"""Private English 2.03 score screen test using the native small font."""
import argparse
import struct
from pathlib import Path
from tempfile import TemporaryDirectory

from tools import briefing_live, intermission, map_hover, movie_preview, root_preview
from tools.briefing_probe import mapping, verify_frames, write_frames
from tools.map_messages import campaign_maps

# Return addresses after the eight resource calls in the single-player score screen.
CALLERS = {17: 0x5E4A36, 18: 0x5E37DC, 19: 0x5E3CF9, 20: 0x5E3A39,
           21: 0x5E3F9F, 22: 0x5E4568, 23: 0x5E4095, 263: 0x5E420A}
PREFIX = 71960


def payload():
    lines = intermission.pages()["score"]
    codes = mapping(lines)
    labels = {key: line.translate(str.maketrans(codes)).encode("latin1")
              for key, line in zip(intermission.SCORE, lines, strict=True)}
    font = write_frames(bytes(PREFIX), codes)
    verify_frames(font, codes)
    return labels, bytes(font[PREFIX:])


def write_include(path):
    labels, pixels = payload()
    rows = ["static Label labels[] = {"]
    for key, value in labels.items():
        rows.append("    {0x%X, %d, {%s, 0}}," % (CALLERS[key], key, ",".join(map(str, value))))
    rows.append("};\nstatic constexpr unsigned char pixels[] = {")
    rows.extend("    " + ",".join(map(str, pixels[i:i+32])) + "," for i in range(0, len(pixels), 32))
    path.write_text("\n".join(rows) + "\n};\n", encoding="ascii")


def quick_win(game, sun):
    """Use the original win action after a short delay in a fresh test copy."""
    data = campaign_maps(game)["GDI1A"]
    event = b"062EE710=3,19,0,1,19,0,3,11,0,1\r\n"
    if data.count(event) != 1 or b"062EE710=1,1,0,0,0,0,0,0,A\r\n" not in data:
        raise ValueError("Unexpected GDI1A victory trigger")
    with (sun / "GDI1A.MAP").open("xb") as f:
        f.write(data.replace(event, b"062EE710=1,13,0,8\r\n"))


def verify(game):
    exe = (game / "Game.exe").read_bytes()
    for key, end in CALLERS.items():
        pos = end - 0x400000
        if exe[pos-10:pos] != struct.pack("<BIBi", 0xB9, key, 0xE8, 0x472350-end):
            raise ValueError(f"Unexpected score call for {key}")
    if exe[0x1E6E0B:0x1E6E10] != struct.pack("<Bi", 0xE8, 0x559DE0-0x5E6E10):
        raise ValueError("Unexpected score font call")
    if exe[0x1543F7:0x1543FC] != struct.pack("<Bi", 0xE8, 0x56C6F0-0x5543FC):
        raise ValueError("Unexpected map hover call")
    original = intermission.check_assets(game)
    lines = intermission.pages()["score"]
    codes = mapping(lines)
    labels, pixels = payload()
    base = briefing_live.header(original, [mapping(group) for group in intermission.pages().values()])
    verify_frames(base + pixels, codes)
    print(f"Verified {len(labels)} score labels, {len(codes)} glyphs and {len(pixels)} bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--prepared", type=Path)
    parser.add_argument("--quick-win", action="store_true")
    args = parser.parse_args()
    if args.quick_win and not args.prepared:
        parser.error("--quick-win requires --prepared")
    verify(args.game)
    if not args.prepared:
        with TemporaryDirectory() as folder:
            map_hover.write_include(args.game, Path(folder) / "hover.inc")
    if args.prepared:
        driver = movie_preview.compile_driver(True, score_game=args.game)
        sun = root_preview.prepare(args.prepared, driver=driver)
        briefing_live.build(args.game, sun / "TS-Chinese")
        if args.quick_win:
            quick_win(args.game, sun)
