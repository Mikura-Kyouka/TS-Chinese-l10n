"""Check loader search order with a synthetic x86 host, never Game.exe."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from tools.paths import ROOT


def run(host, cwd, *args):
    result = subprocess.check_output([host, *args], cwd=cwd, text=True, encoding="mbcs", timeout=15)
    print(host.relative_to(host.parents[1]), "from", cwd.name)
    print(result)
    return dict(line.split("=", 1) for line in result.splitlines())


def probe(linked=False, renderer=False, prepared=None):
    locator = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft Visual Studio/Installer/vswhere.exe"
    vs = subprocess.check_output([locator, "-latest", "-products", "*", "-requires",
                                  "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
                                  "-property", "installationPath"], text=True).strip()
    setup = Path(vs) / "VC/Auxiliary/Build/vcvars32.bat"
    local = ROOT / "local"
    local.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=local) as tmp:
        sun = Path(tmp)
        patch = sun / "TS-Chinese"
        patch.mkdir()
        shutil.copyfile(ROOT / "native/loader_probe.cpp", sun / "host.cpp")
        shutil.copyfile(ROOT / "tools/Game.exe.manifest", sun / "private.xml")
        (sun / "private.rc").write_text('2 24 "private.xml"\n', encoding="ascii")
        (sun / "build.cmd").write_text(
            '@call "%VS_SETUP%" >nul || exit /b 1\n'
            '@rc /nologo private.rc || exit /b 1\n'
            '@cl /nologo /W4 /WX /MT host.cpp ddraw.lib /Fe:host.exe /link /manifest:no || exit /b 1\n'
            '@link /nologo /dll /noentry /machine:x86 /out:launcher.dll private.res || exit /b 1\n'
            + ('@cl /nologo /EHsc /std:c++17 /O2 /MT /W4 /WX /DTS_DUAL_DRIVER /I"%RUNTIME%" '
               '"%NATIVE%\\ddraw_check.cpp" "%RUNTIME%\\ts_l10n.lib" user32.lib ddraw.lib '
               '/Fe:surface.exe || exit /b 1\n' if renderer else '')
            + '@cl /nologo /c marker.c || exit /b 1\n'
            '@link /nologo /dll /noentry /machine:x86 /out:marker.dll marker.obj\n', encoding="ascii")
        (sun / "marker.c").write_text("int marker;\n", encoding="ascii")
        subprocess.run(["cmd.exe", "/d", "/c", "build.cmd"], cwd=sun,
                       env=dict(os.environ, VS_SETUP=str(setup), RUNTIME=str(local / "runtime"),
                                NATIVE=str(ROOT / "native")), check=True)
        # Inert entry-point-free DLLs. The private ddraw marker cannot satisfy DirectDrawCreate.
        for folder in (sun, patch):
            shutil.copyfile(sun / "marker.dll", folder / "Language.dll")
        shutil.copyfile(patch / "Language.dll", patch / "ddraw.dll")
        for cwd in (sun, patch):
            paths = run(sun / "host.exe", cwd)
            if (Path(paths["bare"]).parent != sun or Path(paths["static"]).parent == patch
                    or Path(paths["absolute"]).parent != cwd):
                raise ValueError("Unexpected loader search order")
        if not (linked or renderer):
            return
        host = sun / "host.exe"
        shutil.copyfile(local / "movie-driver/bin/Release/ddraw.dll", patch / "ddraw.dll")
        shutil.copyfile(local / "runtime/ts_l10n.dll", patch / "ts_l10n.dll")
        shutil.copyfile(ROOT / "config/playtest-ddraw.ini", patch / "ddraw.ini")
        if renderer:
            if prepared:
                shutil.copyfile(prepared / "Language.dll", sun / "Language.dll")
                shutil.copyfile(prepared / "TS-Chinese/game/Language.dll", patch / "Language.dll")
                shutil.copyfile(prepared / "blowfish.dll", sun / "blowfish.dll")
            paths = run(host, patch, patch / "ddraw.dll", sun / "launcher.dll",
                        *(["--resources"] if prepared else []))
            if (Path(paths["private"]).parent != patch or Path(paths["static"]).parent == patch
                    or paths["distinct"] != "1" or paths["scoped"] != "1"
                    or Path(paths["absolute"]).parent != patch):
                raise ValueError("Explicit renderer selection failed")
            if prepared and (paths.get("resources") != "1" or Path(paths["com"]).parent != sun):
                raise ValueError("Private language or COM check failed")
            shutil.copyfile(local / "runtime/ts_l10n.dll", sun / "ts_l10n.dll")
            subprocess.run([sun / "surface.exe", patch / "ddraw.dll"], cwd=patch,
                           timeout=60, check=True)
        if not linked:
            return
        private = patch / "host.exe"
        original = host.read_bytes()
        os.link(host, private)
        if not host.samefile(private):
            raise ValueError("Expected one file identity")
        shutil.copyfile(ROOT / "tools/Game.exe.manifest", patch / "host.exe.manifest")
        for exe, cwd in ((private, sun), (private, patch), (host, sun)):
            paths = run(exe, cwd)
            if (Path(paths["bare"]).parent != exe.parent
                    or (Path(paths["static"]).parent == patch) != (exe == private)
                    or paths["manifest"] != str(int(exe == private))):
                raise ValueError("Unexpected module or COM selection")
        private.unlink()
        if host.read_bytes() != original:
            raise ValueError("Original host changed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--linked", action="store_true")
    parser.add_argument("--renderer", action="store_true")
    parser.add_argument("--prepared", type=Path, help="Trusted locally prepared EA SUN folder")
    args = parser.parse_args()
    probe(args.linked, args.renderer or bool(args.prepared), args.prepared)
