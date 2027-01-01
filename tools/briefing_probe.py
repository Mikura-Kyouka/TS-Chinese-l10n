"""Build a disposable shared briefing font test for English TS 2.03."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from tools.briefing_preview import wrap
from tools.menu import pack_mix
from tools.missions import SOURCES, localize_titles, parse, validate_briefing
from tools.paths import ROOT, TRANSLATIONS
from tools.pixel_font import glyph

SLOTS = "".join(chr(n) for n in (*range(161, 249), *range(128, 160))
                if n not in (133, 176))


def mapping(paragraphs):
    used = set("".join(paragraphs))
    chars = sorted(c for c in used if not c.isascii())
    if len(chars) > len(SLOTS):
        raise ValueError(f"Need {len(chars)} characters, have {len(SLOTS)} slots")
    return dict(zip(chars, SLOTS))


def screen_lines(paragraphs):
    groups = [list(wrap(p, 28)) for p in paragraphs]
    remaining = 14 - sum(map(len, groups))
    if remaining < 0:
        raise ValueError("Briefing exceeds 14 rows")
    # Prefer a gap before the first objective when the screen is crowded.
    gaps = list(range(1, len(groups)))
    first = next((i for i in gaps if paragraphs[i].startswith("目标")), None)
    if first:
        gaps.insert(0, gaps.pop(first-1))
    rows = []
    for i, group in enumerate(groups):
        if i in gaps[:remaining]:
            rows.append("")
        rows.extend(group)
    return rows


def encode(paragraphs, codes):
    # Leave room for the native Latin widths and one extra pixel per SHP frame.
    text = "@".join(screen_lines(paragraphs)).translate(str.maketrans(codes))
    if len(text) > 240:
        raise ValueError("Briefing exceeds the single-line probe budget")
    return text.encode("latin1")


def replace_frames(original, codes):
    if hashlib.sha256(original).hexdigest() != "562328e9925df80bc21b0b9f2a6acfd0ca9392c7a3e4b831734a8334536d7b66":
        raise ValueError("Unsupported FULLFNT3.SHP")
    return write_frames(original, codes)


def write_frames(original, codes):
    result = bytearray(original)
    for char, slot in codes.items():
        rows = glyph(char)
        width = len(rows[0])
        frame = 3*(ord(slot)-33)
        for phase, color in enumerate((86, 40, 68)):
            header = 8 + 24*(frame+phase)
            # Native capitals end on row 13. The CJK cell inks rows 1..11.
            struct.pack_into("<4H4I", result, header, (20-width)//2, 2, width,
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


def source(game, index):
    filename, digest, start, stop, _ = SOURCES[index]
    data = (game/filename).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unsupported game archive")
    pos = data.index(start)
    ini = data[pos:data.index(stop, pos)]
    return ini, data[40076888:40076888+71960] if index == 0 else None


def encode_sections(ini, records, selected, translations, codebook, isolated=True):
    new = ini
    for ref in sorted(selected):
        paragraphs = translations[ref]
        codes = codebook(ref)
        entries = [r for r in records.values() if r["briefing"] == ref]
        validate_briefing(entries[0]["lines"], paragraphs)
        if isolated:
            # Keep each physical INI value short. A section may exceed 240 bytes.
            rows = screen_lines(paragraphs)
            encoded = [line.translate(str.maketrans(codes)).encode("latin1")
                       + (b"@" if i+1 < len(rows) else b"")
                       for i, line in enumerate(rows)]
        else:
            encoded = [encode(paragraphs, codes)]
        first = new.index(b"\r\n", new.index(b"["+ref.encode("ascii")+b"]"))+2
        end_key = str(len(entries[0]["lines"])).encode()+b"="
        last = new.index(b"\r\n", new.index(end_key, first))
        body = b"\r\n".join(str(i).encode()+b"="+line for i, line in enumerate(encoded, 1))
        new = new[:first]+body+new[last:]
        for entry in entries:
            entry["lines"] = [line.decode("latin1") for line in encoded]
    if parse(new.decode("latin1")) != records:
        raise ValueError("Unexpected mission changes")
    return new


def package(ini, original, maps, translations, out, ini_name, isolated=False, dialogs=None,
            *, pixel_latin=False):
    records = parse(ini.decode("latin1"))
    selected = {records[name.upper()+".MAP"]["briefing"] for name in maps}
    codes = mapping(p for ref in selected for p in translations[ref])
    new = encode_sections(ini, records, selected, translations, lambda ref: codes, isolated)
    font = checked_font(original, codes, selected, translations, pixel_latin=pixel_latin)
    out.mkdir(parents=True, exist_ok=True)
    if dialogs is None:
        (out/"ecache99.mix").write_bytes(pack_mix({"FULLFNT3.SHP": font}))
    else:
        from tools.skirmish import generate
        titles = json.loads((TRANSLATIONS / "mission-titles.zh-CN.json").read_text("utf8"))
        new = localize_titles(new, titles)
        generate(dialogs, out=out, font=font)
    (out/ini_name).write_bytes(new)
    return len(codes)


def latin_frames(paragraphs):
    # Keep spaces and control characters under the game's control.
    return {c: c for c in sorted(set("".join(paragraphs))) if "!" <= c <= "~" and c != "@"}


def checked_font(original, codes, selected, translations, *, pixel_latin=False):
    latin = latin_frames(p for ref in selected for p in translations[ref]) if pixel_latin else {}
    frames = codes | latin
    font = replace_frames(original, frames)
    pixels = 8 + 24*648
    if original[:8] != font[:8] or original[pixels:] != font[pixels:len(original)]:
        raise ValueError("Original font data changed")
    for slot in range(33, 128):
        start = 8 + 72*(slot-33)
        if chr(slot) not in latin and original[start:start+72] != font[start:start+72]:
            raise ValueError("Unexpected ASCII frame change")
    verify_frames(font, frames)
    for ref in selected:
        for line in screen_lines(translations[ref]):
            width = 0
            for char in line:
                if char == " ":
                    width += 8
                    continue
                slot = ord(codes.get(char, char))
                frame = 3*(slot-33)+2
                width += 1 + struct.unpack_from("<H", font, 12+24*frame)[0]
            if width + 20 > 420:
                raise ValueError(f"{ref}: measured line too wide")
    return font


def build(game, maps, bank=False, combined=None):
    translations = json.loads((TRANSLATIONS / "briefings.zh-CN.json").read_text("utf8"))
    base, original = source(game, 0)
    if combined:
        ref = combined.upper()
        if ref not in translations:
            raise ValueError("Unknown briefing section")
        fs = ref.startswith("FS")
        package(source(game, 1)[0] if fs else base, original, [ref], translations,
                ROOT/"local"/"combined"/ref, "MISSION1.INI" if fs else "MISSION.INI",
                isolated=True, dialogs=game)
        return
    if not bank:
        out = ROOT/"local"/"briefing-probe"
        count = package(base, original, maps, translations, out, "MISSION.INI")
        print(f"{maps}: {count} slots in {out}")
        return
    out = ROOT/"local"/"briefing-bank"
    index = {}
    for ini, name in ((base, "MISSION.INI"), (source(game, 1)[0], "MISSION1.INI")):
        for key, record in parse(ini.decode("latin1")).items():
            ref = record["briefing"]
            if ref not in index:
                count = package(ini, original, [key[:-4]], translations, out/ref, name, True)
                index[ref] = {"maps": [], "slots": count, "ini": name}
            index[ref]["maps"].append(key)
    if index.keys() != translations.keys():
        raise ValueError("Incomplete briefing bank")
    (out/"index.json").write_text(json.dumps(index, indent=2), encoding="utf8")
    print(f"{len(index)} isolated briefing packages in {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--bank", action="store_true", help="Build all isolated test pairs")
    mode.add_argument("--combined", metavar="SECTION", help="Include dialog labels for one briefing")
    parser.add_argument("maps", nargs="*", default=["GDI1A", "NOD1A"])
    args = parser.parse_args()
    build(args.game, args.maps, args.bank, args.combined)
