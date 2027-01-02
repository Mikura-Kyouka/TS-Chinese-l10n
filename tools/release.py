"""Build a Windows patch without reading an English installation."""
import argparse
import hashlib
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from tools import movie_preview, precompile, runtime
from tools.paths import ROOT

LOCAL = ROOT / "local"


def include(name):
    return (name in {"LICENSE", ".gitmodules", "PLAYTEST.md", "PLAYTEST.zh-CN.md", "DEVELOPMENT.md",
                     "TS-Chinese.txt", "TS-Chinese.en.txt",
                     "README.md", "README.zh-CN.md", ".github/workflows/patch.yml",
                     "tools/Game.exe.manifest", "translations/zh-CN.json", ".gitattributes"}
            or re.fullmatch(r"(native/[^/]+\.(cpp|cs|h|cmd)|tools/\w+\.py|config/[^/]+\.(json|ini)"
                            r"|translations/(subtitles/)?[^/]+\.zh-CN\.json"
                            r"|LICENSES/[^/]+\.txt|fonts/.+\.(bdf|otf|txt))", name) is not None)


def route_check(driver):
    with tempfile.TemporaryDirectory(dir=LOCAL) as test:
        root = Path(test)
        game = root / "TS-Chinese/game"
        game.mkdir(parents=True)
        for name in ("SUN.INI", "MOVIES01.MIX", "fsnod01.map", "expand01.mix", "example.sav", "test.dll"):
            (root / name).write_bytes(b"E")
        for name in ("Language.dll", "expand99.mix"):
            (game / name).write_bytes(b"C")
        shutil.copyfile(driver, game / "ddraw.dll")
        shutil.copyfile(ROOT / "config/playtest-ddraw.ini", game / "ddraw.ini")
        shutil.copyfile(LOCAL / "runtime/ts_l10n.dll", game / "ts_l10n.dll")
        shutil.copyfile(LOCAL / "runtime/routes_check.exe", game / "Game.exe")
        subprocess.run([game / "Game.exe"], cwd=game, timeout=30, check=True,
                       env=dict(os.environ, TS_CHINESE_REDIRECT="1"))
        if (game / "SUN.INI").exists() or (root / "SUN.INI").read_bytes() != b"S":
            raise ValueError("Shared settings check failed")


def stage(folder, source, driver, version):
    data = folder / "TS-Chinese/data"
    data.mkdir(parents=True)
    source.mkdir()
    (data / "version.txt").write_text(version, encoding="ascii")
    if not (ROOT / ".git").exists() and (ROOT / "cnc-source.zip").is_file():
        for entry in ROOT.iterdir():
            if entry.name == "local":
                continue
            for path in entry.rglob("*") if entry.is_dir() else [entry]:
                name = path.relative_to(ROOT)
                if path.is_file() and include(name.as_posix()):
                    (source / name).parent.mkdir(exist_ok=True, parents=True)
                    shutil.copyfile(path, source / name)
    else:
        tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
        files = [f for f in tracked if include(f)]
        subprocess.run(["git", "checkout-index", "--prefix=" + source.as_posix() + "/", "--", *files],
                       check=True, cwd=ROOT)
    for name in ("TS-Chinese.txt", "TS-Chinese.en.txt"):
        shutil.copyfile(source / name, folder / name)
    shutil.copyfile(source / "config/settings.ini", data.parent / "settings.ini")
    notices = data / "licenses"
    shutil.copytree(source / "LICENSES", notices)
    shutil.copyfile(source / "LICENSE", notices / "LICENSE")
    for path in (source / "fonts").rglob("*.txt"):
        target = notices / path.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    work = driver.parents[2]
    shutil.copyfile(work / "LICENSE", notices / "cnc-ddraw-LICENSE.txt")
    shutil.copyfile(work / "src/detours/LICENSE.md", notices / "Detours-LICENSE.md")
    shutil.copyfile(work / "cnc-source.zip", source / "cnc-source.zip")
    shutil.copyfile(driver, data / "ddraw.dll")
    shutil.copyfile(LOCAL / "runtime/ts_l10n.dll", data / "ts_l10n.dll")
    shutil.copyfile(source / "tools/Game.exe.manifest", data / "Game.exe.manifest")
    shutil.copyfile(source / "config/playtest-ddraw.ini", data / "ddraw.ini")
    (data / "patch.dat").write_bytes(precompile.compile_data())
    exe = folder / "TS-Chinese.exe"
    compiler = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework/v4.0.30319/csc.exe"
    inputs = sorted((source / "native").glob("Patch*.cs"))
    subprocess.run([compiler, "/nologo", "/target:winexe", "/platform:x86", "/codepage:65001",
                    "/out:" + str(exe), source / "native/StartChinese.cs", *inputs], cwd=folder, check=True)
    selector = folder / "TS-Missions.exe"
    subprocess.run([compiler, "/nologo", "/target:exe", "/platform:x86", "/codepage:65001",
                    "/out:" + str(selector), source / "native/Missions.cs", *inputs], cwd=folder, check=True)
    subprocess.run([exe, "--check"], cwd=folder, check=True, timeout=30)
    check_selector(selector)
    for args in (["--mission", "GDI3B"], ["--mission", "nod10a.map", "--difficulty", "hard"],
                 ["--difficulty", "normal", "--mission", "FSGDI09"],
                 ["--mission", "FSNOD03", "--difficulty", "easy"]):
        subprocess.run([exe, "--check", *args], cwd=folder, check=True, timeout=30)
    for args in (["--mission"], ["--mission", "GDI99A"], ["--mission", "../GDI1A.MAP"],
                 ["--difficulty", "easy"], ["--mission", "GDI1A", "--difficulty", "extreme"],
                 ["--mission", "NOD1A", "--mission", "GDI1A"]):
        result = subprocess.run([exe, "--check", *args], cwd=folder, timeout=30,
                                stderr=subprocess.PIPE)
        if result.returncode != 1:
            raise ValueError(f"Expected invalid campaign arguments: {args}")


