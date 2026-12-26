"""This repository's release content, checked in place (openspec/specs/toolkit-release, toolkit-docs)."""

import json
import os
import re
import subprocess
import tomllib
import unittest

from tests.helpers import REPO_ROOT
from tests.test_security_scan import scanners


def read(relative):
    return (REPO_ROOT / relative).read_text(encoding="utf-8")


PYPROJECT = tomllib.loads(read("pyproject.toml"))
README_SECTIONS = ["Principle", "Layout", "Adoption", "Upgrading", "Workflow", "Adding a skill",
                   "Vendoring a skill", "Adding an adapter"]
ADRS = {
    "0001": ("neutral core", ["Claude plugins only", "per-repo copies", "git submodules"]),
    "0002": ("standard library", ["shell scripts", "Node.js", "PyPI packages"]),
    "0003": ("OpenSpec", []),
    "0004": ("Skill scripts", ["only git", "new toolkit commands", "git hooks only"]),
    "0005": ("approved sources", ["an approval file", "only the started copy's source",
                                  "never running the pinned release's code", "asking on the terminal"]),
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

    def test_adoption_covers_the_ready_commands(self):
        adoption = " ".join(read("README.md").split("## Adoption", 1)[1].split("\n## ", 1)[0].split())
        self.assertIn("`.agents/ready.json`", adoption)
        self.assertIn('"commands": [', adoption)
        self.assertRegex(adoption, r"(?i)run with your permissions")

    def test_adoption_covers_the_security_scan(self):
        adoption = " ".join(read("README.md").split("## Adoption", 1)[1].split("\n## ", 1)[0].split())
        for phrase in ("The `security-scan` skill is not selected", "add `security-scan` to `skills`", "run `install`",
                       "install the scanners yourself", "(skills/security-scan/SKILL.md)"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, adoption)
        for name, link in scanners():
            self.assertIn(f"[{name}]({link})", adoption)
        self.assertRegex(adoption, r"Betterleaks\]\S+ [^.]*secrets[^.]*any repository")
        self.assertRegex(adoption, r"OSV-Scanner\]\S+ [^.]*dependencies[^.]*dependency files")

    def test_workflow_names_ready_at_the_evidence_step(self):
        row = next(line for line in self.sections["Workflow"].splitlines() if line.startswith("| Show the evidence |"))
        self.assertIn("`ready`", row)

    def test_upgrading_names_upgrade(self):
        self.assertIn("upgrade", self.sections["Upgrading"])

    def test_workflow_gives_the_release_cycle(self):
        workflow = self.sections.get("Workflow", "")
        for command in ("upgrade", "check"):
            self.assertIn(f"`{command}", workflow)

    def test_workflow_says_what_the_owner_does(self):
        part = self.sections.get("Workflow", "").split("**What you do.**", 1)
        self.assertEqual(len(part), 2, "the Workflow section has a **What you do.** part")
        text = " ".join(part[1].split("**When something needs to change.**", 1)[0].split())
        for pattern in (r"(?i)once per repository", r"(?i)once per clone", r"(?i)approve the plan",
                        r"(?i)new dependency, a push, a delete or a publish", r"(?i)owner review",
                        r"(?i)also the request to merge", r"merge when the review passes",
                        r"(?i)`check` fails on a push", r"`upgrade <ref>`", r"(?i)ask for an outcome",
                        r"(?i)answer its questions", r"(?i)before any code", r"(?i)otherwise run `check` before merging",
                        r"(?i)read the changelog's migration notes", r"(?i)commit it as one change",
                        r"settings-recommended\.json"):
            with self.subTest(pattern=pattern):
                self.assertRegex(text, pattern)

    def test_workflow_says_how_to_hand_over_with_bigfoot(self):
        part = " ".join(self.sections.get("Workflow", "").split("**What you do.**", 1)[-1].split())
        for pattern in (r'"bigfoot: ', r"(?i)one round of questions", r"(?i)stops before the merge",
                        r"(?i)push, a delete or a new dependency",
                        r"(?i)an instruction, not a technical lock", r"\(skills/bigfoot/SKILL\.md\)"):
            with self.subTest(pattern=pattern):
                self.assertRegex(part, pattern)

    def test_workflow_has_the_owner_review_between_review_and_merge(self):
        rows = [line.split("|")[1].strip() for line in self.sections.get("Workflow", "").splitlines()
                if line.startswith("| ") and not line.startswith("| ---")]
        self.assertIn("Owner review", rows)
        self.assertEqual(rows.index("Owner review"), rows.index("Review") + 1)
        self.assertEqual(rows.index("Merge"), rows.index("Owner review") + 1)
        row = next(line for line in self.sections["Workflow"].splitlines() if line.startswith("| Owner review |"))
        self.assertIn("`workflow`", row)

    def test_workflow_gives_the_working_steps(self):
        workflow = self.sections.get("Workflow", "")
        self.assertIn("worktree", workflow)
        for role in ("reviewer", "plan-reviewer", "security-reviewer"):
            self.assertIn(f"`{role}`", workflow)

    def test_workflow_says_where_fixes_go(self):
        workflow = self.sections.get("Workflow", "")
        self.assertIn("in the toolkit", workflow)
        self.assertIn("managed block", workflow)

    def test_upgrading_lists_what_is_left_to_do(self):
        text = " ".join(self.sections["Upgrading"].split())
        for pattern in (r"(?i)asks yes or no about each item [^.]*does not select", r"(?i)without a terminal[^.]*lists? them", r"`install --add <name>`",
                        r"templates/consumer/hooks/pre-push",
                        r"(?i)snippet", r"`\.agents/toolkit\.lock\.json`"):
            with self.subTest(pattern=pattern):
                self.assertRegex(text, pattern)

    def test_adoption_covers_optional_items(self):
        text = " ".join(self.sections["Adoption"].split())
        for pattern in (r"(?i)asks yes or no about each item", r"`install --add <name>`"):
            with self.subTest(pattern=pattern):
                self.assertRegex(text, pattern)

    def test_adding_a_skill_covers_what_it_needs(self):
        adding = " ".join(self.sections["Adding a skill"].split())
        for phrase in ("`compatibility`", "500 characters", "`install` and `upgrade` show"):
            self.assertIn(phrase, adding)


class McpServers(unittest.TestCase):
    def test_docs_say_whether_any_ship(self):
        none_ship = not json.loads(read("mcp/servers.json"))["servers"]
        places = {
            "README.md": sections(read("README.md"))["Adoption"],
            "docs/migrating.md": sections(read("docs/migrating.md"))["MCP servers"],
            "mcp/README.md": read("mcp/README.md"),
        }
        for name, text in places.items():
            with self.subTest(name):
                self.assertEqual("ships no MCP servers yet" in " ".join(text.split()), none_ship)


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

    def test_0002_links_to_the_record_that_amends_it(self):
        status = sections(read("docs/adr/0002-python-standard-library-only.md"))["Status"]
        self.assertIn("(0004-skill-scripts-run-listed-commands.md)", status)


class ApprovedSources(unittest.TestCase):
    def test_readme_says_how_to_approve_a_source(self):
        adoption = " ".join(sections(read("README.md"))["Adoption"].split())
        self.assertIn("git config --global --add agent-toolkit.approvedSource", adoption)
        self.assertIn("official source needs no approval", adoption)
        self.assertIn("a branch you do not trust", adoption)


class RepositoryName(unittest.TestCase):
    """The repository moved to JasperVanLeeuwen/agent-toolkit; only history and change records keep the old name."""

    OLD = "JasperVanLeeuwen/" + "coding"  # split, so this file does not match itself

    def test_no_current_file_names_the_old_repository(self):
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        listed = subprocess.run(["git", "ls-files", "-z"], cwd=REPO_ROOT, env=env, capture_output=True, check=True)
        for relative in listed.stdout.decode("utf-8").split("\0"):
            if not relative or relative == "CHANGELOG.md" or relative.startswith("openspec/changes/"):
                continue
            path = REPO_ROOT / relative
            if not path.is_file():
                continue
            with self.subTest(path=relative):
                self.assertNotIn(self.OLD, path.read_text(encoding="utf-8", errors="replace"))

    def test_template_source(self):
        source = json.loads(read("templates/consumer/toolkit.json"))["source"]
        self.assertEqual(source, "https://github.com/JasperVanLeeuwen/agent-toolkit.git")


if __name__ == "__main__":
    unittest.main()
