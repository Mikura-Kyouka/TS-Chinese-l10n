import re
import unittest

from tools.paths import ROOT


class PlaytestTests(unittest.TestCase):
    def test_launcher_pages_and_readme_links(self):
        for suffix in (".md", ".zh-CN.md"):
            guide = "PLAYTEST" + suffix
            text = (ROOT / guide).read_text("utf8")
            self.assertEqual(re.findall(r"^## (\d\d) ", text, re.M),
                             [f"{i:02}" for i in range(1, 8)])
            self.assertEqual(text.count("\n## "), 7)
            self.assertIn("Playtest.exe", text)
            self.assertIn("Print Screen", text)
            readme = (ROOT / ("README" + suffix)).read_text("utf8")
            self.assertIn(f"]({guide})", readme)
            self.assertIn("](DEVELOPMENT.md#guided-playtest)", readme)
        self.assertIn("\n## Guided playtest\n", (ROOT / "DEVELOPMENT.md").read_text("utf8"))