def check_selector(selector):
    # Use the real entry's validation path without starting the game.
    keys = ("1\n4\n\n\n0\n2\nnod10a\n3\n\n0\n3\n9\n1\n\n0\n4\n3\n0\n0\n"
            "fsnod03\n1\n\n0\nbad\n\nGDI1A\n2\n0\nq\n")
    output = subprocess.run([selector, "--check"], input=keys.encode("ascii"),
                            stdout=subprocess.PIPE, check=True, timeout=30).stdout.decode("utf8")
    launches = re.findall(r"TS-Chinese\.exe --mission (\w+) --difficulty (\w+)", output)
    if launches != [("GDI3B", "normal"), ("NOD10A", "hard"), ("FSGDI09", "easy"),
                    ("FSNOD03", "easy")]:
        raise ValueError(f"Unexpected mission selection: {launches}")
    if not all(title in output for title in ("占领火车站", "特拉托斯的谢幕", "未找到任务")):
        raise ValueError("Missing Chinese selector text")


def package(folder, target, player=False):
    with ZipFile(target, "w", compression=ZIP_DEFLATED) as z:
        for path in sorted(folder.rglob("*")):
            if not path.is_file():
                continue
            name = path.relative_to(folder).as_posix()
            if name.lower().endswith((".mix", ".map", ".vqa", ".sav", ".tsv", ".log", ".inc",
                                      "game.exe", "language.dll")) or "local/" in name:
                raise ValueError(name)
            if player and ("python" in name.lower() or path.suffix.lower() in
                           {".py", ".pyc", ".pyd", ".bdf", ".otf", ".cpp", ".cs", ".zip"}):
                raise ValueError(name)
            z.write(path, name)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    target.with_suffix(".zip.sha256").write_bytes(f"{digest}  {target.name}\n".encode("ascii"))
    print(target, digest)


def build(version):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]{0,63}", version):
        raise ValueError("Invalid version")
    runtime.build()
    subprocess.run(["cmd.exe", "/d", "/c", r"native\build.cmd"], cwd=ROOT, check=True)
    driver = movie_preview.compile_driver(True)
    dist = LOCAL / "dist"
    dist.mkdir(exist_ok=True)
    route_check(driver)
    with tempfile.TemporaryDirectory(dir=LOCAL) as tmp:
        folder, source = Path(tmp) / "player", Path(tmp) / "source"
        stage(folder, source, driver, version)
        package(folder, dist / f"TS-Chinese-{version}.zip", player=True)
        package(source, dist / f"TS-Chinese-{version}-source.zip")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    build(parser.parse_args().version)
