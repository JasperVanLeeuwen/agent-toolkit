#!/usr/bin/env python3
"""Checks that the current branch is ready for review, and says what is missing.

Usage: python ready.py [--base <branch>]

Prints one line per check and a verdict. Exit codes: 0 ready, 1 a check failed, 2 usage or
configuration error, 3 the environment cannot run it. The configuration is .agents/ready.json in the
repository; the format is in the skill's SKILL.md. Standard library only.
"""

import sys

if sys.version_info < (3, 11):
    sys.stderr.write("ready: needs Python 3.11 or later, this is %d.%d\n" % sys.version_info[:2])
    sys.exit(3)

import argparse
import functools
import json
import os
import re
import signal
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

CONFIG = ".agents/ready.json"
DEFAULT_TIMEOUT = 600
PASS, WARN, FAIL, SKIP = "PASS", "WARN", "FAIL", "SKIP"

# git sets some of these for hooks. Inherited, they would point git, and the repository's own
# commands, at another repository or index.
REPOSITORY_ENV = (
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_DIR", "GIT_GRAFT_FILE",
    "GIT_IMPLICIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_NAMESPACE", "GIT_NO_REPLACE_OBJECTS",
    "GIT_OBJECT_DIRECTORY", "GIT_PREFIX", "GIT_REPLACE_REF_BASE", "GIT_SHALLOW_FILE", "GIT_WORK_TREE",
)


class Stop(Exception):
    """Ends the run with a message and an exit code."""

    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code


def clean(text: str) -> str:
    """The text on one line, without characters that could forge a line or disturb a terminal."""
    return "".join(c if c.isprintable() else "?" for c in text)


# -- programs and git ------------------------------------------------------------------------


def clean_env() -> dict:
    return {k: v for k, v in os.environ.items() if k.upper() not in REPOSITORY_ENV}


def executable(path: Path) -> str | None:
    """`path` when it can be run, on Windows with the extension it needs (npm is npm.cmd)."""
    candidates = [path]
    if os.name == "nt":
        extensions = os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD").lower().split(";")
        if path.suffix.lower() not in extensions:
            candidates = [path.with_name(path.name + extension) for extension in extensions if extension]
    return next((str(c) for c in candidates if c.is_file() and os.access(c, os.X_OK)), None)


def find_program(root: Path, program: str) -> str | None:
    """The program's full path: under `root` when it names a folder, otherwise on PATH.

    Not shutil.which: on Windows that looks in the current folder first, as the system itself does,
    so a branch could plant a git.exe that runs instead of git.
    """
    if os.path.dirname(program):
        return executable(root / program)
    folders = [folder.strip('"') for folder in os.environ.get("PATH", "").split(os.pathsep)]
    found = (executable(Path(folder, program)) for folder in folders if os.path.isabs(folder))
    return next((path for path in found if path), None)


@functools.cache
def git_program() -> str:
    program = find_program(Path.cwd(), "git")
    if program is None:
        raise Stop(3, "git was not found on PATH")
    return program


