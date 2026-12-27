import unittest

from campaigns import PROFILE, TABLES, titles, translate
from skirmish import load_labels, map_labels


class CampaignTests(unittest.TestCase):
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
                self.assertEqual(result, source.replace(b"Test", b"ABC \xb0"))
                with self.assertRaises(ValueError):
                    translate(source.replace(b".MAP", b".BAD") + tail, pairs, names, {})
