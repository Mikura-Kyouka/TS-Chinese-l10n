"""Build loose Chinese menu PCX files from a known English GMENU.MIX."""
import argparse
import atexit
from functools import lru_cache
import configparser
import ctypes as c
import hashlib
import json
from pathlib import Path
import struct
import zlib

from tools.paths import ROOT, TRANSLATIONS

DIGEST = "52ffd2e6c92799576dbb78857885e75d45723c8fcf7de8001e72908a8750e728"
# Offsets for the three unlabelled RGB backdrops in this exact build.
BACKGROUNDS = {"MainMenu": 5228, "Firestorm": 527180, "TiberianSun": 1883756}


def decode(data, pos=0):
    if data[pos:pos+4] != b"\x0a\x05\x01\x08" or data[pos+65] != 3:
        raise ValueError("Expected 24-bit PCX")
    x, y = struct.unpack_from("<HH", data, pos+8)
    stride, = struct.unpack_from("<H", data, pos+66)
    pos += 128
    rows = []
    for _ in range(y+1):
        raw = bytearray()
        while len(raw) < stride*3:
            value = data[pos]
            pos += 1
            if value >= 192:
                raw.extend([data[pos]] * (value & 63))
                pos += 1
            else:
                raw.append(value)
        if len(raw) != stride*3 or stride < x+1:
            raise ValueError("Invalid PCX row")
        rows.append(list(zip(*(raw[i*stride:i*stride+x+1] for i in range(3)))))
    return rows


def encode(rows):
    w, h = len(rows[0]), len(rows)
    buf = bytearray(128)
    struct.pack_into("<4B4H2H", buf, 0, 10, 5, 1, 8, 0, 0, w-1, h-1, w, h)
    # The game uses unpadded planes even for odd-width buttons.
    struct.pack_into("<BHH", buf, 65, 3, w, 1)
    for row in rows:
        for channel in zip(*row):
            i = 0
            while i < w:
                j = i+1
                while j < min(w, i+63) and channel[j] == channel[i]:
                    j += 1
                if j-i > 1 or channel[i] >= 192:
                    buf.append(192 | (j-i))
                buf.append(channel[i])
                i = j
    return bytes(buf)


FONT = ROOT / "fonts" / "SourceHanSansCN-Bold.otf"
FAMILY = "Source Han Sans CN"


@lru_cache(maxsize=1)
def load_font():
    """Register the bundled face only in this process."""
    g = c.WinDLL("gdi32")
    data = FONT.read_bytes()
    count = c.c_uint()
    g.AddFontMemResourceEx.restype = c.c_void_p
    handle = g.AddFontMemResourceEx(data, len(data), None, c.byref(count))
    if not handle:
        raise RuntimeError(f'Cannot load {FONT}')
    atexit.register(g.RemoveFontMemResourceEx, c.c_void_p(handle))


def mask(text, size, width, height):
    """Render white type on black at 3x, crop by ink and area-sample."""
    load_font()
    g = c.WinDLL("gdi32")
    ptr = c.c_void_p
    for name in ("CreateCompatibleDC", "CreateDIBSection", "CreateFontW", "SelectObject"):
        getattr(g, name).restype = ptr
    dc = ptr(g.CreateCompatibleDC(None))
    w, h = width*3, height*3
    info = struct.pack("<IiiHH24x", 40, w, -h, 1, 32)
    bits = ptr()
    bmp = ptr(g.CreateDIBSection(dc, info, 0, c.byref(bits), None, 0))
    font = ptr(g.CreateFontW(-size*3, 0, 0, 0, 700, 0, 0, 0, 134, 0, 0, 4, 0, FAMILY))
    try:
        if not (dc and bmp and bits and font):
            raise RuntimeError("GDI allocation failed")
        g.SelectObject(dc, bmp)
        g.SelectObject(dc, font)
        face = c.create_unicode_buffer(64)
        g.GetTextFaceW(dc, len(face), face)
        if face.value not in (FAMILY, "思源黑体 CN"):
            raise RuntimeError(f"Unexpected font substitution: {face.value}")
        glyphs = (c.c_ushort * len(text))()
        result = g.GetGlyphIndicesW(dc, text, len(text), glyphs, 1)
        if result != len(text) or 65535 in glyphs:
            raise ValueError(f"Missing glyph in {text!r}")
        g.SetTextColor(dc, 0xffffff)
        g.SetBkMode(dc, 1)
        rect = (c.c_int*4)(0, 0, w, h)
        if not c.windll.user32.DrawTextW(dc, text, -1, rect, 1 | 4 | 32 | 2048):
            raise ValueError(text)
        g.GdiFlush()
        raw = c.string_at(bits, w*h*4)[::4]
    finally:
        g.DeleteDC(dc)
        g.DeleteObject(font)
        g.DeleteObject(bmp)
    ink = [divmod(i, w) for i, a in enumerate(raw) if a]
    ys, xs = zip(*ink)
    left, top = min(xs), min(ys)
    if left < 3 or top < 3 or max(xs) >= w-3 or max(ys) >= h-3:
        raise ValueError(f"Text does not fit: {text}")
    return [[sum(sum(raw[p+j*w:p+j*w+3]) for j in range(3))//9
             for p in range(y*w+left, y*w+max(xs)+1, 3)]
            for y in range(top, max(ys)+1, 3)]


