import unittest

from tools.scenario import files_for, selection, start_table


class ScenarioTests(unittest.TestCase):
    def test_direct_start_changes_only_matching_opener(self):
        for gdi, nod, target in (("GDI1A", "NOD1A", "NOD10A"),
                                 ("FSGDI01", "FSNOD01", "FSNOD03")):
            table = (f"Scenario={gdi}.MAP\r\nDescription=战役\r\n"
                     f"Scenario={nod}.MAP\r\n").encode("gbk")
            self.assertEqual(start_table(table, target), table.replace(nod.encode(), target.encode()))
            self.assertEqual(start_table(table, gdi), table)
            with self.assertRaises(ValueError):
                start_table(table * 2, target)
            with self.assertRaises(ValueError):
                start_table(table, target + "\r\nCD=0")

    def test_shared_text_keeps_map_specific_actions(self):
        records = {"A.MAP": {"briefing": "A"}, "B.MAP": {"briefing": "A"}}
        actions = {"A": [20], "B": []}
        self.assertEqual(selection("b.map", records, actions), ("B", "A", []))
        self.assertEqual(selection("a", records, actions), ("A", "A", [20]))
        for name in ("", "../A", "Z", "A.map.map"):
            with self.assertRaises(ValueError):
                selection(name, records, actions)

    def test_hud_files_are_paired_or_absent(self):
        standard = files_for("MISSION1.INI", [])
        self.assertNotIn("MISSION.INI", standard)
        self.assertIn("MISSION1.INI", standard)
        self.assertEqual(files_for("MISSION1.INI", [251]) - standard,
                         {"TUTORIAL.INI", "ecache98.mix"})
        self.assertFalse({"expand99.mix", "Game.exe"} & standard)
