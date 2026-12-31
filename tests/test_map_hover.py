import tempfile
import unittest
from pathlib import Path

from tools import intermission, map_hover


class HoverTests(unittest.TestCase):
    def test_archive_free_pages(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "hover.inc"
            map_hover.write_include(None, target)
            rows = [r for r in target.read_text("ascii").splitlines() if r.startswith("{0x")]
            self.assertEqual(len(rows), 54)
            self.assertEqual(len({r.split(",")[0] for r in rows}), 53)

    def test_wrapped_regions(self):
        texts = intermission.pages()
        del texts["score"]
        self.assertEqual(len(texts), 54)
        for key, (text,) in texts.items():
            with self.subTest(region=key):
                data, codes = map_hover.layout(text)
                self.assertLess(len(data), 256)
                self.assertNotIn(0, data)
                inverse = str.maketrans({v: k for k, v in codes.items()})
                decoded = data.decode("latin1").translate(inverse)
                self.assertEqual("".join(decoded.split()), "".join(text.split()))

    def test_native_advance(self):
        font = bytearray(200)
        font[60] = 12
        font[132] = 6
        self.assertEqual(map_hover.width(font, b'! "'), 13 + 8 + 7)

    def test_phoenix_closing_instruction(self):
        data, codes = map_hover.layout(intermission.pages()["769"][0])
        inverse = str.maketrans({v: k for k, v in codes.items()})
        rows = data.decode("latin1").translate(inverse).split("\n")
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[-1], "届时即可放心摧毁敌军基地。")

    def test_english_reflow(self):
        fingerprint = map_hover.fingerprint
        self.assertEqual(fingerprint(b"One  two"), fingerprint(b"One\r\ntwo"))
        self.assertNotEqual(fingerprint(b"One two"), fingerprint(b"One three"))
