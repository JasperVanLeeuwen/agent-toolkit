import tempfile
import unittest
from pathlib import Path

from agent_toolkit.frontmatter import FrontmatterError, parse_frontmatter
from tests.helpers import REPO_ROOT


def doc(lines, body="Body.\n"):
    """A document: frontmatter `lines` between --- markers, then `body`."""
    return "---\n" + "\n".join(lines) + "\n---\n" + body


def data(*lines):
    return parse_frontmatter(doc(lines)).data


class Case(unittest.TestCase):
    def fails(self, lines, pattern, line=None):
        with self.assertRaises(FrontmatterError) as caught:
            parse_frontmatter(doc(lines))
        self.assertRegex(str(caught.exception), pattern)
        if line is not None:
            self.assertEqual(caught.exception.line, line, str(caught.exception))


class BlockLocation(Case):
    def test_no_frontmatter(self):
        result = parse_frontmatter("# Title\n\ntext\n")
        self.assertIsNone(result.data)
        self.assertEqual(result.body, "# Title\n\ntext\n")
        self.assertEqual(result.body_offset, 0)

    def test_empty_block(self):
        self.assertEqual(parse_frontmatter("---\n---\nx").data, {})

    def test_body_and_offset(self):
        text = doc(["name: a"], "# Hi\n")
        result = parse_frontmatter(text)
        self.assertEqual(result.body, "# Hi\n")
        self.assertEqual(text[result.body_offset:], "# Hi\n")

    def test_crlf_gives_same_data_and_offsets_in_original_text(self):
        lf = doc(["name: a", "description: >", "  one", "  two", "metadata:", "  author: x"])
        crlf = lf.replace("\n", "\r\n")
        a, b = parse_frontmatter(lf), parse_frontmatter(crlf)
        self.assertEqual(b.data, a.data)
        self.assertEqual(b.body, "Body.\r\n")
        self.assertEqual(crlf[b.body_offset:], "Body.\r\n")

    def test_bom(self):
        text = "\ufeff" + doc(["name: a"])
        result = parse_frontmatter(text)
        self.assertEqual(result.data, {"name": "a"})
        self.assertEqual(text[result.body_offset:], "Body.\n")

    def test_no_final_newline_after_closing_line(self):
        result = parse_frontmatter("---\nname: a\n---")
        self.assertEqual(result.data, {"name": "a"})
        self.assertEqual(result.body, "")

    def test_unterminated(self):
        with self.assertRaisesRegex(FrontmatterError, "not closed"):
            parse_frontmatter("---\nname: a\n")

    def test_closing_line_must_be_exact(self):
        with self.assertRaisesRegex(FrontmatterError, "not closed"):
            parse_frontmatter("---\nname: a\n--- \n")


