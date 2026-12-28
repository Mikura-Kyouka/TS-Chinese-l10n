import struct
import unittest

from tools.menu import decode, encode, mask
from tools.menu import mix_id, pack_mix


class MenuTests(unittest.TestCase):
    def test_mix_layout(self):
        files = {"TB02LM-G.PCX": b"gray", "TB01NC.PCX": b"cyan"}
        data = pack_mix(files)
        self.assertEqual(struct.unpack_from("<IHI", data), (0, 2, 8))
        self.assertEqual(struct.unpack_from("<III", data, 10), (0xe199bf5e, 0, 4))
        self.assertEqual(struct.unpack_from("<III", data, 22), (0x3a020f49, 4, 4))
        self.assertEqual(data[34:], b"cyangray")
        self.assertEqual(mix_id("tb01nc.pcx"), 0xe199bf5e)

    def test_duplicate_identifier(self):
        with self.assertRaises(ValueError):
            pack_mix({"a": b"a", "A": b"b"})

    def test_rgb_planes_and_run_limits(self):
        for width in (1, 63, 64, 97, 140, 151, 312):
            rows = [[(i % 256, 192, 255) for i in range(width)],
                    [(0, 0, 0)] * width]
            self.assertEqual(decode(encode(rows)), rows)

    def test_reject_wrong_format(self):
        with self.assertRaises(ValueError):
            decode(bytes(128))

    def test_chinese_ink(self):
        a = mask("开始战役", 20, 312, 30)
        b = mask("载入任务", 20, 312, 30)
        self.assertNotEqual(a, b)
        self.assertGreater(len(a), 12)

    def test_reject_clipping(self):
        with self.assertRaises(ValueError):
            mask("开始战役" * 5, 20, 140, 25)


if __name__ == "__main__":
    unittest.main()
