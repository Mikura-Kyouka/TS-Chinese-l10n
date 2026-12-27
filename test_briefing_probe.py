import json
import unittest

from briefing_probe import ROOT, SLOTS, encode, mapping, replace_frames, screen_lines


class ProbeTests(unittest.TestCase):
    def test_isolated_sections(self):
        data = json.loads((ROOT/"briefings.zh-CN.json").read_text("utf8"))
        for ref, paragraphs in data.items():
            with self.subTest(ref=ref):
                codes = mapping(paragraphs, isolated=True)
                latin = {c for p in paragraphs for c in p if c.isascii()}
                self.assertFalse(set(codes.values()) & latin)
                rows = screen_lines(paragraphs)
                self.assertLessEqual(len(rows), 14)
                encoded = "@".join(rows).translate(str.maketrans(codes)).encode("latin1")
                reverse = str.maketrans({v: k for k, v in codes.items()})
                decoded = encoded.decode("latin1").translate(reverse)
                self.assertEqual(decoded.replace("@", "").replace(" ", ""),
                                 "".join(paragraphs).replace(" ", ""))

    def test_shared_roundtrip(self):
        data = json.loads((ROOT/"briefings.zh-CN.json").read_text("utf8"))
        codes = mapping(data["NOD1A"] + data["GDI1A"])
        reverse = str.maketrans({v: k for k, v in codes.items()})
        for key in ("NOD1A", "GDI1A"):
            text = encode(data[key], codes)
            decoded = text.decode("latin1").translate(reverse).split("@@")
            self.assertEqual([p.replace("@", "") for p in decoded], data[key])
        self.assertEqual(encode(["GDI Nod"], codes), b"GDI Nod")
        self.assertTrue(all(128 <= ord(c) <= 248 for c in SLOTS))

    def test_budget_guards(self):
        with self.assertRaises(ValueError):
            mapping([SLOTS + "中"])
        with self.assertRaises(ValueError):
            encode(["中"*241], mapping(["中"]))
        with self.assertRaises(ValueError):
            replace_frames(b"", {"中": "A"})
