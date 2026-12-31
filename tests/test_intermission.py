import unittest

from tools.intermission import SLOTS, check_pages, header, mapping, pages, pool


class IntermissionTests(unittest.TestCase):
    def test_all_pages(self):
        texts = pages()
        self.assertEqual(len(texts), 55)
        self.assertEqual(len(texts["score"]), 8)
        self.assertEqual(texts["GDIBRIEF09"], texts["NODBRIEF09"])
        original = bytes(8 + 648 * 24)
        count, peak, size = check_pages(original, texts)
        self.assertGreater(count, len(SLOTS))
        self.assertLessEqual(peak, len(SLOTS))
        self.assertGreater(size, 0)

    def test_shared_pixels_and_original_directory(self):
        original = bytes(range(256)) * 61
        font, entries = pool(original, {"a": ["甲乙"], "b": ["乙A"]})
        self.assertEqual(set(entries), {"甲", "乙"})
        self.assertEqual(font[:len(original)], original)
        self.assertEqual(len(entries["甲"]), 72)
        self.assertGreaterEqual(min(map(header, SLOTS)), header(chr(128)))
        self.assertLessEqual(max(map(header, SLOTS)) + 72, 8 + 648 * 24)

    def test_page_overflow(self):
        with self.assertRaises(ValueError):
            mapping(["".join(chr(0x4e00 + i) for i in range(len(SLOTS) + 1))])
