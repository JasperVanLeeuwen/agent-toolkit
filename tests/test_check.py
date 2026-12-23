import unittest

from tests.consumer import ConsumerCase, openspec_files
from tests.fixtures import skill_md

C4 = ".claude/skills/c4-architecture/SKILL.md"


class CheckCase(ConsumerCase):
    def installed(self, files=None, **manifest):
        root = self.consumer(files, **manifest)
        self.install(root)
        return root

    def check(self, root, expect):
        code, out, err = self.run_cli(root, "check")
        self.assertEqual(code, expect, out + err)
        return out + err


class Clean(CheckCase):
    def test_clean_after_install_writes_nothing(self):
        root = self.installed()
        before = self.snapshot(root)
        output = self.check(root, 0)
        self.assertIn("v1.0.0", output)
        self.assertIn(self.toolkit.git("rev-parse", "--short=7", "v1.0.0"), output)
        self.assertIn("8 generated files", output)
        self.assertEqual(self.snapshot(root), before)

    def test_crlf_copies_pass(self):
        root = self.installed()
        for path in (C4, "AGENTS.md"):
            target = root / path
            target.write_bytes(target.read_bytes().replace(b"\n", b"\r\n"))
        self.check(root, 0)

    def test_openspec_and_other_files_are_ignored(self):
        root = self.installed(openspec_files())
        (root / ".claude/skills/openspec-propose/SKILL.md").write_text("changed by openspec update\n", encoding="utf-8")
        (root / ".claude/skills/mine").mkdir(parents=True)
        (root / ".claude/skills/mine/SKILL.md").write_text(skill_md("mine"), encoding="utf-8")
        output = self.check(root, 0)
        self.assertNotIn("openspec", output.lower().replace("agent-toolkit", ""))

    def test_text_outside_the_block_and_claude_notes_are_free(self):
        root = self.installed()
        agents = root / "AGENTS.md"
        agents.write_text("# Mine now\n\n" + agents.read_text(encoding="utf-8") + "\nMore of mine.\n", encoding="utf-8")
        (root / "CLAUDE.md").write_text("@AGENTS.md\n\nClaude-only note.\n", encoding="utf-8")
        self.check(root, 0)

    def test_listed_in_help(self):
        _, out, _ = self.run_cli(self.make_tree({}, toolkit=False), "--help")
        self.assertRegex(out, r"(?m)^\s+check\s+\S")


class Drift(CheckCase):
    def test_missing_lock(self):
        root = self.consumer()
        output = self.check(root, 1)
        self.assertIn("no lock", output)
        self.assertIn("run `install`", output)

    def test_ref_changed_without_install(self):
        root = self.installed()
        self.toolkit.commit({}, tag="v1.1.0")
        self.set_manifest(root, ref="v1.1.0")
        output = self.check(root, 1)
        self.assertIn("v1.1.0", output)
        self.assertIn("v1.0.0", output)
        self.assertIn("run `install`", output)

    def test_selection_changed_without_install(self):
        root = self.installed()
        self.set_manifest(root, skills=["c4-architecture", "tdd"])
        output = self.check(root, 1)
        self.assertIn("skills", output)
        self.assertIn("run `install`", output)

    def test_hand_edited_copy(self):
        root = self.installed()
        (root / C4).write_text((root / C4).read_text(encoding="utf-8") + "my tweak\n", encoding="utf-8")
        output = self.check(root, 1)
        self.assertIn(C4, output)
        self.assertIn("move your edit upstream into the toolkit", output)

    def test_missing_file(self):
        root = self.installed()
        (root / ".agents/roles/reviewer.md").unlink()
        output = self.check(root, 1)
        self.assertIn(".agents/roles/reviewer.md", output)
        self.assertIn("missing", output)

    def test_changed_block(self):
        root = self.installed()
        agents = root / "AGENTS.md"
        agents.write_text(agents.read_text(encoding="utf-8").replace("Plan first.", "Plan later."), encoding="utf-8")
        output = self.check(root, 1)
        self.assertIn("AGENTS.md", output)
        self.assertIn("block", output)

    def test_block_removed(self):
        root = self.installed()
        (root / "AGENTS.md").write_text("# Gone\n", encoding="utf-8")
        self.assertIn("AGENTS.md", self.check(root, 1))

    def test_missing_claude_import(self):
        root = self.installed()
        (root / "CLAUDE.md").write_text("Just notes.\n", encoding="utf-8")
        output = self.check(root, 1)
        self.assertIn("CLAUDE.md", output)
        self.assertIn("@AGENTS.md", output)

    def test_ref_moved(self):
        root = self.installed(ref="main")
        self.toolkit.commit({"skills/c4-architecture/references/notation.md": "# moved\n"})
        output = self.check(root, 1)
        self.assertIn("moved", output)
        self.assertIn("run `install`", output)

    def test_edited_lock(self):
        root = self.installed()
        lock = root / ".agents/toolkit.lock.json"
        lock.write_text(lock.read_text(encoding="utf-8").replace("sha256:", "sha256:0", 1), encoding="utf-8")
        output = self.check(root, 1)
        self.assertIn("lock", output)

    def test_all_problems_reported_together(self):
        root = self.installed()
        (root / C4).write_text("edited\n", encoding="utf-8")
        (root / ".agents/roles/reviewer.md").unlink()
        output = self.check(root, 1)
        self.assertIn(C4, output)
        self.assertIn(".agents/roles/reviewer.md", output)


if __name__ == "__main__":
    unittest.main()
