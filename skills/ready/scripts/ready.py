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
import json
import os
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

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


# -- git -------------------------------------------------------------------------------------


def clean_env() -> dict:
    return {k: v for k, v in os.environ.items() if k.upper() not in REPOSITORY_ENV}


def try_git(cwd: Path, *args: str) -> str | None:
    """git's output, or None when it fails."""
    env = dict(clean_env(), GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")
    try:
        result = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=cwd, env=env,
                                stdin=subprocess.DEVNULL, capture_output=True)
    except FileNotFoundError:
        raise Stop(3, "git was not found on PATH") from None
    return result.stdout.decode("utf-8", "replace") if result.returncode == 0 else None


def git(cwd: Path, *args: str) -> str:
    output = try_git(cwd, *args)
    if output is None:
        raise Stop(3, f"git {args[0]} failed")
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

    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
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


def find_base(root: Path, option: str | None, config: Config) -> str:
    named = option or config.base
    if named:
        if resolve(root, named) is None:
            raise Stop(2, f'the base "{named}" is not a branch or commit here')
        return named
    remote = (try_git(root, "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD") or "").strip()
    for name in (remote, "main", "master"):
        if name and resolve(root, name):
            return name
    raise Stop(2, f'cannot tell which branch to compare with: pass --base <branch> or set "base" in {CONFIG}')


def open_repo(option: str | None) -> Repo:
    top = try_git(Path.cwd(), "rev-parse", "--show-toplevel")
    if not top or not top.strip():
        raise Stop(3, "not a git repository with a working tree")
    root = Path(top.strip())
    if resolve(root, "HEAD") is None:
        raise Stop(2, "this repository has no commits yet")
    config = load_config(root)
    base = find_base(root, option, config)
    merge_base = try_git(root, "merge-base", base, "HEAD")
    if merge_base is None:
        raise Stop(2, f"the branch and {base} have no commit in common")
    branch = (try_git(root, "symbolic-ref", "--quiet", "--short", "HEAD") or "").strip() or None
    return Repo(root, config, branch, base, merge_base.strip())


# -- checks: each returns (status, detail) ---------------------------------------------------

CHECKS = ()


# -- report ----------------------------------------------------------------------------------


class Report:
    def __init__(self, width: int):
        self.width = width
        self.counts = {PASS: 0, WARN: 0, FAIL: 0, SKIP: 0}

    def add(self, name: str, status: str, detail: str) -> None:
        self.counts[status] += 1
        print(f"{status}  {name:<{self.width}}  {detail}", flush=True)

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
    names = [name for name, _ in CHECKS] + [command.name for command in repo.config.commands] + ["commands"]
    report = Report(max(map(len, names)))
    commit = git(repo.root, "rev-parse", "--short", "HEAD").strip()
    print(f"{repo.branch or 'detached HEAD'} at {commit}, compared with {repo.base}")
    for name, check in CHECKS:
        report.add(name, *check(repo))
    if not repo.config.commands:
        report.add("commands", WARN, f"none configured in {CONFIG}: the tests were not run")
    return report.verdict()


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        return run(sys.argv[1:])
    except Stop as stop:
        print(f"ready: {stop}", file=sys.stderr)
        return stop.code


if __name__ == "__main__":
    sys.exit(main())
