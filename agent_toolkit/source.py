"""The pinned toolkit source: a per-user git cache, ref resolution and content snapshots.

Layout under the cache folder:

    repos/<sha256(source)[:16]>.git   bare repository of the source
    snapshots/<commit>/               the commit's files, unpacked from `git archive`

Snapshots are written to a temporary folder and renamed into place, with a marker file
written last, so a half-finished snapshot is never used.
"""

from __future__ import annotations

import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tarfile
import uuid
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from agent_toolkit import approval
from agent_toolkit.approval import absolute_source
from agent_toolkit.errors import ToolkitEnvironmentError, UsageError
from agent_toolkit.textfiles import normalize, printable

SNAPSHOT_MARKER = ".agent-toolkit-snapshot"
FULL_COMMIT = re.compile(r"[0-9a-f]{40}\Z")


# -- cache location --------------------------------------------------------------------------


def default_cache_dir(env, platform: str = sys.platform, home: Path | None = None) -> Path:
    home = Path.home() if home is None else home
    if platform == "win32":
        base = env.get("LOCALAPPDATA")
        return (Path(base) if base else home / "AppData" / "Local") / "agent-toolkit"
    if platform == "darwin":
        return home / "Library" / "Caches" / "agent-toolkit"
    base = env.get("XDG_CACHE_HOME")
    return (Path(base) if base else home / ".cache") / "agent-toolkit"


def cache_dir(option: str | None, env) -> Path:
    if option:
        return Path(option)
    if env.get("AGENT_TOOLKIT_CACHE"):
        return Path(env["AGENT_TOOLKIT_CACHE"])
    return default_cache_dir(env)


def cache_outside(option: str | None, env, root: Path) -> Path:
    """The cache folder, absolute. Refused inside the repository: a branch could fill it."""
    cache = root / cache_dir(option, env)
    repository = approval.repository_root(root)
    if approval.is_inside(cache, repository):
        raise UsageError(
            f"the toolkit's cache folder {cache} is inside the repository {repository}, where a branch can "
            "change it; set AGENT_TOOLKIT_CACHE or --cache-dir to a folder outside it", help_hint=False)
    return cache


# -- git -------------------------------------------------------------------------------------


# Variables that point git at a repository (from `git rev-parse --local-env-vars`, plus
# GIT_NAMESPACE). Git exports some of them to hooks, so `check` run from a hook would otherwise
# work on the consumer's repo instead of the cache. The config variables in that list
# (GIT_CONFIG, GIT_CONFIG_PARAMETERS, GIT_CONFIG_COUNT) are kept on purpose, so a person's `-c`
# settings, such as a proxy, still apply.
REPOSITORY_ENV = (
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_DIR", "GIT_GRAFT_FILE",
    "GIT_IMPLICIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_NAMESPACE", "GIT_NO_REPLACE_OBJECTS",
    "GIT_OBJECT_DIRECTORY", "GIT_PREFIX", "GIT_REPLACE_REF_BASE", "GIT_SHALLOW_FILE", "GIT_WORK_TREE",
)


def absolute_path() -> str:
    """PATH without its empty and relative folders, which mean somewhere in the current folder."""
    folders = os.environ.get("PATH", os.defpath).split(os.pathsep)
    return os.pathsep.join(folder for folder in folders if Path(folder.strip('"')).is_absolute())


def find_git() -> str:
    """git's full path, from the absolute folders on PATH.

    Started by name, git would come from the current folder first on Windows, and the current folder
    is the consumer repository: a branch could hold a git.exe. `shutil.which` looks there too.
    """
    name = "git.exe" if os.name == "nt" else "git"
    for folder in absolute_path().split(os.pathsep):
        path = Path(folder.strip('"'), name)
        if folder and path.is_file() and os.access(path, os.X_OK):
            return str(path)
    raise ToolkitEnvironmentError(
        "git was not found on PATH (only its absolute folders are searched); install git to use agent-toolkit"
    )


def git(*args, cwd: Path | None = None, binary: bool = False):
    """Runs git with an argument list (never a shell). Raises ToolkitEnvironmentError on failure."""
    env = {k: v for k, v in os.environ.items() if k.upper() not in REPOSITORY_ENV}
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["PATH"] = absolute_path()  # for the programs git starts, such as ssh
    result = subprocess.run([find_git(), *map(str, args)], cwd=cwd, capture_output=True, env=env)
    if result.returncode != 0:
        message = result.stderr.decode("utf-8", "replace").strip()
        raise ToolkitEnvironmentError(f"git {' '.join(map(str, args[:3]))} failed: {message}")
    return result.stdout if binary else result.stdout.decode("utf-8", "replace").strip()


