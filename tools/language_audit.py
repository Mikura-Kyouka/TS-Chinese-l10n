"""Compare a prepared private Language.dll against the supported English resources."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re

from tools import skirmish, tutorial_live
from tools.paths import CONFIG, ROOT, TRANSLATIONS
from tools.score_preview import CALLERS
from tools.ts_l10n import catalog, resources


def classify(key, text, routed):
    if key in skirmish.SINGLE:
        return "新增单人提示"
    if key in skirmish.SYSTEM:
        return "新增系统提示"
    if key in routed:
        return "另有游戏内绘制路径"
    if not re.search("[a-zA-Z]", text):
        return "无英文字母"
    if key.startswith("dialog."):
        if re.fullmatch(r"(Slider|Progress|HotKey)\d+|Msg|Button \d+", text):
            return "疑似控件占位符"
        dialog = int(key.split(".")[1])
        if dialog in (226, 3004):
            return "主菜单另有图片路径"
        if dialog in (124, 208, 209, 210, 222, 247):
            return "待查弹窗及备用界面"
        return "其他对话框"
    ident = int(key.split(".")[1])
    if ident in (2, 3, 4, 5, 8, 9, 25, 26, 128, 129, 130, 131, 137, 138, 167, 168,
                 249, 255, 256, 257, 259, 260, 261, 262, 682, 683, 684, 687):
        return "待查战场及格式化文字"
    if ident in (*range(818, 825), 848):
        return "待查进度提示"
    if 920 <= ident <= 971 or 1004 <= ident <= 1037:
        return "地图及规则候选"
    return "其他字符串"


def compare(game, prepared):
    source = game / "Language.dll"
    if hashlib.sha256(source.read_bytes()).hexdigest() != skirmish.LANGUAGE:
        raise ValueError("Expected EA 2.03 Language.dll")
    before = catalog(dict(resources(source)))
    after = catalog(dict(resources(prepared / "Language.dll")))
    labels = skirmish.load_labels()
    _, expected = skirmish.map_labels(labels, labels)
    expected.update(tutorial_live.weather()[1])
    if before.keys() != after.keys() or after != before | expected:
        raise ValueError("Unexpected changes to Language.dll")
    routed = {f"string.{n}" for n in CALLERS}
    for path in (CONFIG / "region-keys.json", TRANSLATIONS / "hover.zh-CN.json",
                 TRANSLATIONS / "sidebar-status.zh-CN.json"):
        routed.update("string." + n for n in json.loads(path.read_text("utf8")))
    rows = []
    for key, original in before.items():
        if key in skirmish.SINGLE + skirmish.SYSTEM:
            if re.findall(r"%.", original) != re.findall(r"%.", labels[key]):
                raise ValueError("Format mismatch: " + key)
        elif original != after[key]:
            continue
        rows.append((classify(key, original, routed), key, original, labels.get(key, "")))
    return sorted(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("prepared", type=Path)
    args = parser.parse_args()
    rows = compare(args.game, args.prepared)
    target = ROOT / "local/language-review.tsv"
    target.parent.mkdir(exist_ok=True)
    with target.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t")
        writer.writerow(("分类", "资源 ID", "英文原文", "本批译文"))
        for row in rows:
            writer.writerow([s.replace("\r", "\\r").replace("\n", "\\n") for s in row])
    print(target, Counter(row[0] for row in rows))


if __name__ == "__main__":
    main()
