"""The consumer walkthrough, checked in place (openspec/specs/toolkit-docs)."""

import re
import unittest

from tests.helpers import REPO_ROOT
from tests.test_security_scan import scanners

WALKTHROUGH = "docs/using-the-toolkit.md"
SECTIONS = ["What install put in your repository", "One piece of work, start to finish",
            "Keeping the setup honest", "Taking a new release"]


def read(relative):
    return (REPO_ROOT / relative).read_text(encoding="utf-8")


def flat(text):
    return " ".join(text.split())


class Walkthrough(unittest.TestCase):
    def setUp(self):
        self.text = read(WALKTHROUGH)

    def test_sections_in_order(self):
        self.assertEqual(re.findall(r"(?m)^## (.+?)\s*$", self.text), SECTIONS)

    def test_names_what_install_writes(self):
        part = self.text.split("## What install put in your repository", 1)[1].split("\n## ", 1)[0]
        for path in ("`AGENTS.md`", "`CLAUDE.md`", "`.agents/roles/`", "`.claude/agents/`", "`.agents/skills/`",
                     "`.claude/skills/`", "`.mcp.json`", "`.agents/toolkit.json`", "`.agents/toolkit.lock.json`"):
            with self.subTest(path=path):
                self.assertIn(path, part)

    def test_piece_of_work_says_who_does_what(self):
        part = flat(self.text.split("## One piece of work, start to finish", 1)[1].split("\n## ", 1)[0])
        for pattern in (r"\*\*You\*\*", r"\*\*The agent\*\*", r"(?i)approve the plan", r"(?i)owner review",
                        r"merge when the review passes", r"(?i)request to merge", r"(?i)small, obvious fix",
                        r"(?i)pull request"):
            with self.subTest(pattern=pattern):
                self.assertRegex(part, pattern)
        for fragment in ("workflow", "openspec", "git", "testing", "dependencies", "decisions-and-changelog",
                         "core", "reviewer", "security-reviewer"):
            with self.subTest(fragment=fragment):
                self.assertIn(f"`{fragment}`", part)

    def test_ready_at_the_evidence_step(self):
        self.assertRegex(flat(self.text), r"7\. \*\*The agent\*\* [^.]*`ready` skill")
        self.assertIn("`.agents/ready.json`", self.text)

    def test_bigfoot(self):
        part = flat(self.text.split("### Hand it over: bigfoot", 1)[-1].split("\n## ", 1)[0])
        self.assertIn("bigfoot: add CSV export to the reports page", part)
        for pattern in (r"(?i)one round of questions", r"(?i)push", r"(?i)new dependency", r"(?i)secret",
                        r"(?i)never merges", r"(?i)each decision", r"(?i)permission prompts",
                        r"(?i)allow only the commands the run needs", r"(?i)don't turn the prompts off",
                        r"(?i)an instruction, not a technical lock"):
            with self.subTest(pattern=pattern):
                self.assertRegex(part, pattern)

    def test_security_scan(self):
        part = flat(self.text.split("### Scan for secrets and vulnerable dependencies", 1)[-1].split("\n## ", 1)[0])
        for phrase in ("`security-scan`", "not selected by default", "to `skills`", "The toolkit does not install scanners",
                       "must be revoked", "does not block the review", "never silences a finding without your approval"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, part)
        for name, link in scanners():
            self.assertIn(f"[{name}]({link})", part)
        self.assertRegex(part, r"Betterleaks\]\S+ [^.]*secrets[^.]*any repository")
        self.assertRegex(part, r"OSV-Scanner\]\S+ [^.]*dependencies[^.]*dependency files")

    def test_honest_and_release(self):
        honest = flat(self.text.split("## Keeping the setup honest", 1)[1].split("\n## ", 1)[0])
        self.assertIn("`check`", honest)
        self.assertRegex(honest, r"(?i)managed block")
        release = flat(self.text.split("## Taking a new release", 1)[1])
        self.assertIn("`upgrade <ref>`", release)
        self.assertRegex(release, r"(?i)commit it as one change")
        self.assertRegex(release, r"(?i)agent [^.]*asks you which")
        self.assertIn("`--add <name>`", release)

    def test_readme_links_to_it(self):
        workflow = read("README.md").split("\n## Workflow", 1)[1].split("\n## ", 1)[0]
        self.assertIn("(docs/using-the-toolkit.md)", workflow)


if __name__ == "__main__":
    unittest.main()
