"""This repository installs its own released toolkit (openspec/specs/self-install)."""

import json
import re
import unittest

from tests.helpers import REPO_ROOT

MANIFEST = ".agents/toolkit.json"
TEMPLATE = "templates/consumer/toolkit.json"


def read(relative):
    return (REPO_ROOT / relative).read_text(encoding="utf-8")


def pin_problems(manifest, template_source, changelog):
    """What is wrong with a manifest's pin: it must name this toolkit and a released tag."""
    problems = []
    if manifest.get("source") != template_source:
        problems.append(f"source is {manifest.get('source')!r}, not the template's {template_source!r}")
    ref = manifest.get("ref", "")
    if not re.fullmatch(r"v\d+\.\d+\.\d+", ref):
        problems.append(f"ref {ref!r} is not a release tag vX.Y.Z")
    elif not re.search(rf"(?m)^## {re.escape(ref)}\b", changelog):
        problems.append(f"ref {ref} has no `## {ref}` section in CHANGELOG.md")
    return problems


class PinRules(unittest.TestCase):
    SOURCE = "https://example.test/toolkit.git"
    CHANGELOG = "# Changelog\n\n## Unreleased\n\n## v0.5.1 - 2026-12-24\n\nTested: x\n"

    def problems(self, **manifest):
        return pin_problems({"source": self.SOURCE, **manifest}, self.SOURCE, self.CHANGELOG)

    def test_release_tag_passes(self):
        self.assertEqual(self.problems(ref="v0.5.1"), [])

    def test_branch_fails(self):
        self.assertIn("not a release tag", " ".join(self.problems(ref="main")))

    def test_unreleased_version_fails(self):
        self.assertIn("no `## v9.9.9` section", " ".join(self.problems(ref="v9.9.9")))

    def test_longer_released_version_does_not_count(self):
        changelog = "# Changelog\n\n## v0.5.10 - 2027-01-01\n\nTested: x\n"
        problems = pin_problems({"source": self.SOURCE, "ref": "v0.5.1"}, self.SOURCE, changelog)
        self.assertIn("no `## v0.5.1` section", " ".join(problems))

    def test_other_source_fails(self):
        problems = pin_problems({"source": "https://elsewhere.test/x.git", "ref": "v0.5.1"},
                                self.SOURCE, self.CHANGELOG)
        self.assertIn("not the template's", " ".join(problems))


class ThisRepository(unittest.TestCase):
    def test_manifest_pins_a_released_tag(self):
        path = REPO_ROOT / MANIFEST
        self.assertTrue(path.is_file(), f"{MANIFEST} is missing: this repository installs its own toolkit")
        manifest = json.loads(read(MANIFEST))
        template_source = json.loads(read(TEMPLATE))["source"]
        self.assertEqual(pin_problems(manifest, template_source, read("CHANGELOG.md")), [])

    def test_project_settings_turn_the_plugin_off(self):
        """The plugin would load every installed skill and role agent a second time here."""
        marketplace = json.loads(read(".claude-plugin/marketplace.json"))
        plugin = f"{marketplace['plugins'][0]['name']}@{marketplace['name']}"
        self.assertTrue((REPO_ROOT / ".claude/settings.json").is_file(), ".claude/settings.json is missing")
        settings = json.loads(read(".claude/settings.json"))
        self.assertIs(settings.get("enabledPlugins", {}).get(plugin), False, f"{plugin} must be false")


if __name__ == "__main__":
    unittest.main()
