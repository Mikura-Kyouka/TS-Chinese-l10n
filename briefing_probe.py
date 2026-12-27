"""Build a disposable shared briefing font test for English TS 2.03."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from briefing_preview import wrap
from menu import pack_mix
from missions import ROOT, SOURCES, parse, validate_briefing
from pixel_font import glyph

SLOTS = "".join(chr(n) for n in (*range(161, 249), *range(128, 160))
                if n not in (133, 176))


def mapping(paragraphs):
    chars = sorted({c for p in paragraphs for c in p if not c.isascii()})
    if len(chars) > len(SLOTS):
        raise ValueError(f"Need {len(chars)} characters, have {len(SLOTS)} slots")
    return dict(zip(chars, SLOTS))


def encode(paragraphs, codes):
    # Leave room for the native Latin widths and one extra pixel per SHP frame.
    lines = ["@".join(wrap(p, 28)) for p in paragraphs]
    text = "@@".join(lines).translate(str.maketrans(codes))
    if len(text) > 240:
        raise ValueError("Briefing exceeds the single-line probe budget")
    return text.encode("latin1")


def replace_frames(original, codes):
    if hashlib.sha256(original).hexdigest() != "562328e9925df80bc21b0b9f2a6acfd0ca9392c7a3e4b831734a8334536d7b66":
        raise ValueError("Unsupported FULLFNT3.SHP")
    result = bytearray(original)
    for char, slot in codes.items():
        rows = glyph(char)
        width = len(rows[0])
        frame = 3*(ord(slot)-33)
        for phase, color in enumerate((86, 40, 68)):
            header = 8 + 24*(frame+phase)
            struct.pack_into("<4H4I", result, header, (20-width)//2, 4, width,
                             len(rows), 1, 0, 0, len(result))
            result.extend(color if pixel else 0 for row in rows for pixel in row)
    return result


def verify_frames(font, codes):
    for char, slot in codes.items():
        rows = glyph(char)
        for phase, color in enumerate((86, 40, 68)):
            header = 8 + 24*(3*(ord(slot)-33)+phase)
            x, y, w, h, mode, _, _, pos = struct.unpack_from("<4H4I", font, header)
            if (w, h, mode) != (len(rows[0]), len(rows), 1) or x+w > 20 or y+h > 20:
                raise ValueError(f"Bad frame for {char}")
            if font[pos:pos+w*h] != b"".join(rows).replace(b"\xff", bytes([color])):
                raise ValueError(f"Bad pixels for {char}")


def build(game, maps):
    filename, digest, start, stop, _ = SOURCES[0]
    data = (game/filename).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unsupported game archive")
    pos = data.index(start)
    ini = data[pos:data.index(stop, pos)]
    records = parse(ini.decode("latin1"))
    selected = {records[name.upper()+".MAP"]["briefing"] for name in maps}
    translations = json.loads((ROOT/"briefings.zh-CN.json").read_text("utf8"))
    codes = mapping(p for ref in selected for p in translations[ref])
    new = ini
    for ref in sorted(selected):
        paragraphs = translations[ref]
        entries = [r for r in records.values() if r["briefing"] == ref]
        validate_briefing(entries[0]["lines"], paragraphs)
        encoded = encode(paragraphs, codes)
        first = new.index(b"\r\n", new.index(b"["+ref.encode("ascii")+b"]"))+2
        end_key = str(len(entries[0]["lines"])).encode()+b"="
        last = new.index(b"\r\n", new.index(end_key, first))
        new = new[:first]+b"1="+encoded+new[last:]
        for entry in entries:
            entry["lines"] = [encoded.decode("latin1")]
    if parse(new.decode("latin1")) != records:
        raise ValueError("Unexpected mission changes")
    original = data[40076888:40076888+71960]
    font = replace_frames(original, codes)
    ascii_end = 8 + 24*3*(128-33)
    if original[:ascii_end] != font[:ascii_end]:
        raise ValueError("ASCII headers changed")
    verify_frames(font, codes)
    out = ROOT/"local"/"briefing-probe"
    out.mkdir(parents=True, exist_ok=True)
    (out/"ecache99.mix").write_bytes(pack_mix({"FULLFNT3.SHP": font}))
    (out/"MISSION.INI").write_bytes(new)
    print(f"{sorted(selected)}: {len(codes)} slots in {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("maps", nargs="*", default=["GDI1A", "NOD1A"])
    args = parser.parse_args()
    build(args.game, args.maps)