def run_git(cwd: Path, *args: str) -> tuple[str | None, str]:
    """(git's output or None when it fails, the end of its error text)."""
    env = dict(clean_env(), GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")
    env.pop("GIT_DIFF_OPTS", None)  # it would override -U0
    result = subprocess.run([git_program(), "-c", "core.quotePath=false", "-c", "log.showRoot=true", *args],
                            cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True)
    error = " ".join(result.stderr.decode("utf-8", "replace").split())
    return (result.stdout.decode("utf-8", "replace") if result.returncode == 0 else None), error[-600:]


def try_git(cwd: Path, *args: str) -> str | None:
    return run_git(cwd, *args)[0]


def git(cwd: Path, *args: str) -> str:
    output, error = run_git(cwd, *args)
    if output is None:
        raise Stop(3, f"git {args[0]} failed: {error}")
    return output


# -- configuration ---------------------------------------------------------------------------


@dataclass
class Command:
    name: str
    run: list
    timeout: float = DEFAULT_TIMEOUT


@dataclass
class Config:
    base: str | None = None
    commands: list = field(default_factory=list)
    allow_secrets_in: list = field(default_factory=list)


def is_text(value) -> bool:
    return isinstance(value, str) and value != "" and value.isprintable()


def load_config(root: Path) -> Config:
    path = root / CONFIG
    if not path.is_file():
        return Config()

    def wrong(problem: str) -> Stop:
        return Stop(2, f"{CONFIG}: {problem}")

    def only(data: dict, allowed: tuple, where: str) -> None:
        for key in data:
            if key not in allowed:
                raise wrong(f'{where}unknown key "{key}"; allowed keys are {", ".join(allowed)}')

    def once(pairs: list) -> dict:
        for key, _ in pairs:
            if [other for other, _ in pairs].count(key) > 1:
                raise wrong(f'"{key}" is given twice')
        return dict(pairs)

    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=once)
    except (ValueError, RecursionError) as error:
        raise wrong(f"not valid JSON: {error}") from None
    if not isinstance(data, dict):
        raise wrong("must be an object")
    only(data, ("base", "commands", "allowSecretsIn"), "")
    if "base" in data and not is_text(data["base"]):
        raise wrong('"base" must be a branch name')
    allowed = data.get("allowSecretsIn", [])
    if not isinstance(allowed, list) or not all(is_text(item) for item in allowed):
        raise wrong('"allowSecretsIn" must be a list of file paths')
    listed = data.get("commands", [])
    if not isinstance(listed, list):
        raise wrong('"commands" must be a list')
    commands = []
    for number, item in enumerate(listed, 1):
        where = f"command {number}: "
        if not isinstance(item, dict):
            raise wrong(f'{where}must be an object with "name" and "run"')
        only(item, ("name", "run", "timeout"), where)
        name, run, timeout = item.get("name"), item.get("run"), item.get("timeout", DEFAULT_TIMEOUT)
        if not is_text(name):
            raise wrong(f'{where}"name" must be a short text on one line')
        if name in [command.name for command in commands]:
            raise wrong(f'{where}the name "{name}" is used twice')
        if not isinstance(run, list) or not run or not all(isinstance(arg, str) for arg in run):
            raise wrong(f'{where}"run" must be a list of strings, the program first')
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0 < timeout <= 86400:
            raise wrong(f'{where}"timeout" must be a number of seconds above 0 and at most 86400')
        commands.append(Command(name, run, timeout))
    return Config(data.get("base"), commands, allowed)


# -- the repository --------------------------------------------------------------------------


@dataclass
class Repo:
    root: Path
    config: Config
    branch: str | None  # None on a detached HEAD
    base: str
    merge_base: str  # the commit where the branch left the base


def resolve(root: Path, name: str) -> str | None:
    """The commit `name` stands for, or None. Never lets git read the name as an option."""
    if name.startswith("-"):
        return None
    commit = try_git(root, "rev-parse", "--verify", "--quiet", name + "^{commit}")
    return commit.strip() if commit else None


def find_base(root: Path, option: str | None, config: Config) -> tuple[str, str]:
    """(name, commit) of the branch to compare with. A branch wins over a tag with its name."""
    named = option or config.base
    remote = (try_git(root, "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD") or "").strip()
    for name in (named,) if named else (remote, "main", "master"):
        if not name or name.startswith("-"):
            continue
        for shown, ref in ((name, f"refs/heads/{name}"), (name, f"refs/remotes/{name}"), (name, name),
                           (f"origin/{name}", f"refs/remotes/origin/{name}")):
            commit = resolve(root, ref)
            if commit:
                return shown, commit
    if named:
        raise Stop(2, f'the base "{named}" is not a branch or commit here')
    raise Stop(2, f'cannot tell which branch to compare with: pass --base <branch> or set "base" in {CONFIG}')


def open_repo(option: str | None) -> Repo:
    top, error = run_git(Path.cwd(), "rev-parse", "--show-toplevel")
    if not top or not top.strip():
        raise Stop(3, f"cannot use this folder as a git repository with a working tree: {error}")
    root = Path(top.strip())
    if resolve(root, "HEAD") is None:
        raise Stop(2, "this repository has no commits yet")
    config = load_config(root)
    base, base_commit = find_base(root, option, config)
    merge_base = try_git(root, "merge-base", base_commit, "HEAD")
    if merge_base is None:
        raise Stop(2, f"the branch and {base} have no commit in common")
    branch = (try_git(root, "symbolic-ref", "--quiet", "--short", "HEAD") or "").strip() or None
    return Repo(root, config, branch, base, merge_base.strip())


# -- checks: each returns (status, detail) ---------------------------------------------------

MAX_NAMED = 10


def some(items: list, limit: int = MAX_NAMED) -> str:
    return ", ".join(items[:limit]) + (f" and {len(items) - limit} more" if len(items) > limit else "")