class Scalars(Case):
    def test_plain_scalars_are_strings_and_numbers_stay_strings(self):
        self.assertEqual(
            data("name: c4-architecture", "version: 1.0", "count: 007"),
            {"name": "c4-architecture", "version": "1.0", "count": "007"},
        )

    def test_typed_plain_scalars(self):
        self.assertEqual(
            data("a: true", "b: false", "c: null", "d: ~", "e:", "f: True", "g: FALSE"),
            {"a": True, "b": False, "c": None, "d": None, "e": None, "f": True, "g": False},
        )

    def test_quoted_keywords_stay_strings(self):
        self.assertEqual(data('a: "true"', "b: 'null'"), {"a": "true", "b": "null"})

    def test_colons_and_quotes_inside_plain_scalars(self):
        self.assertEqual(
            data("allowed-tools: Bash(openspec:*)", "url: https://x.y/z", 'd: say "hi" now'),
            {"allowed-tools": "Bash(openspec:*)", "url": "https://x.y/z", "d": 'say "hi" now'},
        )

    def test_colon_space_in_plain_scalar_asks_to_quote(self):
        self.fails(["description: Use when: X"], "quote", line=2)

    def test_trailing_colon_in_plain_scalar(self):
        self.fails(["description: Use when:"], "quote", line=2)

    def test_trailing_comments(self):
        self.assertEqual(
            data("a: foo # note", "b: foo#bar", 'c: "x" # note'),
            {"a": "foo", "b": "foo#bar", "c": "x"},
        )

    def test_single_quoted(self):
        self.assertEqual(data("a: 'it''s # not a comment'"), {"a": "it's # not a comment"})

    def test_double_quoted_escapes(self):
        self.assertEqual(data(r'a: "q\" b\\ n\n t\t e\u00e9"'), {"a": 'q" b\\ n\n t\t e\u00e9'})

    def test_unknown_escape(self):
        self.fails([r'a: "bad \q"'], "escape", line=2)

    def test_bad_unicode_escape(self):
        self.fails([r'a: "\u12"'], "escape", line=2)

    def test_text_after_closing_quote(self):
        self.fails(['a: "x" y'], "after the closing quote", line=2)

    def test_unclosed_quote(self):
        self.fails(['a: "x'], "closing quote", line=2)

    def test_multi_line_plain_scalar(self):
        self.assertEqual(
            data("description: Use when", "  the user asks", "  for x", "name: n"),
            {"description": "Use when the user asks for x", "name": "n"},
        )

    def test_blank_line_inside_multi_line_plain_scalar(self):
        self.assertEqual(data("d: one", "", "  two"), {"d": "one\ntwo"})

    def test_comment_ends_a_multi_line_plain_scalar(self):
        self.assertEqual(data("a: 1", "", "  # indented comment", "b: 2"), {"a": "1", "b": "2"})

    def test_continuation_with_colon_space(self):
        self.fails(["d: one", "  two: three"], "quote", line=3)


class BlockScalars(Case):
    def test_literal_clip(self):
        self.assertEqual(
            data("a: |", "  line 1", "    indented", "  line 3", "", "b: x"),
            {"a": "line 1\n  indented\nline 3\n", "b": "x"},
        )

    def test_strip_and_keep(self):
        self.assertEqual(
            data("a: |-", "  x", "", "b: |+", "  y", "", "c: z"),
            {"a": "x", "b": "y\n\n", "c": "z"},
        )

    def test_folded(self):
        self.assertEqual(
            data("d: >", "  one", "  two", "", "  three", "e: >-", "  a", "  b"),
            {"d": "one two\nthree\n", "e": "a b"},
        )

    def test_folded_keeps_more_indented_lines(self):
        self.assertEqual(
            data("d: >", "  intro", "    code line", "  outro"),
            {"d": "intro\n  code line\noutro\n"},
        )

    def test_comment_on_indicator_line(self):
        self.assertEqual(data("d: > # folded", "  x"), {"d": "x\n"})

    def test_hash_inside_block_is_text(self):
        self.assertEqual(data("d: |", "  # not a comment"), {"d": "# not a comment\n"})

    def test_explicit_indentation_indicator(self):
        self.fails(["d: |2", "  x"], "indentation indicator", line=2)

    def test_empty_block_scalar(self):
        self.assertEqual(data("d: |", "e: x"), {"d": "", "e": "x"})

    def test_nested_block_scalar(self):
        self.assertEqual(data("m:", "  d: >-", "    a", "    b", "  k: v"), {"m": {"d": "a b", "k": "v"}})


