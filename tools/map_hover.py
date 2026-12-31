"""Compile local selector fingerprints and a deduplicated pool of Chinese pixels."""
import json
import re
import struct

from tools import briefing_live, intermission
from tools.briefing_preview import wrap
from tools.briefing_probe import SLOTS, mapping, verify_frames, write_frames
from tools.missions import SOURCES
from tools.paths import CONFIG
from tools.ts_l10n import catalog, resources


def fingerprint(data):
    # The selector has already replaced English spaces with line breaks.
    value = 2166136261
    for byte in data:
        if byte > 32 and byte != 64:
            value = (value ^ byte) * 16777619 & 0xffffffff
    return value


def english(game):
    labels = catalog(dict(resources(game / "Language.dll")))
    for key in intermission.BASE:
        yield str(key), labels[f"string.{key}"].encode("cp1252")
    archive = (game / SOURCES[1][0]).read_bytes()
    for name in intermission.FIRE:
        section = archive.split(f"[{name}]\r\n".encode(), 1)[1].split(b"[", 1)[0]
        yield name, b" ".join(re.findall(rb"(?m)^\d+=([^\r\n]+)", section))


def layout(text):
    lines = list(wrap(text, 23))
    # Keep a short closing instruction intact without adding a scrolling row.
    if len(lines) > 1:
        head, stop, tail = lines[-2].rpartition("。")
        ending = tail + lines[-1]
        if len(head) >= 9 and tail and len(ending) <= 19:
            lines[-2:] = [head + stop, ending]
    if "".join("".join(lines).split()) != "".join(text.split()):
        raise ValueError("Unexpected loss during wrapping")
    codes = mapping(lines)
    return "\n".join(lines).translate(str.maketrans(codes)).encode("latin1"), codes


def width(font, row):
    # MSFont measures phase 2, adds one pixel and treats spaces separately.
    return sum(8 if c == 32 else 1 + struct.unpack_from("<H", font, 60 + 72*(c-33))[0]
               for c in row)


def write_include(game, path):
    texts = intermission.pages()
    del texts["score"]
    keys = json.loads((CONFIG / "region-keys.json").read_text("ascii"))
    if set(keys) != set(texts) or any(type(k) is not int or not 0 <= k <= 0xffffffff for k in keys.values()):
        raise ValueError("Invalid region keys")
    if game is None:
        # Only extended glyph descriptors are used for Chinese page checks.
        original = bytes(71960)
        chars = sorted({c for lines in texts.values() for c in mapping(lines)})
        base = write_frames(original, dict(zip(chars, SLOTS)))[:len(original)]
    else:
        original = intermission.check_assets(game)
        base = briefing_live.header(original, [mapping(lines) for lines in texts.values()])
        actual = {k: fingerprint(s) for k, s in english(game) if 0 < len(s) < 1024}
        if actual != keys:
            raise ValueError("Region keys differ from EA 2.03")
    font, entries = intermission.pool(original, texts)
    index = {c: n for n, c in enumerate(entries)}
    pixels = font[len(base):]
    if len(pixels) != len(entries) * 432:
        raise ValueError("Expected 12px glyphs")
    rows = ["static constexpr unsigned char pool[][432] = {"]
    for offset in range(0, len(pixels), 432):
        rows.append("{" + ",".join(map(str, pixels[offset:offset+432])) + "},")
    rows.append("};\nstatic Entry entries[] = {")
    seen = {}
    for key, code in keys.items():
        text = texts[key][0]
        if seen.setdefault(code, text) != text:
            raise ValueError(f"Ambiguous map entry {key}")
        data, codes = layout(text)
        offsets = [index[c]*432 for c in codes]
        verify_frames(base + b"".join(pixels[i:i+432] for i in offsets), codes)
        if len(data) >= 256 or any(width(base, row) > 332 for row in data.split(b"\n")):
            raise ValueError(key)
        rows.append('{0x%08Xu, "%s", {%s,0}, %d, {%s}},' % (
            code, key, ",".join(map(str, data)), len(codes),
            ",".join(str(index[c]) for c in codes)))
    path.write_text("\n".join(rows) + "\n};\n", encoding="ascii")
