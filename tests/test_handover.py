import shutil
import sys
import unittest

from tests.consumer import TOOLKIT_V1, ConsumerCase
from tests.helpers import REPO_ROOT


class Handover(ConsumerCase):
    """A pinned ref that carries its own launcher runs its own code, not the caller's."""

    def setUp(self):
        super().setUp()
        self.toolkit = self.make_git_repo()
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

    @unittest.skipUnless(sys.platform == "win32", "only Windows looks in the current folder first")
    def test_planted_git_does_not_run_in_an_older_pinned_release(self):
        launcher = "import subprocess, sys\nsys.exit(subprocess.run(['git', '--version']).returncode)\n"
        self.toolkit.commit({"agent-toolkit.py": launcher}, tag="v1.1.0")  # starts git by name, as v0.6.0 does
        root = self.consumer(ref="v1.1.0")
        self.plant_git(root)
        result = self.launch(root, "install")
        self.assertIn("handing over", result.stdout, result.stderr)
        self.assertIn("git version", result.stdout, result.stderr)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_child_exit_code_and_errors_pass_through(self):
        root = self.consumer({".claude/skills/c4-architecture/SKILL.md": "hand copy\n"})
        _, err = self.install(root, expect=1)
        self.assertIn("--adopt c4-architecture", err)


if __name__ == "__main__":
    unittest.main()
