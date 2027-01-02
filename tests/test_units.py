import json
import unittest

from tools.paths import TRANSLATIONS
from tools.map_messages import split_maps
from tools.units import catalog, mission_review, review, sections, tooltip_index


class UnitTests(unittest.TestCase):
    def test_tooltip_names_follow_active_rules_and_reject_ambiguity(self):
        base = {"A": {"name": "Spy", "zh": "间谍"}, "JEEP": {"name": None}}
        expansion = {"A": {"name": "Scout", "zh": "侦察兵"}}
        special = {"A": {"name": "Guard", "zh": "警卫"}}
        data = {"base": base, "firestorm": expansion, "missions": {"FS2": special}}
        maps = ["TS1", "FS2", "FS1"]
        base["B"] = dict(base["A"])
        self.assertEqual(list(tooltip_index(data, maps)), [
            ("FS1", "Scout", "A"), ("FS2", "Guard", "A"), ("FS_SKIRMISH", "Scout", "A"),
            ("SKIRMISH", "Spy", "A"), ("TS1", "Spy", "A")])
        base["B"]["zh"] = "特工"
        with self.assertRaisesRegex(ValueError, "Ambiguous tooltip"):
            list(tooltip_index(data, maps))

    def test_map_names_before_basic_stay_with_their_mission(self):
        tail = b"[Basic]\r\nName=Map\r\n[Actions]\r\n[Digest]\r\n"
        archive = (b"prefix[SLAV]\r\nName=Default\r\n" + tail +
                   b"1=padding\r\n[SLAV]\r\nName=Priest\r\n" + tail)
        maps = dict(zip(("NOD1A", "FSGDI05"), split_maps(archive, 2)))
        defaults = {"SLAV": {"name": "Default"}}
        catalogs = {"base": defaults, "firestorm": {"SLAV": {"name": "Other"}}}
        labels = {"FSGDI05": {"SLAV": "祭司"}}
        result = mission_review(maps, catalogs, labels)
        self.assertEqual(result, {"FSGDI05": {"SLAV": {"name": "Priest", "zh": "祭司"}}})
        for invalid in ({}, {"NOD1A": labels["FSGDI05"]}, {**labels, "UNKNOWN": {}}):
            with self.assertRaises(ValueError):
                mission_review(maps, catalogs, invalid)
        with self.assertRaises(ValueError):
            list(split_maps(archive, 1))

    def test_layers_keep_ids_and_override_names(self):
        first = sections(b"[VehicleTypes]\n1=A\n1=B\n[A]\nName=First ; old\n")
        extra = sections(b"[vehicletypes]\n1=C\n[a]\nName=New\n[C]\nName=Third")
        base, expansion = catalog(first), catalog(first, extra)
        labels = {"names": {"A": "甲", "C": "丙"}, "firestorm": {"A": "新甲"}}
        result = review(base, expansion, labels)
        self.assertEqual(result["base"]["A"]["name"], "First")
        self.assertEqual(result["firestorm"]["A"]["zh"], "新甲")
        self.assertIsNone(result["base"]["B"]["zh"])
        self.assertNotIn("C", result["base"])
        with self.assertRaises(ValueError):
            review(base, expansion, {**labels, "firestorm": {"C": "错"}})
        with self.assertRaises(ValueError):
            review(base, expansion, {**labels, "names": {"A": "甲"}})

    def test_special_icons(self):
        from tools.runtime import cameo_rows, catalog as runtime_catalog
        names = runtime_catalog()
        self.assertEqual(names["UNIT/EMPULSESPECIAL"], "电磁脉冲")
        self.assertEqual(names["UNIT/FIRESTORMSPECIAL"], "火风暴防御")
        rows = [line for line in cameo_rows(names) if 'SPECIAL"' in line]
        self.assertEqual(len(rows), 7)

    def test_preferred_names(self):
        names = json.loads((TRANSLATIONS / "units.zh-CN.json").read_text("utf8"))["names"]
        terms = json.loads((TRANSLATIONS / "terminology.zh-CN.json").read_text("utf8"))
        for key, term in (("HMEC", "Mammoth Mark II"), ("CYC2", "Cyborg Commando"),
                          ("CYBORG", "Cyborg")):
            self.assertEqual(names[key], terms[term])
        self.assertEqual(names["GAPLUG"], "GDI " + terms["GDI Upgrade Center"])
        self.assertNotIn("JEEP", names)
