"""Generate a private game copy using only the player's English installation."""
import ctypes
import hashlib
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from tools import briefing_live, menu, runtime, subtitles, units
from tools.paths import ROOT
from tools.map_messages import EA_MAPS, loose_maps


GAME_HASH = "bb26c4c7ad134a6f21f936f11f128816b2489a1917ecb0aa0e302ca31e1c86d5"
LIBRARIES = {
    "blowfish.dll": "8597147F8A2F8263F0FD295FFC16EF6AE5B46E16EB7AB8812AE2C6D8C4A98DE3",
    "clcd16.dll": "C9CF95564C2D5A57A89832F127A9E4D8CA3628BE45277F75E38E22D91821AFA0",
    "clcd32.dll": "065100C46E152FFF178F56CBD1B7D486D26B1F3E4C624F4EBCDAD3A3985F3CDD",
    "dplayerx.dll": "200783D2DC07807E55B2736CF33788A9A957DA4CBA72CAEB370AAB7E6D861866",
    "drvmgt.dll": "F6D5912B881D77431ECC26F7123241B6E98E43CD52B774AE4498A6C057C95A56",
    "patchw32.dll": "8EA1EACD4E382B69A0D234416E041F074970A27308EC2871133D93ABA111F84B",
}


def validate(game, target):
    if target.exists():
        raise FileExistsError("The destination already exists. Extract a fresh patch folder.")
    nested = target == game / "TS-Chinese/game" and target.resolve() == target
    if not nested and (target.parent.is_relative_to(game) or game.is_relative_to(target.parent)):
        raise ValueError("Unexpected destination inside the English game.")
    digest = hashlib.sha256((game / "Game.exe").read_bytes()).hexdigest()
    if digest != GAME_HASH:
        raise ValueError(f"Unsupported Game.exe ({digest[:12]}). 请选择 ModDB 的 EA 免费版 SUN 目录。 "
                         "Select the EA freeware SUN folder from ModDB.")
    if (game / "maps03.mix").exists() or (game / "movies03.mix").exists():
        raise ValueError("Mixed installation. Select the original EA freeware SUN folder.")
    loose_maps(game)
    for name in ("blowfish.dll", "Language.dll", "SUN.INI", "movies01.mix",
                 "movies02.mix", "expand01.mix"):
        if not (game / name).is_file():
            raise ValueError("Missing " + name)
    for name in ("expand99.mix", "ecache98.mix", "ecache99.mix"):
        if (game / name).exists():
            raise ValueError("Existing override " + name + ". Select a clean English copy.")
    for name, expected in LIBRARIES.items():
        path = game / name
        if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest().upper() != expected:
            raise ValueError("Unsupported " + name)


def install(game):
    target = ROOT.parent / "game"
    game = game.resolve(strict=True)
    validate(game, target)
    if ctypes.windll.kernel32.GetACP() != 936:
        raise ValueError("This alpha requires Windows code page 936.")
    subtitles.build(game)
    maps = [key.split("/")[0] for key in runtime.catalog(game) if key.endswith("/TITLE")]
    names = units.tooltip_index(units.reviewed_catalogs(game), maps)
    menu.build(game)
    with TemporaryDirectory(dir=target.parent) as temp:
        dest = Path(temp) / "game"
        dest.mkdir()
        for filename in EA_MAPS:
            shutil.copyfile(game / filename, dest / filename)
        for path in game.iterdir():
            name = path.name.lower()
            if path.is_file() and (path.suffix.lower() in {".mix", ".vqa", ".tlb", ".dsk", ".016", ".256"}
                    or name in LIBRARIES or name in {"game.exe", "game.icd", "sun.ini", "keyboard.ini", "sun.lcf"}):
                shutil.copyfile(path, dest / path.name)
        shutil.copyfile(ROOT / "tools/Game.exe.manifest", dest / "Game.exe.manifest")
        shutil.copyfile(ROOT / "local/expand99.mix", dest / "expand99.mix")
        for name in ("ddraw.dll", "ts_l10n.dll", "ddraw.ini"):
            shutil.copyfile(ROOT / "bin" / name, dest / name)
        runtime.write_names(dest, names)
        briefing_live.build(game, dest)
        shutil.copyfile(ROOT / "version.txt", dest / "patch-version.txt")
        dest.rename(target)


if __name__ == "__main__":
    try:
        if ROOT.name != "data" or ROOT.parent.name != "TS-Chinese":
            raise ValueError("Run TS-Chinese.exe in the EA freeware SUN folder.")
        install(ROOT.parent.parent)
    except Exception as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
