import unittest
from skirmish import BLANK, map_labels, unpack


class DialogTests(unittest.TestCase):
    def test_shared_glyphs_and_padding(self):
        slots, labels = map_labels({"dialog.180.1": "地基地", "dialog.180.2": "基地"})
        self.assertEqual(labels["dialog.180.1"].encode("gbk"),
                         bytes([slots["地"], slots["基"], slots["地"], BLANK]))
        self.assertEqual(labels["dialog.180.2"].encode("gbk"),
                         bytes([slots["基"], slots["地"]]))

    def test_capacity(self):
        chars = "".join(chr(0x4e00+i) for i in range(73))
        slots, _ = map_labels({"dialog.180.1": chars[:72]})
        self.assertEqual(slots[chars[71]], BLANK-1)
        with self.assertRaises(ValueError):
            map_labels({"dialog.180.1": chars})

    def test_other_dialog(self):
        with self.assertRaises(ValueError):
            map_labels({"dialog.181.1": "基地"})

    def test_bad_sheet(self):
        with self.assertRaises(ValueError):
            unpack(bytes(128), 0)
