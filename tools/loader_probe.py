"""Check loader search order with a synthetic x86 host, never Game.exe."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from tools.paths import ROOT


def probe():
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
        (sun / "build.cmd").write_text(
            '@call "%VS_SETUP%" >nul || exit /b 1\n'
            '@cl /nologo /W4 /WX /MT host.cpp ddraw.lib /Fe:host.exe || exit /b 1\n'
            '@cl /nologo /c marker.c || exit /b 1\n'
            '@link /nologo /dll /noentry /machine:x86 /out:marker.dll marker.obj\n', encoding="ascii")
        (sun / "marker.c").write_text("int marker;\n", encoding="ascii")
        subprocess.run(["cmd.exe", "/d", "/c", "build.cmd"], cwd=sun,
                       env=dict(os.environ, VS_SETUP=str(setup)), check=True)
        # Inert entry-point-free DLLs. The private ddraw marker cannot satisfy DirectDrawCreate.
        for folder in (sun, patch):
            shutil.copyfile(sun / "marker.dll", folder / "Language.dll")
        shutil.copyfile(patch / "Language.dll", patch / "ddraw.dll")
        for cwd in (sun, patch):
            result = subprocess.check_output([sun / "host.exe"], cwd=cwd, text=True,
                                             encoding="mbcs", timeout=15)
            print("Working directory", cwd.name)
            print(result)
            paths = dict(line.split("=", 1) for line in result.splitlines())
            if (Path(paths["bare"]).parent != sun or Path(paths["static"]).parent == patch
                    or Path(paths["absolute"]).parent != cwd):
                raise ValueError("Unexpected loader search order")


if __name__ == "__main__":
    probe()