def _try_git(*args) -> str | None:
    try:
        return git(*args)
    except ToolkitEnvironmentError:
        return None


def _bare_repo(cache: Path, source: str) -> tuple[Path, bool]:
    """The bare repo for `source`, cloning it first if needed. Returns (path, freshly cloned)."""
    approval.refuse_option(source)  # every fetch passes here: manifest, vendor.json and --source
    cache = Path(os.path.abspath(cache))  # git runs in it
    bare = cache / "repos" / (hashlib.sha256(source.encode("utf-8")).hexdigest()[:16] + ".git")
    if (bare / "HEAD").is_file():
        return bare, False
    bare.parent.mkdir(parents=True, exist_ok=True)
    temporary = bare.with_name(f".tmp-{uuid.uuid4().hex}.git")
    try:
        # In the cache folder, because git first looks for a folder named like the address in the
        # current one. --no-local, because a copied object store holds commits nobody published.
        git("clone", "--bare", "--no-local", "--quiet", "--", source, temporary, cwd=bare.parent)
    except ToolkitEnvironmentError as error:
        remove_tree(temporary)
        raise ToolkitEnvironmentError(f"could not fetch the toolkit from {source}: {error}") from None
    if (bare / "HEAD").is_file():  # another process won the race
        remove_tree(temporary)
    else:
        remove_tree(bare)
        temporary.rename(bare)
    return bare, True


def _fetch(bare: Path, source: str) -> None:
    try:
        git("-C", bare, "fetch", "--quiet", "--prune", "--force", "--", source,
            "+refs/heads/*:refs/heads/*", "+refs/tags/*:refs/tags/*")
    except ToolkitEnvironmentError as error:
        raise ToolkitEnvironmentError(f"could not fetch the toolkit from {source}: {error}") from None


