import unittest

from tools.dialog_pages import pages


class DialogPageTests(unittest.TestCase):
    def test_page_switches_only_between_labels(self):
        groups = list(pages({"a": "甲乙", "b": "乙\n甲", "c": "丙丁"}, limit=2))
        self.assertEqual(len(groups), 2)
        self.assertEqual(groups[0][1]["a"], groups[1][1]["c"])
        self.assertEqual(groups[0][1]["b"], bytes([130, 10, 129]))
        with self.assertRaises(ValueError):
            list(pages({"long": "一二三"}, limit=2))

    def test_more_than_one_full_page(self):
        labels = {i: chr(0x4e00+i) for i in range(300)}
        groups = list(pages(labels))
        self.assertEqual([len(g) for g, _ in groups], [125, 125, 50])
        for slots, lines in groups:
            self.assertNotIn(160, slots.values())
            reverse = {v: k for k, v in slots.items()}
            for key, data in lines.items():
                self.assertEqual(reverse[data[0]], labels[key])
