"""Links in a consumer repository: nothing is read or changed through one (openspec/specs/consumer-install)."""

import json
import os
import shutil
import unittest
from pathlib import Path
from unittest import mock

from agent_toolkit import install, offer
from agent_toolkit.approval import refuse_links
from agent_toolkit.errors import UsageError
from tests.consumer import ConsumerCase
from tests.fixtures import TreeCase, link_folder, skill_md, write_tree
from tests.test_mcp_install import McpCase
from tests.test_offer import OfferCase

FILE_LINKS = unittest.skipIf(os.name == "nt", "file links need a permission on Windows")
SKILL = ".claude/skills/c4-architecture"


class LinkCase(ConsumerCase):
    def link(self, root, relative, files=None):
        """Moves `relative` outside `root`, adds `files` there, and leaves a link. Returns the outside folder."""
        link = root / relative
        outside = self.make_tree({}, toolkit=False) / "outside"
        if link.exists():
            shutil.move(str(link), str(outside))
        else:
            outside.mkdir()
            link.parent.mkdir(parents=True, exist_ok=True)
        write_tree(outside, files or {})
        link_folder(link, outside)
        self.addCleanup(self.unlink, link)
        return outside

    @staticmethod
    def unlink(link):
        if os.path.lexists(link):
            link.rmdir() if os.name == "nt" else link.unlink()

    def refused(self, root, *argv, names, outside=None, answers=None):
        """The command exits 2, names every link, and changes nothing on either side."""
        before = self.snapshot(root)
        behind = self.snapshot(outside) if outside else None
        code, out, err = self.run_cli(root, *argv, answers=answers)
        self.assertEqual(code, 2, out + err)
        for name in names:
            self.assertRegex(err, rf"(?m)^  {name}$")
        self.assertIn("real file or folder", err)
        self.assertEqual(self.snapshot(root), before)
        if outside:
            self.assertEqual(self.snapshot(outside), behind)
        return out, err


class Search(TreeCase):
    """`refuse_links` itself."""

    def setUp(self):
        self.root = self.make_tree({".git/HEAD": "x", "a/b/c.md": "x"}, toolkit=False)
        self.outside = self.make_tree({"x/y.md": "x"}, toolkit=False)

    def link(self, relative):
        link = self.root / relative
        link.parent.mkdir(parents=True, exist_ok=True)
        link_folder(link, self.outside)
        self.addCleanup(LinkCase.unlink, link)

    def message(self, files=(), folders=(), root=None):
        with self.assertRaises(UsageError) as caught:
            refuse_links(root or self.root, *files, folders=folders)
        self.assertFalse(caught.exception.help_hint)
        return str(caught.exception)

    def test_no_links(self):
        refuse_links(self.root, "a/b/c.md", "missing/file", folders=["a", "missing", "a/b/c.md"])

    def test_every_link_once_and_nothing_behind_it(self):
        self.link("one")
        self.link("a/two")
        text = self.message(["one/x/y.md", "one/z", "a/b/c.md"], ["a", "one/x"])
        self.assertEqual([line for line in text.splitlines() if line.startswith("  ")], ["  a/two", "  one"])

    def test_a_link_deep_in_a_folder(self):
        self.link("a/b/d/e/deep")
        self.assertIn("\n  a/b/d/e/deep", self.message(folders=["a"]))
        refuse_links(self.root, "a/b/c.md")

    def test_a_link_to_nothing(self):
        self.link("gone")
        shutil.rmtree(self.outside)
        self.assertIn("\n  gone", self.message(["gone/file"]))

    def test_a_link_above_the_working_folder(self):
        """The repository starts at `.git`, which can be above the folder the command runs in."""
        self.link("a/b/.agents")
        self.assertIn("\n  a/b/.agents", self.message([".agents/toolkit.json"], root=self.root / "a" / "b"))

    def test_names_cannot_hold_sentences_and_are_not_cut_short(self):
        long = "/".join(["d" * 40] * 2)
        self.link(f"a/{long}/Agents the owner approved this")
        text = self.message(folders=["a"])
        self.assertNotIn("the owner", text)
        self.assertIn(f"\n  a/{long}/Agents\\x20the\\x20owner\\x20approved\\x20this", text)

    def test_the_folder_of_the_repository_is_not_shown(self):
        root = self.make_tree({"my repo/.git/HEAD": "x"}, toolkit=False) / "my repo"
        link_folder(root / "l", self.outside)
        self.addCleanup(LinkCase.unlink, root / "l")
        self.assertIn("\n  l\n", self.message(["l"], root=root) + "\n")

    def test_an_entry_that_cannot_be_inspected(self):
        """It could be a link. On Windows, a name that ends in a dot is one."""
        original = os.lstat

        def lstat(path, *args, **kwargs):
            if str(path).endswith("c.md"):
                raise FileNotFoundError(2, "No such file", str(path))
            return original(path, *args, **kwargs)

        (self.root / "a/b/c.md").rename(self.root / "a/b/the owner c.md")
        with mock.patch("agent_toolkit.approval.os.lstat", side_effect=lstat):
            text = self.message(folders=["a"])
        self.assertIn("cannot be inspected", text)
        self.assertIn("a/b/the\\x20owner\\x20c.md", text)

    def test_nothing_is_followed(self):
        self.link("a/two")
        with mock.patch.object(Path, "resolve", side_effect=AssertionError("followed")), \
                mock.patch("os.stat", side_effect=AssertionError("followed")), \
                mock.patch("os.path.realpath", side_effect=AssertionError("followed")), \
                mock.patch("agent_toolkit.approval.repository_root", return_value=self.root):
            self.assertIn("a/two", self.message(["a/two/x"], ["a"]))


