"""Build a private battlefield message preview for the supported English game."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from tools.inspect_fonts import inspect_font
from tools.map_messages import index_maps
from tools.menu import mix_id, pack_mix
from tools.missions import SOURCES
from tools.paths import CONFIG, ROOT, TRANSLATIONS
from tools.pixel_font import glyph


def messages(data):
    rows = {}
    for line in data.splitlines():
        if not line or line.startswith(b";") or line == b"[Tutorial]":
            continue
        key, sep, value = line.partition(b"=")
        if not sep or not key.isdigit() or key in rows:
            raise ValueError(f"Invalid tutorial row {key!r}")
        rows[key] = value
    return rows


def validate(rows, translations):
    for key, text in translations.items():
        ident = key.encode("ascii")
        if (ident not in rows or not text.strip() or not text.isprintable()
                or any(c in text for c in ";@%") or b"%" in rows[ident]):
            raise ValueError(f"Invalid message {key}")
        for char in text:
            if not char.isascii():
                glyph(char)


def validate_catalog(rows, translations):
    expected = {key.decode("ascii") for key, value in rows.items() if value.strip()}
    if expected != translations.keys():
        missing = sorted(expected - translations.keys())
        extra = sorted(translations.keys() - expected)
        raise ValueError(f"Tutorial coverage mismatch: missing {missing}, unexpected {extra}")
    validate(rows, translations)


def translate(data, translations, codes):
    expected = messages(data)
    validate(expected, translations)
    for key, text in translations.items():
        ident = key.encode("ascii")
        expected[ident] = bytes(ord(c) if c.isascii() and c not in codes else codes[c] for c in text)
    lines = data.split(b"\r\n")
    for i, line in enumerate(lines):
        key = line.partition(b"=")[0]
        if key in expected:
            lines[i] = key + b"=" + expected[key]
    output = b"\r\n".join(lines)
    if messages(output) != expected:
        raise ValueError("Message readback failed")
    return output


def font_preview(data, codes):
    start = 26624
    font = bytearray(data[start:start+struct.unpack_from("<H", data, start)[0]])
    original = inspect_font(font, 0)
    _, _, _, offsets, widths, pixels, heights = struct.unpack_from("<7H", font)
    result = bytearray(font)
    result[18:20] = bytes((12, 12))
    for char, slot in codes.items():
        rows = glyph(char)
        ink = b"".join(rows).replace(b"\xff", b"\x01")
        width = 6 if char.isascii() else 12
        if len(ink) != width * 12 or not any(ink):
            raise ValueError(f"Unexpected glyph for {char}")
        struct.pack_into("<H", result, offsets + slot*2, len(result)-pixels)
        result[widths + slot] = width
        struct.pack_into("BB", result, heights + slot*2, 0, 12)
        result.extend(ink)
    struct.pack_into("<H", result, 0, len(result))
    actual = inspect_font(result, 0)
    for i, entry in enumerate(original):
        if i not in codes.values() and actual[i] != entry:
            raise ValueError("Unrelated glyph changed")
    return result


def verify_preview(path, preview, codes):
    archive = (path.parent / "ecache98.mix").read_bytes()
    size = len(archive) - 22
    if struct.unpack_from("<IHIIII", archive) != (0, 1, size, mix_id("GRAD6FNT.FNT"), 0, size):
        raise ValueError("Invalid tutorial font archive")
    frames = inspect_font(archive, 22)
    for char, slot in codes.items():
        ink = b"".join(glyph(char)).replace(b"\xff", b"\x01")
        if frames[slot] != (len(glyph(char)[0]), 0, 12, ink):
            raise ValueError(f"Incorrect glyph for {char}")
    reverse = {v: k for k, v in codes.items()}
    rows = messages(path.read_bytes())
    for key, text in preview.items():
        if "".join(reverse.get(b, chr(b)) for b in rows[key.encode()]) != text:
            raise ValueError(f"Incorrect message {key}")


def resources(game):
    # The expansion table includes the base messages and the starred ID 20
    # observed during the base GDI opening on the supported installation.
    filename, digest, *_ = SOURCES[1]
    data = (game / filename).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unsupported expansion")
    start = data.index(b"[Tutorial]\r\n")
    table = data[start:data.index(b";==============[Hotkey]", start)]
    keys = {str(i).encode() for i in range(1, 419) if i not in (269, 270)}
    if messages(table).keys() != keys:
        raise ValueError("Unexpected tutorial IDs")
    translations = json.loads((TRANSLATIONS / "tutorial.zh-CN.json").read_text("utf8"))
    validate_catalog(messages(table), translations)
    base = (game / SOURCES[0][0]).read_bytes()
    if hashlib.sha256(base).hexdigest() != SOURCES[0][1]:
        raise ValueError("Unsupported base game")
    return translations, table, base


def build(game, scenario=None, *, bank=False):
    translations, table, base = resources(game)
    keys = messages(table).keys()
    out = ROOT / "local" / "tutorial"
    if scenario is not None or bank:
        groups = index_maps(game)
        if any(str(k).encode() not in keys for ids in groups.values() for k in ids):
            raise ValueError("Unknown message ID in campaign actions")
        if bank:
            index = {}
            for name, ids in groups.items():
                count = package(out / name, ids, translations, table, base) if ids else 0
                index[name] = {"ids": ids, "glyphs": count}
            (out / "index.json").write_text(json.dumps(index, indent=2), encoding="utf8")
            used = set().union(*groups.values())
            active = sum(bool(ids) for ids in groups.values())
            print(f"{active}/{len(groups)} maps with actions, {len(used)} distinct IDs")
            return
        scenario = scenario.upper().removesuffix(".MAP")
        if scenario not in groups:
            raise ValueError(f"Unknown map {scenario}")
        selected = groups[scenario]
        if not selected:
            raise ValueError(f"No display-text actions found for {scenario}")
        out = out / scenario
    else:
        selected = json.loads((CONFIG / "tutorial-preview.json").read_text("utf8"))
    count = package(out, selected, translations, table, base)
    print(f"{len(selected)}/{len(keys)} messages, {count} glyphs in {out}")


def package(out, selected, translations, table, base, *, pixel_latin=False):
    path = out / "TUTORIAL.INI"
    if not selected or len(set(selected)) != len(selected):
        raise ValueError("Empty or repeated message selection")
    missing = [k for k in selected if str(k) not in translations]
    if missing:
        raise ValueError(f"{out.name} missing translations: {missing}")
    preview = {str(k): translations[str(k)] for k in selected}
    chars = dict.fromkeys(c for text in preview.values() for c in text if not c.isascii())
    if pixel_latin:
        # Append aliases without moving Chinese slots or changing native ASCII.
        for text in preview.values():
            for c in text:
                if c.isascii() and (c.isalnum() or c == "."):
                    chars[c] = None
    slots = [n for n in range(128, 249) if n not in (133, 160, 176)]
    if len(chars) > len(slots):
        raise ValueError(f"{out.name} requires {len(chars)} glyphs, limit {len(slots)}")
    codes = dict(zip(chars, slots))
    output = translate(table, preview, codes)
    archive = pack_mix({"GRAD6FNT.FNT": font_preview(base, codes)})
    out.mkdir(parents=True, exist_ok=True)
    (path.parent / "ecache98.mix").write_bytes(archive)
    path.write_bytes(output)
    if path.read_bytes() != output:
        raise ValueError("Tutorial file mismatch")
    verify_preview(path, preview, codes)
    return len(codes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--map", help="Select all display-text actions for one campaign map")
    mode.add_argument("--bank", action="store_true", help="Verify isolated map packages offline")
    args = parser.parse_args()
    build(args.game, args.map, bank=args.bank)
