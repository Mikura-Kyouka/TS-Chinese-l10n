"""Build a private caption-enabled cnc-ddraw from a pinned local checkout."""
import argparse
from contextlib import redirect_stdout
import io
import os
import shutil
import subprocess
import zipfile
from pathlib import Path
from tools.paths import ROOT
from tools import preview

REVISION = "541b5de218ec3fbd6ea91e606ebfadc07c1786b0"
LOCAL = ROOT / "local"


def compile_driver(briefings=False):
    source = LOCAL / "cnc-src"
    archive = subprocess.check_output(["git", "archive", "--format=zip", REVISION], cwd=source)
    work = LOCAL / "movie-driver"
    with zipfile.ZipFile(io.BytesIO(archive)) as files:
        files.extractall(work)
    render = work / "src/render_d3d9.c"
    raw = render.read_bytes()
    marker = b"IDirect3DTexture9_UnlockRect(g_d3d9.surface_tex[tex_index], 0);"
    if raw.count(marker) != 1:
        raise ValueError("Unexpected upload path")
    render.write_bytes(b"extern void ts_movie_upload(void*, int, int, int, int);\n" +
                       raw.replace(marker, b"ts_movie_upload(lock_rc.pBits, lock_rc.Pitch, "
                                   b"g_ddraw.primary->width, g_ddraw.primary->height, "
                                   b"g_ddraw.primary->bpp);\n                    " + marker))
    if briefings:
        surface = work / "src/ddsurface.c"
        raw = surface.read_bytes()
        marker = b"HRESULT dds_Unlock(IDirectDrawSurfaceImpl* This, LPRECT lpRect)"
        if raw.count(marker) != 1:
            raise ValueError("Unexpected surface unlock path")
        pos = raw.index(b"{", raw.index(marker)) + 1
        surface.write_bytes(b"extern void ts_briefing_tick(void);\n" + raw[:pos] +
                            b"\n    ts_briefing_tick();\n" + raw[pos:])
    project = work / "cnc-ddraw.vcxproj"
    project.write_bytes(project.read_bytes().replace(
        b"<Link>", b"<Link><GenerateDebugInformation>false</GenerateDebugInformation>").replace(
        b"<ClCompile>", b"<ClCompile><DebugInformationFormat>None</DebugInformationFormat>"
        b"<MultiProcessorCompilation>true</MultiProcessorCompilation>").replace(
        b"avifil32.lib;", b"movie_upload.obj;ts_l10n.lib;bcrypt.lib;avifil32.lib;"))
    runtime = LOCAL / "runtime"
    shutil.copyfile(runtime / "ts_l10n.lib", work / "ts_l10n.lib")
    where = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft Visual Studio/Installer/vswhere.exe"
    vs = subprocess.check_output([where, "-latest", "-products", "*", "-requires",
                                  "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
                                  "-property", "installationPath"], text=True).strip()
    env = Path(vs) / "VC/Auxiliary/Build/vcvars32.bat"
    script = work / "compile-movie.cmd"
    script.write_text(f'@call "{env}" || exit /b 1\n' +
                      ('@cl /DTS_CAMPAIGN /Isrc /nologo ' if briefings else '@cl /nologo ') +
                      ' /c /std:c++17 /EHsc /W4 /WX /MT /O2 /I..\\runtime '
                      '..\\..\\native\\movie_upload.cpp || exit /b 1\n'
                      '@msbuild cnc-ddraw.sln /m /p:Configuration=Release /p:Platform=x86 /p:WholeProgramOptimization=false '
                      '/v:quiet /nologo || exit /b 1\n', encoding="ascii")
    subprocess.run([str(script)], cwd=work, check=True)
    return work / "bin/Release/ddraw.dll"


def build(game, name, briefings=False):
    from tools import briefing_live, install
    install.validate(game.resolve(), (LOCAL / name / "game").resolve())
    dll = compile_driver(briefings)
    with redirect_stdout(io.StringIO()):
        preview.build(game, name, resources=briefing_live.build if briefings else None)
    folder = LOCAL / name / "game"
    for filename in install.EA_MAPS:
        shutil.copyfile(game / filename, folder / filename)
    if briefings:
        from tools import runtime, units
        maps = [key.split("/")[0] for key in runtime.catalog(game) if key.endswith("/TITLE")]
        runtime.write_names(folder, units.tooltip_index(units.reviewed_catalogs(game), maps))
    shutil.copyfile(dll, folder / "ddraw.dll")
    shutil.copyfile(dll.parents[2] / "LICENSE", folder / "cnc-ddraw-LICENSE.txt")
    shutil.copyfile(dll.parents[2] / "src/detours/LICENSE.md", folder / "Detours-LICENSE.md")
    shutil.copyfile(folder.parent / "ts_l10n.dll", folder / "ts_l10n.dll")
    config = folder / "ddraw.ini"
    if not config.exists():
        shutil.copyfile(ROOT / "config/playtest-ddraw.ini", config)
    raw = config.read_bytes()
    if raw.count(b"[game]") != 1:
        raise ValueError("Expected cnc-ddraw Game profile")
    if not raw.split(b"[game]")[1].lstrip().startswith(b"renderer=direct3d9"):
        config.write_bytes(raw.replace(b"[game]", b"[game]\r\nrenderer=direct3d9"))
    print(f"Run {folder / 'Game.exe'} directly for native movie captions.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--name", default="movie-native")
    parser.add_argument("--briefings", action="store_true")
    args = parser.parse_args()
    build(args.game, args.name, args.briefings)
