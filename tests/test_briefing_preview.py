import json
import unittest

from tools.briefing_preview import BODY, BOTTOM, PITCH, TOP, layout, wrap
from tools.paths import TRANSLATIONS
from tools.pixel_font import glyph, pixel_mask


class LayoutTests(unittest.TestCase):
    def test_native_pixels(self):
        rows = pixel_mask("中A")
        self.assertEqual(len(rows), 12)
        self.assertEqual(len(rows[0]), 18)
        self.assertEqual(set(b"".join(rows)), {0, 255})
        with self.assertRaises(ValueError):
            glyph(chr(0x10ffff))

    def test_keep_words_together(self):
        self.assertEqual(list(wrap("一二三四五六七八九十。", 9)),
                         ["一二三四五六", "七八九十。"])
        self.assertEqual(list(wrap("立即寻找赛博格突击队员。", 8)),
                         ["立即寻找", "赛博格突击队员。"])
        for word in ("特拉托斯", "猛犸 Mk.II", "赛博格", "CABAL", "4 名", "“说服”"):
            self.assertEqual(list(wrap("立即寻找" + word + "。", 6)),
                             ["立即寻找", word + "。"])
        with self.assertRaises(ValueError):
            list(wrap("CABAL", 2))

    def test_all_briefings_fit(self):
        data = json.loads((TRANSLATIONS / "briefings.zh-CN.json").read_text(encoding="utf8"))
        for ref, paragraphs in data.items():
            with self.subTest(ref=ref):
                rows = layout(paragraphs)
                self.assertGreaterEqual(rows[0][0], TOP)
                self.assertLessEqual(rows[-1][0]+PITCH, BOTTOM)
                above = rows[0][0] - TOP
                below = BOTTOM - rows[-1][0] - PITCH
                self.assertLessEqual(abs(above-below), 1)
                content = ""
                for _, line in rows:
                    self.assertLessEqual(len(pixel_mask(line)[0]), BODY)
                    for char in line.strip().replace(" ", ""):
                        self.assertIn(255, b"".join(glyph(char)))
                    self.assertNotIn(line[0], "，、：！。”…·")
                    self.assertNotEqual(line[-1], "“")
                    content += line
                self.assertEqual(content.replace(" ", ""),
                                 "".join(paragraphs).replace(" ", ""))

    def test_never_truncate(self):
        with self.assertRaises(ValueError):
            layout(["测试。" * 300])
