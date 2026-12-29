"""Create a fresh private Windows preview for GDI1A or all campaigns."""
import argparse
import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from tools import menu, scenario
from tools.paths import ROOT


def enable_composition(data):
    """Change only the existing cnc-ddraw Game.exe override in the copy."""
    in_game = False
    lines = data.splitlines(keepends=True)
    for index, line in enumerate(lines):
        if line.lstrip().startswith(b"["):
            in_game = line.strip().lower() == b"[game]"
        elif in_game:
            lines[index] = re.sub(rb"(?i)^([ \t]*nonexclusive[ \t]*=[ \t]*)false\b",
                                  rb"\g<1>true", line)
    return b"".join(lines)


def build(game, name="preview", *, resources=None):
    if not name.isascii() or not name.replace("-", "").isalnum():
        raise ValueError("Use letters, digits and hyphens for the preview name")
    local = ROOT / "local"
    out = local / name
    if out.exists():
        raise FileExistsError(f"{out} exists. Use --name to choose a new folder.")
    menu.build(game)
    with TemporaryDirectory(dir=local) as temp:
        staged = Path(temp) / "preview"
        assemble(game, staged, resources)
        staged.rename(out)
    print(f'.\\local\\{out.name}\\briefing.exe .\\local\\{out.name}\\game')


def assemble(game, out, resources):
    local = ROOT / "local"
    dest = out / "game"
    dest.mkdir(parents=True)
    for item in game.iterdir():
        if item.is_file() and (
            item.suffix.lower() in {".mix", ".vqa", ".tlb", ".dsk", ".016", ".256"}
            or item.name.lower() in {
                "game.exe", "game.icd", "sun.ini", "keyboard.ini", "sun.lcf",
                "ddraw.ini", "ddraw.dll", "blowfish.dll", "clcd16.dll",
                "clcd32.dll", "dplayerx.dll", "drvmgt.dll", "patchw32.dll",
            }
        ):
            if item.name.lower() in {"expand99.mix", "ecache98.mix", "ecache99.mix"}:
                raise ValueError("Use an English copy without preview overrides")
            shutil.copyfile(item, dest / item.name)
    config = dest / "ddraw.ini"
    if config.is_file():
        config.write_bytes(enable_composition(config.read_bytes()))
    if (game / "Shaders").is_dir():
        shutil.copytree(game / "Shaders", dest / "Shaders")
    shutil.copyfile(ROOT / "tools/Game.exe.manifest", dest / "Game.exe.manifest")
    shutil.copyfile(local / "expand99.mix", dest / "expand99.mix")
    if resources:
        resources(game, dest)
    else:
        with ZipFile(scenario.build(game, "GDI1A")) as archive:
            for name in archive.namelist():
                if name != Path(name).name:
                    raise ValueError(name)
                with (dest / name).open("xb") as stream:
                    stream.write(archive.read(name))
    for name in ("briefing.exe", "ts_l10n.dll", "OFL.txt"):
        shutil.copyfile(local / "runtime" / name, out / name)
    shutil.copytree(local / "runtime/LICENSES", out / "LICENSES")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--name", default="preview")
    args = parser.parse_args()
    build(args.game, args.name)
