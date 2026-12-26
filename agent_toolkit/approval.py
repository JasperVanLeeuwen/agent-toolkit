"""Which toolkit sources the user approved (docs/adr/0005-run-only-approved-sources.md).

The manifest names the toolkit whose code runs, and a branch can change the manifest. So a source
is used only when the user chose it: it is the one the started copy's template names, or it is in
the user's own git configuration. This module only decides; `source.py` runs git and fetches.
"""

from __future__ import annotations

import itertools
import json
import os
import re
import stat
from collections.abc import Iterable, Iterator
from pathlib import Path

from agent_toolkit.errors import UsageError
from agent_toolkit.textfiles import sentenceless

CONFIG_KEY = "agent-toolkit.approvedSource"
APPROVE = f"git config --global --add {CONFIG_KEY}"
TEMPLATE = "templates/consumer/toolkit.json"
ADDRESS = re.compile(r"[\w.-]+@[\w.-]+:")
MAX_SHOWN = 300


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
    """Whether `path` is `folder` or below it, as written or after following links.

    Goes down one folder at a time and stops as soon as it is inside, so that a link in `folder`, which
    can lead to a network host, is never followed, however the way there is spelled.
    """
    folders = [Path(os.path.normcase(f)) for f in (folder, folder.resolve())]

    def below(candidate: Path) -> bool:
        return any(Path(os.path.normcase(candidate)).is_relative_to(f) for f in folders)

    def same(candidate: Path) -> bool:
        try:
            return os.path.samefile(candidate, folder)
        except (OSError, ValueError):
            return False

    written = Path(os.path.abspath(path))
    steps = [*reversed(written.parents), written]
    return below(written) or any(below(step.resolve()) or same(step) for step in steps) or below(path.resolve())


def refuse_links(root: Path, *files: str, folders: Iterable[str] = ()) -> None:
    """Refuses `files` and `folders` (relative to `root`) that are reached through a link in the repository.

    In `folders`, everything below them counts too. Such a link can lead to a network host, to storage that
    answers differently each time it is read, or to files outside the repository that would be changed. It
    is never followed. A path outside the repository is the user's own choice.
    """
    repository = repository_root(root)
    found = {link for file in (*files, *folders) if (link := _link_on_the_way(repository, root / file))}
    found.update(link for folder in folders for link in _links_below(repository, root / folder))
    if found:
        names = "".join(f"\n  {sentenceless(link.relative_to(repository).as_posix())}" for link in sorted(found))
        raise UsageError("these are links, and the toolkit does not read or write through links in the repository. "
                         "Replace each with a real file or folder (remove the link, not what it leads to):"
                         f"{names}", help_hint=False)


def is_linked(root: Path, file: str) -> bool:
    """Whether `file` (relative to `root`) is a link or lies below one in the repository."""
    return _link_on_the_way(repository_root(root), root / file) is not None


def _link_on_the_way(repository: Path, path: Path) -> Path | None:
    """The first link from `repository` down to `path`, `path` included."""
    path = Path(os.path.abspath(path))
    if not path.is_relative_to(repository):
        return None
    steps = [step for step in (*reversed(path.parents), path) if step != repository and step.is_relative_to(repository)]
    return next((step for step in steps if _is_link(step)), None)


def _links_below(repository: Path, folder: Path) -> Iterator[Path]:
    """Every link in `folder`, at any depth. Not `os.walk`: before Python 3.12 it follows junctions."""
    waiting = [] if _link_on_the_way(repository, folder) else [folder]
    while waiting:
        try:
            names = os.listdir(waiting[-1])
        except OSError:  # missing, a file, or not ours to read; then nothing below it is reached either
            names = []
        current = waiting.pop()
        for path in (current / name for name in names):
            try:
                info = os.lstat(path)
            except OSError:  # on Windows, for example, a name that ends in a dot
                name = sentenceless(path.relative_to(repository).as_posix())
                raise UsageError(f"{name} cannot be inspected, so it could be a link; remove it", help_hint=False) from None
            if _is_link_info(info):
                yield path
            elif stat.S_ISDIR(info.st_mode):
                waiting.append(path)


def _is_link(path: Path) -> bool:
    try:
        return _is_link_info(os.lstat(path))
    except OSError:
        return False


def _is_link_info(info: os.stat_result) -> bool:
    junction = getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", None)  # Windows only
    return stat.S_ISLNK(info.st_mode) or (junction is not None and getattr(info, "st_reparse_tag", 0) == junction)


# -- deciding --------------------------------------------------------------------------------


def never_approved(source: str, consumer_root: Path) -> str | None:
    """Why this source is refused whatever the user approved, or None."""
    if source.strip().lower().startswith("file://"):
        return f"the toolkit source \"{shown(source)}\" is a file:// address; name the folder itself instead"
    if not is_folder(source):
        return None
    parts = [part for part in re.split(r"[\\/]+", source) if part != "."]
    if ".." in list(itertools.dropwhile(lambda part: part == "..", parts)):  # past a link, not what it seems
        return f"the toolkit source \"{shown(source)}\" has \"..\" after a folder name; write the path without it"
    repository = repository_root(consumer_root)
    # git tries "<folder>.git" as well, so a repository in such a folder must not pass as "<folder>".
    if (is_inside(consumer_root / source, repository)
            or is_inside(Path(absolute_source(source, consumer_root) + ".git"), repository)):
        return (f"the toolkit source \"{shown(source)}\" is inside this repository, where any branch can change it, "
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
    if not (is_folder(approved) and Path(approved).is_absolute()):
        return False
    return os.path.normcase(Path(approved).resolve()) == os.path.normcase(location)


def approved_from_the_start(location: str, toolkit_root: Path) -> bool:
    source = template_source(toolkit_root)
    return source is not None and matches(source, location)


# -- telling the user ------------------------------------------------------------------------


def shown(source: str, allowed: str = "") -> str:
    """The source, with every character that a shell or a terminal could act on escaped, and cut short.

    Spaces too, unless `allowed`, so that it cannot hold sentences for an agent.
    """
    return sentenceless(source[:MAX_SHOWN], allowed) + ("..." if len(source) > MAX_SHOWN else "")


def _allowed(location: str) -> str:
    """Spaces for a folder that exists: a branch cannot create one outside the repository.

    Only for a location that never_approved() let through, or this would follow the branch's links.
    """
    return " " if is_folder(location) and Path(location).is_dir() else ""


def how_to_approve(location: str) -> str:
    # sh turns two backslashes into one, and reads one before a quote as part of the text. Git Bash
    # also turns a leading // into /.
    changed_by_sh = "\\\\" in location or location.endswith("\\") or is_network_path(location)
    if shown(location, _allowed(location)) != location or changed_by_sh:
        return f'    {APPROVE} "<source>"\nwith <source> replaced by that source, quoted for your shell.'
    return f'    {APPROVE} "{location}"'


def refusal(location: str) -> str:
    return ("the toolkit source is not approved, so nothing was fetched. Its code would run with your permissions.\n"
            "An agent must not approve it by itself: ask the person you work for.\n"
            "The source, as this repository gives it:\n"
            f'    "{shown(location, _allowed(location))}"\n'
            "If you trust it, approve it once on this machine:\n"
            f"{how_to_approve(location)}")
