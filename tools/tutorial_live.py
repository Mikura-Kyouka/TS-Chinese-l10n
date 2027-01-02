"""Package action-11 messages with a single shared table and per-map FNT pixels."""
import json
import struct
from functools import lru_cache

from tools import tutorial
from tools.inspect_fonts import inspect_font
from tools.map_messages import index_maps
from tools.menu import pack_mix
from tools.pixel_font import glyph
from tools.paths import TRANSLATIONS

TAG = b"TSZH-GRAD6FNT-v1"
SLOTS = tuple(n for n in range(128, 249) if n not in (133, 160, 176))
BANK = len(SLOTS) * 144


@lru_cache(maxsize=2048)
def prompt_ink(char):
    rows = glyph(char)
    if any(rows[0]):
        raise ValueError(f"Cannot lift prompt glyph without clipping: {char}")
    ink = b"".join(rows[1:] + rows[:1]).replace(b"\xff", b"\x01")
    # GRAD6FNT uses 3 for the rim and 2 for the lower-right shadow.
    # Expand only original strokes, never another edge or an adjacent cell.
    pixels = bytearray(ink)
    for i, stroke in enumerate(ink):
        if not stroke:
            continue
        y, x = divmod(i, 12)
        for row in range(max(0, y-1), min(12, y+2)):
            for col in range(max(0, x-1), min(12, x+2)):
                pos = row*12 + col
                if not ink[pos]:
                    if row >= y and col >= x:
                        pixels[pos] = 2
                    elif not pixels[pos]:
                        pixels[pos] = 3
    return bytes(pixels)


def align_ascii(font):
    # Preserve the original bitmap, width and descenders. GRAD6FNT has
    # one free row below its deepest printable ASCII character.
    heights = struct.unpack_from("<H", font, 12)[0]
    for slot in range(33, 127):
        pos = heights + 2*slot
        if font[pos] + font[pos+1] >= 12:
            raise ValueError("No spare row in GRAD6FNT")
        font[pos] += 1


def weather():
    labels = json.loads((TRANSLATIONS / "weather.zh-CN.json").read_text(encoding="utf8"))
    if set(labels) != {"string.685", "string.686", "string.255"}:
        raise ValueError("Unexpected weather resources")
    chars = list(dict.fromkeys("".join(labels.values())))
    slots = dict(zip(chars, (n for n in SLOTS if n > 128)))
    encoded = {k: bytes(slots[c] for c in v).decode("gbk") for k, v in labels.items()}
    return slots, encoded


def mappings(groups, texts, reserved=None):
    # One message ID has one on-disk value. Assign its characters to the
    # same slots on every map using it before filling map-local slots.
    users = {}
    for name, ids in groups.items():
        for ident in ids:
            users.setdefault(ident, set()).add(name)
    shared = {}
    for ident, names in users.items():
        if len(names) > 1:
            for char in texts[str(ident)]:
                if not char.isascii():
                    shared.setdefault(char, set()).update(names)
    reserved = reserved or {}
    codes = {name: dict(reserved) for name in groups}
    free = {name: set(SLOTS).difference(reserved.values()) for name in groups}
    for char in sorted(shared, key=lambda c: (-len(shared[c]), c)):
        if char in reserved:
            continue
        names = shared[char]
        choices = set.intersection(*(free[name] for name in names))
        if not choices:
            raise ValueError(f"Shared slot overflow for {char}")
        slot = min(choices)
        for name in names:
            codes[name][char] = slot
            free[name].remove(slot)
    for name, ids in groups.items():
        slots = iter(sorted(free[name]))
        for ident in ids:
            for char in texts[str(ident)]:
                if char.isascii() or char in codes[name]:
                    continue
                slot = next(slots, None)
                if slot is None:
                    raise ValueError(f"Slot overflow on {name}")
                codes[name][char] = slot
    return codes


def assemble(groups, texts, table, base):
    reserved, _ = weather()
    codes = mappings(groups, texts, reserved)
    chars = sorted(set().union(*(set(c) for c in codes.values())))
    if len(chars) < len(SLOTS) or len(groups) != 57:
        raise ValueError("Incomplete campaign catalog")
    template = tutorial.font_preview(base, dict(zip(chars, SLOTS)))
    align_ascii(template)
    if len(template) != 14796 + BANK or len(TAG) != 16:
        raise ValueError("Unexpected GRAD6FNT layout")
    offsets = {slot: i*144 for i, slot in enumerate(SLOTS)}
    directory = bytearray()
    pixels = bytearray()
    rows = tutorial.messages(table)
    # Global warnings can arrive before the first campaign bank is selected.
    initial = bytearray(BANK)
    for char, slot in reserved.items():
        ink = prompt_ink(char)
        if len(ink) != 144:
            raise ValueError(char)
        start = offsets[slot]
        initial[start:start+144] = ink
    for name, ids in groups.items():
        block = initial.copy()
        for char, slot in codes[name].items():
            if char in reserved:
                continue
            ink = prompt_ink(char)
            if len(ink) != 144:
                raise ValueError(char)
            start = offsets[slot]
            block[start:start+144] = ink
        directory.extend(struct.pack("<16sI", (name+".MAP").encode(), len(pixels)//BANK))
        pixels.extend(block)
        for ident in ids:
            rows[str(ident).encode()] = bytes(ord(c) if c.isascii() else codes[name][c]
                                              for c in texts[str(ident)])
    lines = table.split(b"\r\n")
    for i, line in enumerate(lines):
        key = line.partition(b"=")[0]
        if key in rows:
            lines[i] = key+b"="+rows[key]
    data = b"\r\n".join(lines)
    font = bytes(template[:-BANK]) + initial + TAG + directory + pixels
    initial_frames = inspect_font(font[:14796+BANK], 0)
    for char, slot in reserved.items():
        if initial_frames[slot] != (12, 0, 12, prompt_ink(char)):
            raise ValueError("Missing initial warning glyph")
    actual = tutorial.messages(data)
    if actual != rows:
        raise ValueError("Unexpected tutorial table")
    for key, index in struct.iter_unpack("<16sI", directory):
        name = key.rstrip(b"\0").decode().removesuffix(".MAP")
        frames = inspect_font(font[:14796]+pixels[index*BANK:(index+1)*BANK], 0)
        for char, slot in reserved.items():
            if frames[slot] != (12, 0, 12, prompt_ink(char)):
                raise ValueError(f"Incorrect weather glyph on {name}")
        for ident in groups[name]:
            raw = actual[str(ident).encode()]
            for slot, char in zip(raw, texts[str(ident)], strict=True):
                if char.isascii():
                    if slot != ord(char):
                        raise ValueError(f"ASCII mismatch on {name}")
                elif frames[slot] != (12, 0, 12, prompt_ink(char)):
                    raise ValueError(f"Incorrect glyph on {name} for message {ident}")
    return data, font


def build(game, out):
    groups = index_maps(game)
    data, font = assemble(groups, *tutorial.resources(game))
    (out/"TUTORIAL.INI").write_bytes(data)
    (out/"ecache98.mix").write_bytes(pack_mix({"GRAD6FNT.FNT": font}))
