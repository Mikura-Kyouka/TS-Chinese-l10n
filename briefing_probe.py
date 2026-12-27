"""Build a disposable single-section briefing test for English TS 2.03."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import string

from briefing_preview import wrap
from menu import pack_mix
from missions import ROOT, SOURCES, parse, validate_briefing
from pixel_font import glyph

SLOTS = string.ascii_letters + string.digits + "!$&()*+,-./:<>?^_~"


def encode(paragraphs):
    chars = sorted(set("".join(paragraphs)) - {" "})
    if len(chars) > len(SLOTS):
        raise ValueError("Too many characters for the ASCII probe")
    codes = dict(zip(chars, SLOTS))
    lines = ["@".join(wrap(p, 30)) for p in paragraphs]
    text = "@@".join(lines).translate(str.maketrans(codes))
    if len(text) > 240:
        raise ValueError("Briefing exceeds the single-line probe budget")
    return codes, text.encode("ascii")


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


def build(game, ref):
    filename, digest, start, stop, _ = SOURCES[0]
    data = (game/filename).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unsupported game archive")
    pos = data.index(start)
    ini = data[pos:data.index(stop, pos)]
    records = parse(ini.decode("cp1252"))
    record = records[ref+".MAP"]
    ref = record["briefing"]
    paragraphs = json.loads((ROOT/"briefings.zh-CN.json").read_text("utf8"))[ref]
    validate_briefing(record["lines"], paragraphs)
    codes, encoded = encode(paragraphs)
    first = ini.index(b"\r\n", ini.index(b"["+ref.encode("ascii")+b"]"))+2
    last = ini.index(b"\r\n", ini.index(str(len(record["lines"])).encode()+b"=", first))
    new = ini[:first]+b"1="+encoded+ini[last:]
    check = parse(new.decode("cp1252"))
    for key, entry in records.items():
        if entry["briefing"] == ref:
            entry["lines"] = [encoded.decode("ascii")]
    if check != records:
        raise ValueError("Unexpected mission changes")
    font = replace_frames(data[40076888:40076888+71960], codes)
    verify_frames(font, codes)
    out = ROOT/"local"/"briefing-probe"
    out.mkdir(parents=True, exist_ok=True)
    (out/"ecache99.mix").write_bytes(pack_mix({"FULLFNT3.SHP": font}))
    (out/"MISSION.INI").write_bytes(new)
    print(f"{ref}: {len(codes)} slots, {len(encoded)} bytes in {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("ref", nargs="?", default="NOD1A")
    args = parser.parse_args()
    build(args.game, args.ref.upper())
