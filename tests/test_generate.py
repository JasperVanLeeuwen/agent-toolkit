import json
import unittest

from tests.fixtures import TreeCase, skill_md

DESCRIPTION = "Shared agent instructions and skills."

PYPROJECT = f'''[project]
name = "agent-toolkit"
version = "1.2.3"
description = "{DESCRIPTION}"
license = "MIT"
dependencies = []

[tool.agent-toolkit.claude]
marketplace = "agent-toolkit"
plugin = "team-workflow"
owner = "Test Owner"
repository = "example/toolkit"
'''


def role(name):
    return f"---\nname: {name}\ndescription: The {name} role. Use when a {name} is needed for a change.\n---\n# {name}\n"


EXPECTED_MARKETPLACE = """{
  "name": "agent-toolkit",
  "owner": {
    "name": "Test Owner"
  },
  "description": "Shared agent instructions and skills.",
  "plugins": [
    {
      "name": "team-workflow",
      "source": "./",
      "description": "Shared agent instructions and skills."
    }
  ]
}
"""

EXPECTED_PLUGIN = """{
  "name": "team-workflow",
  "version": "1.2.3",
  "description": "Shared agent instructions and skills.",
  "author": {
    "name": "Test Owner"
  },
  "license": "MIT",
  "agents": [
    "./roles/architect.md",
    "./roles/reviewer.md"
  ]
}
"""

EXPECTED_SETTINGS = """{
  "extraKnownMarketplaces": {
    "agent-toolkit": {
      "source": {
        "source": "github",
        "repo": "example/toolkit",
        "ref": "v1.2.3"
      }
    }
  },
  "enabledPlugins": {
    "team-workflow@agent-toolkit": true
  }
}
"""

GENERATED = (".claude-plugin/marketplace.json", ".claude-plugin/plugin.json", "adapters/claude/settings.json")


class GenerateCase(TreeCase):
    def toolkit(self, pyproject=PYPROJECT, roles=("reviewer", "architect")):
        files = {"skills/c4-architecture/SKILL.md": skill_md("c4-architecture")}
        files.update({f"roles/{name}.md": role(name) for name in roles})
        root = self.make_tree(files)
        (root / "pyproject.toml").write_text(pyproject, encoding="utf-8", newline="\n")
        return root

    def generate(self, root, *argv):
        return self.cli(root, "generate", *argv)

    def read(self, root, path):
        return (root / path).read_bytes().decode("utf-8")


class Output(GenerateCase):
    def test_writes_the_three_files_exactly(self):
        root = self.toolkit()
        code, out, err = self.generate(root)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.read(root, ".claude-plugin/marketplace.json"), EXPECTED_MARKETPLACE)
        self.assertEqual(self.read(root, ".claude-plugin/plugin.json"), EXPECTED_PLUGIN)
        self.assertEqual(self.read(root, "adapters/claude/settings.json"), EXPECTED_SETTINGS)
        for path in GENERATED:
            self.assertIn(f"create {path}", out)

    def test_files_are_valid_json_with_lf(self):
        root = self.toolkit()
        self.generate(root)
        for path in GENERATED:
            raw = (root / path).read_bytes()
            self.assertNotIn(b"\r", raw)
            self.assertTrue(raw.endswith(b"}\n"))
            json.loads(raw)

    def test_no_roles_means_no_agents_key(self):
        root = self.toolkit(roles=())
        code, out, err = self.generate(root)
        self.assertEqual(code, 0, out + err)
        self.assertNotIn("agents", json.loads(self.read(root, ".claude-plugin/plugin.json")))

    def test_no_skills_named(self):
        root = self.toolkit()
        self.generate(root)
        self.assertNotIn("skills", json.loads(self.read(root, ".claude-plugin/plugin.json")))

    def test_second_run_changes_nothing(self):
        root = self.toolkit()
        self.generate(root)
        before = {path: (root / path).read_bytes() for path in GENERATED}
        code, out, err = self.generate(root)
        self.assertEqual(code, 0, out + err)
        self.assertIn("nothing to change", out)
        self.assertEqual({path: (root / path).read_bytes() for path in GENERATED}, before)

    def test_stale_file_is_updated(self):
        root = self.toolkit()
        self.generate(root)
        (root / "roles/tester.md").write_text(role("tester"), encoding="utf-8")
        code, out, err = self.generate(root)
        self.assertEqual(code, 0, out + err)
        self.assertIn("update .claude-plugin/plugin.json", out)
        self.assertNotIn("marketplace.json", out)
        self.assertIn("./roles/tester.md", self.read(root, ".claude-plugin/plugin.json"))

    def test_description_and_license_optional(self):
        pyproject = PYPROJECT.replace(f'description = "{DESCRIPTION}"\n', "").replace('license = "MIT"\n', "")
        root = self.toolkit(pyproject)
        code, out, err = self.generate(root)
        self.assertEqual(code, 0, out + err)
        plugin = json.loads(self.read(root, ".claude-plugin/plugin.json"))
        self.assertNotIn("description", plugin)
        self.assertNotIn("license", plugin)


class Refusals(GenerateCase):
    def assert_refused(self, pyproject, *fragments):
        root = self.toolkit(pyproject)
        code, out, err = self.generate(root)
        self.assertEqual(code, 2, out + err)
        for fragment in fragments:
            self.assertIn(fragment, err)
        for path in GENERATED:
            self.assertFalse((root / path).exists(), path)

    def test_missing_table(self):
        self.assert_refused(PYPROJECT.split("[tool.agent-toolkit.claude]")[0], "[tool.agent-toolkit.claude]",
                            "marketplace", "repository")

    def test_missing_key(self):
        for key in ("marketplace", "plugin", "owner", "repository"):
            with self.subTest(key=key):
                text = "\n".join(line for line in PYPROJECT.splitlines() if not line.startswith(f"{key} =")) + "\n"
                self.assert_refused(text, key)

    def test_invalid_names(self):
        for key, value in (("marketplace", "Agent Toolkit"), ("plugin", "team_workflow"), ("plugin", "")):
            with self.subTest(key=key, value=value):
                self.assert_refused(PYPROJECT.replace(f'{key} = "', f'{key} = "{value}" #'), key)

    def test_reserved_marketplace_names(self):
        for name in ("claude-plugins-official", "claude-code-plugins", "anthropic-marketplace", "claudeai-team"):
            with self.subTest(name=name):
                self.assert_refused(PYPROJECT.replace('marketplace = "agent-toolkit"', f'marketplace = "{name}"'),
                                    "reserved")

    def test_bad_repository(self):
        self.assert_refused(PYPROJECT.replace('"example/toolkit"', '"https://github.com/example/toolkit"'),
                            "repository", "owner/name")

    def test_not_a_toolkit_tree(self):
        root = self.make_tree({}, toolkit=False)
        code, out, err = self.generate(root)
        self.assertEqual(code, 2, out + err)


if __name__ == "__main__":
    unittest.main()
