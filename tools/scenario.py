"""Assemble a private, single-map localization preview outside the installation."""
import argparse
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from tools import briefing_probe, campaigns, tutorial
from tools.map_messages import index_maps
from tools.missions import parse
from tools.paths import ROOT, TRANSLATIONS


def selection(name, records, actions):
    key = name.upper().removesuffix(".MAP")
    if key not in actions or key + ".MAP" not in records:
        raise ValueError(f"Unknown map {name}")
    return key, records[key + ".MAP"]["briefing"], actions[key]


def files_for(ini, ids):
    files = {"Language.dll", "ecache99.mix", "BATTLE.INI", "BATTLEFS.INI", ini}
    if ids:
        files.update(("ecache98.mix", "TUTORIAL.INI"))
    return files


def start_table(data, key):
    """Redirect only the matching campaign in a disposable preview."""
    match = re.fullmatch(r"(FS)?(GDI|NOD)\d+[A-D]?", key)
    if not match:
        raise ValueError("Invalid campaign map ID")
    addon, side = match.groups()
    first = "FS" + side + "01" if addon else side + "1A"
    rows = data.split(b"\r\n")
    source = b"Scenario=" + first.encode("ascii") + b".MAP"
    if rows.count(source) != 1:
        raise ValueError("Missing or repeated campaign opener")
    rows[rows.index(source)] = b"Scenario=" + key.encode("ascii") + b".MAP"
    return b"\r\n".join(rows)


def build(game, name, *, pixel_latin=False, direct_start=False):
    actions = index_maps(game)
    base, original = briefing_probe.source(game, 0)
    expansion = name.upper().startswith("FS")
    data = briefing_probe.source(game, 1)[0] if expansion else base
    ini = "MISSION1.INI" if expansion else "MISSION.INI"
    key, ref, ids = selection(name, parse(data.decode("latin1")), actions)
    translations = json.loads((TRANSLATIONS / "briefings.zh-CN.json").read_text("utf8"))
    directory = "scenarios-pixel" if pixel_latin else "scenarios"
    if direct_start:
        directory += "-direct"
    target = ROOT / "local" / directory / (key + ".zip")
    target.parent.mkdir(parents=True, exist_ok=True)
    expected = files_for(ini, ids)
    with TemporaryDirectory(dir=target.parent) as temp:
        out = Path(temp)
        briefing_probe.package(data, original, [key], translations, out, ini,
                               isolated=True, dialogs=game, pixel_latin=pixel_latin)
        campaigns.write_tables(game, out)
        if direct_start:
            table = out / ("BATTLEFS.INI" if expansion else "BATTLE.INI")
            table.write_bytes(start_table(table.read_bytes(), key))
        if ids:
            tutorial.package(out, ids, *tutorial.resources(game), pixel_latin=pixel_latin)
        if {p.name for p in out.iterdir()} != expected:
            raise ValueError("Unexpected scenario output")
        archive = out / target.name
        with ZipFile(archive, "w", compression=ZIP_DEFLATED) as package:
            for file in sorted(expected):
                package.write(out / file, file)
        with ZipFile(archive) as package:
            if package.namelist() != sorted(expected):
                raise ValueError("Unexpected preview contents")
            for file in expected:
                if package.read(file) != (out / file).read_bytes():
                    raise ValueError(f"Preview readback failed for {file}")
        archive.replace(target)
    print(f"{key}: briefing {ref}, {len(ids)} messages in {target}")
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("map")
    parser.add_argument("--pixel-latin", action="store_true",
                        help="Use Fusion Pixel for Latin text in briefings and battlefield messages")
    parser.add_argument("--direct-start", action="store_true",
                        help="Start the chosen campaign on this map for isolated testing")
    args = parser.parse_args()
    build(args.game, args.map, pixel_latin=args.pixel_latin, direct_start=args.direct_start)
