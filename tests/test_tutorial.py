import unittest

from tools.map_messages import action_ids
from tools.tutorial import messages, translate


class TutorialTests(unittest.TestCase):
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
