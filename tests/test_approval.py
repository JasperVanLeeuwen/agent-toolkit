"""Which toolkit sources may be fetched and run (openspec/specs/toolkit-source)."""

import json
import os
import subprocess
import unittest
from pathlib import Path
from unittest import mock

from agent_toolkit import approval, source
from agent_toolkit.errors import UsageError
from tests.consumer import TOOLKIT_V1, ConsumerCase
from tests.fixtures import TreeCase, write_tree
from tests.helpers import REPO_ROOT

OFFICIAL = json.loads((REPO_ROOT / "templates/consumer/toolkit.json").read_text(encoding="utf-8"))["source"]
FORK = "https://example.org/fork.git"


class Approval(TreeCase):
    def setUp(self):
        self.approve()  # an empty global configuration
        self.top = self.make_git_repo().path.resolve()
        self.root = self.top / "app"
        self.root.mkdir()

    def accept(self, name):
        return source.approved_location(name, self.root)

    def refusal(self, name):
        with self.assertRaises(UsageError) as caught:
            self.accept(name)
        self.assertFalse(caught.exception.help_hint)
        return str(caught.exception)

    def outside(self):
        return self.make_tree({}, toolkit=False).resolve()


class AutomaticApproval(Approval):
    def test_the_template_source(self):
        self.assertEqual(self.accept(OFFICIAL), OFFICIAL)

    def test_a_copy_without_a_usable_template(self):
        for text in (None, "{", "[]", '{"source": 3}', b"\xff\xfe"):
            with self.subTest(template=text):
                files = {} if text is None else {"templates/consumer/toolkit.json": text}
                with mock.patch.object(source, "TOOLKIT_ROOT", self.make_tree(files)):
                    self.refusal(OFFICIAL)

    def test_the_folder_of_the_started_copy(self):
        self.assertIn("not approved", self.refusal(str(REPO_ROOT)))


class ApprovedInGitConfiguration(Approval):
    def test_exact_address(self):
        self.refusal(FORK)
        self.approve(FORK)
        self.assertEqual(self.accept(FORK), FORK)

    def test_near_misses(self):
        self.approve("https://example.org/toolkit.git")
        for name in ("https://example.org/toolkit.git.evil.example/x", "https://example.org/toolkit",
                     "https://example.org/toolkit.git/", "http://example.org/toolkit.git",
                     "https://EXAMPLE.org/toolkit.git", "https://example.org/toolkit.git ",
                     "git@example.org:toolkit.git"):
            with self.subTest(source=name):
                self.refusal(name)

    def test_several_values_and_an_included_file(self):
        folder = self.outside()
        write_tree(folder, {"more": f'[agent-toolkit]\n\tapprovedSource = "{FORK}"\n'})
        subprocess.run(["git", "config", "--global", "include.path", (folder / "more").as_posix()], check=True)
        self.approve("https://example.org/other.git")
        self.accept(FORK)
        self.accept("https://example.org/other.git")

    def test_folder(self):
        folder = self.outside()
        self.approve(folder)
        self.assertEqual(self.accept(str(folder)), str(folder))
        self.assertEqual(self.accept(os.path.relpath(folder, self.root)), str(folder))
        self.refusal(str(folder.parent))

    @unittest.skipUnless(os.name == "nt", "only Windows ignores case")
    def test_folder_case_on_windows(self):
        folder = self.outside()
        self.approve(str(folder).upper())
        self.accept(str(folder).lower())

    def test_a_relative_value_never_matches(self):
        folder = self.outside()
        relative = os.path.relpath(folder, self.root)
        self.approve(relative)
        self.assertIn(str(folder), self.refusal(relative))

    def test_the_repository_configuration_approves_nothing(self):
        subprocess.run(["git", "config", "agent-toolkit.approvedSource", FORK], cwd=self.top, check=True)
        before = os.getcwd()
        self.addCleanup(os.chdir, before)
        os.chdir(self.top)
        self.refusal(FORK)
        os.chdir(before)

    def test_a_git_error_approves_nothing(self):
        self.approve(FORK)
        self.git_config.write_text("[broken\n", encoding="utf-8")
        self.refusal(FORK)


