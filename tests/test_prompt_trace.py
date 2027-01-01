import unittest

from tools.movie_preview import sidebar_rows
from tools.prompt_trace import speech, trace, transitions, validate_pairs


class PromptTraceTests(unittest.TestCase):
    def test_observations_are_not_captions(self):
        lines = ["0 1 -1 0", "25 -1 0 1", "81 -1 0 0", "120 -1 -1 0"]
        rows = list(transitions(lines, ["a", "b"]))
        self.assertEqual([r["audio"] for r in rows], [None, "a", "a", None])
        for bad in ("0 -1 -1 1", "0 2 0 0", "0 -1 0 1024"):
            with self.assertRaises(ValueError):
                list(transitions([bad], ["a", "b"]))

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
3=39,1
[VariableNames]
1=Village,0
"""))
        self.assertEqual([r.get("tutorial") for r in rows], [None, None, 12])
        self.assertEqual(rows[1]["script"], "Reply")
        self.assertEqual(rows[1]["events"], "1,13,0,15")
        self.assertEqual(rows[1]["variable"], "Village")
        table = ["test.AUD"] * 348
        self.assertEqual(speech(rows[0], table), speech(rows[1], table))
        self.assertEqual(speech(rows[2], table), {})
        self.assertEqual(speech(dict(action=32, arg="347"), table), {})
        with self.assertRaises(ValueError):
            speech(dict(action=21, arg="-1"), table)

    def test_flag_and_reply(self):
        first = dict(map="A", trigger="a", candidate_ids=[1, 2], sets_local="4", variable="Town")
        reply = dict(map="A", trigger="b", candidate_ids=[3], events="2,36,0,4,13,0,30")
        validate_pairs([reply, first])
        for change in (dict(map="B"), dict(candidate_ids=[2]), dict(events="2,36,0,40,13,0,30")):
            with self.assertRaises(ValueError):
                validate_pairs([first, dict(reply, **change)])

    def test_status_masks(self):
        rows = list(sidebar_rows())
        self.assertEqual(len(rows), 5)
        self.assertTrue(rows[1].startswith('{"On Hold",20,'))
        for row in rows:
            self.assertEqual(row.count("ULL"), 10)
