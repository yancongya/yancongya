import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from scripts.releases import update


class ProfileTests(unittest.TestCase):
    def test_versions(self):
        url = "(https://github.com/yancongya/skilldo/releases/latest)"
        text = "[v1.0]" + url + " [other](https://example.org)"
        self.assertEqual(
            update(text, lambda _: {"tag_name": "v1.2.3"}),
            text.replace("v1.0", "v1.2.3"),
        )
        for bad in ({"tag_name": "v2", "prerelease": True}, {"tag_name": "v2](x)"}):
            with self.assertRaises(ValueError):
                update(text, lambda _: bad)

    def test_vector(self):
        root = ET.parse(Path("assets/support/beg-bowl.svg"))
        self.assertFalse(root.findall(".//{*}image"))
        self.assertEqual(len(root.findall(".//*[@class='pose']")), 20)
        ids = {e.get("id") for e in root.iter()}
        for use in root.findall(".//{*}use"):
            self.assertIn(use.get("{http://www.w3.org/1999/xlink}href")[1:], ids)
