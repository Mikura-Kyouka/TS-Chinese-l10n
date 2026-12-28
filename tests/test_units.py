import json
import unittest

from tools.paths import TRANSLATIONS
from tools.units import catalog, review, sections


class UnitTests(unittest.TestCase):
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

    def test_preferred_names(self):
        names = json.loads((TRANSLATIONS / "units.zh-CN.json").read_text("utf8"))["names"]
        terms = json.loads((TRANSLATIONS / "terminology.zh-CN.json").read_text("utf8"))
        for key, term in (("HMEC", "Mammoth Mark II"), ("CYC2", "Cyborg Commando"),
                          ("CYBORG", "Cyborg")):
            self.assertEqual(names[key], terms[term])
        self.assertEqual(names["GAPLUG"], "GDI " + terms["GDI Upgrade Center"])
        self.assertNotIn("JEEP", names)
