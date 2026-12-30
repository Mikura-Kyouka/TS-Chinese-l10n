"""Generate a private game copy using only the player's English installation."""
import ctypes
import hashlib
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from tools import briefing_live, menu, runtime, subtitles, units
from tools.paths import ROOT


GAME_HASH = "314b9a18de277064c3234493e309384b44691cc9be5a89fa68448af166852283"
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
    if target.parent.is_relative_to(game) or game.is_relative_to(target.parent):
        raise ValueError("Extract the patch separately from the English game.")
    if hashlib.sha256((game / "Game.exe").read_bytes()).hexdigest() != GAME_HASH:
        raise ValueError("Unsupported Game.exe. Select English 2.03 with Firestorm.")
    for name in ("blowfish.dll", "Language.dll", "SUN.INI", "movies01.mix",
                 "movies02.mix", "movies03.mix", "expand01.mix"):
        if not (game / name).is_file():
            raise ValueError("Missing " + name)
    for name in ("expand99.mix", "ecache98.mix", "ecache99.mix"):
        if (game / name).exists():
            raise ValueError("Existing override " + name + ". Select a clean English copy.")
    for name, digest in LIBRARIES.items():
        path = game / name
        if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest().upper() != digest:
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
        dest.rename(target)


if __name__ == "__main__":
    try:
        install(Path(sys.argv[1]))
    except Exception as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
