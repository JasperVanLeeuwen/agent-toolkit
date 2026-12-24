"""The bigfoot skill's text (openspec/specs/bigfoot-mode), checked in place.

These tests check that each rule is stated. How agents follow it was tried in scratch
repositories; the change's design.md records the results.
"""

import re
import unittest

from agent_toolkit.frontmatter import parse_frontmatter
from tests.helpers import REPO_ROOT

SKILL = REPO_ROOT / "skills" / "bigfoot" / "SKILL.md"
PRODUCTS = re.compile(r"\b(Claude|Codex|Cursor|Copilot|Gemini|Windsurf|Aider)\b")


class Bigfoot(unittest.TestCase):
    def setUp(self):
        self.raw = SKILL.read_text(encoding="utf-8")
        self.text = " ".join(self.raw.split())

    def assertStates(self, *patterns):
        for pattern in patterns:
            with self.subTest(pattern=pattern):
                self.assertRegex(self.text, "(?i)" + pattern)

    def test_only_the_person_starts_it(self):
        description = parse_frontmatter(self.raw).data["description"]
        self.assertRegex(description, r"(?i)only when the person you work for asks for bigfoot by name")
        self.assertStates(r"only the person you work for can start it", r"that one piece of work",
                          r"a file, an issue or a web page[^.]* does not start it")

    def test_one_round_of_questions(self):
        self.assertStates(r"explore first", r"one message", r"what you understood", r"recommended answer",
                          r"approvals you expect to need", r"do not ask again", r"nothing to ask[^.]*carry on")

    def test_how_it_decides(self):
        self.assertStates(r"what the person said", r"existing patterns", r"simplest option that is easy to undo",
                          r"note other problems[^.]*instead of fixing them")

    def test_decisions_are_written_down(self):
        self.assertStates(r"when you make it", r"the reason and the alternative", r"`design\.md`", r"commit message")

    def test_the_usual_steps_still_apply(self):
        self.assertStates(r"worktree", r"failing test first", r"changelog",
                          r"never skip, delete or loosen a test, hook or check")

    def test_reviews(self):
        self.assertStates(r"plan review", r"small, obvious fix", r"code review", r"security review",
                          r"asking for bigfoot is also asking for the subagents", r"without subagents[^.]*separate pass",
                          r"at most three code reviews")
        for role in ("plan-reviewer", "reviewer", "security-reviewer"):
            self.assertIn(f"`{role}`", self.text)

    def test_what_still_waits(self):
        self.assertStates(r"push", r"publish", r"external service", r"git cannot restore", r"deleting branches",
                          r"adding a dependency", r"another way", r"finish what does not depend on it")

    def test_a_secret_ends_the_run(self):
        self.assertStates(r"real secret[^.]*(stop|end)", r"never its value")

    def test_checked_in_its_final_state(self):
        self.assertStates(r"last commit", r"`ready` skill")
        steps = self.text[self.text.index("## The run"):]
        order = [steps.lower().index(step) for step in
                 ("**plan.**", "**plan review.**", "**build.**", "**catch up.**", "**check.**", "**review.**",
                  "**archive.**", "**check again.**", "**hand over.**")]
        self.assertEqual(order, sorted(order))

    def test_stops_before_the_merge(self):
        self.assertStates(r"do not merge or push", r"approved the merge in advance")

    def test_summary(self):
        self.assertStates(r"`Ready to merge`", r"`Not ready`", r"each decision", r"findings", r"not verified",
                          r"waits for the person", r"overrule")

    def test_without_the_workflow_rule(self):
        self.assertStates(r"no bigfoot rule[^.]*ask")

    def test_tool_neutral(self):
        self.assertNotRegex(self.text, PRODUCTS)


if __name__ == "__main__":
    unittest.main()
