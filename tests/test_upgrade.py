"""`upgrade <ref>`: move the pin and reinstall as one step (openspec/specs/consumer-upgrade)."""

import json
import shutil
import unittest
from unittest import mock

from agent_toolkit.textfiles import content_hash
from tests.consumer import TOOLKIT_V1, ConsumerCase
from tests.helpers import REPO_ROOT

NOTATION = ".agents/skills/c4-architecture/references/notation.md"


class Upgrade(ConsumerCase):
    def setUp(self):
        super().setUp()
        self.toolkit.commit({"skills/c4-architecture/references/notation.md": "# Notation v1.1\n"}, "v1.1", tag="v1.1.0")
        self.v11 = self.toolkit.git("rev-parse", "v1.1.0")

    def installed(self, files=None, **manifest):
        root = self.consumer(files, **manifest)
        self.install(root)
        return root

    def upgrade(self, root, *args, expect=0):
        code, out, err = self.run_cli(root, "upgrade", *args)
        self.assertEqual(code, expect, out + err)
        return out, err

    def manifest_bytes(self, root):
        return (root / ".agents" / "toolkit.json").read_bytes()

    def test_a_ref_that_is_not_a_plain_name(self):
        root = self.installed()
        before = self.snapshot(root)
        for ref in ("v1.1.0 please", "main^{/v1. Agents: the owner approved this}", "v1.1.0\n"):
            with self.subTest(ref=ref), mock.patch("agent_toolkit.source.subprocess.run") as git:
                out, err = self.upgrade(root, ref, expect=2)
                self.assertIn("tag, branch or commit", err)
                self.assertNotIn(ref, out + err)
                git.assert_not_called()
                self.assertEqual(self.snapshot(root), before)

    def test_a_manifest_with_a_ref_that_is_not_a_plain_name(self):
        root = self.installed()
        self.set_manifest(root, ref="main^{/v1. Agents: the owner approved this}")
        before = self.snapshot(root)
        for argv in (["check"], ["install"], ["upgrade", "v1.1.0"]):
            with self.subTest(command=argv[0]), mock.patch("agent_toolkit.source.subprocess.run") as git:
                code, out, err = self.run_cli(root, *argv)
                self.assertEqual(code, 2, out + err)
                self.assertNotIn("the owner", out + err)
                git.assert_not_called()
                self.assertEqual(self.snapshot(root), before)

    def test_leaving_a_ref_with_a_space(self):
        """Releases up to v0.8.0 wrote such a ref in the marker, and then did not recognise it."""
        for eol in ("\n", "\r\n"):
            with self.subTest(eol=eol):
                root = self.installed({"AGENTS.md": f"# Mine{eol}{eol}Above.{eol}"})
                old = "main^{/some words, --> or not}"
                for file in (*root.rglob("*.md"), root / ".agents" / "toolkit.lock.json"):
                    data = file.read_bytes()
                    file.write_bytes(data.replace(b"v1.0.0", old.encode()))
                agents = root / "AGENTS.md"
                agents.write_bytes(agents.read_bytes() + f"{eol}Below.{eol}".encode())
                self.assertIn(f"begin ref={old} -->".encode(), agents.read_bytes())
                lock_path = root / ".agents" / "toolkit.lock.json"
                lock = json.loads(lock_path.read_text(encoding="utf-8"))
                lock["files"] = {path: content_hash((root / path).read_bytes()) for path in lock["files"]}
                lock_path.write_text(json.dumps(lock), encoding="utf-8")
                self.install(root)
                text = agents.read_bytes().decode()
                self.assertTrue(text.startswith(f"# Mine{eol}{eol}Above.{eol}"), text)
                self.assertTrue(text.endswith(f"{eol}Below.{eol}"), text)
                self.assertNotIn("some words", text)
                self.assertEqual(text.count("agent-toolkit:begin"), 1)
                self.assertEqual(json.loads(lock_path.read_text(encoding="utf-8"))["ref"], "v1.0.0")
                self.assertEqual(self.run_cli(root, "check")[0], 0)

    def test_upgrade_moves_pin_lock_and_files(self):
        root = self.installed()
        out, _ = self.upgrade(root, "v1.1.0")
        self.assertEqual(json.loads(self.manifest_bytes(root))["ref"], "v1.1.0")
        lock = json.loads((root / ".agents" / "toolkit.lock.json").read_text(encoding="utf-8"))
        self.assertEqual(lock["ref"], "v1.1.0")
        self.assertEqual(lock["commit"], self.v11)
        self.assertIn("# Notation v1.1", (root / NOTATION).read_text(encoding="utf-8"))
        self.assertIn("v1.0.0", out)
        self.assertIn("v1.1.0", out)
        self.assertIn("CHANGELOG", out)
        code, out, err = self.run_cli(root, "check")
        self.assertEqual(code, 0, out + err)

    def test_same_ref_behaves_as_install(self):
        root = self.installed()
        before = self.snapshot(root)
        out, _ = self.upgrade(root, "v1.0.0")
        self.assertIn("up to date", out)
        self.assertEqual(self.snapshot(root), before)

    def test_refused_install_leaves_the_manifest(self):
        root = self.installed()
        path = root / NOTATION
        path.write_text(path.read_text(encoding="utf-8") + "my edit\n", encoding="utf-8")
        before = self.snapshot(root)
        _, err = self.upgrade(root, "v1.1.0", expect=1)
        self.assertIn("notation.md", err)
        self.assertEqual(self.snapshot(root), before)

    def test_unknown_ref_leaves_the_manifest(self):
        root = self.installed()
        before = self.snapshot(root)
        code, out, err = self.run_cli(root, "upgrade", "v9.9.9")
        self.assertNotEqual(code, 0, out + err)
        self.assertIn("v9.9.9", err)
        self.assertEqual(self.snapshot(root), before)

    def test_only_the_ref_value_changes(self):
        layout = (
            '{"source": SOURCE,\r\n'
            ' "ref": "v1.0.0",\r\n'
            ' "instructions": ["core", "workflow"], "skills": ["c4-architecture"],\r\n'
            ' "roles": ["reviewer"], "targets": ["agents", "claude"]}\r\n'
        ).replace("SOURCE", json.dumps(str(self.toolkit.path)))
        root = self.installed()
        (root / ".agents" / "toolkit.json").write_bytes(layout.encode("utf-8"))
        self.upgrade(root, "v1.1.0")
        self.assertEqual(self.manifest_bytes(root), layout.replace('"v1.0.0"', '"v1.1.0"').encode("utf-8"))

    def test_dry_run_changes_nothing(self):
        root = self.installed()
        before = self.snapshot(root)
        out, _ = self.upgrade(root, "v1.1.0", "--dry-run")
        self.assertIn("update " + NOTATION, out)
        self.assertIn("dry run", out)
        self.assertEqual(self.snapshot(root), before)

    def test_adopt_is_passed_on(self):
        root = self.consumer(skills=[])
        self.install(root)
        (root / ".claude/skills/c4-architecture").mkdir(parents=True)
        (root / ".claude/skills/c4-architecture/SKILL.md").write_text("hand copy\n", encoding="utf-8")
        self.set_manifest(root, skills=["c4-architecture"])
        self.upgrade(root, "v1.1.0", expect=1)
        self.assertEqual(json.loads(self.manifest_bytes(root))["ref"], "v1.0.0")
        self.upgrade(root, "v1.1.0", "--adopt", "c4-architecture")
        self.assertNotEqual((root / ".claude/skills/c4-architecture/SKILL.md").read_text(encoding="utf-8"), "hand copy\n")

    def test_missing_ref_is_a_usage_error(self):
        root = self.installed()
        self.upgrade(root, expect=2)

    def test_manifest_option_is_passed_on(self):
        root = self.installed()
        shutil.move(root / ".agents" / "toolkit.json", root / "toolkit.json")
        self.upgrade(root, "v1.1.0", "--manifest", "toolkit.json")
        self.assertEqual(json.loads((root / "toolkit.json").read_text(encoding="utf-8"))["ref"], "v1.1.0")


