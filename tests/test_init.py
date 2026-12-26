"""`init`: a consumer's first manifest from the running toolkit's template (openspec/specs/consumer-init)."""

import json
import shutil
import unittest
from unittest import mock

from agent_toolkit import init
from agent_toolkit.manifest import load_manifest
from tests.consumer import ConsumerCase
from tests.fixtures import GitRepo, TreeCase
from tests.helpers import REPO_ROOT

TEMPLATE = (REPO_ROOT / "templates" / "consumer" / "toolkit.json").read_text(encoding="utf-8")


class Init(TreeCase):
    def setUp(self):
        self.root = self.make_tree({}, toolkit=False)

    def run_init(self, *argv, expect=0):
        code, out, err = self.cli(self.root, "init", *argv)
        self.assertEqual(code, expect, out + err)
        return out, err

    def manifest_text(self, relative=".agents/toolkit.json"):
        return (self.root / relative).read_text(encoding="utf-8")

    def test_writes_the_template(self):
        out, _ = self.run_init()
        self.assertEqual(json.loads(self.manifest_text()), json.loads(TEMPLATE))
        ref = json.loads(TEMPLATE)["ref"]
        self.assertIn(".agents/toolkit.json", out)
        self.assertIn(ref, out)
        self.assertIn("install", out)

    def test_written_with_lf_and_the_template_layout(self):
        self.run_init()
        data = (self.root / ".agents" / "toolkit.json").read_bytes()
        self.assertNotIn(b"\r\n", data)
        self.assertEqual(data.decode("utf-8"), TEMPLATE.replace("\r\n", "\n"))

    def test_a_ref_that_is_not_a_plain_name(self):
        _, err = self.run_init("--ref", "v1.0.0 please", expect=2)
        self.assertIn("tag, branch or commit", err)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_only_the_manifest_is_written(self):
        self.run_init()
        files = sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*") if p.is_file())
        self.assertEqual(files, [".agents/toolkit.json"])

    def test_source_and_ref_overrides(self):
        self.run_init("--source", "https://example.invalid/fork.git", "--ref", "main")
        data = json.loads(self.manifest_text())
        self.assertEqual(data["source"], "https://example.invalid/fork.git")
        self.assertEqual(data["ref"], "main")
        expected = json.loads(TEMPLATE)
        for key in ("instructions", "skills", "roles", "mcp", "targets"):
            self.assertEqual(data[key], expected[key])
        load_manifest(self.root / ".agents" / "toolkit.json")  # still a valid manifest

    def test_another_source_needs_approval(self):
        out, _ = self.run_init("--source", "https://example.org/fork.git")
        self.assertIn('git config --global --add agent-toolkit.approvedSource "https://example.org/fork.git"', out)

    def test_a_source_inside_the_repository_cannot_be_approved(self):
        out, _ = self.run_init("--source", "./tools/toolkit")
        self.assertIn("inside this repository", out)
        self.assertNotIn("git config", out)

    def test_a_template_with_its_own_source(self):
        fork = self.make_tree({}, toolkit=False)
        for name, expected in ((fork.as_posix(), None), (str(fork) + "/", None), ("./tools", "will refuse it"),
                               ("file:///x", "will refuse it"), ("../fork", "approvedSource")):
            copy = self.make_tree({"templates/consumer/toolkit.json": json.dumps(dict(json.loads(TEMPLATE), source=name))})
            self.root = self.make_tree({}, toolkit=False)
            with self.subTest(template=name), mock.patch.object(init, "TOOLKIT_ROOT", copy):
                out, _ = self.run_init()
                if expected:
                    self.assertIn(expected, out)
                else:
                    self.assertNotIn("approvedSource", out)

    def test_the_default_source_needs_no_approval(self):
        out, _ = self.run_init()
        self.assertNotIn("approvedSource", out)

    def test_blank_values_are_refused(self):
        for option in ("--ref", "--source"):
            with self.subTest(option=option):
                _, err = self.run_init(option, "  ", expect=2)
                self.assertIn(option, err)
                self.assertFalse((self.root / ".agents").exists())

    def test_manifest_option(self):
        self.run_init("--manifest", "config/toolkit.json")
        self.assertEqual(json.loads(self.manifest_text("config/toolkit.json")), json.loads(TEMPLATE))
        self.assertFalse((self.root / ".agents").exists())

    def test_existing_manifest_is_refused_and_unchanged(self):
        path = self.root / ".agents" / "toolkit.json"
        path.parent.mkdir()
        path.write_bytes(b'{"mine": true}\r\n')
        _, err = self.run_init(expect=2)
        self.assertIn(".agents/toolkit.json", err)
        self.assertIn("upgrade", err)
        self.assertEqual(path.read_bytes(), b'{"mine": true}\r\n')

    def test_toolkit_copy_without_template(self):
        empty = self.make_tree({}, toolkit=False)
        with mock.patch.object(init, "TOOLKIT_ROOT", empty):
            _, err = self.run_init(expect=3)
        self.assertIn("templates/consumer/toolkit.json", err)
        self.assertFalse((self.root / ".agents").exists())

    def test_help_lists_init(self):
        code, out, _ = self.cli(self.root, "--help")
        self.assertEqual(code, 0)
        self.assertRegex(out, r"(?m)^  init ")


class InstallAfterInit(ConsumerCase):
    def test_install_succeeds_on_what_init_wrote(self):
        toolkit = GitRepo(self.make_tree({}, toolkit=False))
        for folder in ("instructions", "skills", "roles", "templates"):
            shutil.copytree(REPO_ROOT / folder, toolkit.path / folder)
        toolkit.commit({}, "seed content", tag="v9.0.0")
        root = self.make_tree({}, toolkit=False)
        code, out, err = self.run_cli(root, "init", "--source", str(toolkit.path), "--ref", "v9.0.0")
        self.assertEqual(code, 0, out + err)
        self.approve(toolkit.path)
        self.install(root)
        code, out, err = self.run_cli(root, "check")
        self.assertEqual(code, 0, out + err)
        self.assertTrue((root / ".agents" / "skills" / "c4-architecture" / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
