import unittest
from missions import parse


class MissionTests(unittest.TestCase):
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
