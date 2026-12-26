"""`install`: writes the generated copies a consumer's manifest asks for.

Safety rules (openspec/specs/consumer-install): only files listed in the lock are ever
updated or removed, and only `.mcp.json` entries listed in the lock are changed; OpenSpec skills and dotfiles the toolkit did not generate are never
touched; unmanaged or hand-edited files stop the install unless their item is adopted.
All problems are collected first, and nothing is changed when there is any.
"""

from __future__ import annotations

import difflib
import json
import os
from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from pathlib import Path, PurePosixPath

from agent_toolkit import offer
from agent_toolkit.approval import refuse_links
from agent_toolkit.args import ArgumentParser, parse
from agent_toolkit.errors import CheckFailed, UsageError
from agent_toolkit.manifest import (LOCK_PATH, MANIFEST_PATH, Lock, Manifest, add_json_name, dump_lock, load_lock,
                                    load_manifest, parse_manifest, set_json_string)
from agent_toolkit.mcp import MCP_JSON, entry_hash
from agent_toolkit.openspec import is_openspec_skill_dir
from agent_toolkit.plan import (AGENTS_MD, CLAUDE_MD, MANAGED_ROOTS, ROLE_ROOTS, SKILL_ROOTS, Plan, PlanOptions,
                                _eol, plan)
from agent_toolkit.source import HANDOVER_ENV, OFFERED_ENV, ToolkitTree, cache_outside, handed_over, handover, open_toolkit
from agent_toolkit.textfiles import content_hash, is_text, normalize, printable, sentenceless

SUMMARY = "Install the toolkit content the manifest selects (.agents/toolkit.json)."


# -- shared with check -----------------------------------------------------------------------


@dataclass
class State:
    root: Path
    manifest: Manifest
    cache: Path
    tree: ToolkitTree
    lock: Lock | None
    agents_md: str | None
    claude_md: str | None
    mcp_json: str | None = None
    files_read: dict = field(default_factory=dict)  # path -> its bytes, None when it is not there


def add_common_options(parser: ArgumentParser) -> None:
    parser.add_argument("--manifest", default=MANIFEST_PATH, help=f"Manifest path (default: {MANIFEST_PATH}).")
    parser.add_argument("--cache-dir", help="Toolkit cache folder (default: AGENT_TOOLKIT_CACHE or the user cache).")


def read_optional_text(path: Path) -> str | None:
    if not path.is_file():
        return None
    with path.open(encoding="utf-8", newline="") as handle:
        return handle.read()


def load_state(ctx, args, ref: str | None = None) -> State:
    root = ctx.cwd.resolve()
    refuse_links(root, args.manifest, LOCK_PATH)
    manifest_bytes = _bytes(root, args.manifest)
    lock_bytes = _bytes(root, LOCK_PATH)
    manifest = load_manifest(root / args.manifest)
    lock = load_lock(root / LOCK_PATH)
    refuse_managed_links(root, manifest, lock, args.adopt)
    cache = cache_outside(args.cache_dir, ctx.env, root)
    tree = open_toolkit(cache, manifest.source, ref or manifest.ref, root)
    files = root_files(manifest, lock)  # one that is not used may be a link, so it is not read
    # The bytes first: a change between the two reads is then noticed later, and not written over.
    others = {file: _bytes(root, file) for file in files}
    texts = {file: read_optional_text(root / file) for file in files}
    return State(
        root=root,
        files_read={args.manifest: manifest_bytes, LOCK_PATH: lock_bytes, **others},
        manifest=manifest,
        cache=cache,
        tree=tree,
        lock=lock,
        agents_md=texts.get(AGENTS_MD),
        claude_md=texts.get(CLAUDE_MD),
        mcp_json=texts.get(MCP_JSON),
    )


def root_files(manifest: Manifest, lock: Lock | None) -> list[str]:
    """The files at the root of the repository that this manifest and lock use."""
    claude = "claude" in manifest.targets
    files = {AGENTS_MD: True, CLAUDE_MD: claude, MCP_JSON: claude or (lock is not None and bool(lock.mcp_servers))}
    return [file for file, used in files.items() if used]


