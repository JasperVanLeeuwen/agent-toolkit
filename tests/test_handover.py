import os
import shutil
import subprocess
import sys
import unittest

from tests.consumer import TOOLKIT_V1, ConsumerCase
from tests.fixtures import link_folder
from tests.helpers import REPO_ROOT


class Handover(ConsumerCase):
    """A pinned ref that carries its own launcher runs its own code, not the caller's."""

    def setUp(self):
        super().setUp()
        self.toolkit = self.make_git_repo()
        self.approve(self.toolkit.path)
        shutil.copytree(REPO_ROOT / "agent_toolkit", self.toolkit.path / "agent_toolkit",
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy2(REPO_ROOT / "agent-toolkit.py", self.toolkit.path / "agent-toolkit.py")
        for module in ("install.py", "check.py"):
            path = self.toolkit.path / "agent_toolkit" / module
            text = path.read_text(encoding="utf-8")
            marked = text.replace("def run(ctx) -> int | None:\n", "def run(ctx) -> int | None:\n    ctx.stdout.write('pinned-code-ran\\n')\n", 1)
            self.assertNotEqual(marked, text)
            path.write_text(marked, encoding="utf-8", newline="\n")
        files = dict(TOOLKIT_V1)
        files["pyproject.toml"] = '[project]\nname = "agent-toolkit"\nversion = "9.9.9"\ndependencies = []\n'
        self.toolkit.commit(files, "toolkit with code", tag="v1.0.0")

    def test_install_and_check_run_the_pinned_code_once(self):
        root = self.consumer()
        out, err = self.install(root)
        self.assertIn("handing over to the pinned version", out)
        self.assertEqual(out.count("handing over"), 1, out)
        self.assertEqual(out.count("pinned-code-ran"), 1, out)
        self.assertTrue((root / ".claude/skills/c4-architecture/SKILL.md").is_file())

        code, out, err = self.run_cli(root, "check")
        self.assertEqual(code, 0, out + err)
        self.assertIn("pinned-code-ran", out)

    def test_a_fork_with_the_original_template(self):
        """Its release would refuse its own source if it asked again; only the started copy asks."""
        shutil.copy2(REPO_ROOT / "templates/consumer/toolkit.json", self.toolkit.path / "templates/consumer/toolkit.json")
        self.toolkit.commit({}, tag="v1.0.1")
        root = self.consumer(ref="v1.0.1")
        out, _ = self.install(root)
        self.assertIn("pinned-code-ran", out)
        # The child is told nothing but the variable: without it, or for another commit, it asks.
        self.git_config.write_text("", encoding="utf-8")
        commit = self.toolkit.git("rev-parse", "HEAD")
        snapshot = self.cache / "snapshots" / commit
        for value, code in ((commit, 0), ("0" * 40, 2), ("", 2), ("no marker", 2)):
            with self.subTest(value=value):
                if value == "no marker":
                    (snapshot / ".agent-toolkit-snapshot").unlink()
                    value = commit
                env = dict(os.environ, **self.env, AGENT_TOOLKIT_HANDOVER=value)
                result = subprocess.run([sys.executable, str(snapshot / "agent-toolkit.py"), "check"], cwd=root,
                                        env=env, capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(result.returncode, code, result.stdout + result.stderr)

    def test_no_second_handover(self):
        """If the manifest changed after the first handover, the child stops."""
        root = self.consumer()
        self.install(root)
        commit = self.toolkit.git("rev-parse", "HEAD")
        self.toolkit.commit({"instructions/core.md": "## Core\n\nOther.\n"}, tag="v1.1.0")
        self.set_manifest(root, ref="v1.1.0")
        env = dict(os.environ, **self.env, AGENT_TOOLKIT_HANDOVER=commit)
        launcher = self.cache / "snapshots" / commit / "agent-toolkit.py"
        result = subprocess.run([sys.executable, str(launcher), "install"], cwd=root, env=env,
                                capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
        self.assertNotIn("handing over", result.stdout)
        self.assertIn("changed while", result.stderr)

    def older_release(self):
        """A consumer with a planted git, pinned to a release that starts git by name, as v0.6.0 does."""
        launcher = "import subprocess, sys\nsys.exit(subprocess.run(['git', '--version']).returncode)\n"
        self.toolkit.commit({"agent-toolkit.py": launcher}, tag="v1.1.0")
        root = self.consumer(ref="v1.1.0")
        self.plant_git(root)
        return root

    def assertRealGitRan(self, result):
        self.assertIn("handing over", result.stdout, result.stderr)
        self.assertIn("git version", result.stdout, result.stderr)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.skipUnless(sys.platform == "win32", "only Windows looks in the current folder first")
    def test_planted_git_does_not_run_in_an_older_release(self):
        self.assertRealGitRan(self.launch(self.older_release(), "install"))

    def test_relative_folders_on_path_do_not_reach_an_older_release(self):
        root = self.older_release()
        (root / "bin").mkdir()
        self.plant_git(root / "bin")
        for entry in (".", "", "bin"):
            with self.subTest(entry=entry):
                path = entry + os.pathsep + os.environ["PATH"]
                self.assertRealGitRan(self.launch(root, "install", PATH=path))

    def test_an_older_release_is_not_started_when_there_is_a_link(self):
        """It would write through the link: only this copy refuses that."""
        root = self.consumer()
        self.install(root)
        (root / ".claude").rename(root / "elsewhere")
        link_folder(root / ".claude", root / "elsewhere")
        self.addCleanup((root / ".claude").rmdir if os.name == "nt" else (root / ".claude").unlink)
        for argv in (["install"], ["check"], ["upgrade", "v1.0.0"]):
            with self.subTest(command=argv[0]):
                code, out, err = self.run_cli(root, *argv)
                self.assertEqual(code, 2, out + err)
                self.assertNotIn("handing over", out)
                self.assertNotIn("pinned-code-ran", out)

    def test_child_exit_code_and_errors_pass_through(self):
        root = self.consumer({".claude/skills/c4-architecture/SKILL.md": "hand copy\n"})
        _, err = self.install(root, expect=1)
        self.assertIn("--adopt c4-architecture", err)


if __name__ == "__main__":
    unittest.main()
