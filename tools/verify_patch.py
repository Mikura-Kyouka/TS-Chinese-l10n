"""Compare a trusted player ZIP with developer outputs on a disposable EA copy."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

from tools import briefing_live, map_hover, map_messages, menu, movie_preview, runtime, score_preview, units
from tools.paths import ROOT
from tools.language_audit import compare


def digest(path):
    with path.open("rb") as stream:
        result = hashlib.sha256()
        for block in iter(lambda: stream.read(1048576), b""):
            result.update(block)
        return result.digest()


def verify(game, archive):
    movie_preview.mission_movies(map_messages.campaign_maps(game))
    selectors = json.loads((ROOT / "config/campaign-prompts.json").read_text("utf8"))
    movie_preview.mission_stages(selectors, game)
    if selectors != map_messages.index_maps(game):
        raise ValueError("Campaign prompt selectors differ")
    score_preview.verify(game)
    with tempfile.TemporaryDirectory() as out:
        local, cloud = Path(out) / "ea.inc", Path(out) / "cloud.inc"
        map_hover.write_include(game, local)
        map_hover.write_include(None, cloud)
        if digest(local) != digest(cloud):
            raise ValueError("Region pages differ from EA build")
    menu.build(game)
    with tempfile.TemporaryDirectory(dir=ROOT / "local") as tmp:
        sun = Path(tmp) / "测试 SUN"
        shutil.copytree(game, sun)
        originals = {p: digest(p) for p in sun.rglob("*") if p.is_file()}
        with ZipFile(archive) as package:
            if any(sun / name in originals for name in package.namelist()):
                raise ValueError("Use a clean EA installation")
            package.extractall(sun)
        settings = sun / "TS-Chinese/settings.ini"
        if digest(settings) != digest(ROOT / "config/settings.ini"):
            raise ValueError("Unexpected scrolling defaults")
        settings.write_bytes(b"[Scrolling]\r\nRealTimeDrag=no\r\n")
        target = sun / "TS-Chinese/game"
        save = target / "probe.sav"
        for attempt in range(2):
            subprocess.run([sun / "TS-Chinese.exe", "--prepare-only"], cwd=sun, check=True,
                           timeout=90, env=dict(os.environ, PATH=""))
            if settings.read_bytes() != b"[Scrolling]\r\nRealTimeDrag=no\r\n":
                raise ValueError("Player settings overwritten")
            if not attempt:
                with save.open("xb") as stream:
                    stream.write(b"private")
        if save.read_bytes() != b"private" or (sun / save.name).exists():
            raise ValueError("Private save changed")
        for path, before in originals.items():
            shared = (path.suffix.lower() in {".mix", ".map", ".vqa"}
                      or path.name.lower() in {"sun.ini", "keyboard.ini"})
            if digest(path) != before or (shared and (target / path.name).exists()):
                raise ValueError(path.name)
        compare(game, target)
        reference = Path(tmp) / "reference"
        reference.mkdir()
        shutil.copyfile(ROOT / "local/expand99.mix", reference / "expand99.mix")
        maps = [key.split("/")[0] for key in runtime.catalog(game) if key.endswith("/TITLE")]
        runtime.write_names(reference, units.tooltip_index(units.reviewed_catalogs(game), maps))
        briefing_live.build(game, reference)
        for path in reference.iterdir():
            if digest(path) != digest(target / path.name):
                raise ValueError("Output differs: " + path.name)
        print("Matched", sorted(p.name for p in reference.iterdir()), "and preserved", len(originals), "files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    verify(args.game.resolve(), args.archive)
