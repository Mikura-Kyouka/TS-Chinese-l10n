import tempfile
import unittest
from pathlib import Path

from tools import install, release, runtime


class PatchTests(unittest.TestCase):
    def test_archive_independent_catalog(self):
        labels = runtime.catalog()
        self.assertEqual(labels["GDI5C/BRIEF"], labels["GDI5B/BRIEF"])
        self.assertEqual(sum(k.endswith("/BRIEF") for k in labels), 57)

    def test_public_inputs(self):
        for path in ("tools/install.py", "tools/Game.exe.manifest", "native/renderer.cpp",
                     "translations/subtitles/test.zh-CN.json", "fonts/LICENSE.txt"):
            self.assertTrue(release.include(path), path)
        for path in ("local/ts-names.tsv", "native/game.exe", "tools/archive.mix",
                     "translations/subtitles/test.en.json", "local/runtime/catalog.inc"):
            self.assertFalse(release.include(path), path)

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
                install.validate(source, base / "patch/game")
            self.assertEqual((source / "Game.exe").read_bytes(), b"unsupported")
