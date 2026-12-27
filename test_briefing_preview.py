import json
import unittest

from briefing_preview import BODY, BOTTOM, ROOT, TOP, layout, wrap


class LayoutTests(unittest.TestCase):
    def test_keep_words_together(self):
        for word in ("特拉托斯", "猛犸二型", "CABAL", "4 名", "“说服”"):
            self.assertEqual(list(wrap("立即寻找" + word + "。", 6)),
                             ["立即寻找", word + "。"])
        with self.assertRaises(ValueError):
            list(wrap("CABAL", 4))

    def test_all_briefings_fit(self):
        data = json.loads((ROOT/"briefings.zh-CN.json").read_text(encoding="utf8"))
        for ref, paragraphs in data.items():
            with self.subTest(ref=ref):
                size, rows = layout(paragraphs)
                self.assertGreaterEqual(rows[0][0], TOP)
                self.assertLessEqual(rows[-1][0]+size+5, BOTTOM)
                content = ""
                for _, _, line in rows:
                    self.assertLessEqual(len(line)*size, BODY)
                    self.assertNotIn(line[0], "，、：！。”…·")
                    self.assertNotEqual(line[-1], "“")
                    content += line
                self.assertEqual(content.replace(" ", ""),
                                 "".join(paragraphs).replace(" ", ""))

    def test_never_truncate(self):
        with self.assertRaises(ValueError):
            layout(["测试。" * 300])
