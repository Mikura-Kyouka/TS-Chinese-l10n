"""Build a private caption-enabled cnc-ddraw from a pinned local checkout."""
import argparse
from contextlib import redirect_stdout
import io
import json
import re
import os
import shutil
import subprocess
import zipfile
from pathlib import Path
from tools.paths import CONFIG, ROOT
from tools import preview

DRIVER = ROOT / "third_party/cnc-ddraw"
LOCAL = ROOT / "local"


def driver_archive():
    if not (ROOT / ".git").exists() and (ROOT / "cnc-source.zip").is_file():
        return (ROOT / "cnc-source.zip").read_bytes()
    if not (DRIVER / ".git").exists():
        raise RuntimeError("Run git submodule update --init --recursive")
    revision = subprocess.check_output(
        ["git", "rev-parse", ":third_party/cnc-ddraw"], cwd=ROOT, text=True).strip()
    return subprocess.check_output(["git", "archive", "--format=zip", revision], cwd=DRIVER)


def sidebar_rows():
    from tools.paths import TRANSLATIONS
    from tools.runtime import cameo_glyph
    entries = json.loads((TRANSLATIONS / "sidebar-status.zh-CN.json").read_text("utf8"))
    originals = {"6": "Ready", "7": "On Hold", "690": "Activated",
                 "691": "Charging...", "817": "Release"}
    if entries.keys() != originals.keys():
        raise ValueError("Unexpected sidebar state IDs")
    for key, english in originals.items():
        rows = [b"".join(row) for row in zip(*(cameo_glyph(c) for c in entries[key]))]
        if len(rows) != 10 or not 0 < len(rows[0]) <= (24 if key == "7" else 60):
            raise ValueError(key)
        bits = [sum(1 << i for i, v in enumerate(row) if v) for row in rows]
        yield '{"%s",%d,{%s}},' % (english, len(rows[0]), ",".join(f"{v}ULL" for v in bits))


def mission_stages(ids, game=None):
    stages = json.loads((CONFIG / "mission-stages.json").read_text("utf8"))
    if stages.keys() != set(ids) or any(
            type(i) is not int or not 0 <= i < (30 if k.startswith("GDI") else 32)
            for k, i in stages.items()):
        raise ValueError("Invalid campaign stages")
    for side in ("GDI", "NOD"):
        for i in range(9):
            if stages.get(f"FS{side}{i+1:02}") != i:
                raise ValueError("Invalid Firestorm stage order")
    if game is not None:
        from tools.units import sections
        data = (game / "TIBSUN.MIX").read_bytes()
        start = data.index(b"; GDI Progression Stages")
        ini = sections(data[start:start+26000], encoding="latin1")
        expected = {}
        for side, count in (("GDI", 30), ("NOD", 32)):
            table = dict(ini[side])
            for index in range(count):
                section = table[str(index+1)].upper()
                name = dict(ini[section])["SCENARIO"].upper().removesuffix(".MAP")
                # A direct launch has no preceding branch. Prefer the first matching route.
                expected.setdefault(name, index)
        # SkipMapSelect hides the UI, but the engine still validates NextScenario
        # against the current Firestorm stage. The first sections omit Scenario.
        data = (game / "expand01.mix").read_bytes()
        start = data.index(b"; GDI Progression Stages")
        fs = sections(data[start:start+18000], encoding="latin1")
        for side in ("GDI", "NOD"):
            table = dict(fs[side])
            for number in range(1, 10):
                name = table[str(number)].upper()
                stage = dict(fs[name])
                expected[name] = number - 1
                if number > 1 and stage["SCENARIO"].upper() != name + ".MAP":
                    raise ValueError(f"Unexpected Firestorm scenario for {name}")
                if number == 9:
                    continue
                target = stage[str(number+1)].upper()
                basic = dict(sections((game / (name + ".MAP")).read_bytes(),
                                      encoding="latin1")["BASIC"])
                if (target != table[str(number+1)].upper() or
                        basic["NEXTSCENARIO"].upper() != target + ".MAP" or
                        basic["SKIPMAPSELECT"].lower() != "yes"):
                    raise ValueError(f"Unexpected Firestorm transition from {name}")
        if stages != expected:
            raise ValueError("Direct launch stages differ from the campaign tables")
    return stages


def mission_movies(maps=None):
    """Use the preceding map's PreMapSelect only when launching a mission directly."""
    groups = json.loads((CONFIG / "mission-movies.json").read_text("utf8"))
    ids = json.loads((CONFIG / "campaign-prompts.json").read_text("utf8"))
    # The openers keep the native campaign/Intro path. These three use Action.
    movies = dict.fromkeys(("GDI1A", "NOD1A", "FSGDI01", "FSNOD01",
                            "GDI9B", "GDI9C", "GDI9D"), "")
    for source, group in groups.items():
        clip = group["movie"]
        if source not in ids or not re.fullmatch(r"[A-Z0-9_]{1,8}", clip):
            raise ValueError(source)
        if maps is not None:
            basic = maps[source].split(b"[Basic]\r\n", 1)[1].split(b"\r\n[", 1)[0]
            if b"PreMapSelect=" + clip.encode("ascii") not in basic.splitlines():
                raise ValueError(f"Unexpected transition movie for {source}")
        for target in group["targets"]:
            if target in movies or target not in ids:
                raise ValueError(target)
            movies[target] = clip + ".VQA"
    if movies.keys() != ids.keys():
        raise ValueError("Missing mission movie assignments")
    return movies


