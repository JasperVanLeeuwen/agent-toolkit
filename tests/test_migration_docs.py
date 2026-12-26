"""The migration guide and the migration prompt, checked in place (openspec/specs/migration-guide)."""

import re
import tomllib
import unittest

from agent_toolkit.cli import run
from tests.helpers import REPO_ROOT, CapturedIo

GUIDE = "docs/migrating.md"
PROMPT = "docs/migration-prompt.md"
GUIDE_SECTIONS = [
    "Before you start", "Set up the toolkit", "Replace hand copies of skills", "Sort the old instructions",
    "Leave OpenSpec alone", "MCP servers", "Check and commit", "Verify nothing was lost", "Roll back",
]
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
                       "superpowers", "agent-toolkit.py check",
                       "openspec update"):
            with self.subTest(needle=needle):
                self.assertIn(needle, self.text)

    def test_covers_an_import_with_content_and_ignored_files(self):
        flat = " ".join(self.text.split())
        self.assertRegex(flat, r"(?i)both content and an `@AGENTS\.md` line, .{0,90}yourself")
        self.assertIn("git status --short --ignored", flat)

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

    def test_adds_no_ci_workflow(self):
        for workflow in ("templates/consumer/ci", ".github/workflows"):
            self.assertNotIn(workflow, self.text)
    def test_readme_links_the_guide(self):
        adoption = read("README.md").split("## Adoption", 1)[1].split("\n## ", 1)[0]
        self.assertIn("docs/migrating.md", adoption)


class GuideForUpgradesAndHooks(unittest.TestCase):
    def setUp(self):
        self.text = " ".join(read(GUIDE).split())

    def test_opening_sends_upgraders_to_upgrade(self):
        opening = self.text.split("## Before you start", 1)[0]
        self.assertIn("`.agents/toolkit.json`", opening)
        self.assertIn("upgrade <ref>", opening)
        self.assertRegex(opening, r"Upgrading")

    def test_hook_caveats(self):
        section = self.text.split("## Check and commit", 1)[1].split("## Verify nothing was lost", 1)[0]
        for pattern in (r"(?i)core\.hooksPath[^.]*relative", r"(?i)no check runs",
                        r"(?i)setx[^.]*(started afterwards|start(ed)? after)", r"(?i)restart",
                        r"`\.agents/toolkit\.lock\.json`", r"(?i)someone else wrote[^.]*`\.githooks/`",
                        r"(?i)keep it LF", r"(?i)CRLF[^.]*breaks"):
            with self.subTest(pattern=pattern):
                self.assertRegex(section, pattern)

    def test_points_notes_at_the_lock_and_worktrees_at_conventions(self):
        sort = self.text.split("## Sort the old instructions", 1)[1].split("## Leave OpenSpec alone", 1)[0]
        self.assertIn("`.agents/toolkit.lock.json`", sort)
        self.assertRegex(sort, r"(?i)keeps worktrees somewhere other[^:]*under Conventions")


class StartingOpenSpec(unittest.TestCase):
    TITLE = "Starting OpenSpec in an existing project"
    LINK = "(#starting-openspec-in-an-existing-project)"

    def setUp(self):
        self.text = read(GUIDE)

    def section(self, title):
        self.assertIn(title, headings(self.text))
        return " ".join(self.text.split(f"\n## {title}", 1)[1].split("\n## ", 1)[0].split())

    def test_is_the_last_section(self):
        self.assertEqual(headings(self.text)[-1], self.TITLE)

    def test_says_what_to_do(self):
        section = self.section(self.TITLE)
        for rule, pattern in {
            "start empty": r"(?i)start with empty specs",
            "gets the fragment": r"agent-toolkit\.py install --add openspec",
            "behaviour": r"(?i)\| behaviour you can test[^|]* \| a spec",
            "user guides keep explaining": r"(?i)guides for users keep explaining",
            "rules for all work": r"(?i)\| rules for all work[^|]* \| [^|]*`AGENTS\.md`",
            "rules for plans": r"(?i)\| [^|]*only[^|]*OpenSpec[^|]* \| `context` in `openspec/config\.yaml`",
            "backfill as ADDED": r"(?i)as `ADDED` requirements, checked against the code and the tests",
            "ask about differences": r"(?i)the code, the documentation and the intent differ, ask",
            "decisions stay": r"\| [^|]*decisions[^|]* \| [^|]*`docs/adr/`",
            "guides stay": r"(?i)\| [^|]*guides[^|]* \| [^|]*stay",
            "outdated plans": r"(?i)\| outdated plans[^|]* \| [^|]*not converted",
            "which areas": r"(?i)where a wrong guess is costly",
            "one area per change": r"(?i)one area per change",
            "someone approves": r"(?i)someone who knows the area approve",
            "full conversion": r"(?i)full conversion[^.]*(rebuild|compliance)",
        }.items():
            with self.subTest(rule=rule):
                self.assertRegex(section, pattern)

    def test_is_linked_where_readers_look(self):
        self.assertIn(self.LINK, self.text.split("\n## ", 1)[0])
        self.assertIn(self.LINK, self.section("Leave OpenSpec alone"))


