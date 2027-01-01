import unittest

from tools.prompt_trace import detached_scripts, trace, speech
from tools.speech_review import classify, ranker, report, spans


class SpeechReviewTests(unittest.TestCase):
    def test_detached_script_has_no_playback_claim(self):
        rows = list(detached_scripts(b"""[ScriptTypes]
0=S
1=T
[B]
Script=T
[S]
0=24,7
[T]
0=24,8
"""))
        self.assertEqual(rows, [dict(script_id="S", step="0", detached_speech=7)])

    def test_team_paths_exclude_removal(self):
        rows = list(trace(b"""[Actions]
T=3,7,1,B,0,0,0,0,A,5,1,B,0,0,0,0,A,80,1,B,0,0,0,0,W
[B]
Script=S
[S]
2=24,1
"""))
        self.assertEqual([r["action"] for r in rows], [7, 80])
        self.assertEqual([speech(r, ["A", "B"])["audio"] for r in rows], ["B", "B"])

    def test_group_once(self):
        self.assertEqual(sorted(spans([3, 7, 8], [[7, 8]])), [(3,), (7, 8)])
        with self.assertRaises(ValueError):
            list(spans([7], [[7, 8]]))

    def test_rank_without_prior(self):
        rank = ranker({"B": "evac point", "A": "hold position"})
        self.assertEqual(rank("Commander: Evacuation point!")[0][:2], (1, "B"))
        self.assertEqual(rank("..."), [])

    def test_competing_claims_and_escaping(self):
        hit = dict(audio="B", score=.9, covered=False, paths=[])
        row = dict(ids=(1,), text="<input>", draft="test", prior=["B"], position=1, hits=[hit])
        rows = list(classify([row, dict(row, ids=(2,), prior=[])]))
        self.assertEqual(rows[0]["overlaps"], [(2,)])
        self.assertEqual(rows[1]["overlaps"], [(1,)])
        self.assertIn("&lt;input&gt;", report(rows))
