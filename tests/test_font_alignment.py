import struct
import unittest

from tools import briefing_probe, tutorial_live
from tools.pixel_font import glyph


class AlignmentTests(unittest.TestCase):
    def test_briefing_three_phases(self):
        slot = briefing_probe.SLOTS[0]
        font = briefing_probe.write_frames(bytes(71960), {"部": slot})
        for phase in range(3):
            offset = 8 + 72*(ord(slot)-33) + 24*phase
            _, y, width, height = struct.unpack_from("<4H", font, offset)
            self.assertEqual((y, width, height), (2, 12, 12))
            self.assertEqual(y + max(i for i, row in enumerate(glyph("部")) if any(row)), 13)

    def test_prompt_moves_only_blank_row(self):
        for c in "目标神殿，。":
            before = b"".join(glyph(c)).replace(b"\xff", b"\x01")
            pixels = tutorial_live.prompt_ink(c)
            after = bytes(p == 1 for p in pixels)
            self.assertEqual(before, bytes(12) + after[:-12])
            self.assertEqual(after[-12:], bytes(12))

    def test_prompt_rim_stays_inside_cell(self):
        pixels = tutorial_live.prompt_ink("部")
        self.assertEqual(len(pixels), 144)
        self.assertEqual(pixels[2:5], bytes((3, 1, 2)))
        self.assertEqual(pixels[11*12:11*12+3], bytes((3, 2, 2)))
        self.assertEqual(pixels[11*12+11], 0)

    def test_ascii_preserves_descenders_and_other_slots(self):
        font = bytearray(14796)
        struct.pack_into("<H", font, 12, 785)
        pos = 785 + 2*ord("y")
        font[pos:pos+2] = bytes((2, 9))
        expected = font.copy()
        for i in range(33, 127):
            expected[785 + 2*i] += 1
        tutorial_live.align_ascii(font)
        self.assertEqual(font, expected)
        with self.assertRaises(ValueError):
            tutorial_live.align_ascii(font)
