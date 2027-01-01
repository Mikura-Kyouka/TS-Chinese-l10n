import json
import unittest

from tools import prompt_pages, tutorial_live as live
from tools.paths import CONFIG, TRANSLATIONS


class PromptPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = json.loads((CONFIG / "campaign-prompts.json").read_text("utf8"))
        cls.texts = json.loads((TRANSLATIONS / "tutorial.zh-CN.json").read_text("utf8"))
        cls.pages, cls.pool = prompt_pages.compile_pages(cls.groups, cls.texts)

    def test_all_pages_protect_storm_slots_and_catalog_gaps(self):
        reserved = set(live.weather()[0].values())
        self.assertEqual(set(self.pages), set(range(1, 419)) - {258, 269, 270, 387})
        assigned = set().union(*self.groups.values())
        self.assertEqual(len(self.pages.keys() - assigned), 168)
        for ident, page in self.pages.items():
            slots = dict(page.bindings)
            self.assertFalse(reserved.intersection(slots))
            self.assertLessEqual(len(slots) + len(reserved), len(live.SLOTS))
            for c, code in zip(self.texts[str(ident)], page.text, strict=True):
                if c.isascii():
                    self.assertEqual(code, ord(c))
                elif code not in reserved:
                    self.assertEqual(self.pool[slots[code]], live.prompt_ink(c))

    def test_independent_draws_with_same_encoded_bytes(self):
        # NOD7B 39 and FSNOD05 292 historically shared the same bytes.
        # Recreate that ambiguity independently of future translation edits.
        pages, pool = prompt_pages.compile_pages(
            {"NOD7B": [39], "FSNOD05": [292]}, {"39": "毒剂罐车", "292": "废弃机场"})
        self.assertEqual(pages[39].text, pages[292].text)
        template = bytes(14796 + live.BANK)
        first = pages[39].materialize(template, pool)
        second = pages[292].materialize(template, pool)
        self.assertNotEqual(first, second)
        self.assertEqual(first, pages[39].materialize(template, pool))
        self.assertFalse(any(template))

    def test_unassigned_page_capacity(self):
        chars = sorted(set("".join(self.texts.values())) - live.weather()[0].keys())
        chars = [c for c in chars if not c.isascii()]
        limit = len(live.SLOTS) - len(live.weather()[0])
        with self.assertRaisesRegex(ValueError, "exceeds one page"):
            prompt_pages.compile_pages({}, {"7": "".join(chars[:limit+1])})

    def test_reused_queue_slot_rejects_stale_line(self):
        pages = {39: prompt_pages.Page(b"abc", ()), 292: prompt_pages.Page(b"abc", ())}
        queue = prompt_pages.Queue(pages)
        previous = queue.replace(13, 39, 0, 3)
        current = queue.replace(13, 292, 0, 3)
        self.assertIsNone(queue.lookup(13, previous, b"abc"))
        self.assertIsNone(queue.lookup(13, current, b"abd"))
        self.assertIs(queue.lookup(13, current, b"abc"), pages[292])
        self.assertIsNone(queue.replace(13, 258, 0, 1))
        self.assertIsNone(queue.lookup(13, current, b"abc"))
        with self.assertRaises(IndexError):
            queue.replace(14, 39, 0, 3)
        self.assertEqual(prompt_pages.check_splits(pages), 4)
