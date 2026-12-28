import struct
import unittest

from tools.inspect_fonts import atlas, candidates, inspect_font


def sample():
    # Two slots with a blank space and a two-row glyph.
    return (struct.pack("<7H6B", 34, 2, 14, 20, 24, 30, 26, 0, 0, 0, 0, 3, 2)
            + struct.pack("<2H6B", 0, 0, 1, 2, 0, 0, 1, 2)
            + bytes([1, 0, 0, 2]))


class FontTests(unittest.TestCase):
    def test_relative_offsets_and_palette(self):
        hits = list(candidates(b"prefix" + sample()))
        self.assertEqual(len(hits), 1)
        offset, glyphs = hits[0]
        self.assertEqual(offset, 6)
        self.assertEqual(glyphs[1], (2, 1, 2, bytes([1, 0, 0, 2])))
        header, raster = atlas(glyphs).split(b"255\n", 1)
        self.assertEqual(header, b"P5\n64 5\n")
        self.assertEqual(len(raster), 320)
        self.assertEqual(raster[2*64+5], 255)
        self.assertEqual(raster[3*64+6], 190)

    def test_truncated_header_or_data(self):
        for cut in range(len(sample())):
            with self.assertRaises(ValueError):
                inspect_font(sample()[:cut], 0)
        with self.assertRaises(ValueError):
            inspect_font(sample(), -1)

    def test_invalid_glyph_cannot_read_next_block(self):
        bad = bytearray(sample())
        bad[22] = 1
        hits = list(candidates(bad + sample()))
        self.assertEqual([pos for pos, _ in hits], [len(bad)])

    def test_invalid_dimensions(self):
        bad = bytearray(sample())
        bad[18] = 0
        self.assertEqual(list(candidates(bad)), [])
