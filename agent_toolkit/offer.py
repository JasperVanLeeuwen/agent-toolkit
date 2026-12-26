"""Optional items: what the toolkit offers and the manifest does not select.

`install` and `upgrade` ask a person in a terminal about each one, and list them when nobody can
answer (openspec/specs/optional-items). Only a person's answer or `--add` selects an item. This module
writes no file; the names it returns are added to the manifest by `install`.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from agent_toolkit import mcp
from agent_toolkit.approval import is_linked
from agent_toolkit.errors import CheckFailed, UsageError
from agent_toolkit.frontmatter import parse_frontmatter
from agent_toolkit.manifest import MANIFEST_PATH, Manifest, effective_selections
from agent_toolkit.names import is_valid_name
from agent_toolkit.openspec import is_openspec_skill_dir
from agent_toolkit.plan import ROLE_ROOTS, SKILL_ROOTS
from agent_toolkit.source import ToolkitTree
from agent_toolkit.textfiles import escaped, writable

KINDS = {"skills": "skill", "instructions": "instruction fragment", "roles": "role", "mcp": "MCP server"}
LONGEST_DESCRIPTION = 160
LONGEST_NEEDS = 500  # what `validate` allows for `compatibility`


@dataclass(frozen=True)
class Item:
    key: str  # the manifest list it belongs to
    name: str
    description: str = ""
    path: str = ""  # its file in the toolkit
    needs: str = ""  # a skill's `compatibility`: what it does not bring itself

    @property
    def needs_line(self) -> str:
        return f"    Needs: {self.needs}\n" if self.needs else ""

    def __str__(self) -> str:
        return f"{KINDS[self.key]} {self.name}" + (f": {self.description}" if self.description else "")


# -- finding ---------------------------------------------------------------------------------


def offered(tree: ToolkitTree) -> list[Item]:
    """Every item a manifest can select from `tree`. One that cannot be read never stops an install."""
    items = []
    for path in tree.files_under("skills"):
        name, _, rest = path.partition("/")
        if rest == "SKILL.md" and is_valid_name(name) and not is_openspec_skill_dir(tree.root / "skills" / name):
            items.append(_item(tree, "skills", name, f"skills/{path}"))
    for key in ("instructions", "roles"):
        for path in tree.files_under(key):
            name = path.removesuffix(".md")
            if name != path and is_valid_name(name):
                items.append(_item(tree, key, name, f"{key}/{path}"))
    if tree.exists(mcp.SERVERS_PATH):
        try:
            servers = mcp.load(tree.read(mcp.SERVERS_PATH).decode("utf-8"), mcp.SERVERS_PATH)
        except (UsageError, UnicodeDecodeError):
            servers = {}
        items += [Item("mcp", name, _short(servers[name]["description"]), mcp.SERVERS_PATH) for name in sorted(servers)]
    return items


def optional(items: list[Item], manifest: Manifest) -> list[Item]:
    selected = effective_selections(manifest)
    return [item for item in items if item.name not in selected[item.key]
            and (item.key != "mcp" or "claude" in manifest.targets)]


def on_disk(item: Item, root: Path, targets: tuple[str, ...], servers: dict) -> bool:
    """Whether the repository has the item although the manifest does not select it, such as a hand copy.

    A link counts, and is not followed: it can lead to a network host.
    """
    if item.key == "mcp":
        return item.name in servers
    if item.key == "skills":
        places = [f"{SKILL_ROOTS[target]}/{item.name}/SKILL.md" for target in targets]
    elif item.key == "roles":
        places = [f"{ROLE_ROOTS[target]}/{item.name}.md" for target in targets]
    else:
        places = []  # a fragment is only ever part of the managed block
    return any(is_linked(root, place) or (root / place).exists() for place in places)


def _item(tree: ToolkitTree, key: str, name: str, path: str) -> Item:
    try:
        text = tree.read(path).decode("utf-8")
        if key == "instructions":
            heading = next((line.lstrip("#") for line in text.splitlines() if line.startswith("#")), "")
            return Item(key, name, _short(heading), path)
        data = parse_frontmatter(text).data or {}
        return Item(key, name, _short(data.get("description")), path, _needs(data) if key == "skills" else "")
    except Exception:  # noqa: BLE001  (a description is a courtesy; `validate` reports what is wrong with it)
        return Item(key, name, path=path)


def _needs(data: dict) -> str:
    return _line(data.get("compatibility"), LONGEST_NEEDS)


def with_new_needs(items: list[Item], root: Path, targets: tuple[str, ...]) -> list[Item]:
    """The skills whose needs no copy in the repository states in the same words.

    Call it before the install, which brings the copies up to date, and only once links are refused.
    """
    def stated(item: Item, target: str) -> str:
        try:
            text = (root / SKILL_ROOTS[target] / item.name / "SKILL.md").read_text(encoding="utf-8")
            return _needs(parse_frontmatter(text).data or {})
        except (OSError, ValueError):  # no copy, or one that cannot be read
            return ""

    return [item for item in items if item.needs and all(stated(item, target) != item.needs for target in targets)]


def _short(description) -> str:
    """The first sentence, as `_line` gives it."""
    return _line(description, LONGEST_DESCRIPTION, first_sentence=True)


def _line(value, longest: int, *, first_sentence: bool = False) -> str:
    """A text from the toolkit on one line, cut at `longest`, without control characters."""
    if not isinstance(value, str):
        return ""
    text = " ".join(value.split())
    end = text.find(". ") if first_sentence else -1
    text = text if end < 0 else text[: end + 1]
    if len(text) > longest:
        text = text[:longest].rstrip() + "..."
    return _visible(text)


def _visible(text: str) -> str:
    return "".join(c if c.isprintable() else escaped(c) for c in text)


# -- choosing --------------------------------------------------------------------------------


def named(names: list[str], items: list[Item], manifest: Manifest, ref: str) -> list[Item]:
    """The items `--add` names that the manifest does not select yet."""
    selected = effective_selections(manifest)
    found = []
    for name in dict.fromkeys(names):
        matches = [item for item in items if item.name == name]
        if not matches:
            raise UsageError(f'--add: the toolkit at {ref} offers no item "{name}"')
        if len(matches) > 1:
            kinds = " and a ".join(KINDS[item.key] for item in matches)
            raise UsageError(f'--add: "{name}" is a {kinds}; add it to the right list in the manifest yourself')
        found += [item for item in matches if name not in selected[item.key]]
    return found


def ask(ctx, items: list[Item], ref: str) -> list[Item]:
    """The items the person says yes to. Stopping at a question raises, so nothing gets installed."""
    try:
        return _ask(ctx.stdin, ctx.stdout, items, ref)
    except (KeyboardInterrupt, EOFError):
        ctx.stdout.write("\n")
        raise CheckFailed("stopped at a question; nothing was changed") from None


def _ask(stdin, out, items: list[Item], ref: str) -> list[Item]:
    out.write(f"\nagent-toolkit {ref} offers items this repository does not use. "
              "Press Enter to leave one out; `--add NAME` adds it later.\n")
    chosen = []
    for item in items:
        out.write(writable(f"  {item}\n{item.needs_line}", out))
        while True:
            out.write("    Add it? [y/N] ")
            out.flush()
            line = stdin.readline()
            if not line:
                raise EOFError
            answer = line.strip().lower()
            if answer in ("y", "yes"):
                chosen.append(item)
            if answer in ("y", "yes", "n", "no", ""):
                break
    out.write("\n")
    return chosen


def write_list(out, items: list[Item], tree: ToolkitTree, *, can_add: bool, dry_run: bool) -> None:
    """Lists the items nobody was asked about. `can_add`: the started copy knows `--add`."""
    if can_add:
        again = "run the same command again without `--dry-run` and" if dry_run else "run the same command again"
        how = f"{again} with `--add NAME`, for example `--add {items[0].name}`"
    else:
        how = f"add its name to {', '.join(f'`{key}`' for key in KINDS)} in {MANIFEST_PATH} and run `install`"
    lines = "".join(f"  {item}\n{item.needs_line}" for item in items)
    # The snapshot is on disk, so reading it needs no network and shows the offered version. Its folder is the
    # user's own setting, so a space in it stays one. `abspath`, because a relative setting starts in the current
    # folder, whose name a branch can choose.
    folder = _visible(os.path.abspath(tree.root))
    files = ", ".join(dict.fromkeys(item.path for item in items))
    out.write(writable(
        f"\nagent-toolkit {tree.ref} offers items this repository does not use:\n{lines}"
        "Agents: ask the person you work for which of these to add; do not choose for them. Tell them what each one "
        f"does and needs, recommendations included. Before you advise for or against one, read it in {folder}:\n  {files}\n"
        f"To add one, {how}.\n", out))


def write_new_needs(out, items: list[Item], *, person: bool) -> None:
    """Says what items the repository already uses need. `person`: a person reads it in a terminal."""
    lines = "".join(f"  {KINDS[item.key]} {item.name}\n{item.needs_line}" for item in items)
    agents = "" if person else "Agents: tell the person you work for.\n"
    out.write(writable(f"\nNeeds of items this repository uses, new or changed:\n{lines}{agents}", out))


def can_ask(ctx) -> bool:
    return is_terminal(ctx.stdin) and is_terminal(ctx.stdout)


def is_terminal(stream) -> bool:
    try:
        if stream is None or not stream.isatty():
            return False
        descriptor = stream.fileno() if os.name == "nt" else None
    except (OSError, ValueError):  # closed; or, on Windows, a stream without a descriptor
        return stream is not None and not stream.closed
    if descriptor is None:
        return True
    # Windows also calls NUL a terminal; only a console has a mode.
    import ctypes
    import msvcrt
    from ctypes import wintypes
    mode = wintypes.DWORD()
    handle = wintypes.HANDLE(msvcrt.get_osfhandle(descriptor))
    return bool(ctypes.WinDLL("kernel32").GetConsoleMode(handle, ctypes.byref(mode)))