class MigrationPrompt(unittest.TestCase):
    def setUp(self):
        blocks = re.findall(r"(?ms)^(`{3,})[^\n]*\n(.*?)^\1[ \t]*$", read(PROMPT))
        self.assertEqual(len(blocks), 1, "the prompt file holds exactly one fenced block to paste")
        self.prompt = blocks[0][1]

    def test_pins_this_release(self):
        refs = set(re.findall(r"\bv\d+\.\d+\.\d+\b", self.prompt))
        self.assertEqual(refs, {f"v{VERSION}"}, f"{PROMPT} must pin v{VERSION} and nothing else")

    def test_names_the_steps(self):
        for needle in ("worktree", "docs/migrating.md", "CLAUDE.md", "AGENTS.md", "Superpowers", "`superpowers`",
                       ".claude/skills/", ".agents/skills/", "--adopt <name>", "--migrate-claude-md",
                       ".openspec-target", "agent-toolkit.py check", "openspec update"):
            with self.subTest(needle=needle):
                self.assertIn(needle, self.prompt)

    def test_assumes_no_starting_state(self):
        flat = " ".join(self.prompt.split())
        for rule, pattern in {
            "already on the toolkit": r"(?i)has `\.agents/toolkit\.json`[^.]*stop[^.]*`upgrade",
            "inventory": r"(?i)the guide's inventory",
            "with OpenSpec": r"(?i)uses OpenSpec[^.]*OpenSpec change",
            "without OpenSpec": r"(?i)otherwise[^.]*written plan",
            "links": r"(?i)\blinks\b[^.]*places the toolkit manages",
            "OpenSpec's skills": r"named `openspec\*`[^.]*`author: openspec`",
            "optional items": r"(?i)ask me which",
            "import plus content": r"(?i)both content and an `@AGENTS\.md` line, .{0,90}yourself",
            "links before init": r"(?i)replace the links as planned[^.]*, then[^.]*agent-toolkit\.py init",
            "OpenSpec behind a link": r"(?i)link made OpenSpec's skills visible[^.]*tell me at the end to run `openspec update`",
            "hand copies compared": r"git diff --no-index",
            "unshipped copies stay": r"(?i)does not ship[^.]*stay as they are",
            "unselected copies stay": r"(?i)do not select[^.]*stay as they are",
            "stop at the plan": r"(?i)finish the plan[^.]*\. Then stop[^.]*before changing anything else",
            "hook decided in the plan": r"(?i)pre-push hook[^.]*\. Then stop",
            "old rules accounted for": r"(?i)every rule of the old CLAUDE\.md and AGENTS\.md",
            "OpenSpec proof": r"(?i)both no-change commands",
        }.items():
            with self.subTest(rule=rule):
                self.assertRegex(flat, pattern)
        self.assertNotRegex(read(PROMPT), r"(?i)\bpilot\b|c4-architecture")

    def test_is_linked_where_readers_look(self):
        self.assertIn("(docs/migration-prompt.md)", read("README.md").split("## Adoption", 1)[1].split("\n## ", 1)[0])
        self.assertIn("(migration-prompt.md)", read(GUIDE).split("\n## ", 1)[0])

    def test_adds_no_ci_workflow(self):
        for workflow in ("templates/consumer/ci", ".github/workflows"):
            self.assertNotIn(workflow, self.prompt)
    def test_stops_for_approval(self):
        stop = [line for line in self.prompt.splitlines() if re.search(r"(?i)\bstop\b", line)]
        joined = " ".join(stop).lower()
        for action in ("merg", "push", "delet"):
            with self.subTest(action=action):
                self.assertIn(action, joined, "the stop rule covers merging, pushing and deleting")

    def test_commands_and_options_exist(self):
        for command, options in command_options(self.prompt).items():
            with self.subTest(command=command):
                code, out = help_text(command)
                self.assertEqual(code, 0, f"{command} is not a command")
                for option in options:
                    self.assertIn(option, out, f"{command} has no {option}")


if __name__ == "__main__":
    unittest.main()