def refuse_managed_links(root: Path, manifest: Manifest, lock: Lock | None, adopt: Iterable[str] = ()) -> None:
    """Refuses a link in any place `install` would read, write or remove. Needs no toolkit.

    So it runs before the handover, which protects a repository that pins a release without this rule.
    """
    files = root_files(manifest, lock)
    files += [f"{ROLE_ROOTS[target]}/{name}.md" for target in manifest.targets for name in manifest.roles]
    folders = [f"{SKILL_ROOTS[target]}/{name}" for target in manifest.targets for name in manifest.skills]
    # A pinned release up to v0.8.0 removes files from the skill folder of every adopted name, a role's or MCP
    # server's too, whatever the targets.
    selected = {*manifest.skills, *manifest.roles, *manifest.mcp}
    folders += [f"{skill_root}/{name}" for skill_root in SKILL_ROOTS.values() for name in adopt if name in selected]
    for path in filter(is_managed_path, lock.files if lock else ()):  # others are refused later
        files.append(path)
        if folder := skill_folder(path):
            files.append(f"{folder}/SKILL.md")  # read to see whether it is an OpenSpec skill
    refuse_links(root, *files, folders=folders)


def _bytes(root: Path, file: str) -> bytes | None:
    return (root / file).read_bytes() if (root / file).is_file() else None


def is_managed_path(path: str) -> bool:
    """True for a clean relative path inside one of the folders the toolkit writes to."""
    parts = PurePosixPath(path).parts
    if not parts or ".." in parts or "\\" in path or ":" in path or path.startswith("/"):
        return False
    return any(path.startswith(root + "/") and len(parts) > 2 for root in MANAGED_ROOTS)


def item_of(path: str) -> tuple[str, str] | None:
    """("skill" | "role", name) for a managed path."""
    parts = PurePosixPath(path).parts
    prefix = "/".join(parts[:2])
    if prefix in SKILL_ROOTS.values():
        return "skill", parts[2]
    if prefix in ROLE_ROOTS.values():
        return "role", PurePosixPath(parts[2]).stem
    return None


def skill_folder(path: str) -> str | None:
    item = item_of(path)
    if item and item[0] == "skill":
        return "/".join(PurePosixPath(path).parts[:3])
    return None


# -- install ---------------------------------------------------------------------------------


@dataclass
class Change:
    kind: str  # create, update, remove
    path: str
    data: bytes | None = None


def add_install_options(parser: ArgumentParser) -> None:
    """The options `install` and `upgrade` share."""
    add_common_options(parser)
    parser.add_argument("--dry-run", action="store_true", help="Show what would change; change nothing.")
    parser.add_argument("--add", action="append", default=[], metavar="NAME",
                        help="Select this skill, instruction fragment, role or MCP server in the manifest too.")
    parser.add_argument("--adopt", action="append", default=[], metavar="NAME",
                        help="Replace an unmanaged or hand-edited copy of this skill, role or MCP server (diff shown first).")
    claude = parser.add_mutually_exclusive_group()
    claude.add_argument("--migrate-claude-md", action="store_true",
                        help="Move existing CLAUDE.md content into AGENTS.md and make CLAUDE.md import it.")
    claude.add_argument("--keep-claude-md", action="store_true",
                        help="Keep existing CLAUDE.md content and add the @AGENTS.md import line.")


def run(ctx) -> int | None:
    parser = ArgumentParser("agent-toolkit install", SUMMARY)
    add_install_options(parser)
    args = parse(parser, ctx)
    return 0 if args is None else choose_and_install(ctx, args)


def choose_and_install(ctx, args, ref: str | None = None) -> int:
    """Settles the optional items, writes the manifest (with `ref`, for `upgrade`) and installs from it.

    Nothing is written while a question waits, and nothing at all when a file that was read before it
    changed since: a question can wait for minutes, in which someone edits or switches
    branches. The manifest's original bytes are put back when the install does not succeed and after a
    dry run.
    """
    root = ctx.cwd.resolve()
    path = root / args.manifest
    name = Path(args.manifest).as_posix()
    state = load_state(ctx, args, ref)
    chosen, unasked, used = settle_optional_items(ctx, args, state)
    original = state.files_read[args.manifest]
    text = original.decode("utf-8")
    edits = [set_json_string(text, "ref", ref)] if ref is not None else []
    text = edits[0][0] if edits else text
    for item in chosen:
        edits.append(add_json_name(text, item.key, item.name))
        text = edits[-1][0]
    state.manifest = parse_manifest(text, path)
    refuse_links(root, args.manifest, LOCK_PATH)
    refuse_managed_links(root, state.manifest, state.lock, args.adopt)
    changed = [file for file, before in state.files_read.items() if _bytes(root, file) != before]
    if changed:
        raise CheckFailed(f"{', '.join(changed)} changed while the command ran; nothing was written. Run it again.")
    new_needs = offer.with_new_needs(used, root, state.manifest.targets)
    for item in chosen:
        ctx.stdout.write(f"  select {item.name} in {name}\n")
    if any(reformatted for _, reformatted in edits):
        ctx.stdout.write(f"  note: {name} could not be edited in place and is written with two-space indents\n")

    data = text.encode("utf-8")
    succeeded = written = False
    try:
        if data != original:
            written = True
            path.write_bytes(data)
        code = _install(ctx, args, state)
        succeeded = code == 0
    finally:
        if written and (not succeeded or args.dry_run):
            refuse_links(root, args.manifest)
            path.write_bytes(original)
    if succeeded and new_needs:
        offer.write_new_needs(ctx.stdout, new_needs, person=offer.can_ask(ctx))
    if succeeded and unasked:
        offer.write_list(ctx.stdout, unasked, state.tree, can_add=not handed_over(state.cache),
                         dry_run=args.dry_run)
    return code


