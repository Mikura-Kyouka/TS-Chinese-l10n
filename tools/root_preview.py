"""Private side-by-side assembly test. Only use newly created SUN copies."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

from tools.paths import ROOT
from tools import install

LOCAL = ROOT / "local"
NS = "urn:schemas-microsoft-com:asm.v1"


def driver_files(patch, driver=None):
    shutil.copyfile(driver or LOCAL / "movie-driver/bin/Release/ddraw.dll", patch / "ddraw.dll")
    shutil.copyfile(LOCAL / "runtime/ts_l10n.dll", patch / "ts_l10n.dll")
    ini = (ROOT / "config/playtest-ddraw.ini").read_bytes()
    (patch / "ddraw.ini").write_bytes(ini.replace(b"checkfile=.\\blowfish.dll",
                                                 b"checkfile=..\\blowfish.dll"))


def manifests(sun):
    ET.register_namespace("", NS)
    app = ET.parse(ROOT / "tools/Game.exe.manifest")
    identity = dict(type="win32", name="TS-Chinese", version="1.0.0.0", processorArchitecture="x86")
    dep = ET.SubElement(ET.SubElement(app.getroot(), "dependency"), "dependentAssembly")
    ET.SubElement(dep, "assemblyIdentity", identity)
    assembly = ET.Element("assembly", xmlns=NS, manifestVersion="1.0")
    ET.SubElement(assembly, "assemblyIdentity", identity)
    for name in ("ddraw.dll", "ts_l10n.dll"):
        ET.SubElement(assembly, "file", name=name)
    with (sun / "TS-Chinese/TS-Chinese.manifest").open("xb") as f:
        ET.ElementTree(assembly).write(f, encoding="utf-8", xml_declaration=True)
    with (sun / "Game.exe.manifest").open("xb") as f:
        app.write(f, encoding="utf-8", xml_declaration=True)


def check():
    with tempfile.TemporaryDirectory(dir=LOCAL) as tmp:
        sun = Path(tmp)
        patch = sun / "TS-Chinese"
        patch.mkdir()
        manifests(sun)
        shutil.copyfile(LOCAL / "runtime/routes_check.exe", sun / "Game.exe")
        driver_files(patch)
        for name in ("SUN.INI", "MOVIES01.MIX", "fsnod01.map", "expand01.mix", "example.sav", "test.dll"):
            (sun / name).write_bytes(b"E")
        for name in ("expand99.mix", "ecache99.mix", "MISSION.INI"):
            (patch / name).write_bytes(b"C")
        for folder in (sun, patch):
            shutil.copyfile(LOCAL / "runtime/ts_l10n.dll", folder / "Language.dll")
        english = dict(os.environ)
        english.pop("TS_CHINESE_REDIRECT", None)
        subprocess.run([sun / "Game.exe"], cwd=sun, env=english, check=True, timeout=15)
        subprocess.run([sun / "Game.exe"], cwd=patch, env=dict(os.environ, TS_CHINESE_REDIRECT="root"),
                       check=True, timeout=15)
        if (patch / "SUN.INI").exists() or (sun / "SUN.INI").read_bytes() != b"S":
            raise ValueError("Shared settings check failed")
        subprocess.run([sun / "Game.exe"], cwd=sun, env=english, check=True, timeout=15)
        if (patch / "example.sav").read_bytes() != b"C" or (sun / "example.sav").read_bytes() != b"E":
            raise ValueError("Same-name saves collided")


def prepare(source, *, driver=None):
    source = source.resolve()
    if (source in LOCAL.parents or source == LOCAL or
            hashlib.sha256((source / "Game.exe").read_bytes()).hexdigest() != install.GAME_HASH):
        raise ValueError("Expected a locally prepared EA preview")
    sun = Path(tempfile.mkdtemp(prefix="root-", dir=LOCAL)) / "SUN"
    sun.mkdir()
    for item in source.iterdir():
        if item.is_file() and not item.name.lower().startswith("ts-chinese"):
            shutil.copyfile(item, sun / item.name)
    patch = sun / "TS-Chinese"
    patch.mkdir()
    names = ("Language.dll ts-names.tsv expand99.mix ecache98.mix ecache99.mix "
             "MISSION.INI MISSION1.INI BATTLE.INI BATTLEFS.INI TUTORIAL.INI")
    for name in names.split():
        shutil.copyfile(source / "TS-Chinese/game" / name, patch / name)
    driver_files(patch, driver)
    manifests(sun)
    ini = sun / "SUN.INI"
    data = ini.read_bytes()
    for key, value in [(b"ScreenWidth", b"1920"), (b"ScreenHeight", b"1080")]:
        data = re.sub(rb"(?im)^" + key + rb"=\d+", key + b"=" + value, data)
    ini.write_bytes(data)
    compiler = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework/v4.0.30319/csc.exe"
    launcher = sun / "TS-Chinese.exe"
    subprocess.run([compiler, "/nologo", "/target:winexe", "/platform:x86",
                    "/out:" + str(launcher), ROOT / "native/RootPreview.cs"], check=True)
    print(launcher)
    return sun


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", type=Path)
    args = parser.parse_args()
    check()
    if args.prepared:
        prepare(args.prepared)
