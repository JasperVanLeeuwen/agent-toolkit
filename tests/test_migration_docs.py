"""The migration guide and the pilot prompt, checked in place (openspec/specs/migration-guide)."""

import re
import tomllib
import unittest

from agent_toolkit.cli import run
from tests.helpers import REPO_ROOT, CapturedIo

GUIDE = "docs/migrating.md"
PROMPT = "docs/pilot-migration-prompt.md"
GUIDE_SECTIONS = [
    "Before you start", "Set up the toolkit", "Replace hand copies of skills", "Sort the old instructions",
    "Leave OpenSpec alone", "MCP servers", "Check and commit", "Verify nothing was lost", "Roll back",
]
OPENSPEC_SKILLS = ["openspec", "openspec-apply-change", "openspec-archive-change", "openspec-explore",
                   "openspec-propose", "openspec-sync-specs", "openspec-update-change"]
VERSION = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]


def read(relative):
    return (REPO_ROOT / relative).read_text(encoding="utf-8")


def headings(text, level="##"):
    text = re.sub(r"^```.*?^```[ \t]*$", "", text, flags=re.MULTILINE | re.DOTALL)
    return re.findall(rf"(?m)^{level} (.+?)\s*$", text)


def command_options(text):
    """{command: {--option, ...}} for every `agent-toolkit.py <command> ...` line in text."""
    found = {}
    for match in re.finditer(r"agent-toolkit\.py\"?\s+([a-z]+)([^\n`]*)", text):
        found.setdefault(match.group(1), set()).update(re.findall(r"(?<![\w-])--[a-z][a-z-]*", match.group(2)))
    return found


def help_text(command):
    io = CapturedIo()
    code = run([command, "--help"], io)
    return code, io.out()


class Guide(unittest.TestCase):
    def setUp(self):
        self.text = read(GUIDE)

    def test_sections_in_order(self):
        self.assertEqual(headings(self.text)[: len(GUIDE_SECTIONS)], GUIDE_SECTIONS)

    def test_fragment_table_names_every_fragment(self):
        section = self.text.split("## Sort the old instructions", 1)[1].split("\n## ", 1)[0]
        rows = re.findall(r"(?m)^\|\s*`([a-z-]+)`\s*\|", section)
        fragments = sorted(p.stem for p in (REPO_ROOT / "instructions").glob("*.md"))
        self.assertEqual(sorted(rows), fragments)

    def test_names_the_steps_it_relies_on(self):
        for needle in ("--migrate-claude-md", "--adopt", "git diff --no-index", "## Migrated from CLAUDE.md",
                       "superpowers", "templates/consumer/ci/agent-toolkit.yml", "agent-toolkit.py check",
                       "openspec update"):
            with self.subTest(needle=needle):
                self.assertIn(needle, self.text)

    def test_openspec_proof_command(self):
        self.assertRegex(self.text, r"git diff --stat [^\n]*\.openspec-target")
        self.assertRegex(self.text, r"git diff --stat [^\n]*openspec\*")

    def test_every_command_and_option_exists(self):
        used = command_options(self.text)
        self.assertIn("install", used)
        for command, options in used.items():
            with self.subTest(command=command):
                code, out = help_text(command)
                self.assertEqual(code, 0, f"{command} is not a command")
                for option in options:
                    self.assertIn(option, out, f"{command} has no {option}")

    def test_readme_links_the_guide(self):
        adoption = read("README.md").split("## Adoption", 1)[1].split("\n## ", 1)[0]
        self.assertIn("docs/migrating.md", adoption)


if __name__ == "__main__":
    unittest.main()
