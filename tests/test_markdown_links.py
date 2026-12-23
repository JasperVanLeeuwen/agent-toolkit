import unittest

from agent_toolkit.markdown_links import find_links, is_relative_target, link_path


def targets(text):
    return [(link.target, link.line) for link in find_links(text)]


class FindLinks(unittest.TestCase):
    def test_inline_image_and_reference_links(self):
        text = "See [guide](references/guide.md).\n![diagram](assets/c4.png)\n\n[ref]: references/ref.md\n"
        self.assertEqual(
            targets(text),
            [("references/guide.md", 1), ("assets/c4.png", 2), ("references/ref.md", 4)],
        )

    def test_titles_and_angle_brackets(self):
        text = '[a](a.md "Title") [b](<b c.md>) [c](c.md \'t\')\n'
        self.assertEqual(targets(text), [("a.md", 1), ("b c.md", 1), ("c.md", 1)])

    def test_code_spans_and_fences_are_ignored(self):
        text = "\n".join([
            "Use `[x](not-a-link.md)` here.",
            "```markdown",
            "[y](also-not.md)",
            "```",
            "~~~",
            "[z](nope.md)",
            "~~~",
            "[real](real.md)",
        ])
        self.assertEqual(targets(text), [("real.md", 8)])

    def test_unclosed_fence_hides_the_rest(self):
        self.assertEqual(targets("```\n[x](x.md)\n"), [])

    def test_crlf(self):
        self.assertEqual(targets("a\r\n[x](x.md)\r\n"), [("x.md", 2)])

    def test_several_links_on_a_line(self):
        self.assertEqual(targets("[a](a.md) and [b](b.md)"), [("a.md", 1), ("b.md", 1)])


class Targets(unittest.TestCase):
    def test_relative_or_not(self):
        for target in ("https://x.y", "mailto:a@b.c", "#section", "//cdn.x/y", ""):
            with self.subTest(target=target):
                self.assertFalse(is_relative_target(target))
        for target in ("a.md", "./a.md", "../a.md", "references/a.md#part", "/abs.md"):
            with self.subTest(target=target):
                self.assertTrue(is_relative_target(target))

    def test_link_path_strips_fragment_and_query_and_decodes(self):
        self.assertEqual(link_path("references/my%20file.md#part?x=1"), "references/my file.md")
        self.assertEqual(link_path("a.md?raw=1"), "a.md")


if __name__ == "__main__":
    unittest.main()