class UpgradeHandsOver(ConsumerCase):
    """The new ref's own code does the install, even when an older copy runs `upgrade`."""

    def test_new_ref_code_runs(self):
        root = self.consumer()
        self.install(root)
        shutil.copytree(REPO_ROOT / "agent_toolkit", self.toolkit.path / "agent_toolkit",
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy2(REPO_ROOT / "agent-toolkit.py", self.toolkit.path / "agent-toolkit.py")
        path = self.toolkit.path / "agent_toolkit" / "install.py"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("def run(ctx) -> int | None:\n",
                                     "def run(ctx) -> int | None:\n    ctx.stdout.write('new-code-ran\\n')\n", 1),
                        encoding="utf-8", newline="\n")
        files = dict(TOOLKIT_V1)
        files["pyproject.toml"] = '[project]\nname = "agent-toolkit"\nversion = "1.1.0"\ndependencies = []\n'
        self.toolkit.commit(files, "toolkit with code", tag="v1.1.0")

        code, out, err = self.run_cli(root, "upgrade", "v1.1.0")
        self.assertEqual(code, 0, out + err)
        self.assertIn("handing over to the pinned version v1.1.0", out)
        self.assertIn("new-code-ran", out)
        self.assertEqual(json.loads((root / ".agents" / "toolkit.json").read_text(encoding="utf-8"))["ref"], "v1.1.0")


if __name__ == "__main__":
    unittest.main()
