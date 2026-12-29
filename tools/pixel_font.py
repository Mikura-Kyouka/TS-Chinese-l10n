"""Read the pinned Fusion Pixel BDF without installing or scaling it."""
from functools import lru_cache
import hashlib

from tools.paths import ROOT

FONT = ROOT / "fonts/fusion-pixel/fusion-pixel-12px-monospaced-zh_hans.bdf"
DIGEST = "fce624869a7ddc228b45173d8a9f9a3a7a7f3e86ad8008d23d5611218d608f08"
HEIGHT = 12
ASCENT = 10


@lru_cache(maxsize=2)
def index(sidebar=False):
    path = FONT.with_name("fusion-pixel-10px-monospaced-zh_hans.bdf") if sidebar else FONT
    digest = "6b74cde56dd6be78b6bba67a4b839b5c5afd10bb231d73158b49359389f57060" if sidebar else DIGEST
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected Fusion Pixel BDF")
    blocks = data.split(b"\nENCODING ")[1:]
    return {int(b.partition(b"\n")[0]): b for b in blocks}


@lru_cache(maxsize=2048)
def glyph(char, sidebar=False):
    block = index(sidebar).get(ord(char))
    if block is None:
        raise ValueError(f"Missing glyph U+{ord(char):04X}")
    lines = block.splitlines()
    advance = int(lines[2].split()[1])
    width, height, left, bottom = map(int, lines[3].split()[1:])
    cell = 10 if sidebar else HEIGHT
    top = (9 if sidebar else ASCENT) - bottom - height
    if not (0 <= left <= left+width <= advance and 0 <= top <= top+height <= cell):
        raise ValueError(f"Glyph outside its cell: {char}")
    rows = [bytearray(advance) for _ in range(cell)]
    for y in range(height):
        bits = lines[5+y]
        value = int(bits, 16)
        for x in range(width):
            if value & (1 << (4*len(bits)-1-x)):
                rows[top+y][left+x] = 255
    return tuple(map(bytes, rows))


def pixel_mask(text):
    return [b"".join(row) for row in zip(*(glyph(c) for c in text))]
