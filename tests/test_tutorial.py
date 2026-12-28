import unittest

from tools.tutorial import messages, translate


class TutorialTests(unittest.TestCase):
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