def count(number: int, word: str) -> str:
    return f"{number} {word}{'' if number == 1 else 's'}"


def file_at(repo: Repo, commit: str, path: str) -> str | None:
    """The file's text at `commit` with LF line endings, or None."""
    text = try_git(repo.root, "cat-file", "blob", f"{commit}:{path}")
    return None if text is None else text.replace("\r\n", "\n")


def section(text: str, heading: str) -> tuple[str, str]:
    """(the body of the `## ` section whose heading matches, the text without that body)."""
    found = re.search(rf"^##[ \t]+{heading}.*$", text, re.MULTILINE | re.IGNORECASE)
    if not found:
        return "", text
    following = re.search(r"^##?[ \t]", text[found.end():], re.MULTILINE)
    end = found.end() + following.start() if following else len(text)
    return text[found.end():end], text[:found.end()] + "\n" + text[end:]


def check_branch(repo: Repo) -> tuple[str, str]:
    if repo.branch and repo.base in (repo.branch, f"origin/{repo.branch}"):
        return FAIL, f"on {repo.branch}, the branch to compare with: work on a branch of its own"
    if repo.branch is None:
        return WARN, "detached HEAD: no branch to review or merge"
    ahead = int(git(repo.root, "rev-list", "--count", f"{repo.merge_base}..HEAD"))
    if not ahead:
        return WARN, f"{repo.branch} has no commits beyond {repo.base}"
    detail = f"{repo.branch}, {count(ahead, 'commit')} ahead of {repo.base}"
    own, shared = (os.path.realpath(repo.root / git(repo.root, "rev-parse", option).strip())
                   for option in ("--git-dir", "--git-common-dir"))
    if own == shared:
        return WARN, detail + ", but in the main checkout, not a worktree; fine if this repository allows it"
    return PASS, detail


