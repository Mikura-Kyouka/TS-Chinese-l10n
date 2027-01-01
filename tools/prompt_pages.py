"""Read-only EA 2.03 audit and per-message GRAD6FNT experiment."""
import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import struct

from tools import map_messages, tutorial, tutorial_live as live
from tools.inspect_fonts import inspect_font
from tools.install import GAME_HASH
from tools.paths import CONFIG


@dataclass(frozen=True)
class Page:
    text: bytes
    # Each binding pairs an extended byte with an index in the shared pool.
    bindings: tuple[tuple[int, int], ...]

    def materialize(self, template, pool):
        # A queued line owns its pixels. Never edit the map's active font.
        font = bytearray(template)
        for slot, index in self.bindings:
            offset = 14796 + live.SLOTS.index(slot)*144
            font[offset:offset+144] = pool[index]
        return bytes(font)


@dataclass(frozen=True)
class Line:
    ident: int
    text: bytes


class Queue:
    """Model the 14 native buffers. An owner changes even for identical bytes."""

    def __init__(self, pages):
        self.pages = pages
        self.lines = [None] * 14

    def replace(self, slot, ident, start, end):
        if not 0 <= slot < len(self.lines):
            raise IndexError(slot)
        self.lines[slot] = None
        page = self.pages.get(ident)
        if page is None or not 0 <= start < end <= len(page.text):
            return None
        line = Line(ident, page.text[start:end])
        self.lines[slot] = line
        return line

    def lookup(self, slot, owner, visible):
        if owner is None or not 0 <= slot < len(self.lines):
            return None
        if self.lines[slot] is not owner or owner.text != visible:
            return None
        return self.pages[owner.ident]


def compile_pages(groups, texts):
    reserved, _ = live.weather()
    maps = live.mappings(groups, texts, reserved)
    indices = {}
    pages = {}
    for key, text in texts.items():
        ident = int(key)
        used = sorted(set(c for c in text if not c.isascii()) - reserved.keys())
        owners = [maps[name] for name, ids in groups.items() if ident in ids]
        if owners:
            # Match every existing on-disk encoding, including shared IDs.
            codes = {c: owners[0][c] for c in used}
            if any(m[c] != codes[c] for m in owners for c in used):
                raise ValueError(f"Inconsistent slots for prompt {key}")
        else:
            free = [s for s in live.SLOTS if s not in reserved.values()]
            if len(used) > len(free):
                raise ValueError(f"Prompt {key} exceeds one page")
            codes = dict(zip(used, free))
        bindings = tuple((codes[c], indices.setdefault(c, len(indices))) for c in used)
        encoded = text.translate(str.maketrans(reserved | codes)).encode("latin1")
        if not encoded or len(encoded) > 160 or b"\0" in encoded:
            raise ValueError(f"Invalid message length for {key}")
        pages[ident] = Page(encoded, bindings)
    return pages, tuple(live.prompt_ink(c) for c in indices)


def check_dispatch(game):
    exe = (game / "Game.exe").read_bytes()
    if hashlib.sha256(exe).hexdigest() != GAME_HASH:
        raise ValueError("Expected EA freeware 2.03")
    # The switch subtracts one from the action number, then accepts 0..104.
    if not exe.startswith(bytes.fromhex("8b561c4a83fa68"), 0x219134):
        raise ValueError("Unexpected action range")
    if not exe.startswith(bytes.fromhex("ff2495d4a96100"), 0x219141):
        raise ValueError("Unexpected action dispatch")
    handlers = struct.unpack_from("<105I", exe, 0x21A9D4)
    if [i+1 for i, addr in enumerate(handlers) if addr == 0x619943] != [11]:
        raise ValueError("Review tutorial action aliases")
    if not exe.startswith(bytes.fromhex("8b46408d4c241051b940247e00"), 0x219943):
        raise ValueError("Unexpected tutorial lookup")
    if not exe.startswith(struct.pack("<Bi", 0xE8, 0x572FE0-0x619999), 0x219994):
        raise ValueError("Unexpected message queue call")
    for offset, pattern in [(0x173331, "83f80e"), (0x17339A, "895530"),
                            (0x17343B, "e8a0fbffff"), (0x24D17E, "8b5630"),
                            (0x24D187, "e8c478e2ff")]:
        if not exe.startswith(bytes.fromhex(pattern), offset):
            raise ValueError("Unexpected queue storage, wrapping or drawing")


def check_splits(pages):
    queue = Queue(pages)
    count = 0
    for ident, page in pages.items():
        for split in range(1, len(page.text)):
            slot = count % len(queue.lines)
            other = (slot+1) % len(queue.lines)
            old = queue.lines[slot]
            first = queue.replace(slot, ident, 0, split)
            last = queue.replace(other, ident, split, len(page.text))
            if (queue.lookup(other, last, page.text[split:]) is not page
                    or queue.lookup(slot, first, page.text[:split]) is not page
                    or (old is not None and queue.lookup(slot, old, old.text) is not None)):
                raise ValueError(f"Prompt {ident} lost line ownership at {split}")
            count += 1
    return count


def verify(game):
    check_dispatch(game)
    groups = map_messages.index_maps(game)
    if groups != json.loads((CONFIG / "campaign-prompts.json").read_text("utf8")):
        raise ValueError("Campaign prompt index differs")
    texts, table, base = tutorial.resources(game)
    original = tutorial.messages(table)
    assigned = set().union(*groups.values())
    data, font = live.assemble(groups, texts, table, base)
    shipped = tutorial.messages(data)
    pages, pool = compile_pages(groups, texts)
    template = font[:14796+live.BANK]
    initial = inspect_font(template, 0)
    reserved = live.weather()[0]
    untouched = set(range(len(initial))) - set(live.SLOTS) | set(reserved.values())
    if original.keys() != shipped.keys():
        raise ValueError("Prompt inventory changed")
    for key, value in original.items():
        if int(key) not in assigned and shipped[key] != value:
            raise ValueError(f"Unexpected translation for {key}")
    for ident, page in pages.items():
        if ident in assigned and shipped[str(ident).encode()] != page.text:
            raise ValueError(f"Changed encoding for {ident}")
        frames = inspect_font(page.materialize(template, pool), 0)
        if any(frames[s] != initial[s] for s in untouched):
            raise ValueError(f"Protected glyph changed for {ident}")
        for c, slot in zip(texts[str(ident)], page.text, strict=True):
            if c.isascii():
                if slot != ord(c):
                    raise ValueError(ident)
            elif frames[slot] != (12, 0, 12, live.prompt_ink(c)):
                raise ValueError(f"Incorrect pixels for {ident}")
    unassigned = pages.keys() - assigned
    overflow = {}
    for name, codes in live.mappings(groups, texts, reserved).items():
        count = sum(len(set(codes) | {c for c in texts[str(i)] if not c.isascii()})
                    > len(live.SLOTS) for i in unassigned)
        if count:
            overflow[name] = count
    print(f"{len(groups)} maps, {len(assigned)} assigned, {len(unassigned)} unassigned")
    print(f"{check_splits(pages)} simulated two-line splits with buffer reuse")
    print(f"{len(pages)} verified pages, {len(pool)} shared glyphs + {len(reserved)} reserved, "
          f"peak {max(len(p.bindings) for p in pages.values()) + len(reserved)} slots")
    print("Hypothetical single additions exceeding the map budget:", overflow)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    verify(parser.parse_args().game)
