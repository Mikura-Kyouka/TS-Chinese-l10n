import json
import unittest

from tools.paths import TRANSLATIONS

from tools.skirmish import SETUP, BUTTONS, TERRAIN, TERRAIN_ALIASES
from tools.skirmish import BLANK, NATIVE, PAGE_LABELS, RULES_DISPLAY, SINGLE, SYSTEM, SLOTS, load_labels, map_labels, unpack, windows_bytes


class DialogTests(unittest.TestCase):
    def test_preview_round_trip(self):
        labels = load_labels()
        slots, encoded = map_labels(labels, labels.keys())
        reverse = {v: k for k, v in slots.items()}
        for key, value in encoded.items():
            if key in NATIVE:
                self.assertEqual(value, labels[key])
                continue
            decoded = "".join(reverse[b] for b in value.encode("gbk"))
            self.assertEqual(decoded.rstrip(), labels[key])
        self.assertIn("dialog.148.0.65535", encoded)
        self.assertIn("dialog.180.24.1596", encoded)
        self.assertEqual(labels["string.148"], "简单")
        self.assertEqual(labels["dialog.181.1.1004"], "查看简报")
        self.assertEqual(labels["dialog.692.0.1"], "保存")

    def test_shared_glyphs_and_padding(self):
        slots, labels = map_labels({"dialog.180.1": "地基地", "dialog.180.2": "基地"})
        self.assertEqual(labels["dialog.180.1"].encode("gbk"),
                         bytes([slots["地"], slots["基"], slots["地"], BLANK]))
        self.assertEqual(labels["dialog.180.2"].encode("gbk"),
                         bytes([slots["基"], slots["地"]]))

    def test_capacity(self):
        chars = "".join(chr(0x4e00+i) for i in range(len(SLOTS)+1))
        slots, _ = map_labels({"dialog.180.1": chars[:-1]})
        self.assertEqual(slots[chars[71]], 247)
        self.assertEqual(slots[chars[72]], 129)
        with self.assertRaises(ValueError):
            map_labels({"dialog.180.1": chars})

    def test_options_controls(self):
        labels = load_labels()
        slots, encoded = map_labels(labels, labels)
        self.assertEqual(len(labels), 574)
        error = {k: v for k, v in labels.items() if k.startswith("dialog.247.")}
        self.assertEqual(len(error), 6)
        self.assertEqual(error["dialog.247.3.1153"], "关闭")
        for key, value in error.items():
            self.assertEqual(encoded[key], value)
        self.assertEqual(len(slots) - 1, 144)
        self.assertEqual(len(set(slots.values())), len(slots))
        self.assertTrue(all(n >= 33 for n in slots.values()))
        self.assertFalse(any(n < 128 and chr(n).isalnum() for n in slots.values()))
        self.assertEqual(labels["dialog.3003.4.65535"], "游戏速度")
        self.assertEqual(labels["dialog.184.4.65535"], "音效音量")
        self.assertEqual(labels["dialog.214.5.65535"], "语音音量")
        for key, value in encoded.items():
            self.assertEqual(windows_bytes(value), value.encode("gbk"), key)

    def test_multiplayer_reuses_existing_cells(self):
        labels = load_labels()
        extra = json.loads((TRANSLATIONS / "multiplayer.zh-CN.json").read_text("utf8"))
        old = {k: v for k, v in labels.items() if k not in extra and k not in PAGE_LABELS + SINGLE + SYSTEM + SETUP}
        self.assertEqual(len(old), 246)
        before, encoded = map_labels(old, old)
        after, combined = map_labels(labels, labels)
        self.assertEqual(before, after)
        self.assertEqual(encoded, {k: combined[k] for k in old})
        colors = [856, 694, 696, 699, 857, 858, 695, 859]
        self.assertEqual([combined[f"string.{i}"] for i in colors],
                         "金色 红色 蓝色 绿色 橙色 天蓝色 紫色 粉色".split())
        self.assertEqual(labels["dialog.112.5.1411"], "随机地图")
        self.assertEqual(labels["dialog.3002.0.1653"], labels["dialog.181.0.1653"])
        self.assertNotIn("dialog.206.3.1455", labels)
        self.assertNotIn("dialog.124.1.1456", labels)

    def test_terrain_preserves_existing_labels(self):
        labels = load_labels()
        previous = {k: v for k, v in labels.items() if k not in PAGE_LABELS + SINGLE + SYSTEM + SETUP}
        self.assertEqual(len(previous), 465)
        slots, encoded = map_labels(labels, labels)
        self.assertEqual(map_labels(previous, previous),
                         (slots, {k: encoded[k] for k in previous}))
        self.assertEqual(labels["dialog.107.37.1017"], "离子风暴")

    def test_rules_and_display(self):
        labels = load_labels()
        previous = {k: v for k, v in labels.items() if k not in RULES_DISPLAY + SINGLE + SYSTEM + SETUP}
        self.assertEqual(len(previous), 481)
        slots, encoded = map_labels(labels, labels)
        self.assertEqual(map_labels(previous, previous),
                         (slots, {k: encoded[k] for k in previous}))
        self.assertIn("超时", labels["dialog.217.2.1499"])
        self.assertNotIn("dialog.199.5.1446", labels)

    def test_single_player_messages(self):
        labels = load_labels()
        old = {k: v for k, v in labels.items() if k not in SINGLE + SYSTEM + SETUP}
        self.assertEqual(len(old), 490)
        slots, encoded = map_labels(labels, labels)
        self.assertEqual(map_labels(old, old), (slots, {k: encoded[k] for k in old}))
        self.assertNotIn("string.165", NATIVE)
        self.assertEqual([labels[f"string.{n}"] for n in (11, 12, 15)], ["是", "否", "取消"])
        self.assertIn("覆盖", labels["string.65"])
        self.assertIn("重新开始", labels["string.264"])
        self.assertTrue(set(SYSTEM) <= NATIVE)

    def test_setup_prompts(self):
        labels = load_labels()
        old = {k: v for k, v in labels.items() if k not in SETUP}
        slots, encoded = map_labels(labels, labels)
        self.assertEqual(map_labels(old, old), (slots, {k: encoded[k] for k in old}))
        self.assertEqual(len(BUTTONS), 4)
        for key, target in BUTTONS.items():
            self.assertEqual(encoded[key], encoded[target])
        self.assertEqual(len(SETUP), 41)
        self.assertEqual(set(TERRAIN_ALIASES.values()), set(TERRAIN))
        self.assertEqual(len(TERRAIN_ALIASES), 28)
        for key, target in TERRAIN_ALIASES.items():
            self.assertTrue(key.startswith(("dialog.110.", "dialog.101.")))
            self.assertEqual(encoded[key], encoded[target])
        self.assertEqual(labels["dialog.101.7.65535"], "地图宽度")
        self.assertEqual(labels["string.908"], "变异区")
        self.assertTrue(all(len(encoded[f"string.{n}"].encode("gbk")) == 4 for n in range(843, 847)))
        self.assertIn("请稍候", labels["dialog.232.1.1592"])

    def test_save_feedback(self):
        labels = load_labels()
        self.assertEqual([labels[f"string.{i}"] for i in (10, 293, 328)],
                         ["确定", "任务已保存", "正在保存任务，请稍候…"])
        old = {k: v for k, v in labels.items() if k not in {"string.10", "string.164", "string.293", "string.328"}}
        slots, encoded = map_labels(labels, labels)
        self.assertEqual(map_labels(old, old), (slots, {k: encoded[k] for k in old}))

    def test_keyboard_controls(self):
        labels = load_labels()
        self.assertEqual(labels["string.166"], "空位")
        self.assertEqual(labels["dialog.163.11.4294967295"], "快捷键设置")
        self.assertNotIn("dialog.163.7.1229", labels)
        for index in range(31, 39):
            self.assertEqual(labels[f"string.{index}"].count("%"), 1)
            self.assertIn("%2d" if index % 2 else "%d", labels[f"string.{index}"])

    def test_all_gbk_pairs(self):
        values = (*SLOTS, BLANK)
        self.assertEqual(len(set(values)), len(values))
        for a in values:
            for b in values:
                pair = bytes([a, b])
                self.assertEqual(pair.decode("gbk").encode("gbk"), pair)
                self.assertEqual(windows_bytes(pair.decode("gbk")), pair)

    def test_other_dialog(self):
        with self.assertRaises(ValueError):
            map_labels({"dialog.181.1": "基地"})

    def test_bad_sheet(self):
        with self.assertRaises(ValueError):
            unpack(bytes(128), 0)