class Collections(Case):
    def test_nested_maps(self):
        self.assertEqual(
            data("metadata:", "  author: openspec", '  version: "1.0"', "  deep:", "    k: v", "name: n"),
            {"metadata": {"author": "openspec", "version": "1.0", "deep": {"k": "v"}}, "name": "n"},
        )

    def test_block_list_indented(self):
        self.assertEqual(data("tags:", "  - a", '  - "b c"', "x: y"), {"tags": ["a", "b c"], "x": "y"})

    def test_block_list_at_key_indentation(self):
        self.assertEqual(data("tags:", "- a", "- b", "x: y"), {"tags": ["a", "b"], "x": "y"})

    def test_flow_list(self):
        self.assertEqual(data("a: [x, \"y, z\", 'w']", "b: []", "c: [ t , true ] # c"),
                         {"a": ["x", "y, z", "w"], "b": [], "c": ["t", True]})

    def test_comments_and_blank_lines_between_entries(self):
        self.assertEqual(data("# top", "a: 1", "", "m:", "  # c", "  k: v"), {"a": "1", "m": {"k": "v"}})

    def test_nested_flow_list(self):
        self.fails(["a: [x, [y]]"], "nested", line=2)

    def test_unclosed_flow_list(self):
        self.fails(["a: [x, y"], "same line", line=2)

    def test_empty_flow_item(self):
        self.fails(["a: [x, , y]"], "empty", line=2)

    def test_flow_map(self):
        self.fails(["a: {b: c}"], "flow map", line=2)

    def test_list_of_maps(self):
        self.fails(["a:", "  - b: c"], "list of maps", line=3)

    def test_inconsistent_indentation(self):
        self.fails(["m:", "    a: 1", "  b: 2"], "indentation", line=4)

    def test_list_item_where_a_key_belongs(self):
        self.fails(["a: 1", "- b"], "list item", line=3)


class Rejections(Case):
    def test_anchor_alias_tag(self):
        self.fails(["a: &anchor text"], "anchor", line=2)
        self.fails(["a: *alias"], "alias", line=2)
        self.fails(["a: !!str text"], "tag", line=2)

    def test_tab_indentation(self):
        self.fails(["m:", "\tk: v"], "(?i)tab", line=3)

    def test_duplicate_key(self):
        self.fails(["a: 1", "b: 2", "a: 3"], 'duplicate key "a"', line=4)

    def test_duplicate_key_in_nested_map(self):
        self.fails(["m:", "  k: 1", "  k: 2"], 'duplicate key "k"', line=4)

    def test_directive_and_document_end(self):
        self.fails(["%YAML 1.2"], "directive", line=2)
        self.fails(["a: 1", "..."], "document", line=3)

    def test_quoted_key(self):
        self.fails(['"a b": c'], "quoted keys", line=2)

    def test_malformed_line(self):
        self.fails(["just some text"], 'expected "key: value"', line=2)

    def test_reserved_indicators(self):
        self.fails(["a: @x"], "reserved", line=2)
        self.fails(["a: `x`"], "reserved", line=2)

    def test_list_value_on_key_line(self):
        self.fails(["a: - x"], "next line", line=2)

    def test_error_names_file_and_line(self):
        with self.assertRaises(FrontmatterError) as caught:
            parse_frontmatter(doc(["a: &x y"]), file="skills/x/SKILL.md")
        self.assertTrue(str(caught.exception).startswith("skills/x/SKILL.md:2: "), str(caught.exception))
        self.assertEqual(caught.exception.file, "skills/x/SKILL.md")


def openspec_skill_files(root):
    """The SKILL.md of each OpenSpec skill under .agents/skills/ and .claude/skills/."""
    return [
        path
        for folder in (".agents/skills", ".claude/skills")
        for path in sorted((root / folder).glob("*/SKILL.md"))
        if path.parent.name.startswith("openspec")
    ]


class RealFiles(unittest.TestCase):
    def test_only_openspec_folders_are_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("openspec-x", "c4-architecture"):
                (root / ".claude/skills" / name).mkdir(parents=True)
                (root / ".claude/skills" / name / "SKILL.md").write_text("---\nname: x\n---\n", encoding="utf-8")
            self.assertEqual(openspec_skill_files(root), [root / ".claude/skills/openspec-x/SKILL.md"])

    def test_openspec_skills_in_this_repo_parse(self):
        files = openspec_skill_files(REPO_ROOT)
        if not files:
            self.skipTest("no OpenSpec skills in this checkout")
        for path in files:
            with self.subTest(path=str(path.relative_to(REPO_ROOT))):
                fm = parse_frontmatter(path.read_text(encoding="utf-8"), file=str(path)).data
                self.assertEqual(fm["name"], path.parent.name)
                self.assertIsInstance(fm["description"], str)
                self.assertEqual(fm["metadata"]["author"], "openspec")


if __name__ == "__main__":
    unittest.main()
