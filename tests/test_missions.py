import unittest

from tools.missions import attach_briefings, localize_titles, parse, validate_briefing


class MissionTests(unittest.TestCase):
    def test_native_names_preserve_shared_briefing_bytes(self):
        data = (b"[A.MAP]\r\nName=First\r\nBriefing=Intro\r\nVoiceOver=A.AUD\r\n"
                b"[B.MAP]\r\nName=Second\r\nBriefing=Intro\r\n"
                b"[Intro]\r\n1=First@\x81\xe0\r\n")
        titles = {"A.MAP": "增援", "B.MAP": "Nod 01：重启行动"}
        expected = data.replace(b"Name=First", "Name=增援".encode("gbk"))
        expected = expected.replace(b"Second", titles["B.MAP"].encode("gbk"))
        self.assertEqual(localize_titles(data, titles), expected)
        for bad in ("", "A;B", "A\nB", "A\0B", "A@B"):
            with self.assertRaises(ValueError):
                localize_titles(data, {**titles, "A.MAP": bad})

    def test_firestorm_transmission(self):
        for source, ending in (("END TRANSMISSION.", "传输结束。"),
                               ("DATA LINK CLOSED.", "数据链路已关闭。")):
            lines = ["Intro@@", "Warning.@", source + "@@", "First Objective: Find.@",
                     "Second Objective: Destroy.@@@", "Third Objective: Leave.@"]
            valid = ["简报", "警告", ending, "目标一：找到。", "目标二：摧毁。", "目标三：撤离。"]
            validate_briefing(lines, valid)
            for bad in [valid[:-1], valid[:2] + ["结束。"] + valid[3:],
                        valid[:3] + valid[3:][::-1]]:
                with self.assertRaises(ValueError):
                    validate_briefing(lines, bad)
        with self.assertRaises(ValueError):
            attach_briefings({"A.MAP": {"briefing": "FSNOD01"}}, {})

    def test_nod_heading_and_warning(self):
        lines = ["Intro@@", "@Warning@@", "Object One: Find.@",
                 "Objective Two: Destroy."]
        valid = ["简报", "警告", "目标一：找到。", "目标二：摧毁。"]
        record = {"briefing": "NOD4A", "lines": lines}
        attach_briefings({"A.MAP": record}, {"NOD4A": valid})
        self.assertEqual(record["zh_paragraphs"], valid)
        for missing in (1, 2):
            with self.assertRaises(ValueError):
                validate_briefing(lines, valid[:missing] + valid[missing+1:])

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
