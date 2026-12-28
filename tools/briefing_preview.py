"""Build standalone 640x400 briefing layout proofs with the bundled face."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import zlib

from tools.missions import validate_briefing
from tools.paths import ROOT, TRANSLATIONS
from tools.pixel_font import glyph, pixel_mask

WIDTH, HEIGHT = 640, 400
LEFT, TOP, BOTTOM = 110, 60, 340
PITCH = 20
BODY = WIDTH - 2*LEFT
TERMS = json.loads((TRANSLATIONS / "terminology.zh-CN.json").read_text("utf8"))
PROTECTED = "|".join(re.escape(t) for t in sorted(TERMS.values(), key=len, reverse=True))
TOKEN = re.compile(
    r'(?:“[^”]{1,10}”|“*(?:特拉托斯|乌玛贡|奥克萨娜|杰克·麦克尼尔|麦克尼尔|布德罗|哈桑|凯恩|维加|所罗门|'
    rf'科迪亚克号|费城号|蒙托克号|塔西佗|泰伯利亚|{PROTECTED}|女妖战机|'
    r'变色龙间谍|幽灵追踪者|奥卡运输机|基地车|火风暴|[0-9]+ [座名处个]|[A-Za-z0-9]+|.))'
    r'[，、：！。”…·]*'
)


def wrap(text, columns):
    """Pack full and half cells without splitting protected tokens."""
    def width(value):
        return sum(len(glyph(c)[0]) for c in value)

    lines = []
    line = ""
    for token in TOKEN.findall(text):
        if width((line + token).rstrip()) > columns*12:
            if line.strip():
                lines.append(line)
            line = ""
        line = (line + token).lstrip()
        if width(line.rstrip()) > columns*12:
            raise ValueError(f"Token too wide: {token}")
    if line:
        lines.append(line)
    if len(lines) > 1:
        tokens = TOKEN.findall(lines[-2])
        while len(tokens) > 1 and width(lines[-1]) < min(72, columns*6):
            tail = tokens[-1] + lines[-1]
            if width(tail) > columns*12 or width("".join(tokens[:-1])) < 48:
                break
            tokens.pop()
            lines[-1] = tail
            lines[-2] = "".join(tokens)
    yield from (line.strip() for line in lines)


def layout(paragraphs):
    lines = []
    y = TOP
    for paragraph in paragraphs:
        for line in wrap(paragraph, BODY//12):
            lines.append((y, line))
            y += PITCH
        y += 6
    height = y - 6 - TOP
    if height > BOTTOM - TOP:
        raise ValueError("Briefing would overlap the resume area")
    offset = (BOTTOM - TOP - height)//2
    return [(y + offset, line) for y, line in lines]


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data)))


def backdrop(game, nod):
    if nod:
        name, offset, length = "sidecd02.mix", 4426420, 185128
        digest = "11bc7cb1006e14dae745224abe910a0479a12ea37d2181548d1c94fe085beee4"
    else:
        name, offset, length = "sidecd01.mix", 3676580, 243796
        digest = "5a9dcc6920b0a492ffd9607731ee53db8f116be613e6fc6f6956736718063573"
    with (game/name).open("rb") as source:
        source.seek(offset)
        data = source.read(length)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unsupported briefing backdrop in {name}")
    palette = [data[i:i+3] for i in range(length-768, length, 3)]
    stream = iter(data[128:-769])
    pixels = bytearray()
    for b in stream:
        if b >= 192:
            pixels.extend([next(stream)] * (b & 63))
        else:
            pixels.append(b)
    if len(pixels) != WIDTH*HEIGHT or data[-769] != 12:
        raise ValueError("Invalid indexed PCX")
    return [b"".join(palette[v] for v in pixels[i:i+WIDTH])
            for i in range(0, len(pixels), WIDTH)]


def render(ref, background, paragraphs):
    lines = layout(paragraphs)
    color = (253, 54, 54) if "NOD" in ref else (57, 221, 116)
    rows = [bytearray(row) for row in background]

    masks = [(y, pixel_mask(text)) for y, text in lines]
    # Center the block as a unit, keeping a common left edge on every line.
    x0 = LEFT + (BODY - max(len(ink[0]) for _, ink in masks))//2

    def label(ink, y, color):
        width = len(ink[0])
        if width > BODY or len(ink) >= PITCH:
            raise ValueError(f"{ref}: ink overflow at row {y}")
        y0 = y + (PITCH-len(ink))//2
        for dy, row in enumerate(ink):
            target = rows[y0+dy]
            for x, alpha in enumerate(row, x0):
                if alpha:
                    for i, component in enumerate(color, 3*x):
                        target[i] += (component-target[i])*alpha//255

    for y, ink in masks:
        label(ink, y+1, (0, 0, 0))
        label(ink, y, color)
    data = b"".join(b"\0"+row for row in rows)
    header = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(data)) + chunk(b"IEND", b""))


def build(game):
    backgrounds = {side: backdrop(game, side) for side in (False, True)}
    records = json.loads((ROOT/"local/missions.json").read_text(encoding="utf8"))
    translations = json.loads((TRANSLATIONS / "briefings.zh-CN.json").read_text(encoding="utf8"))
    out = ROOT/"local/briefings"
    out.mkdir(exist_ok=True)
    seen = set()
    for record in records.values():
        ref = record["briefing"]
        if ref in seen:
            continue
        paragraphs = translations[ref]
        validate_briefing(record["lines"], paragraphs)
        image = render(ref, backgrounds["NOD" in ref], paragraphs)
        (out/f"{ref}.png").write_bytes(image)
        seen.add(ref)
    if seen != translations.keys():
        raise ValueError("Rebuild the mission index")
    print(f"Rendered {len(seen)} briefing proofs in {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    build(parser.parse_args().game)
