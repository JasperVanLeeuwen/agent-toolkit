"""Temporary toolkit and consumer trees for tests."""

import shutil
import tempfile
import unittest
from pathlib import Path

from agent_toolkit.cli import DEFAULT_COMMANDS, run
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


class TreeCase(unittest.TestCase):
    """A TestCase that can make temporary trees and run CLI commands in them."""

    def make_tree(self, files=None, toolkit=True):
        root = Path(tempfile.mkdtemp(prefix="agent-toolkit-test-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        if toolkit:
            write_tree(root, {"pyproject.toml": TOOLKIT_PYPROJECT})
        write_tree(root, files or {})
        return root

    def cli(self, root, *argv, commands=None):
        """Runs `agent-toolkit <argv>` with cwd=root; returns (exit code, stdout, stderr)."""
        io = CapturedIo(cwd=root)
        code = run(list(argv), io, commands=commands or DEFAULT_COMMANDS)
        return code, io.out(), io.err()