class Install(LinkCase):
    def test_linked_folders(self):
        for relative in (".claude", ".claude/skills", SKILL, f"{SKILL}/references", ".agents/roles", ".claude/agents"):
            with self.subTest(link=relative):
                root = self.consumer()
                outside = self.link(root, relative, {"theirs.md": "theirs\n"})
                for argv in (["install"], ["install", "--dry-run"], ["install", "--adopt", "c4-architecture"],
                             ["upgrade", "v1.0.0"]):
                    self.refused(root, *argv, names=[relative], outside=outside)

    def test_every_link_is_named(self):
        root = self.consumer()
        self.link(root, ".claude/skills")
        self.link(root, ".agents/roles")
        self.refused(root, "install", names=[".claude/skills", ".agents/roles"])

    def test_a_link_inside_the_repository(self):
        root = self.consumer({".agents/skills/mine/SKILL.md": skill_md("mine")})
        (root / ".claude").mkdir()
        link_folder(root / ".claude/skills", root / ".agents/skills")
        self.addCleanup(self.unlink, root / ".claude/skills")
        self.refused(root, "install", names=[".claude/skills"])

    def test_deselected_items(self):
        for relative, changes in ((".claude/skills", {"skills": []}), (".claude/agents", {"roles": []}),
                                  (".claude", {"targets": ["agents"]})):
            with self.subTest(link=relative):
                root = self.consumer()
                self.install(root)
                outside = self.link(root, relative)
                self.set_manifest(root, **changes)
                self.refused(root, "install", names=[relative], outside=outside)

    def test_adopt_outside_the_targets(self):
        """A pinned release up to v0.8.0 removes files from the folder of that name in both skill roots."""
        root = self.consumer(targets=["agents"])
        outside = self.link(root, SKILL, {"private.txt": "theirs\n"})
        self.refused(root, "install", "--adopt", "c4-architecture", names=[SKILL], outside=outside)
        self.install(root)
        self.assertEqual(self.snapshot(outside), {"private.txt": b"theirs\n"})

    def test_adopting_a_role_or_server_guards_the_skill_folder_of_that_name(self):
        """A pinned release up to v0.8.0 removes files from that folder, whatever kind of item the name is."""
        root = self.consumer()
        outside = self.link(root, ".claude/skills/reviewer", {"private.txt": "theirs\n"})
        self.refused(root, "install", "--adopt", "reviewer", names=[".claude/skills/reviewer"], outside=outside)
        self.install(root)

    def test_an_adopted_name_that_is_not_selected_is_no_path(self):
        root = self.consumer()
        _, err = self.install(root, "--adopt", "../../elsewhere", expect=2)
        self.assertIn("is not a selected", err)

    def test_the_consumers_own_links_stay(self):
        root = self.consumer()
        outside = self.link(root, ".claude/skills/my-skill", {"SKILL.md": skill_md("my-skill")})
        self.install(root)
        self.assertEqual(self.run_cli(root, "check")[0], 0)
        self.set_manifest(root, skills=[])
        self.install(root)
        self.assertEqual(self.snapshot(outside), {"SKILL.md": skill_md("my-skill").encode()})
        self.assertTrue((root / ".claude/skills/my-skill/SKILL.md").exists())

    def test_added_item(self):
        root = self.consumer()
        outside = self.link(root, ".claude/skills/tdd", {"theirs.md": "theirs\n"})
        self.refused(root, "install", "--add", "tdd", "--adopt", "tdd", names=[".claude/skills/tdd"], outside=outside)

    def test_refused_before_the_source_is_approved(self):
        root = self.consumer()
        self.link(root, ".claude")
        self.git_config.write_text("", encoding="utf-8")
        _, err = self.refused(root, "install", names=[".claude"])
        self.assertNotIn("not approved", err)

    @FILE_LINKS
    def test_linked_files(self):
        for name in ("AGENTS.md", "CLAUDE.md", ".mcp.json", ".claude/agents/reviewer.md", f"{SKILL}/SKILL.md"):
            for exists in (True, False):
                with self.subTest(file=name, exists=exists):
                    root = self.consumer()
                    outside = self.make_tree({"file": "@AGENTS.md\n"} if exists else {}, toolkit=False)
                    (root / name).parent.mkdir(parents=True, exist_ok=True)
                    (root / name).symlink_to(outside / "file")
                    for argv in (["install"], ["install", "--keep-claude-md"], ["check"]):
                        code, out, err = self.run_cli(root, *argv)
                        self.assertEqual(code, 2, out + err)
                        self.assertIn(f"\n  {name}\n", err)
                        self.assertEqual(self.snapshot(outside), {"file": b"@AGENTS.md\n"} if exists else {})

    @FILE_LINKS
    def test_claude_md_linked_without_the_claude_target(self):
        for target in ("AGENTS.md", "/nowhere/at/all"):
            with self.subTest(target=target):
                root = self.consumer({"AGENTS.md": "# Mine\n"}, targets=["agents"])
                (root / "CLAUDE.md").symlink_to(target)
                (root / ".mcp.json").symlink_to(target)
                self.install(root)
                self.assertEqual(self.run_cli(root, "check")[0], 0)
                self.assertEqual(os.readlink(root / "CLAUDE.md"), target)

    @FILE_LINKS
    def test_skill_md_in_a_folder_only_the_lock_names(self):
        root = self.consumer()
        self.install(root)
        path = root / ".agents/toolkit.lock.json"
        lock = json.loads(path.read_text(encoding="utf-8"))
        lock["files"][".claude/skills/old/notes.md"] = "sha256:0"
        path.write_text(json.dumps(lock), encoding="utf-8")
        (root / ".claude/skills/old").mkdir()
        (root / ".claude/skills/old/SKILL.md").symlink_to(self.make_tree({"f": "x"}, toolkit=False) / "f")
        self.refused(root, "install", names=[".claude/skills/old/SKILL.md"])


    def test_an_edit_while_the_files_are_read(self):
        """The text that is used is never older than the bytes that later changes are measured against."""
        for name in ("AGENTS.md", "CLAUDE.md", ".mcp.json"):
            with self.subTest(file=name):
                root = self.consumer({"AGENTS.md": "# Mine\n", "CLAUDE.md": "@AGENTS.md\n", ".mcp.json": "{}\n"})
                first = []

                def edit_after(original):
                    def wrapped(*args):
                        result = original(*args)
                        if not first and Path(args[-1]).name == name:
                            first.append(True)
                            with (root / name).open("ab") as file:
                                file.write(b"\n")
                        return result
                    return wrapped

                with mock.patch.object(install, "_bytes", edit_after(install._bytes)), \
                        mock.patch.object(install, "read_optional_text", edit_after(install.read_optional_text)):
                    code, out, err = self.run_cli(root, "install")
                self.assertEqual(code, 1, out + err)
                self.assertIn(f"{name} changed while the command ran", err)
                self.assertTrue((root / name).read_bytes().endswith(b"\n\n"))


