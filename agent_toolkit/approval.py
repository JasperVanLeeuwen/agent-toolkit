"""Which toolkit sources the user approved (docs/adr/0005-run-only-approved-sources.md).

The manifest names the toolkit whose code runs, and a branch can change the manifest. So a source
is used only when the user chose it: it is the one the started copy's template names, or it is in
the user's own git configuration. This module only decides; `source.py` runs git and fetches.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

from agent_toolkit.errors import UsageError

CONFIG_KEY = "agent-toolkit.approvedSource"
APPROVE = f"git config --global --add {CONFIG_KEY}"
TEMPLATE = "templates/consumer/toolkit.json"
ADDRESS = re.compile(r"[\w.-]+@[\w.-]+:")
# Inside double quotes these mean the same to sh, cmd.exe and PowerShell. ASCII only, so that a
# look-alike letter is noticed. Two backslashes would become one in sh; see is_network_path.
UNSAFE = re.compile(r"[^A-Za-z0-9 ._:/\\@~+-]")


# -- what a source names ---------------------------------------------------------------------


def is_network_path(source: str) -> bool:
    """`\\\\host\\share` or `//host/share`. Resolving one already contacts the host."""
    return re.match(r"[\\/]{2}", source) is not None


def is_folder(source: str) -> bool:
    return not ("://" in source or ADDRESS.match(source) or is_network_path(source))


def absolute_source(source: str, consumer_root: Path) -> str:
    """Local paths are made absolute against the consumer repo; URLs and network paths are left alone."""
    return str((consumer_root / source).resolve()) if is_folder(source) else source


def refuse_option(source: str) -> None:
    if source.lstrip().startswith("-"):
        raise UsageError(f'toolkit source "{source}" must not start with "-": git would read it as an option')


# -- inside the repository -------------------------------------------------------------------


def repository_root(folder: Path) -> Path:
    """The nearest folder that holds `.git`, from `folder` upwards; `folder` itself without one."""
    return next((f for f in (folder, *folder.parents) if (f / ".git").exists()), folder)


def is_inside(path: Path, folder: Path) -> bool:
    """Whether `path` is `folder` or below it, as written or after following links."""
    folders = {os.path.normcase(folder), os.path.normcase(folder.resolve())}
    written = Path(os.path.normcase(os.path.abspath(path)))
    if any(written.is_relative_to(f) for f in folders):
        return True  # before resolving: a link in the repository can lead to a network path
    return any(Path(os.path.normcase(path.resolve())).is_relative_to(f) for f in folders)


# -- deciding --------------------------------------------------------------------------------


def never_approved(source: str, consumer_root: Path) -> str | None:
    """Why this source is refused whatever the user approved, or None."""
    if source.strip().lower().startswith("file://"):
        return f"the toolkit source {shown(source)} is a file:// address; name the folder itself instead"
    if is_folder(source) and is_inside(consumer_root / source, repository_root(consumer_root)):
        return (f"the toolkit source {shown(source)} is inside this repository, where any branch can change it, "
                "so it cannot be approved; use a toolkit outside the repository")
    return None


def template_source(toolkit_root: Path) -> str | None:
    """The source that this toolkit copy's own template names; None without a readable template."""
    try:
        source = json.loads((toolkit_root / TEMPLATE).read_text(encoding="utf-8"))["source"]
    except (OSError, ValueError, LookupError, TypeError):
        return None
    return source if isinstance(source, str) else None


def matches(approved: str, location: str) -> bool:
    """`location` comes from absolute_source(). Addresses match as text, folders as absolute paths."""
    if approved == location:
        return True
    if not (is_folder(location) and is_folder(approved) and Path(approved).is_absolute()):
        return False
    return os.path.normcase(Path(approved).resolve()) == os.path.normcase(location)


# -- telling the user ------------------------------------------------------------------------


def shown(source: str) -> str:
    """The source, with every character that a shell or a terminal could act on escaped."""
    def escape(match):
        code = ord(match.group())
        return f"\\x{code:02x}" if code < 0x100 else f"\\u{code:04x}" if code < 0x10000 else f"\\U{code:08x}"
    return UNSAFE.sub(escape, source)


def how_to_approve(location: str) -> str:
    if UNSAFE.search(location) or is_network_path(location):
        return f'    {APPROVE} "<source>"\nwith <source> replaced by {shown(location)}, quoted for your shell'
    return f'    {APPROVE} "{location}"'


def refusal(location: str) -> str:
    return (f"the toolkit source {shown(location)} is not approved. Its code would run with your permissions, "
            "so nothing was fetched.\nIf you trust it, approve it once on this machine:\n"
            f"{how_to_approve(location)}\n"
            "An agent must not do this by itself: ask the person you work for.")
