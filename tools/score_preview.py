"""Private English 2.03 score screen test using the native small font."""
import argparse
import json
import struct
from pathlib import Path
from tempfile import TemporaryDirectory

from tools import briefing_live, intermission, map_hover, movie_preview, root_preview
from tools.briefing_probe import mapping, verify_frames, write_frames
from tools.map_messages import campaign_maps
from tools.paths import CONFIG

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


def quick_win(game, sun, *, campaigns=False, delay=8):
    """Change only the event condition in a disposable preview."""
    if type(delay) is not int or not 1 <= delay <= 600:
        raise ValueError("Invalid preview delay")
    rules = json.loads((CONFIG / "quick-win.json").read_text("utf8"))
    if campaigns:
        if (sun.resolve().parent.parent != root_preview.LOCAL or
                not sun.parent.name.startswith("root-") or sun.name != "SUN" or
                sun.resolve() == game.resolve()):
            raise ValueError("Expected a disposable root preview")
    else:
        rules = {"GDI1A": rules["GDI1A"]}
    maps = campaign_maps(game)
    pending = []
    for name, (key, condition, action) in rules.items():
        data = maps[name]
        event = f"{key}={condition}\r\n".encode()
        win = f"{key}={action}\r\n".encode()
        if data.count(event) != 1 or data.count(win) != 1:
            raise ValueError(f"Unexpected {name} victory trigger")
        target = sun / (name + ".MAP")
        loose = name.startswith("FS")
        if loose:
            original = (game / target.name).read_bytes()
            if not original.startswith(data) or target.read_bytes() != original:
                raise ValueError(f"Modified loose map {name}")
        elif target.exists():
            raise FileExistsError(target)
        pending.append((target, loose, data.replace(event, f"{key}=1,13,0,{delay}\r\n".encode())))
    for target, loose, data in pending:
        if loose:
            temp = target.with_suffix(".quick")
            with temp.open("xb") as f:
                f.write(data)
            temp.replace(target)
        else:
            with target.open("xb") as f:
                f.write(data)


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
    parser.add_argument("--campaign-wins", action="store_true")
    parser.add_argument("--speech-probe", action="store_true")
    args = parser.parse_args()
    if args.speech_probe and not args.prepared:
        parser.error("Speech tracing requires --prepared")
    if (args.quick_win or args.campaign_wins) and not args.prepared:
        parser.error("Quick victory requires --prepared")
    verify(args.game)
    if not args.prepared:
        with TemporaryDirectory() as folder:
            map_hover.write_include(args.game, Path(folder) / "hover.inc")
    if args.prepared:
        driver = movie_preview.compile_driver(True, score_game=args.game,
                                              speech_probe=args.speech_probe)
        sun = root_preview.prepare(args.prepared, driver=driver)
        briefing_live.build(args.game, sun / "TS-Chinese")
        if args.quick_win or args.campaign_wins:
            quick_win(args.game, sun, campaigns=args.campaign_wins)
