"""Inspect bitmap font candidates in an English TIBSUN.MIX without modifying it."""
import argparse
from pathlib import Path
import re
import struct

from tools.paths import ROOT


def inspect_font(data, start):
    if start < 0 or start + 20 > len(data):
        raise ValueError("Truncated font header")
    size, version, info, offsets, widths, pixels, heights = struct.unpack_from("<7H", data, start)
    count = heights - widths
    if not (version == 2 and info == 14 and offsets == 20 and 0 < count <= 256
            and widths == offsets + 2 * count and pixels == heights + 2 * count
            and pixels < size <= len(data) - start):
        raise ValueError("Invalid font layout")
    block = memoryview(data)[start:start+size]
    if not (0 < block[18] <= 64 and 0 < block[19] <= 64):
        raise ValueError("Invalid font dimensions")
    glyphs = []
    for index in range(count):
        pos = pixels + struct.unpack_from("<H", block, offsets + index*2)[0]
        width = block[widths + index]
        top, height = block[heights + index*2:heights + index*2 + 2]
        if pos + width*height > size:
            raise ValueError("Glyph outside font block")
        glyphs.append((width, top, height, block[pos:pos+width*height]))
    return glyphs


def candidates(data):
    for match in re.finditer(rb"\x02\x00\x0e\x00\x14\x00", data):
        start = match.start() - 2
        if start >= 0 and start + 20 <= len(data):
            try:
                yield start, inspect_font(data, start)
            except ValueError:
                continue


def atlas(glyphs):
    # Sixteen columns, indexed by byte. Brightness distinguishes palette indices.
    dx = max(g[0] for g in glyphs) + 2
    dy = max(g[1]+g[2] for g in glyphs) + 2
    w, h = dx*16, dy*((len(glyphs)+15)//16)
    buf = bytearray(w*h)
    for i, (width, top, height, samples) in enumerate(glyphs):
        for y in range(height):
            pos = (i//16*dy+top+y+1)*w + i%16*dx + 1
            row = samples[y*width:(y+1)*width]
            buf[pos:pos+width] = bytes(0 if not v else max(48, 255-65*(v-1)) for v in row)
    return f"P5\n{w} {h}\n255\n".encode() + buf


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    game = parser.parse_args().game
    out = ROOT / "local" / "atlases"
    out.mkdir(parents=True, exist_ok=True)
    for offset, glyphs in candidates((game / "TIBSUN.MIX").read_bytes()):
        path = out / f"{offset}.pgm"
        path.write_bytes(atlas(glyphs))
        print(f"{path.name}: {len(glyphs)} slots")
