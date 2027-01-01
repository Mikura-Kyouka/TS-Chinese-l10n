import unittest

from tools.movie_preview import sidebar_rows
from tools.prompt_trace import trace


class PromptTraceTests(unittest.TestCase):
    def test_separate_namespaces(self):
        rows = list(trace(b"""[Triggers]
T=GDI,<none>,Village,0
[Events]
T=1,13,0,15
[Actions]
T=3,21,0,347,0,0,0,0,A,4,1,B,0,0,0,0,A,11,0,12,0,0,0,0,A
[B]
Script=S
[S]
Name=Reply
2=24,347
"""))
        self.assertEqual([r.get("tutorial") for r in rows], [None, None, 12])
        self.assertEqual(rows[1]["script"], "Reply")
        self.assertEqual(rows[1]["events"], "1,13,0,15")

    def test_status_masks(self):
        rows = list(sidebar_rows())
        self.assertEqual(len(rows), 5)
        self.assertTrue(rows[1].startswith('{"On Hold",20,'))
        for row in rows:
            self.assertEqual(row.count("ULL"), 10)
