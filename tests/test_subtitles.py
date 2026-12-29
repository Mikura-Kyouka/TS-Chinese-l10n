import unittest
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from tools.paths import TRANSLATIONS
from tools.dialogue_review import aligned_rows
from tools.subtitles import build, subrip, timestamp


class SubtitleTests(unittest.TestCase):
    def test_english_transcripts_match_chinese_frames(self):
        movies, rows = aligned_rows()
        self.assertEqual(set(movies), {row[0] for row in rows})
        self.assertTrue(rows)

    def test_all_tracks_without_game_archives(self):
        lengths = set()
        digests = set()
        for path in (TRANSLATIONS / "subtitles").glob("*.zh-CN.json"):
            with self.subTest(track=path.name):
                track = json.loads(path.read_text("utf8"))
                self.assertRegex(track["sha256"], r"^[0-9a-f]{64}$")
                self.assertNotIn(track["sha256"], digests)
                self.assertNotIn(track["frames"], lengths)
                digests.add(track["sha256"])
                lengths.add(track["frames"])
                self.assertGreater(track["fps"], 0)
                self.assertTrue(subrip(track))

    def test_intro(self):
        path = TRANSLATIONS / "subtitles/gdi-intro.zh-CN.json"
        track = json.loads(path.read_text("utf8"))
        self.assertEqual(len(track["cues"]), 46)
        self.assertIn("GDI 部队全军覆没！", subrip(track))

    def test_gdi_finale_repeats_earlier_dialogue(self):
        def lines(scene):
            path = TRANSLATIONS / "subtitles" / f"gdi-{scene}.zh-CN.json"
            return [cue[2] for cue in json.loads(path.read_text("utf8"))["cues"]]

        mcneil, umagon = lines("finale")[-2:]
        self.assertIn(mcneil, lines("vega-dam"))
        self.assertIn(umagon, lines("umagon"))

    def test_nod_slogans(self):
        folder = TRANSLATIONS / "subtitles"
        intro = subrip(json.loads((folder / "nod-intro.zh-CN.json").read_text("utf8")))
        speech = subrip(json.loads((folder / "nod-return.zh-CN.json").read_text("utf8")))
        self.assertIn("以科技缔造和平！", intro)
        self.assertLess(speech.index("以科技缔造和平！"), speech.index("以力量求和平！"))

    def test_reject_ambiguous_movie_length(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "movies01.mix").touch()
            folder = root / "subtitles"
            folder.mkdir()
            track = dict(sha256="a", fps=15, frames=90, cues=[[1, 20, "甲"]])
            (folder / "one.zh-CN.json").write_text(json.dumps(track), encoding="utf8")
            rows = [("a", 0, 640, 400, 90, 15, 6, digest) for digest in ("a", "b")]
            with patch("tools.subtitles.ROOT", root), patch("tools.subtitles.TRANSLATIONS", root), \
                    patch("tools.subtitles.clips", return_value=rows):
                with self.assertRaisesRegex(ValueError, "Ambiguous"):
                    build(root)

    def test_frame_rounding_and_line_breaks(self):
        self.assertEqual(timestamp(1, 15), "00:00:00,067")
        self.assertEqual(timestamp(54001, 15), "01:00:00,067")
        track = dict(fps=15, frames=45, cues=[[0, 15, "凯恩"], [15, 45, "凤凰\n基地"]])
        self.assertEqual(subrip(track),
                         "1\n00:00:00,000 --> 00:00:01,000\n凯恩\n\n"
                         "2\n00:00:01,000 --> 00:00:03,000\n凤凰\n基地\n")

    def test_reject_overlap_overrun_and_unreadable_layout(self):
        for cue in ([9, 12, "甲"], [10, 16, "乙"], [10, 10, "丙"],
                    [10, 14, "甲\n乙\n丙"], [10, 14, r"甲\n乙"],
                    [10, 14, "甲"*49], [10, 14, ""]):
            with self.assertRaises(ValueError):
                subrip(dict(fps=15, frames=15, cues=[[0, 10, "前"], cue]))
