import json
import unittest

from briefing_probe import ROOT, SLOTS, encode, replace_frames


class ProbeTests(unittest.TestCase):
    def test_nod1a_roundtrip(self):
        paragraphs = json.loads((ROOT/"briefings.zh-CN.json").read_text("utf8"))["NOD1A"]
        codes, text = encode(paragraphs)
        reverse = str.maketrans({v: k for k, v in codes.items()})
        decoded = text.decode("ascii").translate(reverse).split("@@")
        self.assertEqual([p.replace("@", "") for p in decoded], paragraphs)
        self.assertFalse(set(SLOTS) & set("@;[]=#%"))

    def test_budget_guards(self):
        with self.assertRaises(ValueError):
            encode([SLOTS + "中"])
        with self.assertRaises(ValueError):
            encode(["中"*241])
        with self.assertRaises(ValueError):
            replace_frames(b"", {"中": "A"})
