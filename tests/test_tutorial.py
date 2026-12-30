import json
from pathlib import Path
import unittest

from tools.map_messages import action_ids
from tools.tutorial_live import mappings, SLOTS, weather
from tools.paths import TRANSLATIONS
from tools.tutorial import messages, package, translate, validate_catalog


class TutorialTests(unittest.TestCase):
    def test_weather_warnings_share_slots_even_on_empty_maps(self):
        slots, encoded = weather()
        labels = json.loads((TRANSLATIONS / "weather.zh-CN.json").read_text(encoding="utf8"))
        groups = {"A": [1], "B": [1], "C": []}
        for codes in mappings(groups, {"1": "警告：立即撤退！"}, slots).values():
            reverse = {v: k for k, v in codes.items()}
            self.assertEqual(len(reverse), len(codes))
            for key, text in encoded.items():
                self.assertEqual("".join(reverse[n] for n in text.encode("gbk")), labels[key])

    def test_shared_prompts_use_one_encoding_across_maps(self):
        groups = {"A": [1, 2], "B": [2, 3], "C": [3], "D": []}
        texts = {"1": "地图 A", "2": "连接", "3": "接收 B"}
        codes = mappings(groups, texts)
        self.assertEqual(codes["D"], {})
        for name, mapping in codes.items():
            self.assertEqual(len(mapping), len(set(mapping.values())))
            self.assertTrue(set(mapping.values()) <= set(SLOTS))
            self.assertFalse(any(c.isascii() for c in mapping))
        for char in "连接":
            self.assertEqual(codes["A"][char], codes["B"][char])
        for char in "接收":
            self.assertEqual(codes["C"][char], codes["B"][char])
        self.assertEqual(codes, mappings(dict(reversed(list(groups.items()))), texts))

    def test_prompt_slot_budget_and_reserved_bytes(self):
        chars = "".join(chr(0x4e00+i) for i in range(118))
        codes = mappings({"A": [1]}, {"1": chars})
        self.assertEqual(len(codes["A"]), 118)
        self.assertFalse({133, 160, 176}.intersection(codes["A"].values()))
        for groups in ({"A": [1]}, {"A": [1], "B": [1]}):
            with self.assertRaisesRegex(ValueError, "overflow"):
                mappings(groups, {"1": chars+"！"})

    def test_full_catalog_excludes_blank_rows_and_gaps(self):
        rows = messages(b"257=Go\r\n258= \r\n387=\r\n")
        validate_catalog(rows, {"257": "走"})
        for invalid in ({}, {"257": "走", "258": "空"}, {"257": "走", "269": "空"}):
            with self.assertRaisesRegex(ValueError, "coverage mismatch"):
                validate_catalog(rows, invalid)

    def test_latin_aliases_only_affect_selected_messages(self):
        table = b"[Tutorial]\r\n1=First\r\n2=Nod 01\r\n"
        codes = {"神": 128, "N": 129, "o": 130, "d": 131, "1": 132}
        result = translate(table, {"1": "*Nod 神 1*"}, codes)
        self.assertEqual(result, table.replace(b"First", b"*\x81\x82\x83 \x80 \x84*"))

    def test_unit_names(self):
        terms = json.loads((TRANSLATIONS / "terminology.zh-CN.json").read_text("utf8"))
        texts = json.loads((TRANSLATIONS / "tutorial.zh-CN.json").read_text("utf8"))
        for key in ("158", "159", "161", "162", "229", "230"):
            self.assertIn(terms["Mammoth Mark II"], texts[key])
        self.assertIn(terms["Cyborg Commando"], texts["316"])
        for key in ("407", "408"):
            self.assertIn(terms["Cyborg"], texts[key])

    def test_upgrade_center_targets(self):
        def read(name):
            return json.loads((TRANSLATIONS / name).read_text("utf8"))

        term = read("terminology.zh-CN.json")["GDI Upgrade Center"]
        briefings = read("briefings.zh-CN.json")
        summaries = read("zh-CN.json")
        prompts = read("tutorial.zh-CN.json")
        for mission, summary, ids in (("NOD10A", "string.801", ("157",)),
                                      ("NOD12B", "string.804", ("57", "59"))):
            for text in [*briefings[mission][:2], summaries[summary], *(prompts[i] for i in ids)]:
                self.assertIn(term, text)
                self.assertNotIn("雷达站", text)

    def test_reject_incomplete_or_oversized_sets_before_writing(self):
        with self.assertRaisesRegex(ValueError, "missing translations"):
            package(Path("example"), [1, 2], {"1": "test"}, b"", b"")
        text = "".join(chr(0x4e00 + i) for i in range(119))
        with self.assertRaisesRegex(ValueError, "limit 118"):
            package(Path("example"), [1], {"1": text}, b"", b"")

    def test_walk_actions_by_field_count(self):
        section = (b"first=3,80,1,team,0,0,0,0,AA,11,0,102,0,0,0,0,A,53,2,11,0,0,0,0,A\r\n"
                   b"second=2,11,0,102,0,0,0,0,A,11,0,4,0,0,0,0,A\r\n")
        self.assertEqual(action_ids(section), [4, 102])
        self.assertEqual(action_ids(b"; no actions\r\n"), [])

    def test_reject_truncated_action_list(self):
        with self.assertRaises(ValueError):
            action_ids(b"trigger=2,11,0,251,0,0,0,0,A")

    def test_preserve_gaps_and_original_bytes(self):
        table = b"[Tutorial]\r\n268=ABC\r\n; comment\r\n271=Keep  \r\n"
        result = translate(table, {"268": "Nod 目标"}, {"目": 128, "标": 129})
        self.assertEqual(result, table.replace(b"ABC", b"Nod \x80\x81"))
        self.assertEqual(list(messages(result)), [b"268", b"271"])

    def test_invalid_rows(self):
        with self.assertRaises(ValueError):
            messages(b"1=first\r\n1=again")
        for key, value in (("2", "missing"), ("1", "bad;comment"), ("1", "A\nB"),
                           ("1", "%s"), ("1", " ")):
            with self.assertRaises(ValueError):
                translate(b"1=original", {key: value}, {})