def settle_optional_items(ctx, args, state: State) -> tuple[list[offer.Item], list[offer.Item], list[offer.Item]]:
    """(items to add to the manifest, items to list because nobody could be asked, items in use).

    The items in use are the selected ones and those `--add` names, not what a person just read and chose.
    """
    tree = state.tree
    child = handed_over(state.cache)
    if child and os.environ.get(OFFERED_ENV) == os.environ[HANDOVER_ENV]:
        return [], [], []  # the started copy does it
    offered = offer.offered(tree)
    chosen = offer.named(args.add, offered, state.manifest, tree.ref)
    optional = offer.optional(offered, state.manifest)
    used = [item for item in offered if item not in optional or item in chosen]
    if state.lock is not None and state.lock.commit == tree.commit:
        return chosen, [], used
    servers = (read_mcp_json(state.mcp_json)[0] or {}).get("mcpServers", {})
    left = [item for item in optional if item not in chosen
            and not offer.on_disk(item, state.root, state.manifest.targets, servers)]
    if not left:
        return chosen, [], used
    if args.dry_run or child or not offer.can_ask(ctx):
        return chosen, left, used
    return chosen + offer.ask(ctx, left, tree.ref), [], used


def _argv(args) -> list[str]:
    """The arguments for the pinned release: without `--add`, which it may not know and the manifest now holds."""
    argv = [f"--manifest={args.manifest}"]
    if args.cache_dir:
        argv.append(f"--cache-dir={args.cache_dir}")
    if args.dry_run:
        argv.append("--dry-run")
    argv += [f"--adopt={name}" for name in args.adopt]
    if args.migrate_claude_md:
        argv.append("--migrate-claude-md")
    if args.keep_claude_md:
        argv.append("--keep-claude-md")
    return argv


def _install(ctx, args, state: State) -> int:
    code = handover("install", replace(ctx, argv=_argv(args)), state.tree, state.cache)
    if code is not None:
        return code
    selected_items = set(state.manifest.skills) | set(state.manifest.roles) | set(state.manifest.mcp)
    for name in args.adopt:
        if name not in selected_items:
            raise UsageError(f'--adopt: "{name}" is not a selected skill, role or MCP server in the manifest')
    options = PlanOptions("migrate" if args.migrate_claude_md else "keep" if args.keep_claude_md else None)
    result = plan(state.manifest, state.tree, state.agents_md, state.claude_md, options)
    changes, diffs, notes = decide(state, result, set(args.adopt))

    tree = state.tree
    ctx.stdout.write(f"install: agent-toolkit {tree.ref} ({tree.commit[:7]}) from {tree.source}\n")
    for text in diffs:
        ctx.stdout.write(printable(text))
    for note in notes:
        ctx.stdout.write(f"  {note}\n")
    for change in changes:
        ctx.stdout.write(f"  {change.kind} {sentenceless(change.path)}\n")
    if not changes:
        ctx.stdout.write("install: up to date; nothing to change\n")
        return 0
    if args.dry_run:
        ctx.stdout.write("install: dry run; nothing was changed\n")
        return 0
    apply(state.root, changes)
    counts = {kind: sum(1 for c in changes if c.kind == kind) for kind in ("create", "update", "remove")}
    ctx.stdout.write(f"install: {counts['create']} created, {counts['update']} updated, {counts['remove']} removed\n")
    return 0


