import unittest
from missions import attach_briefings, parse, validate_briefing


class MissionTests(unittest.TestCase):
    def test_objective_without_separator(self):
        lines = ["Briefing@@", "Objective One: Build.", "Objective Two: Defend."]
        valid = ["简报", "目标一：建造。", "目标二：防守。"]
        validate_briefing(lines, valid)
        for bad in [valid[:-1], valid[::-1], valid + ["多余"], ["简报@@", *valid[1:]]]:
            with self.assertRaises(ValueError):
                validate_briefing(lines, bad)

    def test_translation_reuse(self):
        records = {name: {"briefing": "GDI5B", "lines": ["Rescue."]}
                   for name in ("GDI5B.MAP", "GDI5C.MAP")}
        attach_briefings(records, {"GDI5B": ["救援。"]})
        for entry in records.values():
            self.assertEqual(entry["zh_paragraphs"], ["救援。"])
        with self.assertRaises(ValueError):
            attach_briefings(records, {"GDI5C": ["救援。"]})

    def test_shared_briefing_and_markers(self):
        data = parse("[A.MAP]\nName=A\nBriefing=A\n[A]\n1=Go@@\n2=Stop@\n"
                     "[B.MAP]\nName=B\nBriefing=A\n")
        self.assertEqual(data["B.MAP"]["lines"], ["Go@@", "Stop@"])
        self.assertEqual(data["A.MAP"]["briefing"], data["B.MAP"]["briefing"])

    def test_missing_line(self):
        with self.assertRaises(ValueError):
            parse("[A.MAP]\nName=A\nBriefing=A\n[A]\n1=Go\n3=Stop")

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            parse("[A]\n1=Go\n[A]\n1=Stop")
