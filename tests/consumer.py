"""A toolkit source repo plus a consumer repo, for install and check tests."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from tests.fixtures import TreeCase, skill_md
from tests.helpers import LAUNCHER

TEMPLATE = "# Repo name\n\nRepo-specific instructions go here.\n\n<!-- agent-toolkit:begin -->\n<!-- agent-toolkit:end -->\n"
ROLE = "---\nname: reviewer\ndescription: Reviews changes. Use when a branch is ready for review.\n---\n# Reviewer\n\nCheck it.\n"

TOOLKIT_V1 = {
    "templates/consumer/AGENTS.md": TEMPLATE,
    "instructions/core.md": "## Core\n\nCore rules.\n",
    "instructions/workflow.md": "## Workflow\n\nPlan first.\n",
    "skills/c4-architecture/SKILL.md": skill_md("c4-architecture"),
    "skills/c4-architecture/references/notation.md": "# Notation v1\n",
    "skills/c4-architecture/references/old.md": "# Old\n",
    "skills/tdd/SKILL.md": skill_md("tdd", description="Test first. Use when writing code that can be tested."),
    "roles/reviewer.md": ROLE,
}

# OpenSpec's own files in a consumer, as `openspec init` writes them.
OPENSPEC_NAMES = ("openspec", "openspec-apply-change", "openspec-propose")


def openspec_files():
    files = {}
    for folder in (".claude/skills", ".agents/skills"):
        for name in OPENSPEC_NAMES:
            files[f"{folder}/{name}/SKILL.md"] = skill_md(
                name, description=f"OpenSpec {name}. Use when working on OpenSpec changes.",
                extra='metadata:\n  author: openspec\n  version: "1.0"',
            )
            files[f"{folder}/{name}/references/notes.md"] = f"# {name} notes\n"
    files[".agents/skills/.openspec-target"] = "agents\nclaude own-files\n"
    return files


class ConsumerCase(TreeCase):
    def setUp(self):
        self.cache = self.make_tree({}, toolkit=False)
        self.env = {"AGENT_TOOLKIT_CACHE": str(self.cache)}
        self.toolkit = self.make_git_repo(TOOLKIT_V1, tag="v1.0.0")
        self.approve(self.toolkit.path)

    def consumer(self, files=None, **manifest):
        data = {
            "source": str(self.toolkit.path),
            "ref": "v1.0.0",
            "instructions": ["core", "workflow"],
            "skills": ["c4-architecture"],
            "roles": ["reviewer"],
            "mcp": [],
            "targets": ["agents", "claude"],
        }
        data.update(manifest)
        tree = {".agents/toolkit.json": json.dumps(data, indent=2) + "\n"}
        tree.update(files or {})
        return self.make_tree(tree, toolkit=False)

    def set_manifest(self, root, **changes):
        path = root / ".agents" / "toolkit.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data.update(changes)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    def run_cli(self, root, *argv, answers=None):
        return self.cli(root, *argv, env=self.env, answers=answers)

    def install(self, root, *args, expect=0):
        code, out, err = self.run_cli(root, "install", *args)
        self.assertEqual(code, expect, out + err)
        return out, err

    @staticmethod
    def plant_git(folder, name="git"):
        """Puts a program (git, unless named) in `folder` that fails when it runs."""
        if sys.platform == "win32":
            shutil.copy(Path(os.environ["SystemRoot"], "System32", "where.exe"), folder / f"{name}.exe")
        else:
            (folder / name).write_text("#!/bin/sh\necho planted program ran >&2\nexit 9\n", encoding="utf-8")
            (folder / name).chmod(0o755)

    def launch(self, root, *argv, **env):
        """Runs the launcher as a user does: its own process, with `root` as the current folder."""
        # This Windows option hides the problem; some tools, agents among them, set it.
        environ = {k: v for k, v in os.environ.items() if k.upper() != "NODEFAULTCURRENTDIRECTORYINEXEPATH"}
        environ.update(self.env, **env)
        return subprocess.run([sys.executable, str(LAUNCHER), *argv], cwd=root, env=environ,
                              capture_output=True, text=True, encoding="utf-8", errors="replace")

    @staticmethod
    def snapshot(root):
        """{relative path: bytes} of every file under root except .git."""
        return {
            p.relative_to(root).as_posix(): p.read_bytes()
            for p in sorted(Path(root).rglob("*"))
            if p.is_file() and ".git" not in p.relative_to(root).parts
        }

    @staticmethod
    def openspec_part(snapshot):
        return {k: v for k, v in snapshot.items() if "/openspec" in k or k.endswith(".openspec-target")}
