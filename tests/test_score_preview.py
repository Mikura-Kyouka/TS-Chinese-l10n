import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import score_preview as score
from tools.briefing_live import BANK
from tools.intermission import SCORE, pages


class ScorePreviewTests(unittest.TestCase):
    def test_private_labels(self):
        labels, pixels = score.payload()
        self.assertEqual(set(labels), set(SCORE))
        self.assertEqual(len(set(score.CALLERS.values())), len(SCORE))
        self.assertLessEqual(len(pixels), BANK)
        chars = sorted(set("".join(pages()["score"])))
        self.assertEqual(len(pixels), len(chars) * 12 * 12 * 3)
        for key, line in zip(SCORE, pages()["score"], strict=True):
            self.assertLess(len(labels[key]), 32)
            self.assertEqual(len(labels[key]), len(line))
            self.assertNotIn(0, labels[key])

    def test_skirmish_score(self):
        lines = score.multi_lines()
        labels, pixels = score.payload(lines)
        self.assertEqual(set(labels), set(score.MULTI))
        self.assertEqual(len({site for sites in score.MULTI.values() for site in sites}), 9)
        self.assertEqual(lines[17], pages()["score"][0])
        self.assertLessEqual(len(pixels), BANK)
        self.assertIn(b"01:02:03", labels[2] % (1, 2, 3))
        self.assertIn(b"12", labels[903] % 12)
        for value in labels.values():
            self.assertNotIn(0, value)
            self.assertLess(len(value), 32)

    def test_quick_win_only_in_new_file(self):
        event = b"062EE710=3,19,0,1,19,0,3,11,0,1\r\n"
        action = b"062EE710=1,1,0,0,0,0,0,0,A\r\n"
        with tempfile.TemporaryDirectory() as folder, patch.object(
                score, "campaign_maps", return_value={"GDI1A": event + action}):
            sun = Path(folder)
            score.quick_win(None, sun)
            self.assertEqual((sun / "GDI1A.MAP").read_bytes(), b"062EE710=1,13,0,8\r\n" + action)
            with self.assertRaises(FileExistsError):
                score.quick_win(None, sun)

    def test_campaign_wins_validate_before_writing(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            sun = root / "root-test" / "SUN"
            sun.mkdir(parents=True)
            game = root / "original"
            game.mkdir()
            rules = {
                "GDI1A": ["A", "old", "win"],
                "FSNOD01": ["B", "old", "win"],
            }
            data = b"B=old\r\nB=win\r\n"
            maps = {"GDI1A": data.replace(b"B", b"A"), "FSNOD01": data}
            source = game / "FSNOD01.MAP"
            target = sun / source.name
            source.write_bytes(data + b"[Digest]")
            target.write_bytes(b"changed")
            with patch.object(score.root_preview, "LOCAL", root), patch.object(
                    score, "campaign_maps", return_value=maps), patch.object(
                    score.json, "loads", return_value=rules):
                with self.assertRaisesRegex(ValueError, "disposable"):
                    score.quick_win(game, game, campaigns=True)
                with self.assertRaisesRegex(ValueError, "Modified"):
                    score.quick_win(game, sun, campaigns=True)
                self.assertFalse((sun / "GDI1A.MAP").exists())
                target.write_bytes(source.read_bytes())
                score.quick_win(game, sun, campaigns=True)
            self.assertEqual(target.read_bytes(), b"B=1,13,0,8\r\nB=win\r\n")
            self.assertEqual(source.read_bytes(), data + b"[Digest]")

    def test_transition_delay_only_changes_first_mission(self):
        from tools.briefing_pages import settings
        delay = settings()["victory_delay"]
        self.assertGreater(delay, 8)
        event = b"062EE710=3,19,0,1,19,0,3,11,0,1\r\n"
        action = b"062EE710=1,1,0,0,0,0,0,0,A\r\n"
        with tempfile.TemporaryDirectory() as tmp, patch.object(
                score, "campaign_maps", return_value={"GDI1A": event + action}):
            sun = Path(tmp)
            for invalid in (0, -1, True, 601, "8"):
                with self.assertRaises(ValueError):
                    score.quick_win(None, sun, delay=invalid)
            score.quick_win(None, sun, delay=delay)
            self.assertEqual(list(sun.iterdir()), [sun / "GDI1A.MAP"])
            self.assertEqual((sun / "GDI1A.MAP").read_bytes(),
                             f"062EE710=1,13,0,{delay}\r\n".encode() + action)
