"""This repository's C4 model in docs/architecture/, checked against the code (openspec/specs/toolkit-docs).

Mermaid cannot be parsed with the standard library, so the diagrams are checked as text: which
diagrams exist, that each has a title, which modules the component diagrams show, and links.
"""

import re
import unittest

from agent_toolkit.markdown_links import find_links, is_relative_target, link_path
from tests.helpers import REPO_ROOT

ARCHITECTURE = REPO_ROOT / "docs" / "architecture"
MERMAID = re.compile(r"^```mermaid[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)

PACKAGE = REPO_ROOT / "agent_toolkit"
NOT_COMPONENTS = {"__init__.py", "__main__.py"}
# Any alias (up to the first comma), so an unusual one cannot hide a stale label.
COMPONENT = re.compile(r'^\s*Component(?:Db|Queue)?(?:_Ext)?\(\s*[^,()]+?\s*,\s*"([^"]+)"', re.MULTILINE)

# file -> the diagram type its Mermaid block must start with
REQUIRED = {
    "c4-context.md": "C4Context",
    "c4-containers.md": "C4Container",
    "c4-dynamic-install.md": "C4Dynamic",
}


def read(path):
    return path.read_text(encoding="utf-8")


def mermaid_blocks(path):
    return MERMAID.findall(read(path))


def diagram_type(block):
    """The first non-blank line of a Mermaid block, such as `C4Context`."""
    return next((line.strip() for line in block.splitlines() if line.strip()), "")


def markdown_files():
    return sorted(ARCHITECTURE.glob("*.md"))


class Diagrams(unittest.TestCase):
    def test_required_diagrams(self):
        for name, kind in REQUIRED.items():
            with self.subTest(diagram=name):
                path = ARCHITECTURE / name
                self.assertTrue(path.is_file(), f"docs/architecture/{name} is missing")
                types = [diagram_type(block) for block in mermaid_blocks(path)]
                self.assertIn(kind, types, f"docs/architecture/{name} needs a mermaid block starting {kind}")

    def test_every_diagram_has_a_title(self):
        self.assertTrue(ARCHITECTURE.is_dir(), "docs/architecture/ is missing")
        for path in markdown_files():
            for block in mermaid_blocks(path):
                with self.subTest(file=path.name, diagram=diagram_type(block)):
                    self.assertRegex(block, r"(?m)^\s*title\s+\S", f"{path.name}: a diagram has no title line")


class Components(unittest.TestCase):
    """The component diagrams show every module of agent_toolkit/, labelled by file name, and no
    diagram names a module that is gone."""

    def shown(self, pattern):
        """{module file name: [diagram files matching `pattern` that show it]}"""
        found = {}
        for path in sorted(ARCHITECTURE.glob(pattern)):
            for block in mermaid_blocks(path):
                for label in COMPONENT.findall(block):
                    if label.endswith(".py"):
                        found.setdefault(label, []).append(path.name)
        return found

    def test_every_module_is_a_component(self):
        modules = {path.name for path in PACKAGE.glob("*.py")} - NOT_COMPONENTS
        missing = sorted(modules - set(self.shown("c4-components-*.md")))
        self.assertEqual(missing, [], "modules of agent_toolkit/ that no c4-components-*.md diagram shows")

    def test_every_component_is_a_module(self):
        stale = sorted(
            f"{diagram}: {label}"
            for label, diagrams in self.shown("c4-*.md").items()
            if label in NOT_COMPONENTS or not (PACKAGE / label).is_file()
            for diagram in diagrams
        )
        self.assertEqual(stale, [], "components that name no module in agent_toolkit/")

    def test_component_diagrams_are_c4component(self):
        paths = sorted(ARCHITECTURE.glob("c4-components-*.md"))
        self.assertTrue(paths, "docs/architecture/ has no c4-components-*.md diagrams")
        for path in paths:
            with self.subTest(diagram=path.name):
                types = [diagram_type(block) for block in mermaid_blocks(path)]
                self.assertIn("C4Component", types, f"{path.name} needs a mermaid block starting C4Component")


class Index(unittest.TestCase):
    def test_links_every_diagram(self):
        index = ARCHITECTURE / "README.md"
        self.assertTrue(index.is_file(), "docs/architecture/README.md is missing")
        targets = {link_path(link.target) for link in find_links(read(index))}
        diagrams = [path.name for path in ARCHITECTURE.glob("c4-*.md")]
        self.assertTrue(diagrams, "docs/architecture/ has no c4-*.md diagrams")
        for name in sorted(diagrams):
            with self.subTest(diagram=name):
                self.assertIn(name, targets, f"docs/architecture/README.md does not link to {name}")

    def test_relative_links_resolve(self):
        self.assertTrue(ARCHITECTURE.is_dir(), "docs/architecture/ is missing")
        broken = []
        for path in markdown_files():
            for link in find_links(read(path)):
                relative = link_path(link.target)
                if is_relative_target(link.target) and relative and not (path.parent / relative).exists():
                    broken.append(f"{path.name}:{link.line}: {link.target}")
        self.assertEqual(broken, [], "links under docs/architecture/ that point at nothing")


class ContributorRules(unittest.TestCase):
    """AGENTS.md tells contributors to keep the model current, and lists it in its layout."""

    def setUp(self):
        text = read(REPO_ROOT / "AGENTS.md")
        parts = re.split(r"(?m)^## (.+)$", text)
        self.sections = {parts[i].strip(): parts[i + 1] for i in range(1, len(parts), 2)}

    def test_how_to_work_names_the_model(self):
        self.assertIn("`docs/architecture/`", self.sections.get("How to work", ""))

    def test_layout_lists_the_model(self):
        self.assertRegex(self.sections.get("Layout", ""), r"(?m)^docs/\s.*\barchitecture/")


if __name__ == "__main__":
    unittest.main()
