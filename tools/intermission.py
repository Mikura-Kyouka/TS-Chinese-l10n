"""Offline FULLFNT3 page experiment. Never install the result in a game."""
import argparse
import json
import re
from pathlib import Path

from tools.briefing_probe import SLOTS, mapping, source, verify_frames, write_frames
from tools.missions import SOURCES
from tools.paths import TRANSLATIONS
from tools.ts_l10n import catalog, resources

BASE = [*range(768, 805), 854]
SCORE = [*range(17, 24), 263]
FIRE = [f"{side}BRIEF{i:02}" for side in ("GDI", "NOD") for i in range(2, 10)]


def pages():
    common = json.loads((TRANSLATIONS / "zh-CN.json").read_text("utf8"))
    extra = json.loads((TRANSLATIONS / "intermission.zh-CN.json").read_text("utf8"))
    if set(extra) != set(FIRE) | {f"string.{i}" for i in SCORE[1:] + [854]}:
        raise ValueError("Unexpected intermission keys")
    labels = common | extra
    result = {str(i): [labels[f"string.{i}"]] for i in BASE}
    result.update({key: [extra[key]] for key in FIRE})
    result["score"] = [labels[f"string.{i}"] for i in SCORE]
    return result


def check_assets(game):
    english = catalog(dict(resources(game / "Language.dll")))
    for i in BASE + SCORE:
        text = english[f"string.{i}"]
        if not text.strip() or "%" in text:
            raise ValueError(f"Check resource {i}")
    for index, expected in enumerate((list(map(str, BASE)), FIRE)):
        # source() authenticates the containing archive before reading its text.
        _, font = source(game, index)
        if index == 0:
            original = font
        data = (game / SOURCES[index][0]).read_bytes()
        start = data.index(b"TextRect=92,322,332,78")
        stop = data.index((b"; SOUND.INI", b"[Tutorial]")[index], start)
        data = data[start:stop]
        refs = re.findall(rb"(?im)^Description=([^\r\n]+)", data)
        if len(refs) != (62, 16)[index] or set(refs) != {k.encode("ascii") for k in expected}:
            raise ValueError("Unexpected map description set")
        for key in set(refs):
            if not key.isdigit() and b"[" + key + b"]\r\n1=" not in data:
                raise ValueError(key)
    return original


def header(slot):
    return 8 + 72 * (ord(slot) - 33)


def pool(original, texts):
    # Append pixels once per character. Save the three relocated frame headers
    # together, then restore every original entry before selecting a page.
    chars = sorted({c for group in texts.values() for s in group for c in s if not c.isascii()})
    font = bytearray(original)
    entries = {}
    for start in range(0, len(chars), len(SLOTS)):
        batch = dict(zip(chars[start:start + len(SLOTS)], SLOTS))
        font = write_frames(font, batch)
        for char, slot in batch.items():
            pos = header(slot)
            entries[char] = bytes(font[pos:pos+72])
            font[pos:pos+72] = original[pos:pos+72]
    return font, entries


def check_pages(original, texts):
    font, entries = pool(original, texts)
    peak = 0
    for name, lines in texts.items():
        codes = mapping(lines)
        inverse = str.maketrans({v: k for k, v in codes.items()})
        for line in lines:
            encoded = line.translate(str.maketrans(codes)).encode("latin1")
            if encoded.decode("latin1").translate(inverse) != line or b"\0" in encoded:
                raise ValueError(f"Invalid page encoding for {name}")
        peak = max(peak, len(codes))
        for char, slot in codes.items():
            pos = header(slot)
            font[pos:pos+72] = entries[char]
        verify_frames(font, codes)
        for slot in codes.values():
            pos = header(slot)
            font[pos:pos+72] = original[pos:pos+72]
        if font[:len(original)] != original:
            raise ValueError(f"Failed to restore {name}")
    return len(entries), peak, len(font) - len(original)


def check(game):
    original = check_assets(game)
    texts = pages()
    briefings = json.loads((TRANSLATIONS / "briefings.zh-CN.json").read_text("utf8"))
    for group in (texts, texts | briefings):
        count, peak, size = check_pages(original, group)
        print(f"{len(group)} pages, {count} glyphs, peak {peak}/{len(SLOTS)}, "
              f"{size} extra pixel bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    check(parser.parse_args().game)
