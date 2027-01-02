"""Build the combo font page and optional private EA 2.03 dialog pages."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from tools import skirmish
from tools.install import GAME_HASH
from tools.paths import TRANSLATIONS
from tools.ts_l10n import catalog, resources


def pages(strings, limit=125):
    # Codes never pass through Windows: each draw supplies one byte per glyph.
    cells = [n for n in range(129, 255) if n != skirmish.BLANK][:limit]
    slots = {}
    labels = {}
    for key, text in strings.items():
        chars = dict.fromkeys(text.replace("\n", ""))
        if not chars or len(chars) > len(cells):
            raise ValueError(key)
        if len(slots.keys() | chars.keys()) > len(cells):
            yield slots, labels
            slots, labels = {}, {}
        for c in chars:
            if c not in slots:
                slots[c] = cells[len(slots)]
        labels[key] = bytes(10 if c == "\n" else slots[c] for c in text)
    if labels:
        yield slots, labels


def literal(data):
    return '"' + "".join(f"\\{v:03o}" for v in data) + '"'


def sheets(archive, name, slots):
    files = {}
    for suffix, offset, mono in (("a", 27965480, True), ("i", 27941112, False)):
        filename = name + suffix + ".pcx"
        files[filename] = skirmish.make_sheet(archive, offset, slots, mono)
        skirmish.verify_sheet(files[filename], slots, filename, 254 if mono else 0)
    return files


def standard_pages():
    base = skirmish.load_labels()
    _, encoded = skirmish.map_labels(base, base)
    combo = [f"string.{i}" for i in skirmish.COMBOS] + list(skirmish.PAGE_LABELS)
    selected = set(combo) | set(skirmish.PROMPTS)
    # Reuse the page rows for identical controls in separate dialog templates.
    for key, target in skirmish.SHARED.items():
        if target not in selected or encoded[key] != encoded[target]:
            raise ValueError("Mismatched shared label " + key)
        selected.add(key)
    seen = {v.encode("gbk") for k, v in encoded.items() if k not in selected}
    # Preserve all zdc0000 assignments, even when another glyph could fit.
    number = 0
    for keys in (combo, skirmish.PROMPTS):
        for slots, lines in pages({key: base[key] for key in keys}):
            name = f"zdc{number:04d}"
            rows = []
            for key, data in lines.items():
                raw = encoded[key].encode("gbk")
                if raw in seen or not raw or b"\0" in raw:
                    raise ValueError("Ambiguous dialog page item " + key)
                seen.add(raw)
                rows.append('{"%s","%sa.pcx","%si.pcx",%s,%s},' %
                            (name, name, name, literal(raw), literal(data)))
            yield name, slots, "\n".join(rows)
            number += 1


def check_pool(archive):
    drafts = json.loads((TRANSLATIONS / "tutorial.zh-CN.json").read_text("utf8"))
    chars = sorted({c for text in drafts.values() for c in text if "\u4e00" <= c <= "\u9fff"})
    groups = list(pages(dict(enumerate(chars))))
    for slots, _ in groups:
        for offset, mono in ((27965480, True), (27941112, False)):
            data = skirmish.make_sheet(archive, offset, slots, mono)
            skirmish.verify_sheet(data, slots, "test", 254 if mono else 0)
            before = skirmish.unpack(archive, offset)[1]
            after = skirmish.unpack(data, 0)[1]
            for code in (*range(129), skirmish.BLANK, 255):
                row, column = divmod(code+1, 45)
                for y in range(18):
                    start = (row*18+y)*skirmish.WIDTH + column*14
                    if before[start:start+14] != after[start:start+14]:
                        raise ValueError(f"Changed reserved cell {code}")
    print(f"Pool check: {len(chars)} glyphs on {len(groups)} paired pages")


def map_titles(data, count, titles, expansion=False):
    """Read the verified English catalog for private draw-time matching only."""
    block = data.split(b"[MultiMaps]\r\n", 1)[1][:8192].decode("latin1")
    index = block.split("\r\n\r\n", 1)[0].splitlines()
    if len(index) != count:
        raise ValueError("Unexpected multiplayer map count")
    result = {}
    for number, line in enumerate(index, 1):
        key = line.partition("=")[2]
        if line != f"{number}={key}" or key not in titles or key in result:
            raise ValueError(line)
        pattern = (rf"^\[{re.escape(key)}\]\r\nDescription=([^\r\n]+)\r\n"
                   r"CD=[0-9,]+\r\nMinPlayers=(\d)\r\nMaxPlayers=(\d)\r?$")
        (original, low, high), = re.findall(pattern, block, re.M)
        suffix = f" ({low})" if low == high else f" ({low}-{high})"
        if not original.endswith(suffix) or original.startswith("FS ") != expansion:
            raise ValueError(key)
        result[key] = original, ("火风暴 " if expansion else "") + titles[key] + suffix
    return result


def compile_pages(game):
    exe = (game / "Game.exe").read_bytes()
    if hashlib.sha256(exe).hexdigest() != GAME_HASH:
        raise ValueError("Expected EA 2.03")
    for pos, expected in ((0x19e100, "81ec28040000"), (0x19e259, "c21400"),
                          (0x19e874, "25ff00000040"), (0x1fe0ee, "c20400")):
        if not exe.startswith(bytes.fromhex(expected), pos):
            raise ValueError(hex(pos))
    archive = (game / "TIBSUN.MIX").read_bytes()
    if hashlib.sha256(archive).hexdigest() != skirmish.ARCHIVE:
        raise ValueError("Unexpected game archive")
    check_pool(archive)
    for page, slots, rows in standard_pages():
        sheets(archive, page, slots)
        print(f"{page}: {len(rows.splitlines())} labels, {len(slots)} glyphs")
    originals = catalog(dict(resources(game / "Language.dll")))
    for key, target in skirmish.TERRAIN_ALIASES.items():
        if originals[key] != originals[target]:
            raise ValueError("Different terrain controls " + key)
    base = skirmish.load_labels()
    main, encoded = skirmish.map_labels(base, base)
    texts = json.loads((TRANSLATIONS / "dialog-pages.zh-CN.json").read_text("utf8"))
    from tools.missions import SOURCES
    expansion = (game / SOURCES[1][0]).read_bytes()
    if hashlib.sha256(expansion).hexdigest() != SOURCES[1][1]:
        raise ValueError("Unexpected Firestorm archive")
    titles = json.loads((TRANSLATIONS / "map-titles.zh-CN.json").read_text("utf8"))
    maps = map_titles(archive, 25, titles) | map_titles(expansion, 14, titles, True)
    if len(maps) != 39 or maps.keys() != titles.keys():
        raise ValueError("Map title inventory mismatch")
    for key, (original, translated) in maps.items():
        originals["map." + key] = original
        texts["map." + key] = translated
    files, rows, seen = {}, [], set()
    for number, (slots, labels) in enumerate(pages(texts)):
        name = f"zdf{number:04d}"
        files.update(sheets(archive, name, slots))
        for key, data in labels.items():
            original = encoded.get(key, originals[key]).encode("gbk")
            if not original or original in seen or b"\0" in original:
                raise ValueError(key)
            seen.add(original)
            rows.append('{"%s","%sa.pcx","%si.pcx",%s,%s},' %
                        (name, name, name, literal(original), literal(data)))
    print(f"{len(rows)} labels, extra pages: {len(files)//2}, "
          f"{len(set(''.join(texts.values())) - set(main) - {chr(10)})} new glyphs")
    return files, "\n".join(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--prepared", type=Path)
    args = parser.parse_args()
    files, source = compile_pages(args.game)
    if args.prepared:
        from tools import briefing_live, movie_preview, root_preview
        driver = movie_preview.compile_driver(True, score_game=args.game, dialog_source=source)
        sun = root_preview.prepare(args.prepared, driver=driver)
        briefing_live.build(args.game, sun / "TS-Chinese", dialog_files=files)
