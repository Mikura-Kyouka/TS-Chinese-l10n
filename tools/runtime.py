"""Generate an offline x86 renderer catalog and reference masks for local testing."""
import argparse
import json
from pathlib import Path
import shutil
import struct

from tools.briefing_probe import screen_lines, source
from tools.missions import parse
from tools.paths import CONFIG, ROOT, TRANSLATIONS
from tools.pixel_font import FONT, glyph, pixel_mask
from tools import subtitles, units


def catalog(game=None):
    def load(stem):
        return json.loads((TRANSLATIONS / (stem + ".zh-CN.json")).read_text("utf8"))

    briefings = load("briefings")
    titles = load("mission-titles")
    units = load("units")
    overrides = load("mission-units")
    hover = load("hover")
    if set(hover) != {"50", "51", "52", "130", "249"}:
        raise ValueError("Unexpected tooltip IDs")
    lines = hover["249"].split("\n")
    if len(lines) != 2 or any(not line.endswith("%d") or line.count("%") != 1 for line in lines):
        raise ValueError("Expected two power values")
    hover["249"] = hover["249"].replace("%d", "")
    hover["DIGITS"] = "0123456789-"
    entries = {"HOVER/" + key: text for key, text in hover.items()}
    minerals = load("tiberium")
    if len(minerals) != 4 or any(not k.startswith("Tiberium ") for k in minerals):
        raise ValueError("Unexpected Tiberium names")
    entries.update({"ORE/" + k.removeprefix("Tiberium ").upper(): v for k, v in minerals.items()})
    routes = {name: name.removesuffix(".MAP") for name in titles}
    routes["GDI5C.MAP"] = "GDI5B"
    if len(routes) != 57 or set(routes.values()) != briefings.keys():
        raise ValueError("Unexpected briefing coverage")
    if game is not None:
        actual = {name: record["briefing"] for i in range(2)
                  for name, record in parse(source(game, i)[0].decode("cp1252")).items()}
        if routes != actual:
            raise ValueError("Incompatible campaign routes")
    for name, ref in routes.items():
        key = name.removesuffix(".MAP")
        entries[key + "/TITLE"] = titles[name]
        entries[key + "/BRIEF"] = "\n".join(screen_lines(briefings[ref]))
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


def cameo_glyph(char):
    # Original 10px bitmap for the missing second character of Mammoth.
    if char == "犸":
        return tuple(bytes(int(bit) for bit in row) for row in (
            "0010000000", "1010111100", "0100000100", "0100100100", "1010100100",
            "0110111110", "1010000010", "0010111010", "0010000010", "0110000110"))
    return glyph(char, True)


def cameo_rows(entries):
    short = json.loads((TRANSLATIONS / "cameos.zh-CN.json").read_text("utf8"))
    if any("UNIT/" + ident not in entries for ident in short):
        raise ValueError("Unknown sidebar name")
    for key, value in sorted(entries.items()):
        if "UNIT/" not in key:
            continue
        if key.startswith("UNIT/"):
            value = short.get(key[5:], value)
        rows = [b"".join(row) for row in zip(*(cameo_glyph(c) for c in value))]
        width = len(rows[0])
        if width > 60:
            if key.startswith("UNIT/") and key[5:] in short:
                raise ValueError(key)
            continue
        pad = (62-width)//2
        bits = [sum(1 << (pad+i) for i, v in enumerate(row) if v) for row in rows]
        yield '{"%s",{%s}},' % (key, ",".join(f"0x{x:x}ULL" for x in bits))


def write_names(out, rows):
    with (out / "ts-names.tsv").open("wb") as target:
        for key, name, ident in rows:
            if not name.isprintable() or not name:
                raise ValueError("Invalid sidebar name")
            target.write(f"{key}\t{name}\tUNIT/{ident}\n".encode("cp1252"))


def speech_rows(entries, game=None):
    selectors = json.loads((CONFIG / "speech-captions.json").read_text("utf8"))
    if game is not None:
        from tools.prompt_trace import campaign_trace
        paths = {(r["map"], r["speech"]) for r in campaign_trace(game) if "speech" in r}
    for name, group in selectors.items():
        if name + "/TITLE" not in entries:
            raise ValueError(name)
        for index, span in group.items():
            if not 0 <= int(index) < 575 or (game is not None and (name, int(index)) not in paths):
                raise ValueError((name, index))
            if not span or span != list(range(span[0], span[-1]+1)):
                raise ValueError(span)
            text = "".join(entries[f"MSG/{i}"] for i in span)
            width, height, mask = reference(text)
            if not 0 < width <= 480 or height != 12 or not any(mask):
                raise ValueError(span)
            yield '{"%s.MAP",%d,%d,{%s}},' % (
                name, int(index), width, ",".join(str(int(bool(x))) for x in mask))


def build(game=None):
    entries = catalog(game)
    cues = []
    tracks = (subtitles.build(game) if game is not None else
              [t for _, t, _ in subtitles.reviewed_tracks().values()])
    for track in tracks:
        for start, stop, label in track["cues"]:
            key = f"SUB/{len(cues)}"
            entries[key] = label
            cues.append('{%d,%d,%d,"%s"},' % (track["frames"], start, stop, key))
    chars = sorted(set("".join(entries.values())) - {"\n"})
    ids = {c: i for i, c in enumerate(chars, 1)}
    ids["\n"] = 0
    out = ROOT / "local" / "runtime"
    out.mkdir(parents=True, exist_ok=True)
    (out / "speech.inc").write_text("\n".join(speech_rows(entries, game)), encoding="ascii")
    (out / "cameos.inc").write_text("\n".join(cameo_rows(entries)), encoding="ascii")
    maps = [key.split("/")[0] for key in entries if key.endswith("/TITLE")]
    # CI fixtures exercise lookup only. Neither file is part of a release ZIP.
    rows = (list(units.tooltip_index(units.reviewed_catalogs(game), maps)) if game is not None else
            [("GDI1A", "Barracks", "GAPILE"), ("GDI1A", "Tiberium Refinery", "PROC"),
             ("SKIRMISH", "Barracks", "GAPILE"), ("FS_SKIRMISH", "Drop Pod", "DPOD")])
    write_names(out, rows)
    with (out / "tooltips.inc").open("w", encoding="ascii") as header:
        for key, name, ident in rows:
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
    parser.add_argument("game", type=Path, nargs="?")
    build(parser.parse_args().game)
