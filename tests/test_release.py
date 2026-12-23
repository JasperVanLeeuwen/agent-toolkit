"""This repository's release content, checked in place (openspec/specs/toolkit-release, toolkit-docs)."""

import re
import tomllib
import unittest

from tests.helpers import REPO_ROOT


def read(relative):
    return (REPO_ROOT / relative).read_text(encoding="utf-8")


PYPROJECT = tomllib.loads(read("pyproject.toml"))
README_SECTIONS = ["Principle", "Layout", "Adoption", "Upgrading", "Adding a skill", "Vendoring a skill",
                   "Adding an adapter"]
ADRS = {
    "0001": ("neutral core", ["Claude plugins only", "per-repo copies", "git submodules"]),
    "0002": ("standard library", ["shell scripts", "Node.js", "PyPI packages"]),
    "0003": ("OpenSpec", []),
}
ADR_HEADINGS = ["Status", "Context", "Decision", "Alternatives considered", "Consequences"]


def sections(text, level="##"):
    """{heading: body} for every heading of `level`, in order (fenced code ignored)."""
    text = re.sub(r"^```.*?^```[ \t]*$", "", text, flags=re.MULTILINE | re.DOTALL)
    parts = re.split(rf"(?m)^{level} (.+)$", text)
    return {parts[i].strip(): parts[i + 1] for i in range(1, len(parts), 2)}


class Version(unittest.TestCase):
    def test_version_is_a_release_version(self):
        self.assertRegex(PYPROJECT["project"]["version"], r"^\d+\.\d+\.\d+$")

    def test_changelog_has_a_section_for_this_version(self):
        version = PYPROJECT["project"]["version"]
        self.assertRegex(read("CHANGELOG.md"), rf"(?m)^## v{re.escape(version)}\b")
    def test_release_section_records_where_it_was_tested(self):
        version = PYPROJECT["project"]["version"]
        section = read("CHANGELOG.md").split(f"\n## v{version}", 1)[1].split("\n## ", 1)[0]
        self.assertRegex(section, r"(?m)^Tested: \S", f"the v{version} section needs a `Tested:` line")


class Readme(unittest.TestCase):
    def setUp(self):
        self.sections = sections(read("README.md"))

    def test_sections_in_order(self):
        self.assertEqual(list(self.sections)[: len(README_SECTIONS)], README_SECTIONS)

    def test_adoption_gives_the_commands(self):
        adoption = read("README.md").split("## Adoption", 1)[1].split("\n## ", 1)[0]
        for command in ("git ", "init", "install", "check"):
            self.assertIn(command, adoption)
        for workflow in ("templates/consumer/ci", ".github/workflows"):
            self.assertNotIn(workflow, adoption, "the README adds no CI workflow file")
        claude = PYPROJECT["tool"]["agent-toolkit"]["claude"]
        self.assertIn(f"/plugin marketplace add {claude['repository']}", adoption)
        self.assertIn(f"/plugin install {claude['plugin']}@{claude['marketplace']}", adoption)

    def test_upgrading_names_upgrade(self):
        self.assertIn("upgrade", self.sections["Upgrading"])


class DecisionRecords(unittest.TestCase):
    def test_each_record(self):
        found = sorted(p.name for p in (REPO_ROOT / "docs" / "adr").glob("*.md"))
        for number, (topic, alternatives) in ADRS.items():
            with self.subTest(adr=number):
                names = [name for name in found if name.startswith(number + "-")]
                self.assertEqual(len(names), 1, found)
                text = read(f"docs/adr/{names[0]}")
                self.assertRegex(text.splitlines()[0], rf"^# {number}\. .*{topic}", )
                parts = sections(text)
                self.assertEqual(list(parts), ADR_HEADINGS)
                for alternative in alternatives:
                    self.assertIn(alternative.lower(), parts["Alternatives considered"].lower())


if __name__ == "__main__":
    unittest.main()
