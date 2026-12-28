import unittest

from tools.preview import enable_composition


class PreviewTests(unittest.TestCase):
    def test_only_game_profile_changes(self):
        data = (b"[ddraw]\r\nnonexclusive=false\r\n[Game]\r\n"
                b"NonExclusive = false ; test\r\n[sun]\r\nnonexclusive=false")
        expected = data.replace(b"= false", b"= true")
        self.assertEqual(enable_composition(data), expected)
        self.assertEqual(enable_composition(expected), expected)
