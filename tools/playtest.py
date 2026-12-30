"""Prepare one private bilingual playtest folder after the x86 runtime build."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess

from tools import movie_preview
from tools.paths import ROOT


def compile_launcher(folder):
    exe = folder / "Playtest.exe"
    if exe.exists():
        raise FileExistsError(exe)
    compiler = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework/v4.0.30319/csc.exe"
    subprocess.run([compiler, "/nologo", "/target:winexe", "/platform:x86", "/codepage:65001",
                    "/resource:PLAYTEST.zh-CN.md,zh", "/resource:PLAYTEST.md,en",
                    "/out:" + str(exe), ROOT / "native/Playtest.cs"], cwd=ROOT, check=True)
    return exe


def launcher(folder):
    folder = folder.resolve()
    if folder.parent != (ROOT / "local").resolve() or not (folder / "game").is_dir():
        raise ValueError("Expected a private campaign preview")
    exe = compile_launcher(folder)
    subprocess.run([exe, "--check"], cwd=folder, check=True, timeout=30)
    # Keep the obsolete companion out of the tester's folder.
    for name in ("briefing.exe", "ts_l10n.dll"):
        item = folder / name
        if item.read_bytes() != (ROOT / "local/runtime" / name).read_bytes():
            raise ValueError("Unexpected companion output")
        item.unlink()
    for name in ("PLAYTEST.zh-CN.md", "PLAYTEST.md", "LICENSE"):
        shutil.copyfile(ROOT / name, folder / name)
    shutil.copytree(ROOT / "LICENSES", folder / "LICENSES/project")
    print(exe)


def build(game, name):
    movie_preview.build(game, name, briefings=True)
    launcher(ROOT / "local" / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--name", default="ts-zh-demo")
    args = parser.parse_args()
    build(args.game, args.name)
