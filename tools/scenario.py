"""Assemble a private, single-map localization preview outside the installation."""
import argparse
import json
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


def build(game, name, *, pixel_latin=False):
    actions = index_maps(game)
    base, original = briefing_probe.source(game, 0)
    expansion = name.upper().startswith("FS")
    data = briefing_probe.source(game, 1)[0] if expansion else base
    ini = "MISSION1.INI" if expansion else "MISSION.INI"
    key, ref, ids = selection(name, parse(data.decode("latin1")), actions)
    translations = json.loads((TRANSLATIONS / "briefings.zh-CN.json").read_text("utf8"))
    directory = "scenarios-pixel" if pixel_latin else "scenarios"
    target = ROOT / "local" / directory / (key + ".zip")
    target.parent.mkdir(parents=True, exist_ok=True)
    expected = files_for(ini, ids)
    with TemporaryDirectory(dir=target.parent) as temp:
        out = Path(temp)
        briefing_probe.package(data, original, [key], translations, out, ini,
                               isolated=True, dialogs=game, pixel_latin=pixel_latin)
        campaigns.write_tables(game, out)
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
    args = parser.parse_args()
    build(args.game, args.map, pixel_latin=args.pixel_latin)