def resolve(cache: Path, source: str, ref: str) -> str:
    """The commit `ref` names in `source`. Cached tags and full commit IDs need no network."""
    if not ref or ref.startswith("-"):
        raise UsageError(f'"{ref}" is not a valid ref')
    bare, fresh = _bare_repo(cache, source)
    offline = _try_git("-C", bare, "rev-parse", "--verify", "--quiet", f"refs/tags/{ref}^{{commit}}")
    if offline is None and FULL_COMMIT.match(ref):
        offline = _try_git("-C", bare, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
    if offline:
        return offline
    if not fresh:
        _fetch(bare, source)
    commit = _try_git("-C", bare, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
    if commit is None:
        raise ToolkitEnvironmentError(f'ref "{ref}" was not found in {source}')
    return commit


def require_published(cache: Path, source: str, commit: str) -> None:
    """Refuses a commit that no branch or tag of `source` contains, even when the cache holds it."""
    bare, _ = _bare_repo(cache, source)

    def published():
        return git("-C", bare, "for-each-ref", "--count=1", f"--contains={commit}", "refs/heads", "refs/tags")

    if not published():
        _fetch(bare, source)  # it may have been published since the cache was filled
        if not published():
            raise ToolkitEnvironmentError(
                f"commit {commit[:7]} is on no branch or tag of {source}; run `install`, or pin another "
                "ref if that does not help")


def snapshot(cache: Path, source: str, commit: str) -> Path:
    """The folder holding the files of `commit`, unpacked once and reused."""
    target = cache / "snapshots" / commit
    if (target / SNAPSHOT_MARKER).is_file():
        return target
    bare, _ = _bare_repo(cache, source)
    archive = git("-c", "core.autocrlf=false", "-C", bare, "archive", "--format=tar", commit, binary=True)
    temporary = target.with_name(f".tmp-{commit}-{uuid.uuid4().hex}")
    temporary.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        if hasattr(tarfile, "data_filter"):
            tar.extractall(temporary, filter="data")
        else:  # Python 3.11 before 3.11.4
            tar.extractall(temporary)
    (temporary / SNAPSHOT_MARKER).write_text(commit + "\n", encoding="utf-8")
    if (target / SNAPSHOT_MARKER).is_file():
        remove_tree(temporary)
    else:
        remove_tree(target)
        temporary.rename(target)
    return target


def remove_tree(path: Path) -> None:
    """shutil.rmtree that also removes read-only files (git objects on Windows)."""
    if not path.exists():
        return

    def make_writable(function, failed, _info):
        os.chmod(failed, 0o700)
        function(failed)

    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=make_writable)
    else:
        shutil.rmtree(path, onerror=make_writable)


# -- reading a snapshot ----------------------------------------------------------------------


@dataclass(frozen=True)
class ToolkitTree:
    """Read-only view of the toolkit at one commit. Text comes back with LF line endings."""

    root: Path
    source: str
    ref: str
    commit: str

    def _path(self, relative: str) -> Path:
        return self.root.joinpath(*PurePosixPath(relative).parts)

    def exists(self, relative: str) -> bool:
        return self._path(relative).exists()

    def read(self, relative: str) -> bytes:
        return normalize(self._path(relative).read_bytes())

    def files_under(self, relative: str) -> list[str]:
        """Files below `relative` (posix paths relative to it), sorted, skipping dotfiles and dot-folders."""
        base = self._path(relative)
        found = []
        for folder, dirs, files in os.walk(base):
            dirs[:] = sorted(d for d in dirs if not d.startswith("."))
            for name in files:
                if not name.startswith("."):
                    found.append(Path(folder, name).relative_to(base).as_posix())
        return sorted(found)


HANDOVER_ENV = "AGENT_TOOLKIT_HANDOVER"
OFFERED_ENV = "AGENT_TOOLKIT_OFFERED"  # the started copy asks about optional items, or lists them, itself
# Windows then leaves the current folder out when a program is started by name. Capitals, as in
# os.environ, so that a value the user set is replaced.
NO_CURRENT_FOLDER_ENV = "NODEFAULTCURRENTDIRECTORYINEXEPATH"
TOOLKIT_ROOT = Path(__file__).resolve().parent.parent
LAUNCHER = "agent-toolkit.py"


def handover(command: str, ctx, tree: ToolkitTree, cache: Path) -> int | None:
    """Re-runs `command` with the snapshot's own launcher. None when this code is the right code.

    The pinned ref's code does the work, so the result never depends on which toolkit copy
    the user happened to start. The child gets AGENT_TOOLKIT_HANDOVER=<commit>, so it never
    hands over again.
    """
    launcher = tree.root / LAUNCHER
    if not launcher.is_file() or tree.root.resolve() == TOOLKIT_ROOT:
        return None
    if ctx.env.get(HANDOVER_ENV) == tree.commit:
        return None
    env = dict(os.environ, **{HANDOVER_ENV: tree.commit, OFFERED_ENV: tree.commit, "AGENT_TOOLKIT_CACHE": str(cache)})
    env["PATH"] = absolute_path()  # releases up to v0.6.0 start git by name (see find_git)
    if os.name == "nt":
        env[NO_CURRENT_FOLDER_ENV] = "1"
    ctx.stdout.write(f"agent-toolkit: handing over to the pinned version {printable(tree.ref)} ({tree.commit[:7]})\n")
    result = subprocess.run(
        [sys.executable, str(launcher), command, *ctx.argv],
        cwd=ctx.cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    ctx.stdout.write(result.stdout)
    ctx.stderr.write(result.stderr)
    return result.returncode


def handed_over(cache: Path) -> bool:
    """Whether this code is the cached snapshot that a started copy handed over to.

    The variable alone proves nothing: it could be left over in the user's shell.
    """
    commit = os.environ.get(HANDOVER_ENV, "")
    return (FULL_COMMIT.match(commit) is not None and (TOOLKIT_ROOT / SNAPSHOT_MARKER).is_file()
            and TOOLKIT_ROOT == (cache / "snapshots" / commit).resolve())


def approved_location(source: str, consumer_root: Path) -> str:
    """The source to fetch, absolute. Raises UsageError when the user did not approve it."""
    never = approval.never_approved(source, consumer_root)
    if never:
        raise UsageError(never, help_hint=False)
    location = absolute_source(source, consumer_root)
    approval.refuse_option(location)
    if approval.approved_from_the_start(location, TOOLKIT_ROOT):
        return location
    find_git()  # without git, say that and not that the source is not approved
    # Only the user's own configuration counts. No value and a git error both approve nothing.
    values = _try_git("config", "--global", "--includes", "--null", "--get-all", approval.CONFIG_KEY)
    if not any(approval.matches(value, location) for value in (values or "").split("\0") if value):
        raise UsageError(approval.refusal(location), help_hint=False)
    return location


def open_toolkit(cache: Path, source: str, ref: str, consumer_root: Path) -> ToolkitTree:
    """The toolkit at `ref`, whose code may then run: only approved sources and published commits."""
    asked = handed_over(cache)  # by the started copy
    source = absolute_source(source, consumer_root) if asked else approved_location(source, consumer_root)
    commit = resolve(cache, source, ref)
    if asked and commit != os.environ[HANDOVER_ENV]:  # what it asked about is not this
        raise ToolkitEnvironmentError("the manifest or the pinned ref changed while the command ran; run it again")
    require_published(cache, source, commit)
    return ToolkitTree(snapshot(cache, source, commit), source, ref, commit)
