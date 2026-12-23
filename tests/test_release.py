"""This repository's release content, checked in place (openspec/specs/toolkit-release, toolkit-docs).

There is no YAML parser in the standard library, so the workflow files are checked as text.
"""

import re
import tomllib
import unittest

from tests.helpers import REPO_ROOT

INSTALLERS = re.compile(r"\b(pip3?|pipx|uv|uvx|poetry|conda|npm|npx)\b\s+\w")


def read(relative):
    return (REPO_ROOT / relative).read_text(encoding="utf-8")


def run_lines(text):
    """The commands of every `run:` step, one string per step."""
    steps, block, indent = [], None, 0
    for line in text.splitlines() + ["end:"]:
        if block is not None:
            if not line.strip() or len(line) - len(line.lstrip()) > indent:
                block.append(line.strip())
                continue
            steps.append("\n".join(block).strip())
            block = None
        match = re.match(r"^(\s*)(?:- )?run:\s*(.*)$", line)
        if match:
            value = match.group(2).strip()
            if value == "|":
                block, indent = [], len(match.group(1))
            else:
                steps.append(value)
    return steps


class ToolkitWorkflow(unittest.TestCase):
    PATH = ".github/workflows/ci.yml"

    def setUp(self):
        self.text = read(self.PATH)

    def test_runs_on_push_and_pull_request(self):
        self.assertRegex(self.text, r"(?m)^on:")
        self.assertIn("push", self.text)
        self.assertIn("pull_request", self.text)

    def test_matrix_covers_three_systems_and_two_pythons(self):
        for system in ("ubuntu-latest", "windows-latest", "macos-latest"):
            self.assertIn(system, self.text)
        self.assertRegex(self.text, r'python[-\w]*:\s*\[\s*"3\.11"\s*,\s*"3\.x"\s*\]')
        self.assertRegex(self.text, r"fail-fast:\s*false")

    def test_runs_the_tests_and_strict_validate(self):
        steps = run_lines(self.text)
        self.assertIn("python -m unittest", steps)
        self.assertIn("python agent-toolkit.py validate --strict", steps)

    def test_only_checkout_and_setup_python_actions(self):
        uses = re.findall(r"uses:\s*([\w./-]+)@(\S+)", self.text)
        self.assertEqual(sorted({name for name, _ in uses}), ["actions/checkout", "actions/setup-python"])

    def test_no_package_install(self):
        for step in run_lines(self.text):
            self.assertNotRegex(step, INSTALLERS)


class ConsumerWorkflowTemplate(unittest.TestCase):
    PATH = "templates/consumer/ci/agent-toolkit.yml"

    def setUp(self):
        self.text = read(self.PATH)
        self.script = "\n".join(run_lines(self.text))

    def test_reads_source_and_ref_from_the_manifest(self):
        self.assertIn(".agents/toolkit.json", self.script)
        self.assertIn("['source']", self.script)
        self.assertIn("['ref']", self.script)

    def test_fetches_any_ref_with_git(self):
        self.assertIn("git init", self.script)
        self.assertRegex(self.script, r"git .*fetch --depth 1 ")
        self.assertIn("FETCH_HEAD", self.script)
        self.assertNotIn("--branch", self.script)  # git clone --branch cannot take a commit SHA

    def test_runs_check(self):
        self.assertRegex(self.script, r"agent-toolkit\.py\"? check\b")

    def test_no_package_install(self):
        self.assertNotRegex(self.script, INSTALLERS)
        uses = re.findall(r"uses:\s*([\w./-]+)@", self.text)
        self.assertEqual(uses, ["actions/checkout"])

    def test_runs_on_push_and_pull_request(self):
        self.assertIn("push", self.text)
        self.assertIn("pull_request", self.text)


class Version(unittest.TestCase):
    def test_version_is_a_release_version(self):
        version = tomllib.loads(read("pyproject.toml"))["project"]["version"]
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")


if __name__ == "__main__":
    unittest.main()