class NeverApproved(Approval):
    def test_folders_inside_the_repository(self):
        for name in ("./tools/toolkit", "../tools/toolkit", ".", "..", str(self.top / "x")):
            with self.subTest(source=name):
                self.approve(os.path.abspath(self.root / name))
                message = self.refusal(name)
                self.assertIn("inside this repository", message)
                self.assertNotIn("git config", message)

    def test_without_git_the_current_folder_is_the_boundary(self):
        root = self.outside()
        with self.assertRaisesRegex(UsageError, "inside this repository"):
            source.approved_location("./x", root)

    def test_links(self):
        target = self.outside()
        (self.top / "tools").mkdir()
        link_in, link_out = self.top / "link", target / "link"
        try:
            link_in.symlink_to(target, target_is_directory=True)
            link_out.symlink_to(self.top / "tools", target_is_directory=True)
        except OSError:
            self.skipTest("links need a permission on this Windows")
        self.approve(target, link_out)
        self.assertIn("inside this repository", self.refusal("../link"))
        self.assertIn("inside this repository", self.refusal(str(link_out)))

    def test_file_addresses(self):
        for name in (self.outside().as_uri(), "FILE:///x"):
            with self.subTest(source=name):
                self.approve(name)
                self.assertIn("name the folder", self.refusal(name))


class NetworkPaths(Approval):
    def test_never_resolved(self):
        for name in (r"\\evil.example\share\x", "//evil.example/share/x", r"\/evil.example/x"):
            with self.subTest(source=name):
                with mock.patch.object(Path, "resolve", side_effect=AssertionError("resolved")):
                    with self.assertRaises(UsageError) as caught:
                        source.approved_location(name, self.root)
                self.assertIn("<source>", str(caught.exception))

    def test_approved_as_text(self):
        name = r"\\server.example\share\toolkit"
        self.approve(name)
        self.assertEqual(self.accept(name), name)
        self.refusal("//server.example/share/toolkit")


class Message(Approval):
    def test_ordinary_address(self):
        message = self.refusal(FORK)
        self.assertIn(f'git config --global --add agent-toolkit.approvedSource "{FORK}"', message)
        self.assertIn("your permissions", message)
        self.assertIn("agent", message)

    def test_odd_addresses(self):
        for name, shown in (('https://x.example/a" & calc & "', "\\x22 \\x26 calc"),
                            ("https://x.example/$(id)`id`", "\\x24\\x28id\\x29\\x60id\\x60"),
                            ("https://x.example/\x1b[2J\n", "\\x1b\\x5b2J\\x0a"),
                            ("https://ex\u0430mple.org/a", "ex\\u0430mple"),
                            ("https://x.example/\U0001f600", "\\U0001f600")):
            with self.subTest(source=name):
                message = self.refusal(name)
                self.assertIn(shown, message)
                self.assertIn('approvedSource "<source>"', message)
                self.assertNotIn(name, message)


class InTheCommands(ConsumerCase):
    """A refused source is not fetched, and none of its code runs."""

    def setUp(self):
        super().setUp()
        self.proof = self.make_tree({}, toolkit=False) / "ran"
        launcher = f"open({str(self.proof)!r}, 'w').close()\n"
        self.evil = self.make_git_repo(dict(TOOLKIT_V1, **{"agent-toolkit.py": launcher}), tag="v1.0.0")

    def pinned_to(self, name):
        root = self.consumer()
        self.install(root)
        lock = root / ".agents" / "toolkit.lock.json"
        data = json.loads(lock.read_text(encoding="utf-8"))
        data.update(source=name, commit=self.evil.git("rev-parse", "HEAD"))
        lock.write_text(json.dumps(data), encoding="utf-8")
        self.set_manifest(root, source=name)
        self.cache = self.make_tree({}, toolkit=False)
        self.env["AGENT_TOOLKIT_CACHE"] = str(self.cache)
        return root

    def assertRefused(self, root, *argv, **env):
        before = self.snapshot(root)
        result = self.launch(root, *argv, **env)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("not approved", result.stderr)
        self.assertFalse(self.proof.exists())
        self.assertEqual(list(self.cache.iterdir()), [])
        self.assertEqual(self.snapshot(root), before)

    def test_unapproved_source(self):
        root = self.pinned_to(str(self.evil.path))
        for argv in (["check"], ["install"], ["upgrade", "v2.0.0"]):
            with self.subTest(command=argv[0]):
                self.assertRefused(root, *argv)

    def test_a_leftover_handover_variable(self):
        root = self.pinned_to(str(self.evil.path))
        for value in (self.evil.git("rev-parse", "HEAD"), "1", "", ".."):
            with self.subTest(value=value):
                self.assertRefused(root, "check", AGENT_TOOLKIT_HANDOVER=value)

    def test_the_attack_works_once_approved(self):
        """Shows that the tests above would notice the code running."""
        root = self.pinned_to(str(self.evil.path))
        self.approve(self.evil.path)
        self.assertEqual(self.launch(root, "check").returncode, 0)
        self.assertTrue(self.proof.exists())

    def test_approved_once_for_every_repository(self):
        for root in (self.consumer(), self.consumer()):
            self.install(root)
            self.assertEqual(self.run_cli(root, "check")[0], 0)


if __name__ == "__main__":
    unittest.main()
