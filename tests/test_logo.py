"""The logo files in docs/assets/ and their place in the README (openspec/specs/toolkit-docs)."""

import re
import unittest
from xml.etree import ElementTree

from tests.helpers import REPO_ROOT

ASSETS = REPO_ROOT / "docs" / "assets"
FILES = ("logo-light.svg", "logo-dark.svg", "icon.svg")
SVG = "{http://www.w3.org/2000/svg}"
COLOUR = re.compile(r"#[0-9a-f]{6}\b")
BLACK, WHITE = "#211c1f", "#ffffff"


def read(path):
    return path.read_text(encoding="utf-8")


class LogoFiles(unittest.TestCase):
    def test_self_contained_svg(self):
        allowed = {SVG + tag for tag in ("svg", "title", "style", "mask", "rect", "path", "g")}
        for name in FILES:
            with self.subTest(file=name):
                text = read(ASSETS / name)
                root = ElementTree.fromstring(text)
                self.assertEqual(root.tag, SVG + "svg")
                self.assertEqual(root.findtext(SVG + "title"), "agent-toolkit")
                self.assertLessEqual({element.tag for element in root.iter()}, allowed,
                                     "letters must be paths, and nothing may load or run")
                attributes = {key for element in root.iter() for key in element.attrib}
                self.assertEqual([key for key in attributes if key.startswith("on")], [])
                self.assertNotIn("href", text)
                self.assertNotIn("@import", text)
                self.assertEqual(set(re.findall(r"url\(([^)]*)\)", text)), {"#face"})

    def test_logos_differ_only_in_colour(self):
        light, dark = (read(ASSETS / name) for name in FILES[:2])
        self.assertEqual(set(COLOUR.findall(light)), {BLACK})
        self.assertEqual(set(COLOUR.findall(dark)), {WHITE})
        self.assertEqual(COLOUR.sub("#", light), COLOUR.sub("#", dark))

    def test_icon_follows_the_theme(self):
        style = ElementTree.fromstring(read(ASSETS / "icon.svg")).findtext(SVG + "style")
        self.assertEqual(style, f"svg{{color:{BLACK}}}@media(prefers-color-scheme:dark){{svg{{color:{WHITE}}}}}")

    def test_icon_is_square(self):
        box = ElementTree.fromstring(read(ASSETS / "icon.svg")).get("viewBox").split()
        self.assertEqual(box[2], box[3])


class ReadmeLogo(unittest.TestCase):
    def test_logo_above_the_title(self):
        above, title, _ = read(REPO_ROOT / "README.md").partition("# agent-toolkit\n")
        self.assertTrue(title, "the README keeps its title")
        picture = ElementTree.fromstring(above.strip())
        self.assertEqual(picture.tag, "picture")
        source, image = picture
        self.assertEqual(source.get("media"), "(prefers-color-scheme: dark)")
        self.assertEqual(source.get("srcset"), "docs/assets/logo-dark.svg")
        self.assertEqual(image.get("src"), "docs/assets/logo-light.svg")
        self.assertTrue(image.get("alt"))


if __name__ == "__main__":
    unittest.main()
