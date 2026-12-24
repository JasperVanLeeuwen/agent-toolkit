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


SHA_A = "522986dabe61efd8bee711a6ffe30df679cf6195"
SHA_B = "b" * 40
SHA_C = "c" * 40


def recommended(plugin="superpowers", marketplace="superpowers-dev", repository="obra/superpowers", ref=SHA_A):
    """One [[tool.agent-toolkit.claude.recommended-plugins]] entry; a None value leaves its key out."""
    lines = ["[[tool.agent-toolkit.claude.recommended-plugins]]"]
    for key, value in (("plugin", plugin), ("marketplace", marketplace), ("repository", repository), ("ref", ref)):
        if value is not None:
            lines.append(f'{key} = "{value}"')
    return "\n" + "\n".join(lines) + "\n"


EXPECTED_SETTINGS_WITH_SUPERPOWERS = """{
  "extraKnownMarketplaces": {
    "agent-toolkit": {
      "source": {
        "source": "github",
        "repo": "example/toolkit",
        "ref": "v1.2.3"
      }
    },
    "superpowers-dev": {
      "source": {
        "source": "github",
        "repo": "obra/superpowers",
        "ref": "522986dabe61efd8bee711a6ffe30df679cf6195"
      }
    }
  },
  "enabledPlugins": {
    "team-workflow@agent-toolkit": true,
    "superpowers@superpowers-dev": true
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


class RecommendedPlugins(GenerateCase):
    def settings(self, pyproject):
        root = self.toolkit(pyproject)
        code, out, err = self.generate(root)
        self.assertEqual(code, 0, out + err)
        return self.read(root, "adapters/claude/settings.json")

    def test_adds_a_pinned_marketplace_and_the_plugin(self):
        self.assertEqual(self.settings(PYPROJECT + recommended()), EXPECTED_SETTINGS_WITH_SUPERPOWERS)

    def test_order_follows_the_list(self):
        pyproject = PYPROJECT + recommended("zeta", "zeta-market", "z/z", SHA_B) + recommended("alpha", "alpha-market", "a/a", SHA_C)
        snippet = json.loads(self.settings(pyproject))
        self.assertEqual(list(snippet["extraKnownMarketplaces"]), ["agent-toolkit", "zeta-market", "alpha-market"])
        self.assertEqual(list(snippet["enabledPlugins"]),
                         ["team-workflow@agent-toolkit", "zeta@zeta-market", "alpha@alpha-market"])

    def test_two_plugins_share_one_marketplace(self):
        pyproject = PYPROJECT + recommended() + recommended(plugin="elements-of-style")
        snippet = json.loads(self.settings(pyproject))
        self.assertEqual(list(snippet["extraKnownMarketplaces"]), ["agent-toolkit", "superpowers-dev"])
        self.assertEqual(list(snippet["enabledPlugins"]),
                         ["team-workflow@agent-toolkit", "superpowers@superpowers-dev",
                          "elements-of-style@superpowers-dev"])

    def test_empty_list_changes_nothing(self):
        self.assertEqual(self.settings(PYPROJECT + "recommended-plugins = []\n"), EXPECTED_SETTINGS)

    def test_other_files_unchanged(self):
        root = self.toolkit(PYPROJECT + recommended())
        code, out, err = self.generate(root)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.read(root, ".claude-plugin/marketplace.json"), EXPECTED_MARKETPLACE)
        self.assertEqual(self.read(root, ".claude-plugin/plugin.json"), EXPECTED_PLUGIN)


class RecommendedOnlySnippet(GenerateCase):
    PATH = "adapters/claude/settings-recommended.json"

    def test_holds_only_the_recommended_plugins(self):
        root = self.toolkit(PYPROJECT + recommended())
        code, out, err = self.generate(root)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.read(root, self.PATH), (
            "{\n"
            '  "extraKnownMarketplaces": {\n'
            '    "superpowers-dev": {\n'
            '      "source": {\n'
            '        "source": "github",\n'
            '        "repo": "obra/superpowers",\n'
            f'        "ref": "{SHA_A}"\n'
            "      }\n"
            "    }\n"
            "  },\n"
            '  "enabledPlugins": {\n'
            '    "superpowers@superpowers-dev": true\n'
            "  }\n"
            "}\n"))

    def test_same_order_as_the_full_snippet(self):
        pyproject = PYPROJECT + recommended("zeta", "zeta-market", "z/z", SHA_B) + recommended("alpha", "alpha-market", "a/a", SHA_C)
        root = self.toolkit(pyproject)
        self.assertEqual(self.generate(root)[0], 0)
        snippet = json.loads(self.read(root, self.PATH))
        self.assertEqual(list(snippet["extraKnownMarketplaces"]), ["zeta-market", "alpha-market"])
        self.assertEqual(list(snippet["enabledPlugins"]), ["zeta@zeta-market", "alpha@alpha-market"])

    def test_not_written_without_recommended_plugins(self):
        for pyproject in (PYPROJECT, PYPROJECT + "recommended-plugins = []\n"):
            with self.subTest(pyproject=pyproject[-30:]):
                root = self.toolkit(pyproject)
                self.assertEqual(self.generate(root)[0], 0)
                self.assertFalse((root / self.PATH).exists())

    def test_second_run_changes_nothing(self):
        root = self.toolkit(PYPROJECT + recommended())
        self.generate(root)
        code, out, _ = self.generate(root)
        self.assertEqual(code, 0)
        self.assertIn("nothing to change", out)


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

    def test_recommended_plugins_not_a_list_of_tables(self):
        for value in ('"superpowers@superpowers-dev"', '["superpowers@superpowers-dev"]'):
            with self.subTest(value=value):
                self.assert_refused(PYPROJECT + f"recommended-plugins = {value}\n",
                                    "recommended-plugins", "plugin", "marketplace", "repository", "ref")

    def test_recommended_plugin_missing_key(self):
        for key in ("plugin", "marketplace", "repository", "ref"):
            with self.subTest(key=key):
                self.assert_refused(PYPROJECT + recommended(**{key: None}), "recommended-plugins", key)
        self.assert_refused(PYPROJECT + recommended(ref=""), "recommended-plugins", "ref")

    def test_recommended_plugin_ref_must_be_a_full_commit(self):
        for ref in ("v7.1.0", "main", SHA_A[:12], SHA_A.upper(), SHA_A + "0"):
            with self.subTest(ref=ref):
                self.assert_refused(PYPROJECT + recommended(ref=ref), "recommended-plugins", "entry 1", "ref",
                                    "40-character")

    def test_recommended_plugin_invalid_names(self):
        for key, value, fragments in (("plugin", "Superpowers", ("plugin",)),
                                      ("marketplace", "superpowers_dev", ("marketplace",)),
                                      ("repository", "https://github.com/obra/superpowers", ("repository", "owner/name"))):
            with self.subTest(key=key):
                self.assert_refused(PYPROJECT + recommended(**{key: value}), "recommended-plugins", *fragments)

    def test_recommended_marketplace_reserved(self):
        self.assert_refused(PYPROJECT + recommended(marketplace="claude-plugins-official"),
                            "claude-plugins-official", "reserved")

    def test_recommended_marketplace_is_the_toolkits_own(self):
        self.assert_refused(PYPROJECT + recommended(marketplace="agent-toolkit"), "agent-toolkit", "toolkit's own")

    def test_one_marketplace_two_sources(self):
        for second in (recommended(plugin="other", ref=SHA_B), recommended(plugin="other", repository="fork/superpowers")):
            with self.subTest(second=second):
                self.assert_refused(PYPROJECT + recommended() + second, "superpowers-dev", "different")

    def test_same_plugin_twice(self):
        self.assert_refused(PYPROJECT + recommended() + recommended(), "superpowers@superpowers-dev", "twice")

    def test_not_a_toolkit_tree(self):
        root = self.make_tree({}, toolkit=False)
        code, out, err = self.generate(root)
        self.assertEqual(code, 2, out + err)


if __name__ == "__main__":
    unittest.main()
