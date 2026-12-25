"""Temporary toolkit and consumer trees for tests."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from agent_toolkit.cli import DEFAULT_COMMANDS, run
from agent_toolkit.source import remove_tree
from tests.helpers import CapturedIo

TOOLKIT_PYPROJECT = '[project]\nname = "agent-toolkit"\nversion = "0.0.0"\ndependencies = []\n'

GOOD_DESCRIPTION = "Draws C4 architecture diagrams. Use when the user asks to document or review system architecture."


def skill_md(name, description=GOOD_DESCRIPTION, extra="", body="# Skill\n\nDo the thing.\n"):
    lines = [f"name: {name}", f"description: {description}"]
    if extra:
        lines.append(extra.rstrip("\n"))
    return "---\n" + "\n".join(lines) + "\n---\n" + body


def write_tree(root, files):
    """Writes {relative path: text} under root, byte for byte (no newline translation)."""
    for relative, content in files.items():
        path = Path(root, *relative.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8", newline="")


def link_folder(link, target):
    """A link to a folder: a junction on Windows, which needs no permission, else a symlink."""
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(target), str(link))
    else:
        Path(link).symlink_to(target, target_is_directory=True)


def _quiet_remove(path):
    try:
        remove_tree(path)
    except OSError:
        pass  # a leftover temp folder must not fail a test


class GitRepo:
    """A throwaway git repository used as a toolkit source in tests."""

    def __init__(self, path):
        self.path = Path(path)
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        result = subprocess.run(
            ["git", "-c", "core.autocrlf=false", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args],
            cwd=self.path, capture_output=True, text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr}")
        return result.stdout.strip()

    def commit(self, files, message="change", tag=None, remove=()):
        for relative in remove:
            target = Path(self.path, *relative.split("/"))
            if target.is_dir():
                shutil.rmtree(target)
            else:
                target.unlink()
        write_tree(self.path, files)
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)
        if tag:
            self.git("tag", tag)
        return self.git("rev-parse", "HEAD")


class TreeCase(unittest.TestCase):
    """A TestCase that can make temporary trees and run CLI commands in them."""

    def make_tree(self, files=None, toolkit=True):
        root = Path(tempfile.mkdtemp(prefix="agent-toolkit-test-"))
        self.addCleanup(_quiet_remove, root)
        if toolkit:
            write_tree(root, {"pyproject.toml": TOOLKIT_PYPROJECT})
        write_tree(root, files or {})
        return root

    def make_git_repo(self, files=None, tag=None):
        repo = GitRepo(self.make_tree({}, toolkit=False))
        if files is not None:
            repo.commit(files, "initial", tag=tag)
        return repo

    def approve(self, *sources):
        """Approves toolkit sources in a temporary global git configuration, for this test only."""
        if not hasattr(self, "git_config"):
            self.git_config = self.make_tree({"gitconfig": ""}, toolkit=False) / "gitconfig"
            patch = mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": str(self.git_config)})
            patch.start()
            self.addCleanup(patch.stop)
        for source in sources:
            subprocess.run(["git", "config", "--global", "--add", "agent-toolkit.approvedSource", str(source)],
                           check=True, capture_output=True)

    def cli(self, root, *argv, commands=None, env=None, answers=None):
        """Runs `agent-toolkit <argv>` with cwd=root; returns (exit code, stdout, stderr).

        With `answers`, the command runs in a fake terminal where this text is typed."""
        io = CapturedIo(cwd=root, env=env, answers=answers)
        code = run(list(argv), io, commands=commands or DEFAULT_COMMANDS)
        return code, io.out(), io.err()
