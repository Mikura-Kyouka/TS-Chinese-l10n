"""Build a Windows patch without reading an English installation."""
import argparse
import hashlib
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZIP_DEFLATED, ZipFile

from tools import movie_preview, playtest, runtime
from tools.paths import ROOT

PYTHON_URL = "https://www.python.org/ftp/python/3.13.12/python-3.13.12-embed-amd64.zip"
PYTHON_SHA = "76f238f606250c87c6beac75dccd35ee99070a13490555936abb6cb64ecce3d0"
LOCAL = ROOT / "local"


def interpreter(archive, dest):
    if not archive.exists():
        with urlopen(PYTHON_URL, timeout=90) as response:
            payload = response.read()
        if hashlib.sha256(payload).hexdigest() != PYTHON_SHA:
            raise ValueError("Unexpected Python download")
        archive.write_bytes(payload)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != PYTHON_SHA:
        raise ValueError("Unexpected embedded Python digest")
    with ZipFile(archive) as z:
        z.extractall(dest)
    (dest / "python313._pth").write_text("python313.zip\n.\n..\n", encoding="ascii")


def include(name):
    return (name in {"LICENSE", "PLAYTEST.md", "PLAYTEST.zh-CN.md", "DEVELOPMENT.md",
                     "README.md", "README.zh-CN.md", ".github/workflows/patch.yml",
                     "tools/Game.exe.manifest", "translations/zh-CN.json", ".gitattributes"}
            or re.fullmatch(r"(native/[^/]+\.(cpp|cs|h|cmd)|tools/\w+\.py|config/[^/]+\.(json|ini)"
                            r"|translations/(subtitles/)?[^/]+\.zh-CN\.json"
                            r"|LICENSES/[^/]+\.txt|fonts/.+\.(bdf|otf|txt))", name) is not None)


def stage(folder, driver, version):
    data = folder / "data"
    data.mkdir()
    (data / "version.txt").write_text(version, encoding="ascii")
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    files = [f for f in tracked if include(f)]
    subprocess.run(["git", "checkout-index", "--prefix=" + data.as_posix() + "/", "--", *files],
                   check=True, cwd=ROOT)
    for name in ("PLAYTEST.md", "PLAYTEST.zh-CN.md", "LICENSE"):
        shutil.copyfile(data / name, folder / name)
    interpreter(LOCAL / "python-embed.zip", data / "python")
    binaries = data / "bin"
    binaries.mkdir()
    shutil.copyfile(driver, binaries / "ddraw.dll")
    shutil.copyfile(LOCAL / "runtime/ts_l10n.dll", binaries / "ts_l10n.dll")
    shutil.copyfile(data / "config/playtest-ddraw.ini", binaries / "ddraw.ini")
    source = driver.parents[2]
    shutil.copyfile(source / "LICENSE", binaries / "cnc-ddraw-LICENSE.txt")
    shutil.copyfile(source / "src/detours/LICENSE.md", binaries / "Detours-LICENSE.md")
    subprocess.run(["git", "archive", "--format=zip", "-o", data / "cnc-source.zip",
                    movie_preview.REVISION], cwd=LOCAL / "cnc-src", check=True)
    exe = playtest.compile_launcher(folder)
    exe = exe.rename(folder / "TS-Chinese.exe")
    subprocess.run([exe, "--check"], cwd=folder, check=True, timeout=30)
    subprocess.run([data / "python/python.exe", "-B", "-X", "utf8", "-c",
                    "from tools import install,runtime,subtitles; "
                    "runtime.catalog(); subtitles.reviewed_tracks()"], cwd=folder, check=True)


def build(version):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]{0,63}", version):
        raise ValueError("Invalid version")
    runtime.build()
    subprocess.run(["cmd.exe", "/d", "/c", r"native\build.cmd"], cwd=ROOT, check=True)
    driver = movie_preview.compile_driver(True)
    dist = LOCAL / "dist"
    dist.mkdir(exist_ok=True)
    package = dist / f"TS-Chinese-{version}.zip"
    with tempfile.TemporaryDirectory(dir=LOCAL) as tmp:
        folder = Path(tmp)
        stage(folder, driver, version)
        with ZipFile(package, "w", compression=ZIP_DEFLATED) as z:
            for path in sorted(folder.rglob("*")):
                if not path.is_file():
                    continue
                name = path.relative_to(folder).as_posix()
                if name.lower().endswith((".mix", ".map", ".vqa", ".sav", ".tsv", ".log", ".inc",
                                          "/game.exe", "/language.dll")) or "local/" in name:
                    raise ValueError(name)
                z.write(path, name)
    digest = hashlib.sha256(package.read_bytes()).hexdigest()
    package.with_suffix(".zip.sha256").write_bytes(f"{digest}  {package.name}\n".encode("ascii"))
    print(package, digest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    build(parser.parse_args().version)
