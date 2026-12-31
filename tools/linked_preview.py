"""Prepare a disposable hard-link experiment. Never link to the installation."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

from tools import install
from tools.paths import ROOT


def prepare(source, archive):
    if hashlib.sha256((source / "Game.exe").read_bytes()).hexdigest() != install.GAME_HASH:
        raise ValueError("Expected the EA freeware baseline")
    local = (ROOT / "local").resolve()
    if source == local or source in local.parents or (source / "TS-Chinese").exists():
        raise ValueError("Use a clean SUN folder")
    base = Path(tempfile.mkdtemp(prefix="linked-", dir=local))
    sun = base / "SUN"
    shutil.copytree(source, sun)
    with ZipFile(archive) as package:
        if any((sun / name).is_file() for name in package.namelist()):
            raise ValueError("Patch overlaps the baseline")
        package.extractall(sun)
    subprocess.run([sun / "TS-Chinese.exe", "--prepare-only"], cwd=sun, check=True, timeout=90)
    private = sun / "TS-Chinese/game"
    backup = base / "unused"
    backup.mkdir()
    for name in ["Game.exe", *install.LIBRARIES]:
        original = sun / name
        copy = private / name
        if not copy.exists():
            continue
        if original.samefile(source / name) or original.read_bytes() != copy.read_bytes():
            raise ValueError(name)
        copy.rename(backup / name)
        if name.lower() in ("game.exe", "blowfish.dll"):
            os.link(original, copy)
            if not copy.samefile(original):
                raise ValueError(name)
    ini = sun / "SUN.INI"
    data = ini.read_bytes()
    for key, value in [(b"ScreenWidth", b"1920"), (b"ScreenHeight", b"1080")]:
        data, count = re.subn(rb"(?im)^" + key + rb"=\d+", key + b"=" + value, data)
        if count != 1:
            raise ValueError(key)
    ini.write_bytes(data)
    subprocess.run([sun / "TS-Chinese.exe", "--prepare-only"], cwd=sun, check=True, timeout=90)
    print(sun / "TS-Chinese.exe")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("archive", type=Path, help="Trusted locally built player ZIP")
    args = parser.parse_args()
    prepare(args.game.resolve(), args.archive)
