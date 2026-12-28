"""Index embedded WVQA headers without extracting or changing game files."""
import argparse
import csv
import hashlib
import mmap
import re
import struct
from pathlib import Path

from tools.paths import ROOT


def clips(path):
    with path.open("rb") as file, mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ) as buf:
        for match in re.finditer(rb"FORM....WVQAVQHD", buf, re.S):
            start = match.start()
            end = start + 8 + struct.unpack_from(">I", buf, start+4)[0]
            if end > len(buf) or end < start+32:
                raise ValueError((path, start, end))
            frames, width, height, fps = struct.unpack_from("<HHHxxB", buf, start+24)
            digest = hashlib.sha256(memoryview(buf)[start:end]).hexdigest()
            yield path.name, start, width, height, frames, fps, round(frames/fps, 3), digest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("game", type=Path)
    game = parser.parse_args().game.resolve()
    files = sorted(game.glob("movies*.mix")) + sorted(game.glob("*.vqa"))
    rows = [row for path in files for row in clips(path)]
    if not rows:
        parser.error("No WVQA headers found")
    out = ROOT / "local"
    out.mkdir(exist_ok=True)
    with (out / (game.name + "-video.csv")).open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["file", "offset", "width", "height", "frames", "fps", "seconds", "sha256"])
        writer.writerows(rows)
    print(game.name, len(rows))
