import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import install, map_messages, release, runtime


class PatchTests(unittest.TestCase):
    def test_player_excludes_build_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "player"
            folder.mkdir()
            for name in ("python313.dll", "build.py", "font.bdf", "source.zip", "game.exe"):
                with self.subTest(name=name):
                    (folder / name).touch()
                    with self.assertRaises(ValueError):
                        release.package(folder, Path(tmp) / "player.zip", player=True)
                    (folder / name).unlink()

    def test_archive_independent_catalog(self):
        labels = runtime.catalog()
        self.assertEqual(labels["GDI5C/BRIEF"], labels["GDI5B/BRIEF"])
        self.assertEqual(sum(k.endswith("/BRIEF") for k in labels), 57)

    def test_firestorm_direct_starts(self):
        import json
        from tools import movie_preview
        ids = json.loads((movie_preview.CONFIG / "campaign-prompts.json").read_text("utf8"))
        stages = movie_preview.mission_stages(ids)
        self.assertEqual(len(stages), 57)
        for side in ("GDI", "NOD"):
            keys = [f"FS{side}{n:02}" for n in range(1, 10)]
            self.assertEqual([stages[k] for k in keys], list(range(9)))
            broken = dict(stages, **{keys[1]: 0})
            with patch.object(json, "loads", return_value=broken):
                with self.assertRaisesRegex(ValueError, "Firestorm stage"):
                    movie_preview.mission_stages(ids)

    def test_public_inputs(self):
        for path in ("tools/install.py", "tools/Game.exe.manifest", "native/renderer.cpp",
                     "native/StartChinese.cs", "native/Missions.cs", "TS-Chinese.txt", "TS-Chinese.en.txt",
                     "translations/subtitles/test.zh-CN.json", "fonts/LICENSE.txt"):
            self.assertTrue(release.include(path), path)
        for path in ("local/ts-names.tsv", "native/game.exe", "tools/archive.mix", "tools/FSNOD01.MAP",
                     "translations/subtitles/test.en.json", "local/runtime/catalog.inc"):
            self.assertFalse(release.include(path), path)

    def test_freeware_maps(self):
        with tempfile.TemporaryDirectory() as temp:
            game = Path(temp)
            digest = hashlib.sha256()
            for name in map_messages.EA_MAPS:
                raw = b"[Basic]\r\nName=" + name.encode() + b"\r\n[Actions]\r\n[Digest]\r\n"
                (game / name).write_bytes(raw)
                digest.update(hashlib.sha256(raw).digest())
            with patch.object(map_messages, "EA_DIGEST", digest.hexdigest()):
                maps = map_messages.loose_maps(game)
                self.assertEqual(len(maps), 18)
                self.assertIn(b"FSNOD09.MAP", maps["FSNOD09"])
                (game / name).write_bytes(raw + b"changed")
                with self.assertRaisesRegex(ValueError, "Unsupported Firestorm"):
                    map_messages.loose_maps(game)
                (game / name).unlink()
                with self.assertRaisesRegex(ValueError, "Missing Firestorm"):
                    map_messages.loose_maps(game)

    def test_version_layout(self):
        with tempfile.TemporaryDirectory() as temp:
            game = Path(temp) / "source"
            game.mkdir()
            target = Path(temp) / "patch/game"
            (game / "Game.exe").write_bytes(b"fixture")
            digest = hashlib.sha256(b"fixture").hexdigest()
            with patch.object(install, "GAME_HASH", digest), self.assertRaisesRegex(ValueError, "Missing Firestorm"):
                install.validate(game, target)
            (game / "maps03.mix").touch()
            with patch.object(install, "GAME_HASH", digest), self.assertRaisesRegex(ValueError, "Mixed"):
                install.validate(game, target)

    def test_protect_existing_copies(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "original"
            source.mkdir()
            with self.assertRaises(ValueError):
                install.validate(source, source / "patch/game")
            with self.assertRaises(FileExistsError):
                install.validate(source, source)
            (source / "Game.exe").write_bytes(b"unsupported")
            with self.assertRaisesRegex(ValueError, "Unsupported Game.exe"):
                install.validate(source.resolve(), source.resolve() / "TS-Chinese/game")
            with self.assertRaisesRegex(ValueError, "Unsupported Game.exe"):
                install.validate(source, base / "patch/game")
            self.assertEqual((source / "Game.exe").read_bytes(), b"unsupported")
