import unittest

from campaigns import PROFILE, TABLES, encode_title, plan_shared_slots, titles, translate
from skirmish import BLANK, load_labels, map_labels, windows_bytes


class CampaignTests(unittest.TestCase):
    def test_shared_titles_preserve_all_dialog_bytes(self):
        labels = load_labels()
        original, _ = map_labels(labels, labels)
        names = titles()
        slots = plan_shared_slots(names)
        self.assertLessEqual(original.items(), slots.items())
        reverse = {b: c for c, b in slots.items()}
        self.assertEqual(len(reverse), len(slots))
        for name in names.values():
            raw = encode_title(name, slots)
            self.assertEqual(windows_bytes(raw.decode("gbk")), raw)
            self.assertEqual("".join(reverse.get(b, chr(b)) for b in raw if b != BLANK),
                             name)

    def test_shared_overflow(self):
        with self.assertRaises(ValueError):
            plan_shared_slots({"test": "".join(chr(0x5000+i) for i in range(50))})

    def test_pad_each_run_before_ascii_or_end(self):
        raw = encode_title("战 - GDI 战役战", {"战": 176, "役": 177})
        self.assertEqual(raw, b"\xb0\xa0 - GDI \xb0\xb1\xb0\xa0")

    def test_profile_preserves_dialog_codes(self):
        labels = load_labels(PROFILE)
        extra = "".join(c for name in titles().values() for c in name if not c.isascii())
        slots, encoded = map_labels(labels, labels, extra=extra)
        self.assertEqual(encoded, map_labels(labels, labels)[1])
        self.assertFalse(set(extra) - slots.keys())
        self.assertFalse(any(k.startswith("dialog.180.") for k in labels))

    def test_only_descriptions_change(self):
        for target, pairs in TABLES.items():
            with self.subTest(target=target):
                source = b"[Battles]\r\n"
                for i, (key, _) in enumerate(pairs, 1):
                    source += f"{i}={key}\r\n".encode()
                for key, scenario in pairs:
                    source += f"[{key}]\r\nScenario={scenario}.MAP\r\n".encode()
                    if target == "BATTLEFS.INI":
                        source += b"RequiredAddon=1\r\n"
                    source += b"Description=Test\r\n"
                tail = b";next" if target == "BATTLE.INI" else b"[Battles]"
                names = {key: "ABC 战" for key, _ in pairs}
                result = translate(source + tail, pairs, names, {"战": 176})
                self.assertEqual(result, source.replace(b"Test", b"ABC \xb0\xa0"))
                with self.assertRaises(ValueError):
                    translate(source.replace(b".MAP", b".BAD") + tail, pairs, names, {})
