import unittest

from tools.campaigns import TABLES, titles, translate


class CampaignTests(unittest.TestCase):
    def test_titles_use_native_gbk(self):
        for name in titles().values():
            self.assertEqual(name.encode("gbk").decode("gbk"), name)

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
                result = translate(source + tail, pairs, names)
                self.assertEqual(result, source.replace(b"Test", "ABC 战".encode("gbk")))
                with self.assertRaises(ValueError):
                    translate(source.replace(b".MAP", b".BAD") + tail, pairs, names)