def layers(w, h, label, back):
    lines = label.splitlines()
    for i, line in enumerate(lines):
        glyph = mask(line, 20 if w >= 300 else 18, w, h)
        x0 = 7 if back else (w-len(glyph[0]))//2
        y0 = (h-len(glyph))//2 + (2*i+1-len(lines))*11
        ink = {(x0+x, y0+y): a for y, row in enumerate(glyph) for x, a in enumerate(row) if a}
        shade = {}
        for (x, y), alpha in ink.items():
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    weight = max(0, min(255, 310-17*(dx*dx+dy*dy)))
                    key = x+dx, y+dy
                    shade[key] = max(shade.get(key, 0), alpha*weight//255)
        for (x, y), a in shade.items():
            if 0 <= x < w and 0 <= y < h:
                yield x, y, a, ink.get((x, y), 0)


def draw(rows, label, color, back):
    for x, y, a, t in layers(len(rows[0]), len(rows), label, back):
        rows[y][x] = tuple((v*(255-a)*(255-t)//255 + c*t)//255
                           for v, c in zip(rows[y][x], color))


def mix_id(name):
    """Westwood TS filename CRC with the final partial word padded."""
    raw = name.upper().encode("ascii")
    tail = len(raw) % 4
    if tail:
        raw += bytes([tail]) + bytes([raw[-tail]]) * (3-tail)
    return zlib.crc32(raw)


def pack_mix(files):
    entries = sorted(((mix_id(name), data) for name, data in files.items()),
                     key=lambda entry: entry[0] ^ 0x80000000)
    if len({key for key, _ in entries}) != len(entries):
        raise ValueError("Duplicate MIX identifier")
    index = bytearray()
    body = bytearray()
    for key, data in entries:
        index.extend(struct.pack("<III", key, len(body), len(data)))
        body.extend(data)
    return struct.pack("<IHI", 0, len(entries), len(body)) + index + body


def build(game):
    data = (game/"GMENU.MIX").read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unsupported English GMENU.MIX")
    menu = configparser.ConfigParser()
    menu.read_string(data[data.index(b"[MainMenu]"):data.index(b"[MainMenu]", 800)].decode("ascii"))
    labels = json.loads((TRANSLATIONS / "menu.zh-CN.json").read_text(encoding="utf-8"))
    out = ROOT/"local"/"menu"
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for group, pos in BACKGROUNDS.items():
        bg = decode(data, pos)
        for key, label in labels.items():
            if group+key not in menu:
                continue
            item = menu[group+key]
            x, y = map(int, item["Origin"].split(","))
            _, _, w, h = map(int, item["ActiveRect"].split(","))
            w, h = {(96, 80): (97, 79), (150, 58): (151, 58), (140, 24): (140, 25)}.get((w, h), (w, h))
            normal = (60, 235, 255)
            if group == "MainMenu":
                normal = (255, 178, 68)
            elif key == "Back":
                normal = (100, 255, 90)
            for state, color in (("Image", normal), ("Highlighted", (255, 255, 255)), ("Disabled", (142, 153, 156))):
                if state not in item:
                    continue
                rows = [row[x:x+w] for row in bg[y:y+h]]
                draw(rows, label, color, key == "Back")
                pcx = encode(rows)
                if decode(pcx) != rows:
                    raise ValueError(item[state])
                files[item[state].upper()+".PCX"] = pcx
    count = len(files)
    if count != 44:
        raise ValueError(f"Expected 44 button states, got {count}")
    for name, payload in files.items():
        (out/name).write_bytes(payload)
    package = out.parent / "expand99.mix"
    package.write_bytes(pack_mix(files))
    print(f"Built {package}")
    print(f"Verified {count} PCX files in {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    build(parser.parse_args().game)