def decide(state: State, result: Plan, adopt: set[str]) -> tuple[list[Change], list[str], list[str]]:
    """(changes, diffs, notes) install would make, or CheckFailed listing every reason it must not."""
    root = state.root
    old = state.lock.files if state.lock else {}
    problems: list[str] = []
    writes: list[Change] = []
    removes: list[Change] = []
    diffs: list[str] = []

    for path in sorted(old):
        if not is_managed_path(path):
            problems.append(
                f"{sentenceless(path)}: the lock lists a file outside the folders agent-toolkit manages "
                f"({', '.join(MANAGED_ROOTS)}); refusing to touch it. Restore the lock from git."
            )

    folders = {skill_folder(p) for p in [*result.files, *(p for p in old if is_managed_path(p))]}
    openspec_folders = {f for f in folders if f and (root / f).is_dir() and is_openspec_skill_dir(root / f)}
    for folder in sorted(openspec_folders):
        problems.append(
            f"{sentenceless(folder)}: is an OpenSpec skill (or its SKILL.md cannot be read); agent-toolkit never "
            "writes or removes OpenSpec skills. Remove that skill from the manifest or rename the toolkit skill."
        )

    for path, data in sorted(result.files.items()):
        if skill_folder(path) in openspec_folders:
            continue
        disk = root / path
        kind, name = result.items[path]
        if disk.is_dir():
            problems.append(f"{path}: is a folder, but install needs to write a file there")
            continue
        if not disk.exists():
            writes.append(Change("create", path, data))
            continue
        current = disk.read_bytes()
        if content_hash(current) == content_hash(data):
            continue
        if name in adopt:
            diffs.append(unified_diff(path, current, data))
            writes.append(Change("update", path, data))
        elif path in old and content_hash(current) == old[path]:
            writes.append(Change("update", path, data))
        elif path in old:
            problems.append(
                f"{path}: was edited by hand since the last install. Move your edit upstream into the "
                f"toolkit (or discard it), or run `install --adopt {name}` to overwrite it."
            )
        else:
            problems.append(
                f'{path}: exists, was not generated by agent-toolkit and differs from the toolkit\'s {kind} '
                f'"{name}". Run `install --adopt {name}` to replace it (the differences are shown first).'
            )

    # Only the folders this install writes an adopted skill to: a role or MCP server has none, and a folder
    # of the same name elsewhere is the consumer's own.
    adopted_folders = {skill_folder(path) for path, (_, name) in result.items.items() if name in adopt} - {None}
    for folder in sorted(adopted_folders - openspec_folders):
        for file in sorted((root / folder).rglob("*")):
            relative = file.relative_to(root).as_posix()
            if file.is_file() and relative not in result.files and not file.name.startswith("."):
                removes.append(Change("remove", relative))

    for path, locked_hash in sorted(old.items()):
        if path in result.files or not is_managed_path(path) or skill_folder(path) in openspec_folders:
            continue
        disk = root / path
        if not disk.is_file():
            continue
        if content_hash(disk.read_bytes()) != locked_hash and skill_folder(path) not in adopted_folders:
            problems.append(
                f"{sentenceless(path)}: was edited by hand since the last install, so it is not removed. Move "
                "the edit upstream or delete the file yourself, then run install."
            )
            continue
        if all(change.path != path for change in removes):
            removes.append(Change("remove", path))

    mcp_change, mcp_diffs, notes, mcp_problems = decide_mcp(state, result, adopt)
    diffs.extend(mcp_diffs)
    problems.extend(mcp_problems)
    if mcp_change is not None:
        (removes if mcp_change.kind == "remove" else writes).append(mcp_change)

    if result.agents_md != state.agents_md:
        kind = "create" if state.agents_md is None else "update"
        writes.append(Change(kind, AGENTS_MD, result.agents_md.encode("utf-8")))
    if result.claude_md is not None:
        kind = "create" if state.claude_md is None else "update"
        writes.append(Change(kind, CLAUDE_MD, result.claude_md.encode("utf-8")))
    lock_bytes = dump_lock(result.lock)
    lock_path = root / LOCK_PATH
    current_lock = lock_path.read_bytes() if lock_path.is_file() else None
    if current_lock is None or normalize(current_lock) != lock_bytes:
        writes.append(Change("create" if current_lock is None else "update", LOCK_PATH, lock_bytes))

    if problems:
        raise CheckFailed("install stopped; nothing was changed:\n  " + "\n  ".join(problems))
    return sorted(removes, key=lambda c: c.path) + writes, diffs, notes


BOM = "\ufeff"  # some Windows editors start JSON files with one; kept as found


