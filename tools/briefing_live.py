"""Prepare map-specific briefing pixels for the native FULLFNT3 renderer."""
import json
import struct

from tools import briefing_probe as probe, campaigns, skirmish, tutorial_live
from tools.missions import parse, localize_titles
from tools.paths import TRANSLATIONS

TAG = b"TSZH-FULLFNT3-v1"
BANK = len(probe.SLOTS) * 3 * 12 * 12


def header(original, tables):
    # All non-ASCII tiles share the same dimensions. Populate every frame
    # descriptor even if the longest translation later needs fewer slots.
    chars = sorted(set().union(*(set(t) for t in tables)))
    if len(chars) < len(probe.SLOTS):
        raise ValueError("Too few distinct glyphs for the template")
    return probe.replace_frames(original, dict(zip(chars, probe.SLOTS)))[:len(original)]


def build(game, out, *, dialog_files=None):
    texts = json.loads((TRANSLATIONS / "briefings.zh-CN.json").read_text("utf8"))
    titles = json.loads((TRANSLATIONS / "mission-titles.zh-CN.json").read_text("utf8"))
    original = probe.source(game, 0)[1]
    codes = {ref: probe.mapping(lines) for ref, lines in texts.items()}
    banks = {}
    directory = bytearray()
    routing = {}
    pixels = bytearray()
    for i, name in enumerate(("MISSION.INI", "MISSION1.INI")):
        ini = probe.source(game, i)[0]
        records = parse(ini.decode("latin1"))
        for key, entry in records.items():
            ref = entry["briefing"]
            if ref not in banks:
                font = probe.checked_font(original, codes[ref], [ref], texts)
                block = font[len(original):].ljust(BANK, b"\0")
                if len(block) != BANK:
                    raise ValueError(ref)
                banks[ref] = len(banks)
                pixels.extend(block)
            if key in routing or len(key) >= 16:
                raise ValueError(key)
            routing[key] = ref
            directory.extend(struct.pack("<16sI", key.encode("ascii"), banks[ref]))
        refs = {entry["briefing"] for entry in records.values()}
        data = probe.encode_sections(ini, records, refs, texts, codes.__getitem__)
        (out / name).write_bytes(localize_titles(data, titles))
    if len(directory) != 57*20 or len(banks) != 56 or len(TAG) != 16:
        raise ValueError("Unexpected briefing inventory")
    # Keep native ASCII and all three animation frames. Only the appended
    # pixel area is updated by the game-side selector.
    base = header(original, codes.values())
    font = base + bytes(BANK) + TAG + directory + pixels
    for key, index in struct.iter_unpack("<16sI", directory):
        start = index*BANK
        table = routing.pop(key.rstrip(b"\0").decode("ascii"))
        probe.verify_frames(base + pixels[start:start+BANK], codes[table])
    skirmish.generate(game, out=out, font=font, dialog_files=dialog_files)
    campaigns.write_tables(game, out)
    tutorial_live.build(game, out)
