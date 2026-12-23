"""templates/consumer/hooks/pre-push (openspec/specs/seed-content): git runs it on a real push."""

import os
import shutil
import subprocess
import sys

from tests.consumer import ConsumerCase
from tests.fixtures import GitRepo
from tests.helpers import LAUNCHER, REPO_ROOT

HOOK = REPO_ROOT / "templates" / "consumer" / "hooks" / "pre-push"


class HookFile(ConsumerCase):
    def test_posix_shell_with_lf_endings(self):
        data = HOOK.read_bytes()
        self.assertTrue(data.startswith(b"#!/bin/sh\n"))
        self.assertNotIn(b"\r", data)

    def test_committed_as_executable(self):
        result = subprocess.run(["git", "ls-files", "-s", "templates/consumer/hooks/pre-push"],
                                cwd=REPO_ROOT, capture_output=True, text=True)
        self.assertTrue(result.stdout.startswith("100755"), result.stdout)


class PushThroughTheHook(ConsumerCase):
    def setUp(self):
        super().setUp()
        self.root = self.consumer()
        self.install(self.root)
        self.repo = GitRepo(self.root)
        hooks = self.root / ".githooks"
        hooks.mkdir()
        shutil.copyfile(HOOK, hooks / "pre-push")
        (hooks / "pre-push").chmod(0o755)
        self.repo.git("config", "core.hooksPath", ".githooks")
        self.repo.commit({}, "install the toolkit")
        remote = self.make_tree({}, toolkit=False)
        subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True, capture_output=True)
        self.repo.git("remote", "add", "origin", str(remote))
        self.push_env = dict(os.environ, AGENT_TOOLKIT=str(LAUNCHER), AGENT_TOOLKIT_PYTHON=sys.executable,
                             AGENT_TOOLKIT_CACHE=str(self.cache))
        self.push_env.pop("AGENT_TOOLKIT_HANDOVER", None)

    def push(self, env):
        return subprocess.run(["git", "push", "-q", "origin", "main"], cwd=self.root, env=env,
                              capture_output=True, text=True, encoding="utf-8", errors="replace")

    def test_push_succeeds_when_check_passes(self):
        result = self.push(self.push_env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_push_refused_after_a_hand_edit(self):
        role = self.root / ".agents" / "roles" / "reviewer.md"
        role.write_text(role.read_text(encoding="utf-8") + "\nHand edit.\n", encoding="utf-8", newline="\n")
        self.repo.commit({}, "hand edit")
        result = self.push(self.push_env)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(".agents/roles/reviewer.md", result.stdout + result.stderr)

    def test_push_refused_without_the_launcher(self):
        for value in (None, str(self.root / "missing.py")):
            with self.subTest(value=value):
                env = dict(self.push_env)
                if value is None:
                    env.pop("AGENT_TOOLKIT")
                else:
                    env["AGENT_TOOLKIT"] = value
                result = self.push(env)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("AGENT_TOOLKIT", result.stdout + result.stderr)