def read_mcp_json(text: str | None) -> tuple[dict | None, str | None]:
    """(parsed .mcp.json or {} when missing, problem). Shared with check."""
    if text is None:
        return {}, None
    try:
        data = json.loads(text.removeprefix(BOM))
    except json.JSONDecodeError as error:
        return None, f"{MCP_JSON}: is not valid JSON ({error.msg}, line {error.lineno}); fix it by hand, then run install"
    if not isinstance(data, dict) or not isinstance(data.get("mcpServers", {}), dict):
        return None, f'{MCP_JSON}: must be a JSON object whose "mcpServers" is an object; fix it by hand'
    return data, None


def decide_mcp(state: State, result: Plan, adopt: set[str]):
    """(change to .mcp.json or None, diffs, notes, problems) for the MCP entries the toolkit owns."""
    owned = state.lock.mcp_servers if state.lock else {}
    if not result.mcp and not owned:
        return None, [], [], []
    data, problem = read_mcp_json(state.mcp_json)
    if problem:
        return None, [], [], [problem]
    servers = dict(data.get("mcpServers", {}))
    diffs, notes, problems = [], [], []
    for name, wanted in result.mcp.items():
        current = servers.get(name)
        if current is None:
            notes.append(f'add MCP server "{name}" to {MCP_JSON}')
        elif entry_hash(current) == entry_hash(wanted):
            continue
        elif name in adopt:
            diffs.append(_entry_diff(name, current, wanted))
            notes.append(f'update MCP server "{name}" in {MCP_JSON}')
        elif name in owned and entry_hash(current) == owned[name]:
            notes.append(f'update MCP server "{name}" in {MCP_JSON}')
        elif name in owned:
            problems.append(
                f'{MCP_JSON}: MCP server "{name}" was edited by hand since the last install. Move your edit '
                f"upstream into the toolkit (or discard it), or run `install --adopt {name}` to overwrite it."
            )
            continue
        else:
            problems.append(
                f'{MCP_JSON}: MCP server "{name}" exists, was not written by agent-toolkit and differs from the '
                f"toolkit's. Run `install --adopt {name}` to replace it (the differences are shown first)."
            )
            continue
        servers[name] = wanted
    for name, locked in sorted(owned.items()):
        if name in result.mcp or name not in servers:
            continue
        if entry_hash(servers[name]) != locked:
            problems.append(
                f'{MCP_JSON}: MCP server "{sentenceless(name)}" was edited by hand since the last install, so it is not '
                "removed. Move the edit upstream or delete the entry yourself, then run install."
            )
            continue
        del servers[name]
        notes.append(f'remove MCP server "{sentenceless(name)}" from {MCP_JSON}')
    if not notes or problems:
        return None, diffs, notes, problems
    if not servers and set(data) <= {"mcpServers"}:
        return Change("remove", MCP_JSON), diffs, notes, problems
    data["mcpServers"] = servers
    eol = _eol(state.mcp_json) if state.mcp_json else "\n"
    text = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").replace("\n", eol)
    if state.mcp_json and state.mcp_json.startswith(BOM):
        text = BOM + text
    return Change("create" if state.mcp_json is None else "update", MCP_JSON, text.encode("utf-8")), diffs, notes, problems


def _entry_diff(name: str, current, wanted) -> str:
    lines = difflib.unified_diff(
        (json.dumps(current, indent=2, sort_keys=True) + "\n").splitlines(keepends=True),
        (json.dumps(wanted, indent=2, sort_keys=True) + "\n").splitlines(keepends=True),
        fromfile=f'{MCP_JSON} "{name}" (current)',
        tofile=f'{MCP_JSON} "{name}" (toolkit)',
    )
    return "".join(lines)


def unified_diff(path: str, current: bytes, new: bytes) -> str:
    if not (is_text(current) and is_text(new)):
        return f"  {path}: binary content differs\n"
    lines = difflib.unified_diff(
        normalize(current).decode("utf-8").splitlines(keepends=True),
        new.decode("utf-8").splitlines(keepends=True),
        fromfile=f"{path} (current)",
        tofile=f"{path} (toolkit)",
    )
    return "".join(line if line.endswith("\n") else line + "\n" for line in lines)


def apply(root: Path, changes: list[Change]) -> None:
    for change in changes:
        path = root / change.path
        if change.kind == "remove":
            path.unlink()
            prune_empty_folders(root, change.path)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(change.data)


def prune_empty_folders(root: Path, removed: str) -> None:
    """Removes folders left empty by a removal, up to (not including) the managed root."""
    parts = PurePosixPath(removed).parts
    stop = root.joinpath(*parts[:2])
    folder = (root / removed).parent
    while folder != stop and stop in folder.parents and folder.is_dir() and not any(folder.iterdir()):
        folder.rmdir()
        folder = folder.parent