def compile_driver(briefings=False, scale_preview=False, *, score_game=None, wide=False,
                   speech_probe=False, dialog_source=None):
    if dialog_source and (not briefings or score_game is None):
        raise ValueError("Dialog pages require a private campaign preview")
    if speech_probe and (not briefings or score_game is None):
        raise ValueError("Speech tracing requires a private campaign preview")
    if wide and (not briefings or score_game is None):
        raise ValueError("Requires a private campaign preview")
    score = score_game is not None
    archive = driver_archive()
    work = LOCAL / ("score-driver" if score else "movie-driver")
    with zipfile.ZipFile(io.BytesIO(archive)) as files:
        files.extractall(work)
    mode = "Campaign" if briefings else "Movie"
    runtime = LOCAL / "runtime"
    if briefings:
        from tools.dialog_pages import standard_pages
        ids = json.loads((CONFIG / "campaign-prompts.json").read_text("utf8"))
        if len(ids) != 57 or not all(re.fullmatch(r"(?:FS)?(?:GDI|NOD)[0-9]{1,2}[A-D]?", i) for i in ids):
            raise ValueError("Invalid campaign mission list")
        (work / "mission_ids.inc").write_text("".join(f'"{i}.MAP",\n' for i in ids), "ascii")
        movies = mission_movies()
        stages = mission_stages(ids)
        (work / "mission_stages.inc").write_text("".join(f"{stages[i]},\n" for i in ids), "ascii")
        (work / "mission_movies.inc").write_text("".join(f'"{movies[i]}",\n' for i in ids), "ascii")
        (work / "combo_page.inc").write_text(
            "\n".join(rows for _, _, rows in standard_pages()), "ascii")
        if dialog_source:
            (work / "dialog_pages.inc").write_text(dialog_source, "ascii")
        from tools.score_preview import write_include
        from tools import map_hover
        write_include(work / "score.inc")
        (work / "status.inc").write_text("\n".join(sidebar_rows()), "ascii")
        map_hover.write_include(score_game, work / "hover.inc")
        if wide:
            from tools import briefing_pages
            briefing_pages.write_include(work / "wide.inc")
    shutil.copyfile(runtime / "ts_l10n.lib", work / "ts_l10n.lib")
    where = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft Visual Studio/Installer/vswhere.exe"
    vs = subprocess.check_output([where, "-latest", "-products", "*", "-requires",
                                  "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
                                  "-property", "installationPath"], text=True).strip()
    env = Path(vs) / "VC/Auxiliary/Build/vcvars32.bat"
    script = work / "compile-movie.cmd"
    script.write_text(f'@call "{env}" || exit /b 1\n' +
                      ('@cl /nologo /std:c++17 /EHsc /W4 /WX /MT /O2 /I. '
                       '..\\..\\native\\mission_request_check.cpp || exit /b 1\n'
                       '@mission_request_check.exe || exit /b 1\n'
                       '@cl /nologo /std:c++17 /EHsc /W4 /WX /MT /O2 '
                       '..\\..\\native\\drag_check.cpp || exit /b 1\n'
                       '@drag_check.exe || exit /b 1\n' if briefings else '') +
                      ('@cl /nologo /std:c++17 /EHsc /W4 /WX /MT /O2 /I. '
                       '..\\..\\native\\briefing_pages_check.cpp || exit /b 1\n'
                       '@briefing_pages_check.exe || exit /b 1\n' if wide else '') +
                      ('@cl /DTS_CAMPAIGN /Isrc /nologo ' if briefings else '@cl /nologo ') +
                      ('/I. ' if briefings else '') +
                      ('/DTS_WIDE_PREVIEW ' if wide else '') +
                      ('/DTS_SPEECH_PROBE ' if speech_probe else '') +
                      ('/DTS_DIALOG_PAGES ' if dialog_source else '') +
                      ('/DTS_SCALE_PREVIEW ' if scale_preview else '') +
                      ' /c /std:c++17 /EHsc /W4 /WX /MT /O2 /I..\\runtime '
                      '..\\..\\native\\movie_upload.cpp || exit /b 1\n'
                      f'@msbuild cnc-ddraw.sln /m /p:TSLocalization={mode} /p:Configuration=Release /p:Platform=x86 /p:WholeProgramOptimization=false '
                      '/v:quiet /nologo || exit /b 1\n', encoding="ascii")
    subprocess.run([str(script)], cwd=work, check=True)
    (work / "cnc-source.zip").write_bytes(archive)
    return work / "bin/Release/ddraw.dll"


def build(game, name, briefings=False, scale_preview=False):
    from tools import briefing_live, install
    install.validate(game.resolve(), (LOCAL / name / "game").resolve())
    dll = compile_driver(briefings, scale_preview)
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
    if scale_preview:
        import re
        ini = folder / "SUN.INI"
        settings = ini.read_bytes()
        for key, value in ((b"ScreenWidth", b"1920"), (b"ScreenHeight", b"1080"),
                           (b"StretchMovies", b"no")):
            settings, count = re.subn(rb"(?im)^" + key + rb"=[^\r\n]*", key+b"="+value, settings)
            if count != 1:
                raise ValueError(f"Expected one {key!r} in SUN.INI")
        ini.write_bytes(settings)
        profile = (ROOT / "config/playtest-ddraw.ini").read_bytes()
        config.write_bytes(profile.replace(b"minfps=-1", b"minfps=-2"))
    print(f"Run {folder / 'Game.exe'} directly for native movie captions.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--name", default="movie-native")
    parser.add_argument("--briefings", action="store_true")
    parser.add_argument("--scale-preview", action="store_true", help="1080p visual comparison only")
    args = parser.parse_args()
    build(args.game, args.name, args.briefings, args.scale_preview)
