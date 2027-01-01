import unittest

from tools import briefing_pages as pages
from tools.briefing_probe import SLOTS


class BriefingPageTests(unittest.TestCase):
    def test_reused_slots(self):
        chars = "".join(chr(0x4e00 + i) for i in range(237))
        rows = [chars[i:i+20].encode("gbk") for i in range(0, len(chars), 20)]
        plan = pages.compile_rows(rows)
        self.assertEqual(list(map(len, plan.tables)), [118, 118, 1])
        for i in range(len(chars)):
            pos = i + i // 20
            page, slot = divmod(i, len(SLOTS))
            self.assertEqual(plan.at(pos), (page, ord(SLOTS[slot])))
            self.assertEqual(plan.at(pos+1, revealing=True), plan.at(pos))

    def test_gbk_trail_byte_and_ascii(self):
        plan = pages.compile_rows([b"GDI \x81\x40", b"", b"Nod 42"])
        self.assertEqual(plan.text, b"GDI " + SLOTS[0].encode("latin1") + b"\n\nNod 42")
        self.assertEqual(plan.pages, bytes(len(plan.text)))
        with self.assertRaises(IndexError):
            plan.at(0, revealing=True)
        with self.assertRaises(IndexError):
            plan.at(len(plan.text))

    def test_invalid_input(self):
        for rows in ([], [b""]*15, [b"@"], [b"x\x00y"], [b"\x81"]):
            with self.assertRaises(ValueError):
                pages.compile_rows(rows)

    def test_preview_crosses_boundary(self):
        plan = pages.preview_plan()
        self.assertGreater(len(plan.tables), 1)
        self.assertLess(plan.text.count(b"\n"), 14)
        self.assertEqual(len(plan.pages), len(plan.text))
