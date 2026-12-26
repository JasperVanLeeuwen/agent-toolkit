"""`check`: fails when generated copies differ from what the locked toolkit commit produces.

For CI and git hooks. It reads the lock and regenerates the expected content with the same
`plan()` that install uses; it writes nothing, and ignores every file not in the lock and every
`.mcp.json` server the lock does not record.
"""

from __future__ import annotations

from agent_toolkit.approval import refuse_links, shown
from agent_toolkit.args import ArgumentParser, parse
from agent_toolkit.errors import CheckFailed, UsageError
from agent_toolkit.install import add_common_options, read_mcp_json, read_optional_text, refuse_managed_links
from agent_toolkit.manifest import LOCK_PATH, effective_selections, load_lock, load_manifest
from agent_toolkit.mcp import MCP_JSON, entry_hash
from agent_toolkit.plan import AGENTS_MD, CLAUDE_IMPORT, CLAUDE_MD, PlanOptions, find_block, plan
from agent_toolkit.source import FULL_COMMIT, ToolkitTree, absolute_source, cache_outside, handover, open_toolkit, resolve
from agent_toolkit.textfiles import content_hash, printable

SUMMARY = "Fail if generated toolkit files differ from the locked ref (for CI and git hooks)."
RUN_INSTALL = "run `install`"
MOVE_UPSTREAM = "this is a generated copy: move your edit upstream into the toolkit, then run `install`"


def run(ctx) -> int | None:
    parser = ArgumentParser("agent-toolkit check", SUMMARY)
    add_common_options(parser)
    args = parse(parser, ctx)
    if args is None:
        return 0

    root = ctx.cwd.resolve()
    refuse_links(root, args.manifest, LOCK_PATH)
    manifest = load_manifest(root / args.manifest)
    lock = load_lock(root / LOCK_PATH)
    refuse_managed_links(root, manifest, lock)
    if lock is None:
        fail(ctx, [f"no lock file at {LOCK_PATH}: {RUN_INSTALL}"])

    if not FULL_COMMIT.match(lock.commit):  # git would take it as a ref
        raise UsageError(f"the commit in {LOCK_PATH} is not a full commit ID: {RUN_INSTALL}", help_hint=False)

    disagreements = []
    if lock.source != manifest.source:
        disagreements.append(f"the manifest's source is {shown(manifest.source)} but the lock was installed from {shown(lock.source)}: {RUN_INSTALL}")
    if lock.ref != manifest.ref:
        disagreements.append(f"the manifest pins {manifest.ref} but the lock was installed from {shown(lock.ref)}: {RUN_INSTALL}")
    selected = effective_selections(manifest)
    for key, value in selected.items():
        if lock.selected.get(key) != value:
            disagreements.append(f'the manifest selects {key} {value} but the lock has {_shown_names(lock.selected.get(key))}: {RUN_INSTALL}')
    if disagreements:
        fail(ctx, disagreements)

    cache = cache_outside(args.cache_dir, ctx.env, root)
    locked = open_toolkit(cache, manifest.source, lock.commit, root)
    tree = ToolkitTree(locked.root, locked.source, manifest.ref, lock.commit)
    handed_over = handover("check", ctx, tree, cache)
    if handed_over is not None:
        return handed_over
    current = resolve(cache, absolute_source(manifest.source, root), manifest.ref)
    if current != lock.commit:
        fail(ctx, [f"{manifest.ref} has moved: it now points to {current[:7]} but the lock has {lock.commit[:7]}: {RUN_INSTALL}"])

    agents_md = read_optional_text(root / AGENTS_MD)
    try:
        expected = plan(manifest, tree, agents_md or "", None, PlanOptions())
    except UsageError as error:  # e.g. broken markers in AGENTS.md
        fail(ctx, [f"{error}"])

    problems = []
    for path, data in sorted(expected.files.items()):
        disk = root / path
        if not disk.is_file():
            problems.append(f"missing: {path}: {RUN_INSTALL}")
        elif content_hash(disk.read_bytes()) != content_hash(data):
            problems.append(f"modified: {path}: {MOVE_UPSTREAM}")

    if (lock.files != expected.lock.files or lock.agents_md != expected.lock.agents_md
            or lock.mcp_servers != expected.lock.mcp_servers):
        problems.append(f"the lock does not match what {manifest.ref} generates (was {LOCK_PATH} edited?): {RUN_INSTALL}")

    problems.extend(mcp_problems(root, expected.mcp))

    if agents_md is None:
        problems.append(f"missing: {AGENTS_MD}: {RUN_INSTALL}")
    else:
        span = find_block(agents_md)
        if span is None:
            problems.append(f"{AGENTS_MD} has no agent-toolkit block: {RUN_INSTALL}")
        elif content_hash(agents_md[span[0]:span[1]].encode("utf-8")) != expected.lock.agents_md:
            problems.append(
                f"modified: the agent-toolkit block in {AGENTS_MD}: put repo-specific text outside the "
                f"markers, or move the change upstream into the toolkit; then {RUN_INSTALL}"
            )

    if "claude" in selected["targets"]:
        claude_md = read_optional_text(root / CLAUDE_MD)
        if claude_md is None or not any(line.strip() == CLAUDE_IMPORT for line in claude_md.splitlines()):
            problems.append(f"{CLAUDE_MD} does not import {AGENTS_MD} (no `{CLAUDE_IMPORT}` line): {RUN_INSTALL}")

    if problems:
        fail(ctx, problems)
    count = len(expected.files)
    servers = len(expected.mcp)
    mcp_part = f", {servers} MCP server{'' if servers == 1 else 's'}" if servers else ""
    ctx.stdout.write(
        f"check: ok: agent-toolkit {manifest.ref} ({lock.commit[:7]}), {count} generated "
        f"file{'' if count == 1 else 's'}{mcp_part} and the AGENTS.md block match\n"
    )
    return 0


def _shown_names(value) -> str:
    """A selection from the lock, which can hold anything, shown like the manifest's list."""
    if isinstance(value, list):
        return "[" + ", ".join(f"'{shown(str(name))}'" for name in value) + "]"
    return shown(str(value))


def mcp_problems(root, expected: dict) -> list[str]:
    """Problems with the .mcp.json entries the toolkit owns; other servers are ignored."""
    if not expected:
        return []
    text = read_optional_text(root / MCP_JSON)
    if text is None:
        return [f"missing: {MCP_JSON}: {RUN_INSTALL}"]
    data, problem = read_mcp_json(text)
    if problem:
        return [problem]
    servers = data.get("mcpServers", {})
    problems = []
    for name, wanted in sorted(expected.items()):
        if name not in servers:
            problems.append(f'missing: MCP server "{name}" in {MCP_JSON}: {RUN_INSTALL}')
        elif entry_hash(servers[name]) != entry_hash(wanted):
            problems.append(f'modified: MCP server "{name}" in {MCP_JSON}: {MOVE_UPSTREAM}')
    return problems


def fail(ctx, problems: list[str]):
    for problem in problems:
        ctx.stdout.write(f"check: {printable(problem)}\n")
    raise CheckFailed(f"check failed: {len(problems)} problem{'' if len(problems) == 1 else 's'}")
