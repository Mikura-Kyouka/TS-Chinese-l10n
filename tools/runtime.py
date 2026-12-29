"""Generate an offline x86 renderer catalog and reference masks for local testing."""
import argparse
import json
from pathlib import Path
import shutil
import struct

from tools.briefing_probe import screen_lines, source
from tools.missions import parse
from tools.paths import ROOT, TRANSLATIONS
from tools.pixel_font import FONT, glyph, pixel_mask
from tools import subtitles, units


def catalog(game):
    def load(stem):
        return json.loads((TRANSLATIONS / (stem + ".zh-CN.json")).read_text("utf8"))

    briefings = load("briefings")
    titles = load("mission-titles")
    units = load("units")
    overrides = load("mission-units")
    entries = {}
    for i in range(2):
        for name, record in parse(source(game, i)[0].decode("cp1252")).items():
            key = name.removesuffix(".MAP")
            entries[key + "/TITLE"] = titles[name]
            entries[key + "/BRIEF"] = "\n".join(screen_lines(briefings[record["briefing"]]))
            for ident, text in overrides.get(key, {}).items():
                entries[key + "/UNIT/" + ident] = text
    for ident, text in units["names"].items():
        entries["UNIT/" + ident] = text
    for ident, text in units["firestorm"].items():
        entries["FS/UNIT/" + ident] = text
    for ident, text in load("tutorial").items():
        entries["MSG/" + ident] = text
    return entries


def reference(text, centered=False):
    lines = text.split("\n")
    masks = [pixel_mask(line) if line else [] for line in lines]
    width = max(len(mask[0]) for mask in masks if mask)
    height = 12 + 20 * (len(lines) - 1)
    out = bytearray(width * height)
    for i, mask in enumerate(masks):
        for y, row in enumerate(mask):
            start = (20*i + y)*width + ((width-len(row))//2 if centered else 0)
            out[start:start+len(row)] = row
    return width, height, out


def build(game):
    entries = catalog(game)
    cues = []
    for track in subtitles.build(game):
        for start, stop, label in track["cues"]:
            key = f"SUB/{len(cues)}"
            entries[key] = label
            cues.append('{%d,%d,%d,"%s"},' % (track["frames"], start, stop, key))
    chars = sorted(set("".join(entries.values())) - {"\n"})
    ids = {c: i for i, c in enumerate(chars, 1)}
    ids["\n"] = 0
    out = ROOT / "local" / "runtime"
    out.mkdir(parents=True, exist_ok=True)
    maps = [key.split("/")[0] for key in entries if key.endswith("/TITLE")]
    with (out / "tooltips.inc").open("w", encoding="ascii") as header:
        for key, name, ident in units.tooltip_index(units.reviewed_catalogs(game), maps):
            literal = "".join(f"\\{byte:03o}" for byte in name.encode("cp1252"))
            print(f'{{"{key}", "{literal}", "UNIT/{ident}"}},', file=header)
    (out / "cues.inc").write_text("\n".join(cues), encoding="ascii")
    shutil.copy2(FONT.parent / "OFL.txt", out)
    shutil.copytree(FONT.parent / "LICENSES", out / "LICENSES", dirs_exist_ok=True)
    with (out / "catalog.inc").open("w", encoding="ascii") as header, (
            out / "reference.bin").open("wb") as ref:
        print("static constexpr Glyph glyphs[] = { {},", file=header)
        for c in chars:
            rows = glyph(c)
            bits = [sum(1 << i for i, v in enumerate(row) if v) for row in rows]
            print("{%d,{%s}}," % (len(rows[0]), ",".join(map(str, bits))), file=header)
        print("};\nstatic constexpr unsigned short text[] = {", file=header)
        offset = 0
        records = []
        for key, value in sorted(entries.items()):
            if not all(c.isascii() and (c.isalnum() or c in "_/") for c in key):
                raise ValueError(key)
            w, h, mask = reference(value, centered=key.startswith("SUB/"))
            records.append('{"%s",%d,%d,%d,%d},' % (key, offset, len(value), w, h))
            print(",".join(str(ids[c]) for c in value) + ",", file=header)
            offset += len(value)
            ref.write(key.encode("ascii") + b"\0" + struct.pack("<II", w, h) + mask)
        print("};\nstatic constexpr Entry entries[] = {", *records, "};", sep="\n", file=header)
    print(f"{len(entries)} labels, {len(chars)} glyphs in {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    build(parser.parse_args().game)