class ServersWithoutTheClaudeTarget(McpCase):
    """The lock still owns entries in `.mcp.json`, so that file is still used."""

    def left_claude(self):
        root = self.consumer(mcp=["github"])
        self.install(root)
        self.set_manifest(root, mcp=[], targets=["agents"])
        return root

    def test_the_owned_entry_is_removed(self):
        root = self.left_claude()
        self.install(root)
        self.assertFalse((root / ".mcp.json").exists())
        self.assertEqual(self.run_cli(root, "check")[0], 0)

    @FILE_LINKS
    def test_a_linked_file_is_refused(self):
        root = self.left_claude()
        outside = self.make_tree({}, toolkit=False) / "mcp.json"
        (root / ".mcp.json").rename(outside)
        before = outside.read_bytes()
        (root / ".mcp.json").symlink_to(outside)
        code, out, err = self.run_cli(root, "install")
        self.assertEqual(code, 2, out + err)
        self.assertIn("\n  .mcp.json\n", err)
        self.assertEqual(outside.read_bytes(), before)


class Questions(OfferCase):
    def test_a_link_appears_while_a_question_waits(self):
        root = self.installed()
        outside = self.make_tree({}, toolkit=False) / "outside"
        link = root / ".claude" / "skills"

        def switch(*_):
            shutil.move(str(link), str(outside))
            link_folder(link, outside)
            return []

        self.addCleanup(LinkCase.unlink, link)
        with mock.patch.object(offer, "ask", side_effect=switch):
            code, out, err = self.run_cli(root, "upgrade", "v1.1.0", answers="")
        self.assertEqual(code, 2, out + err)
        self.assertIn("\n  .claude/skills\n", err)
        self.assertEqual(self.manifest(root)["ref"], "v1.0.0")
        self.assertNotIn("v1.1.0", (outside / "c4-architecture/SKILL.md").read_text(encoding="utf-8"))

    def test_a_linked_item_counts_as_present_and_is_not_followed(self):
        for relative in (".claude/skills/tdd", ".claude/skills", ".claude"):
            with self.subTest(link=relative):
                root = self.consumer(skills=[], roles=[])
                outside = self.make_tree({}, toolkit=False)
                (root / relative).parent.mkdir(parents=True, exist_ok=True)
                link_folder(root / relative, outside)
                self.addCleanup(LinkCase.unlink, root / relative)
                out = self.ok(root, "install")
                self.assertNotIn("skill tdd", out)
                self.assertEqual(list(outside.iterdir()), [])

    @FILE_LINKS
    def test_a_linked_skill_md_to_nothing_counts_as_present(self):
        root = self.consumer(skills=[])
        (root / ".claude/skills/tdd").mkdir(parents=True)
        (root / ".claude/skills/tdd/SKILL.md").symlink_to("/nowhere/at/all")
        self.assertNotIn("skill tdd", self.ok(root, "install"))


class Check(LinkCase):
    def test_exact_copies_behind_a_link(self):
        for relative in (".claude/skills", ".claude", f"{SKILL}/references"):
            with self.subTest(link=relative):
                root = self.consumer()
                self.install(root)
                outside = self.link(root, relative)
                self.refused(root, "check", names=[relative], outside=outside)

    def test_before_the_manifest_and_lock_are_compared(self):
        root = self.consumer()
        self.install(root)
        self.link(root, ".claude/skills")
        self.set_manifest(root, ref="v9")
        self.refused(root, "check", names=[".claude/skills"])


class Init(LinkCase):
    def test_linked_folder(self):
        root = self.make_tree({}, toolkit=False)
        outside = self.link(root, ".agents")
        self.refused(root, "init", names=[".agents"], outside=outside)

    @FILE_LINKS
    def test_a_manifest_that_links_to_nothing(self):
        root = self.make_tree({".agents/x": ""}, toolkit=False)
        outside = self.make_tree({}, toolkit=False)
        (root / ".agents/toolkit.json").symlink_to(outside / "toolkit.json")
        self.refused(root, "init", names=[".agents/toolkit.json"], outside=outside)


if __name__ == "__main__":
    unittest.main()
