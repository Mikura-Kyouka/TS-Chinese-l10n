"""Read-only EA 2.03 briefing experiment. No player resources are changed."""
import argparse
import hashlib
from dataclasses import dataclass
import json
from pathlib import Path
import struct

from tools import briefing_live, briefing_probe as probe
from tools.install import GAME_HASH
from tools.paths import CONFIG, TRANSLATIONS


@dataclass(frozen=True)
class Layout:
    text: bytes
    pages: bytes
    tables: tuple

    def at(self, position, *, revealing=False):
        # The reveal loop has already advanced. The repaint loop has not.
        i = position - int(revealing)
        if not 0 <= i < len(self.text):
            raise IndexError(i)
        return self.pages[i], self.text[i]


def compile_rows(rows):
    # Decode before interpreting separators. A GBK trail byte can equal '@'.
    lines = [row.decode("gbk") for row in rows]
    if not 1 <= len(lines) <= 14 or any(c in line for line in lines for c in "\0@\r\n"):
        raise ValueError("Invalid native briefing rows")
    text = "\n".join(lines)
    chars = sorted({c for c in text if not c.isascii()})
    size = len(probe.SLOTS)
    tables = tuple(dict(zip(chars[i:i+size], probe.SLOTS))
                   for i in range(0, max(1, len(chars)), size))
    address = {c: (page, ord(slot)) for page, table in enumerate(tables)
               for c, slot in table.items()}
    stream = [address.get(c, (0, ord(c))) for c in text]
    return Layout(bytes(code for _, code in stream), bytes(page for page, _ in stream), tables)


def verify_executable(game):
    exe = (game / "Game.exe").read_bytes()
    if hashlib.sha256(exe).hexdigest() != GAME_HASH:
        raise ValueError("Expected the ModDB EA 2.03 executable")
    sites = {
        0x5C0622: "e8c9c0faff8b570833c0895750c707bc476d00",
        0x56D0AD: "8b461c8a0407473c0a88442410",
        0x56D0DA: "ff5210",
        0x56D2E2: "8b4e1c8a04293c0a",
        0x56D321: "ff5210",
        0x572432: "25ff00000083c0df",
    }
    for address, pattern in sites.items():
        if not exe.startswith(bytes.fromhex(pattern), address - 0x400000):
            raise ValueError(f"Unexpected briefing code at {address:X}")
    if struct.unpack_from("<II", exe, 0x6D47BC - 0x400000 + 16) != (0x56CFD0, 0x56D290):
        raise ValueError("Unexpected briefing animation table")


def check_layout(rows, original, header):
    plan = compile_rows([line.encode("gbk") for line in rows])
    for table in plan.tables:
        pixels = probe.write_frames(original, table)[len(original):]
        if len(pixels) != len(table)*432:
            raise ValueError("Unexpected three-phase glyph size")
        probe.verify_frames(header + pixels, table)
    inverse = [{ord(v): k for k, v in table.items()} for table in plan.tables]
    for i, c in enumerate("\n".join(rows)):
        page, code = plan.at(i)
        if plan.at(i+1, revealing=True) != (page, code) or inverse[page].get(code, chr(code)) != c:
            raise ValueError(f"Position mismatch at {i}")
        if code >= 128:
            frame = 8 + 72*(code-33)
            if any(struct.unpack_from("<H", header, frame+phase*24+4)[0] != 12
                   for phase in range(3)):
                raise ValueError("Inconsistent advance")
    return plan


def verify(game):
    verify_executable(game)
    original = probe.source(game, 0)[1]
    texts = json.loads((TRANSLATIONS / "briefings.zh-CN.json").read_text("utf8"))
    mappings = [probe.mapping(lines) for lines in texts.values()]
    header = briefing_live.header(original, mappings)
    for lines, codes in zip(texts.values(), mappings, strict=True):
        rows = probe.screen_lines(lines)
        plan = check_layout(rows, original, header)
        previous = "\n".join(rows).translate(str.maketrans(codes)).encode("latin1")
        if plan.text != previous or plan.tables != (codes,):
            raise ValueError("Existing briefing changed")
    # Interleave pages so adjacent glyphs reuse the same slot for different ink.
    chars = sorted(set().union(*mappings))
    size = len(probe.SLOTS)
    sample = "".join(chars[i] for j in range(size) for i in range(j, 252, size))
    rows = [sample[i:i+21] for i in range(0, len(sample), 21)]
    plan = check_layout(rows, original, header)
    print(f"{len(texts)} unchanged briefings, {len(chars)} glyphs in catalog")
    print(f"Stress screen: {len(set(sample))} distinct glyphs, {len(rows)} rows, "
          f"{len(plan.tables)} native pages")


def settings():
    return json.loads((CONFIG / "briefing-pages.json").read_text("utf8"))


def preview_plan():
    texts = json.loads((TRANSLATIONS / "briefings.zh-CN.json").read_text("utf8"))
    refs = settings()["paragraphs"]
    rows = probe.screen_lines([texts[name][0] for name in refs])
    plan = compile_rows([row.encode("gbk") for row in rows])
    if len(plan.tables) < 2 or len(plan.text) >= 512:
        raise ValueError("Expected a multi-page briefing under 512 bytes")
    return plan


def write_include(path):
    plan = preview_plan()

    def array(data):
        return "\n".join(",".join(map(str, data[i:i+32])) + "," for i in range(0, len(data), 32))

    rows = ["static constexpr unsigned char expected[] = {", array(plan.text), "};",
            "static constexpr unsigned char indices[] = {", array(plan.pages), "};",
            "static constexpr unsigned char ink[][50976] = {"]
    for table in plan.tables:
        block = probe.write_frames(bytes(71960), table)[71960:]
        rows.extend(["{", array(block), "},"])
    path.write_text("\n".join(rows) + "\n};\n", encoding="ascii")


def preview(game, source, transition=False):
    from tools import movie_preview, root_preview, score_preview
    driver = movie_preview.compile_driver(True, score_game=game, wide=True)
    sun = root_preview.prepare(source, driver=driver)
    folder = sun / "TS-Chinese"
    briefing_live.build(game, folder)
    path = folder / "MISSION.INI"
    data = path.read_bytes()
    start = data.index(b"[GDI1A]\r\n") + len(b"[GDI1A]\r\n")
    end = data.index(b"\r\n\r\n", start)
    plan = preview_plan()
    rows = plan.text.replace(b"\n", b"@\n").split(b"\n")
    body = b"\r\n".join(str(i).encode() + b"=" + line for i, line in enumerate(rows, 1))
    if b"[" in data[start:end] or not data[start:end].startswith(b"1="):
        raise ValueError("Unexpected GDI1A section")
    path.write_bytes(data[:start] + body + data[end:])
    if transition:
        score_preview.quick_win(game, sun, delay=settings()["victory_delay"])
    print(f"GDI1A test: {sum(map(len, plan.tables))} glyphs, {len(rows)} rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--prepared", type=Path)
    parser.add_argument("--transition", action="store_true")
    args = parser.parse_args()
    if args.transition and not args.prepared:
        parser.error("--transition requires --prepared")
    verify(args.game)
    if args.prepared:
        preview(args.game, args.prepared, args.transition)
