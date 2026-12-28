"""Build and check a private, map-keyed briefing bundle for a future renderer."""
import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from tools.briefing_probe import checked_font, mapping, screen_lines, source, verify_frames
from tools.missions import parse, validate_briefing
from tools.paths import ROOT, TRANSLATIONS


def routes(records):
    result = {}
    for key, record in records.items():
        name = key.upper()
        if name in result:
            raise ValueError(f"Ambiguous map {key}")
        result[name] = record["briefing"]
    return result


def select(archive, name):
    """Return both resources or leave an unknown scenario entirely untouched."""
    table = json.loads(archive.read("maps.json"))
    ref = table.get(name.upper())
    if ref is None:
        return None
    return archive.read(ref+".txt"), archive.read(ref+".shp")


def build(game):
    base, original = source(game, 0)
    records = parse(base.decode("cp1252"))
    expansion = parse(source(game, 1)[0].decode("cp1252"))
    if records.keys() & expansion.keys():
        raise ValueError("Duplicate map across campaigns")
    records.update(expansion)
    table = routes(records)
    translations = json.loads((TRANSLATIONS / "briefings.zh-CN.json").read_text("utf8"))
    if len(table) != 57 or set(table.values()) != translations.keys():
        raise ValueError("Incomplete scenario coverage")
    for name, ref in table.items():
        validate_briefing(records[name]["lines"], translations[ref])

    out = ROOT/"local"/"briefings.zip"
    out.parent.mkdir(exist_ok=True)
    temp = out.with_suffix(".zip.tmp")
    with ZipFile(temp, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("maps.json", json.dumps(table, sort_keys=True))
        for ref, paragraphs in translations.items():
            codes = mapping(paragraphs)
            font = checked_font(original, codes, [ref], translations)
            text = "@".join(screen_lines(paragraphs)).translate(str.maketrans(codes))
            archive.writestr(ref+".txt", text.encode("latin1"))
            archive.writestr(ref+".shp", font)

    with ZipFile(temp) as archive:
        for name, ref in table.items():
            encoded, font = select(archive, name.lower())
            paragraphs = translations[ref]
            codes = mapping(paragraphs)
            verify_frames(font, codes)
            reverse = str.maketrans({slot: char for char, slot in codes.items()})
            decoded = encoded.decode("latin1").translate(reverse)
            if decoded.split("@") != screen_lines(paragraphs):
                raise ValueError(f"Invalid text for {name}")
            if decoded.replace("@", "").replace(" ", "") != "".join(paragraphs).replace(" ", ""):
                raise ValueError(f"Text loss in {name}")
    temp.replace(out)
    print(f"Verified {len(table)} maps and {len(translations)} resource pairs in {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    build(parser.parse_args().game)
