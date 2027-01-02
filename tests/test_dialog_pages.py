import re
import unittest

from tools.dialog_pages import standard_pages, map_titles, pages
from tools.skirmish import COMBOS, PAGE_LABELS, PROMPTS, TERRAIN, load_labels, windows_bytes


class DialogPageTests(unittest.TestCase):
    def test_combo_bytes_and_glyphs(self):
        combo, prompts = standard_pages()
        self.assertEqual((combo[0], len(combo[1])), ("zdc0000", 113))
        self.assertEqual(prompts[0], "zdc0001")
        self.assertEqual(len(COMBOS), 20)
        self.assertEqual(len(TERRAIN), 16)
        keys = [f"string.{i}" for i in COMBOS] + list(PAGE_LABELS)
        self.assertEqual(len(keys), 45)
        self.check_page(combo, keys)
        self.check_page(prompts, PROMPTS)

    def check_page(self, page, keys):
        name, slots, source = page
        decode = {v: c for c, v in slots.items()}
        labels = load_labels()
        for key, row in zip(keys, source.splitlines(), strict=True):
            self.assertIn(name + "i.pcx", row)
            raw, codes = [bytes(int(n, 8) for n in re.findall(r"\\([0-7]{3})", part))
                          for part in row.split('"')[7:10:2]]
            expected = labels[key]
            self.assertEqual(raw, windows_bytes(expected))
            self.assertEqual("".join(decode[b] for b in codes), expected)
            self.assertEqual(len(raw), 2*len(codes))

    def test_private_map_titles_keep_player_counts(self):
        sample = (b"[MultiMaps]\r\n1=TEST\r\n\r\n[TEST]\r\nDescription=Example (2-4)\r\n"
                  b"CD=0,1\r\nMinPlayers=2\r\nMaxPlayers=4\r\n")
        titles = {"TEST": "测试"}
        self.assertEqual(map_titles(sample, 1, titles)["TEST"], ("Example (2-4)", "测试 (2-4)"))
        fs = sample.replace(b"Example (2-4)", b"FS Example (2)").replace(b"Players=4", b"Players=2")
        self.assertEqual(map_titles(fs, 1, titles, True)["TEST"][1], "火风暴 测试 (2)")
        for bad in (fs, sample.replace(b"2-4", b"2-8"), sample.replace(b"1=", b"2=")):
            with self.assertRaises(ValueError):
                map_titles(bad, 1, titles)

    def test_page_switches_only_between_labels(self):
        groups = list(pages({"a": "甲乙", "b": "乙\n甲", "c": "丙丁"}, limit=2))
        self.assertEqual(len(groups), 2)
        self.assertEqual(groups[0][1]["a"], groups[1][1]["c"])
        self.assertEqual(groups[0][1]["b"], bytes([130, 10, 129]))
        with self.assertRaises(ValueError):
            list(pages({"long": "一二三"}, limit=2))

    def test_more_than_one_full_page(self):
        labels = {i: chr(0x4e00+i) for i in range(300)}
        groups = list(pages(labels))
        self.assertEqual([len(g) for g, _ in groups], [125, 125, 50])
        for slots, lines in groups:
            self.assertNotIn(160, slots.values())
            reverse = {v: k for k, v in slots.items()}
            for key, data in lines.items():
                self.assertEqual(reverse[data[0]], labels[key])