def uncommitted(root: Path) -> list:
    entries = iter(git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all").split("\0"))
    paths = []
    for entry in entries:
        if entry:
            paths.append(entry[3:])
            if "R" in entry[:2] or "C" in entry[:2]:
                next(entries, None)  # the old name
    return sorted(paths)


def check_tree(repo: Repo) -> tuple[str, str]:
    paths = uncommitted(repo.root)
    if paths:
        return FAIL, f"{count(len(paths), 'uncommitted file')}: {some(paths)}"
    return PASS, "nothing uncommitted"


CHECKBOX = re.compile(r"^\s*[-*+][ \t]+\[[ \t]*([^\s\]]?)[ \t]*\][ \t]+(\S.*)$", re.MULTILINE)


def check_tasks(repo: Repo) -> tuple[str, str]:
    touched = git(repo.root, "diff", "--name-only", "--no-renames", "-z", repo.merge_base, "HEAD", "--",
                  "openspec/changes").split("\0")
    names = {path.split("/")[2] for path in touched if path.count("/") > 2} - {"archive"}
    problems, unclear, passed = [], [], []
    for name in sorted(names):
        folder = f"openspec/changes/{name}"
        if resolve_path(repo, folder) is None:
            continue  # archived or dropped on this branch
        text = file_at(repo, "HEAD", f"{folder}/tasks.md")
        if text is None:
            unclear.append(f"no tasks.md in {name}")
            continue
        tasks = CHECKBOX.findall(text)
        if not tasks:
            unclear.append(f"no tasks to tick in {name}")
            continue
        still_open = [task for mark, task in tasks if mark.lower() != "x"]
        if still_open:
            labels = [re.match(r"[\d.]*\d|.{1,40}", task).group(0) for task in still_open]
            problems.append(f"{name}: {len(still_open)} of {len(tasks)} open ({some(labels)})")
        else:
            passed.append(f"{name}: {len(tasks)} done")
    if problems:
        return FAIL, "; ".join(problems)
    if unclear:
        return WARN, some(unclear)
    if passed:
        return PASS, "; ".join(passed)
    return SKIP, "no OpenSpec change on this branch"


def resolve_path(repo: Repo, path: str) -> str | None:
    return try_git(repo.root, "rev-parse", "--verify", "--quiet", f"HEAD:{path}")


def check_changelog(repo: Repo) -> tuple[str, str]:
    text = file_at(repo, "HEAD", "CHANGELOG.md")
    if text is None:
        return SKIP, "no CHANGELOG.md"
    before = section(file_at(repo, repo.merge_base, "CHANGELOG.md") or "", r"\[?Unreleased\b")[0].split("\n")
    for line in section(text, r"\[?Unreleased\b")[0].split("\n"):
        if line.strip() and not line.startswith("#") and line not in before:
            return PASS, "a line added under Unreleased"
    return WARN, "no line added under Unreleased; fine if users see no change"


ADR_FOLDER = "docs/adr"


def adrs_at(repo: Repo, commit: str) -> list:
    listed = git(repo.root, "ls-tree", "--name-only", "-z", commit, "--", ADR_FOLDER + "/").split("\0")
    names = [PurePosixPath(path).name for path in listed]
    return [name for name in names if re.match(r"\d+-.*\.md$", name)]


def status_of(text: str) -> tuple[str, str]:
    """(an ADR's status, the rest of its text): a Status section, or a line such as `Status: accepted`."""
    body, rest = section(text, r"Status\b")
    if body.strip():
        return body.strip().lower(), rest
    line = re.search(r"^[ \t]*(?:[-*][ \t]+)?\**status\**[ \t]*:\**[ \t]*(.*)$", text, re.MULTILINE | re.IGNORECASE)
    return (line[1].strip().lower(), text[:line.start()] + text[line.end():]) if line else ("", text)


def check_adrs(repo: Repo) -> tuple[str, str]:
    if resolve_path(repo, ADR_FOLDER) is None:
        return SKIP, f"no {ADR_FOLDER}/"
    names = adrs_at(repo, "HEAD")
    numbers = [int(name.split("-")[0]) for name in names]
    same = [name for name, number in zip(names, numbers) if numbers.count(number) > 1]
    if same:
        return FAIL, f"the same number twice: {some(same)}"
    touched = git(repo.root, "diff", "--name-only", "--no-renames", "-z", repo.merge_base, "HEAD", "--",
                  ADR_FOLDER).split("\0")
    changed, unknown = [], []
    for name in adrs_at(repo, repo.merge_base):
        if f"{ADR_FOLDER}/{name}" not in touched:
            continue
        old = file_at(repo, repo.merge_base, f"{ADR_FOLDER}/{name}") or ""
        new = file_at(repo, "HEAD", f"{ADR_FOLDER}/{name}")
        status, rest = status_of(old)
        if not status:
            unknown.append(name)
        elif status.lstrip("*_\"'").startswith("accepted") and (new is None or status_of(new)[1] != rest):
            changed.append(name)
    note = f"; no status found in {some(unknown)}, which this branch changes" if unknown else ""
    if changed:
        return WARN, f"accepted records edited or deleted: {some(changed)}; supersede a decision, don't rewrite it{note}"
    return PASS, "numbers are unique, no accepted record edited" + note


# Known token shapes only. Looser patterns, or measuring randomness, would raise false alarms.
# A token may follow an escape such as the \n in "x\nghp_...", but not another letter or digit.
START = r"(?:(?<![A-Za-z0-9])|(?<=\\[nrt]))"
SECRETS = tuple((kind, re.compile(f"{START}(?:{pattern})")) for kind, pattern in (
    ("GitHub token", r"gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{60}"),
    ("GitLab token", r"glpat-[A-Za-z0-9_-]{20}"),
    ("Anthropic key", r"sk-ant-[A-Za-z0-9_-]{24}"),
    ("OpenAI key", r"sk-(?:[A-Za-z0-9]{32}|(?:proj|svcacct|admin)-[A-Za-z0-9_-]{32})"),
    ("Slack token", r"xox[abeoprs]-[A-Za-z0-9-]{10}"),
    ("AWS access key", r"(?:AKIA|ASIA)[0-9A-Z]{16}(?![0-9A-Z])"),
    ("Google API key", r"AIza[A-Za-z0-9_-]{35}"),
    ("Stripe key", r"[rs]k_live_[A-Za-z0-9]{20}"),
    ("npm token", r"npm_[A-Za-z0-9]{36}"),
    ("PyPI token", r"pypi-[A-Za-z0-9_-]{50}"),
    ("private key", r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----"),
))
# Fixed options, so that personal settings and .gitattributes cannot hide or reshape a line.
PATCH = ("-p", "-U0", "--text", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames",
         "--inter-hunk-context=0", "--submodule=short", "--src-prefix=a/", "--dst-prefix=b/")
HUNK = re.compile(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def secrets_in_patch(patch: str):
    """(commit, path, line number, kind, matched text) for each secret in an added line.

    Counts the lines of each hunk, so that content cannot pass for a header. NUL characters are
    dropped, so that UTF-16 text reads as plain text.
    """
    commit = path = ""
    old = new = number = 0
    for line in patch.split("\n"):
        if old > 0 and line.startswith("-"):
            old -= 1
        elif new > 0 and line.startswith("+"):
            new -= 1
            content = line[1:].replace("\0", "")
            for kind, pattern in SECRETS:
                for match in pattern.finditer(content):
                    yield commit, path, number, kind, match.group(0)
            number += 1
        elif old > 0 and new > 0 and line.startswith(" "):
            old, new, number = old - 1, new - 1, number + 1
        elif line.startswith("commit:"):
            commit = line[7:]
        elif line.startswith("+++ "):
            path = line[4:].rstrip("\t").removeprefix("b/")
        elif hunk := HUNK.match(line):
            old, number, new = int(hunk[1] or 1), int(hunk[2]), int(hunk[3] or 1)


def added_secrets(repo: Repo) -> list:
    """Unique (path, kind, matched text, first commit), oldest first."""
    commits = f"{repo.merge_base}..HEAD"
    found = [(path, kind, text, commit) for commit, path, _, kind, text in secrets_in_patch(
        git(repo.root, "log", "--reverse", "--no-merges", "--no-show-signature", "--format=commit:%H", *PATCH, commits))]
    for merge in git(repo.root, "rev-list", "--reverse", "--merges", "--parents", commits).splitlines():
        commit, *parents = merge.split()
        # What the merge itself added is new compared with every parent.
        each = [{hit[1:] for hit in secrets_in_patch(git(repo.root, "diff-tree", *PATCH, parent, commit))}
                for parent in parents]
        found += [(path, kind, text, commit) for path, _, kind, text in sorted(set.intersection(*each))]
    first = {}
    for path, kind, text, commit in found:
        first.setdefault((path, kind, text), commit)
    return [(*key, commit) for key, commit in first.items()]


def check_secrets(repo: Repo) -> tuple[str, str]:
    if repo.merge_base == git(repo.root, "rev-parse", "HEAD").strip():
        return SKIP, f"no commits beyond {repo.base} to look at"
    allowed, places = [], []
    for path, kind, text, commit in added_secrets(repo):
        if path in repo.config.allow_secrets_in:
            allowed.append(path)
            continue
        lines = (file_at(repo, "HEAD", path) or "").replace("\0", "").split("\n")
        number = next((n for n, line in enumerate(lines, 1) if text in line), None)
        places.append(f"{path}:{number} ({kind})" if number else f"{path} ({kind}) in commit {commit[:7]}")
    left_out = ""
    if allowed:
        matches = "1 match" if len(allowed) == 1 else f"{len(allowed)} matches"
        left_out = f"; left out {matches} in {some(sorted(set(allowed)))} (allowSecretsIn)"
    if places:
        return FAIL, some(list(dict.fromkeys(places))) + left_out
    return PASS, "nothing token-like in the lines this branch adds" + left_out


CHECKS = (
    ("branch", check_branch),
    ("clean tree", check_tree),
    ("tasks", check_tasks),
    ("changelog", check_changelog),
    ("adr", check_adrs),
    ("secrets", check_secrets),
)


# -- the repository's own commands ------------------------------------------------------------

TAIL_LINES = 40
TAIL_BYTES = 64 * 1024
LINE_LENGTH = 300
ESCAPE = re.compile(r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\)|.)")


def end(process: subprocess.Popen) -> None:
    """Ends the command; on macOS and Linux also everything it started."""
    if os.name == "posix":
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    else:
        process.kill()
    process.wait()


def execute(root: Path, command: Command, log) -> tuple[bool, str]:
    """(passed, what happened). The output goes to `log`, not a pipe, so leftovers cannot block us."""
    argv = [sys.executable if arg == "{python}" else arg for arg in command.run]
    program = find_program(root, argv[0])
    if program is None:
        return False, f"cannot start: {argv[0]} was not found"
    started = time.monotonic()
    try:
        process = subprocess.Popen([program, *argv[1:]], cwd=root, env=clean_env(), stdin=subprocess.DEVNULL,
                                   stdout=log, stderr=subprocess.STDOUT, start_new_session=os.name == "posix")
    except (OSError, ValueError) as error:
        return False, f"cannot start: {error}"
    try:
        code = process.wait(command.timeout)
    except subprocess.TimeoutExpired:
        end(process)
        return False, f"timed out after {command.timeout:g}s"
    except BaseException:
        end(process)
        raise
    return code == 0, f"exit {code} in {time.monotonic() - started:.0f}s"


KEY_BEGIN, KEY_END = (rf"-----{word} (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----" for word in ("BEGIN", "END"))
# The patterns above match only the start of a longer token, so these take the rest of it too.
HIDE = (re.compile(rf"{KEY_BEGIN}.*?(?:{KEY_END}|\Z)", re.DOTALL),
        re.compile(rf"\A.*?{KEY_END}", re.DOTALL),  # its beginning is above what we read
        *(re.compile(rf"(?:{pattern.pattern})[A-Za-z0-9_-]*") for _, pattern in SECRETS))


def tail(path: Path) -> list:
    """The last lines of the output, without control characters, secrets and the rest of long lines."""
    with path.open("rb") as file:
        file.seek(max(0, path.stat().st_size - TAIL_BYTES))
        text = file.read().decode("utf-8", "replace")
    # Control characters go first: a colour code or NUL inside a token would hide it from the patterns.
    text = ESCAPE.sub("", text).expandtabs()
    text = "".join(c for c in text if c == "\n" or c.isprintable())
    for pattern in HIDE:
        text = pattern.sub("[hidden]", text)
    return [line if len(line) <= LINE_LENGTH else line[:LINE_LENGTH] + " [cut]"
            for line in text.rstrip("\n").split("\n")[-TAIL_LINES:]]


def run_command(root: Path, command: Command) -> tuple[str, str, list]:
    """(status, detail, output lines to show)."""
    handle, name = tempfile.mkstemp(prefix="ready-", suffix=".log")
    path = Path(name)
    keep = False
    try:
        with os.fdopen(handle, "wb") as log:
            passed, detail = execute(root, command, log)
        if passed or not path.stat().st_size:
            return PASS if passed else FAIL, detail, []
        keep = True
        return FAIL, f"{detail}; the end of its output is below, all of it in {path}", tail(path)
    finally:
        if not keep:
            try:
                path.unlink()
            except OSError:
                pass  # on Windows a process the command left behind can still hold it


# -- report ----------------------------------------------------------------------------------


class Report:
    def __init__(self, width: int):
        self.width = width
        self.counts = {PASS: 0, WARN: 0, FAIL: 0, SKIP: 0}

    def add(self, name: str, status: str, detail: str) -> None:
        self.counts[status] += 1
        print(f"{status}  {clean(name):<{self.width}}  {clean(detail)}", flush=True)

    def verdict(self) -> int:
        failed, warned = self.counts[FAIL], self.counts[WARN]
        word = "Not ready" if failed else "Ready"
        print(f"{word}: {failed} failed, {warned} warning{'' if warned == 1 else 's'}")
        return 1 if failed else 0


def run(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="ready", description="Checks that this branch is ready for review.")
    parser.add_argument("--base", help=f'branch to compare with (default: "base" in {CONFIG}, the remote\'s '
                                       "default branch, main or master)")
    repo = open_repo(parser.parse_args(argv).base)
    names = [name for name, _ in CHECKS] + [command.name for command in repo.config.commands] + ["tree after"]
    report = Report(max(map(len, names)))
    commit = git(repo.root, "rev-parse", "--short", "HEAD").strip()
    print(clean(f"{repo.branch or 'detached HEAD'} at {commit}, compared with {repo.base}"))
    for name, check in CHECKS:
        report.add(name, *check(repo))
    if not repo.config.commands:
        report.add("commands", WARN, f"none configured in {CONFIG}: the tests were not run")
        return report.verdict()
    before = uncommitted(repo.root)
    for command in repo.config.commands:
        status, detail, output = run_command(repo.root, command)
        report.add(command.name, status, detail)
        for line in output:
            print(f"    | {line}")
    changed = sorted(set(uncommitted(repo.root)) ^ set(before))
    if changed:
        report.add("tree after", WARN, f"the commands changed {some(changed)}")
    return report.verdict()


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        return run(sys.argv[1:])
    except Stop as stop:
        print(f"ready: {clean(str(stop))}", file=sys.stderr)
        return stop.code
    except KeyboardInterrupt:
        print("ready: interrupted", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
