"""Experimental CP936 atlas for fixed dialog labels."""
import argparse
import ctypes
import hashlib
import json
import struct
from pathlib import Path

from menu import ROOT, mask, pack_mix
from ts_l10n import build, resources

ARCHIVE = "23431290b211cd039315095e1987f1c411ecd3b6440861c4874572c92e5f6b2a"
LANGUAGE = "ab40933f572103663900afb4a1d93ca31d8dcf05752a612ca2e6e4c0ebe660e6"
WIDTH, HEIGHT = 640, 160
BLANK = 248
PROFILE = ROOT / "dialog-preview.json"


def load_labels(profile=PROFILE):
    labels = {}
    for file, dialogs in json.loads(profile.read_text(encoding="utf8")).items():
        source = json.loads((ROOT / file).read_text(encoding="utf8"))
        for dialog in dialogs:
            if isinstance(dialog, int):
                prefix = f"dialog.{dialog}."
                subset = {k: v for k, v in source.items() if k.startswith(prefix)}
            elif dialog.startswith("string.") and dialog in source:
                subset = {dialog: source[dialog]}
            else:
                raise ValueError(f"Unknown selector {dialog}")
            if not subset or labels.keys() & subset.keys():
                raise ValueError(f"Missing or repeated dialog {dialog} in {file}")
            labels.update(subset)
    return labels


def map_labels(labels, allowed=None):
    if allowed is None:
        allowed = {key for key in labels if key.startswith("dialog.180.")}
    chars = dict.fromkeys("".join(labels.values()).replace(" ", ""))
    if len(chars) > 72:
        raise ValueError("Dialog preview exceeds 72 glyphs")
    slots = dict(zip(chars, range(176, BLANK)))
    slots[" "] = BLANK
    encoded = {}
    for key, label in labels.items():
        if key not in allowed or not label.strip():
            raise ValueError(key)
        raw = bytes(slots[ch] for ch in label)
        if len(raw) % 2:
            raw += bytes([BLANK])
        encoded[key] = raw.decode("gbk")
        if encoded[key].encode("gbk") != raw:
            raise ValueError(key)
    return slots, encoded


def unpack(data, pos):
    header = data[pos:pos+128]
    if (header[:4] != b"\x0a\x05\x01\x08" or header[65] != 1 or
            struct.unpack_from("<HH", header, 8) != (WIDTH-1, HEIGHT-1)):
        raise ValueError("Unexpected dialog PCX")
    pos += 128
    image = bytearray()
    while len(image) < WIDTH*HEIGHT:
        v = data[pos]
        pos += 1
        if v >= 192:
            image.extend([data[pos]] * (v & 63))
            pos += 1
        else:
            image.append(v)
    palette = data[pos:pos+769]
    if len(image) != WIDTH*HEIGHT or len(palette) != 769 or palette[0] != 12:
        raise ValueError("Invalid dialog PCX palette or image length")
    return header, image, palette


def make_sheet(data, offset, slots, mono):
    header, image, palette = unpack(data, offset)
    for ch, idx in slots.items():
        row, col = divmod(idx+1, 45)
        start = row*18*WIDTH + col*14
        for j in range(18):
            a = start+j*WIDTH
            image[a:a+14] = bytes([254 if mono else 0])*14
        if ch == " ":
            continue
        glyph = mask(ch, 12, 32, 32)
        if len(glyph) > 14 or len(glyph[0]) > 13:
            raise ValueError(f"Glyph too large: {ch}")
        for j, line in enumerate(glyph):
            for i, v in enumerate(line):
                if v >= 75:
                    image[start+(j+2)*WIDTH+i] = 255 if mono else (1 if v > 154 else 5)
    out = bytearray(header)
    for v in image:
        if v >= 192:
            out.append(193)
        out.append(v)
    out.extend(palette)
    if unpack(out, 0) != (header, image, palette):
        raise ValueError("PCX round trip failed")
    return bytes(out)


def generate(game):
    if ctypes.windll.kernel32.GetACP() != 936:
        raise ValueError("The preview requires Windows ACP 936")
    source = game/"Language.dll"
    data = (game/"TIBSUN.MIX").read_bytes()
    if (hashlib.sha256(data).hexdigest() != ARCHIVE or
            hashlib.sha256(source.read_bytes()).hexdigest() != LANGUAGE):
        raise ValueError("Use the supported English game as input")
    labels = load_labels()
    slots, encoded = map_labels(labels, labels.keys())
    package = pack_mix({
        "DLGSYSA.PCX": make_sheet(data, 27965480, slots, True),
        "DLGSYSI.PCX": make_sheet(data, 27941112, slots, False),
    })
    out = ROOT/"local"/"skirmish"
    if out.resolve() == game.resolve():
        raise ValueError("Use a separate input directory")
    out.mkdir(exist_ok=True, parents=True)
    build(source, dict(resources(source)), encoded, out/"Language.dll")
    (out/"ecache99.mix").write_bytes(package)
    print(f"{len(labels)} labels, {len(slots)-1} glyphs in {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    generate(parser.parse_args().game)
