"""Package action-11 messages with a single shared table and per-map FNT pixels."""
import struct

from tools import tutorial
from tools.inspect_fonts import inspect_font
from tools.map_messages import index_maps
from tools.menu import pack_mix
from tools.pixel_font import glyph

TAG = b"TSZH-GRAD6FNT-v1"
SLOTS = tuple(n for n in range(128, 249) if n not in (133, 160, 176))
BANK = len(SLOTS) * 144


def mappings(groups, texts):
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
    codes = {name: {} for name in groups}
    free = {name: set(SLOTS) for name in groups}
    for char in sorted(shared, key=lambda c: (-len(shared[c]), c)):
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
    codes = mappings(groups, texts)
    chars = sorted(set().union(*(set(c) for c in codes.values())))
    if len(chars) < len(SLOTS) or len(groups) != 57:
        raise ValueError("Incomplete campaign catalog")
    template = tutorial.font_preview(base, dict(zip(chars, SLOTS)))
    if len(template) != 14796 + BANK or len(TAG) != 16:
        raise ValueError("Unexpected GRAD6FNT layout")
    offsets = {slot: i*144 for i, slot in enumerate(SLOTS)}
    directory = bytearray()
    pixels = bytearray()
    rows = tutorial.messages(table)
    for name, ids in groups.items():
        block = bytearray(BANK)
        for char, slot in codes[name].items():
            ink = b"".join(glyph(char)).replace(b"\xff", b"\x01")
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
    font = bytes(template[:-BANK]) + bytes(BANK) + TAG + directory + pixels
    actual = tutorial.messages(data)
    if actual != rows:
        raise ValueError("Unexpected tutorial table")
    for key, index in struct.iter_unpack("<16sI", directory):
        name = key.rstrip(b"\0").decode().removesuffix(".MAP")
        frames = inspect_font(font[:14796]+pixels[index*BANK:(index+1)*BANK], 0)
        for ident in groups[name]:
            raw = actual[str(ident).encode()]
            for slot, char in zip(raw, texts[str(ident)], strict=True):
                if char.isascii():
                    if slot != ord(char):
                        raise ValueError(f"ASCII mismatch on {name}")
                elif frames[slot] != (12, 0, 12, b"".join(glyph(char)).replace(b"\xff", b"\x01")):
                    raise ValueError(f"Incorrect glyph on {name} for message {ident}")
    return data, font


def build(game, out):
    groups = index_maps(game)
    data, font = assemble(groups, *tutorial.resources(game))
    (out/"TUTORIAL.INI").write_bytes(data)
    (out/"ecache98.mix").write_bytes(pack_mix({"GRAD6FNT.FNT": font}))
