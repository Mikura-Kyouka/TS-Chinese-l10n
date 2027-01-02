"""Experimental CP936 atlas for fixed dialog labels."""
import argparse
import ctypes
import hashlib
import json
import struct
from pathlib import Path

from tools.menu import mix_id, pack_mix
from tools.pixel_font import glyph as pixel_glyph
from tools.paths import CONFIG, ROOT, TRANSLATIONS
from tools.ts_l10n import build, catalog, resources

ARCHIVE = "23431290b211cd039315095e1987f1c411ecd3b6440861c4874572c92e5f6b2a"
LANGUAGE = "ab40933f572103663900afb4a1d93ca31d8dcf05752a612ca2e6e4c0ebe660e6"
WIDTH, HEIGHT = 640, 160
BLANK = 160
# Keep the first 72 assignments stable. The extension bytes can occur
# in either position of a GBK pair, unlike ASCII and reserved code points.
SLOTS = (*range(176, 248), *range(129, BLANK))
PROFILE = CONFIG / "dialog-preview.json"
EXTRA = CONFIG / "dialog-extra-slots.json"


def load_labels(profile=PROFILE):
    labels = {}
    for file, dialogs in json.loads(profile.read_text(encoding="utf8")).items():
        source = json.loads((TRANSLATIONS / file).read_text(encoding="utf8"))
        for dialog in dialogs:
            if isinstance(dialog, int):
                prefix = f"dialog.{dialog}."
                subset = {k: v for k, v in source.items() if k.startswith(prefix)}
            elif dialog == "all":
                subset = source
            elif dialog.startswith("string.") and dialog in source:
                subset = {dialog: source[dialog]}
            else:
                raise ValueError(f"Unknown selector {dialog}")
            if not subset or labels.keys() & subset.keys():
                raise ValueError(f"Missing or repeated dialog {dialog} in {file}")
            labels.update(subset)
    for key, source in TERRAIN_ALIASES.items():
        if source in labels:
            if key in labels:
                raise ValueError("Duplicate terrain label " + key)
            labels[key] = labels[source]
    return labels


# Combo items are stored as CP936 but use a named bitmap page at draw time.
COMBOS = (856, 694, 696, 699, 857, 858, 695, 859, *range(835, 847))
TERRAIN = tuple(json.loads((TRANSLATIONS / "terrain.zh-CN.json").read_text("utf8")))
RULES_DISPLAY = tuple(json.loads((TRANSLATIONS / "rules-display.zh-CN.json").read_text("utf8")))
TERRAIN_ALIASES = json.loads((CONFIG / "terrain-aliases.json").read_text("utf8"))
PAGE_LABELS = TERRAIN + RULES_DISPLAY
SINGLE = tuple(f"string.{n}" for n in range(11, 16)) + tuple(
    json.loads((TRANSLATIONS / "single-player.zh-CN.json").read_text("utf8")))
SETUP = tuple(json.loads((TRANSLATIONS / "setup-prompts.zh-CN.json").read_text("utf8"))) + tuple(TERRAIN_ALIASES)
BUTTONS = {f"dialog.{dialog}.{item}": f"string.{resource}"
           for dialog in (124, 208) for item, resource in (("2.7", 12), ("3.6", 11))}
SHARED = BUTTONS | TERRAIN_ALIASES
SYSTEM = tuple(json.loads((TRANSLATIONS / "system-errors.zh-CN.json").read_text("utf8")))
# The delete prompt is formatted with a second line containing the save name.
# Encode its prefix directly in dlgsys so it never depends on a whole-text match.
PROMPTS = tuple(k for k in SINGLE + SETUP if k != "string.165" and k not in SHARED)
NATIVE = set(PAGE_LABELS + PROMPTS + SYSTEM) | SHARED.keys() | {"string.166", "dialog.163.5.4294967295"} | {f"string.{i}" for i in (
    *range(31, 47), *range(91, 127), *range(133, 137), 140, 141, *range(342, 382),
    *COMBOS, 997, 998)}


def map_labels(labels, allowed=None):
    if allowed is None:
        allowed = {key for key in labels if key.startswith("dialog.180.")}
    chars = dict.fromkeys("".join(v for k, v in labels.items() if k not in NATIVE).replace(" ", ""))
    # Pin only the new menu glyphs. Use selected punctuation in pairs.
    # The game silently skips control bytes even when the PCX contains ink.
    runs = json.loads(EXTRA.read_text(encoding="utf8"))
    reserved = {ch: int(start)+i for start, run in runs.items() for i, ch in enumerate(run)}
    usable = {34, 35, 36, 42, 59, 60, 61, 62, 64, *range(91, 97), *range(123, 127),
              *range(129, 255)} - {BLANK}
    if (len(reserved) != sum(map(len, runs.values())) or len(set(reserved.values())) != len(reserved)
            or not usable.issuperset(reserved.values())):
        raise ValueError("Invalid dialog extension cells")
    combined = any(k.startswith("dialog.") and not k.startswith("dialog.180.") for k in labels)
    pinned = {c: reserved[c] for c in chars if c in reserved} if combined else {}
    free = [n for n in SLOTS if n not in pinned.values()]
    ordinary = [c for c in chars if c not in pinned]
    if len(ordinary) > len(free):
        raise ValueError("Dialog glyph budget exceeded")
    slots = dict(zip(ordinary, free))
    slots.update(pinned)
    slots[" "] = BLANK
    encoded = {}
    for key, label in labels.items():
        if key not in allowed or not label.strip():
            raise ValueError(key)
        if key in NATIVE:
            label.encode("gbk")
            encoded[key] = label
            continue
        raw = bytes(slots[ch] for ch in label)
        if len(raw) % 2:
            raw += bytes([BLANK])
        if any(a < 128 <= b for a, b in zip(raw[::2], raw[1::2])):
            raise ValueError(f"Mixed dialog byte pair in {key}")
        encoded[key] = raw.decode("gbk")
        if encoded[key].encode("gbk") != raw:
            raise ValueError(key)
    return slots, encoded


def unpack(data, pos):
    header = data[pos:pos+128]
    if (header[:4] != b"\x0a\x05\x01\x08" or header[65] != 1 or
            struct.unpack_from("<HH", header, 8) != (WIDTH-1, HEIGHT-1)):
        raise ValueError("Unexpected dialog PCX")
    pos += 128
    image = bytearray()
    while len(image) < WIDTH*HEIGHT:
        v = data[pos]
        pos += 1
        if v >= 192:
            image.extend([data[pos]] * (v & 63))
            pos += 1
        else:
            image.append(v)
    palette = data[pos:pos+769]
    if len(image) != WIDTH*HEIGHT or len(palette) != 769 or palette[0] != 12:
        raise ValueError("Invalid dialog PCX palette or image length")
    return header, image, palette


def make_sheet(data, offset, slots, mono):
    header, image, palette = unpack(data, offset)
    for ch, idx in slots.items():
        row, col = divmod(idx+1, 45)
        start = row*18*WIDTH + col*14
        for j in range(18):
            a = start+j*WIDTH
            image[a:a+14] = bytes([254 if mono else 0])*14
        if ch == " ":
            continue
        glyph = pixel_glyph(ch)
        if len(glyph) > 14 or len(glyph[0]) > 13:
            raise ValueError(f"Glyph too large: {ch}")
        for j, line in enumerate(glyph):
            for i, v in enumerate(line):
                if v:
                    image[start+(j+2)*WIDTH+i] = 255 if mono else 1
    out = bytearray(header)
    for v in image:
        if v >= 192:
            out.append(193)
        out.append(v)
    out.extend(palette)
    if unpack(out, 0) != (header, image, palette):
        raise ValueError("PCX round trip failed")
    return bytes(out)


def windows_bytes(text):
    """Use the same ANSI code page as the target installation."""
    buffer = ctypes.create_string_buffer(len(text) * 2 + 1)
    size = ctypes.windll.kernel32.WideCharToMultiByte(
        936, 0, text, len(text), buffer, len(buffer), None, None)
    if not size:
        raise ValueError("Windows CP936 conversion failed")
    return buffer.raw[:size]


def verify_sheet(data, slots, name, bg):
    _, pixels, _ = unpack(data, 0)
    for char, slot in slots.items():
        row, col = divmod(slot+1, 45)
        cell = (row*18)*WIDTH + col*14
        actual = {j*14+i for j in range(18) for i in range(14)
                  if pixels[cell+j*WIDTH+i] != bg}
        glyph = [] if char == " " else pixel_glyph(char)
        expected = {(j+2)*14+i for j, line in enumerate(glyph)
                    for i, alpha in enumerate(line) if alpha}
        if actual != expected or (char != " " and not actual):
            raise ValueError(f"Unexpected glyph in {name}, slot {slot}")


def verify_output(out, labels, slots, font=None, dialog_files=None):
    """Check the actual DLL and both images in the serialized MIX as a pair."""
    strings = catalog(dict(resources(out/"Language.dll")))
    archive = (out/"ecache99.mix").read_bytes()
    flags, count, size = struct.unpack_from("<IHI", archive)
    start = 10 + 12*count
    if flags or count != (2 if font is None else 3) + len(dialog_files or {}) or size != len(archive)-start:
        raise ValueError("Invalid atlas package")
    index = {key: (offset, length) for key, offset, length in
             struct.iter_unpack("<III", archive[10:start])}
    for name, body in (dialog_files or {}).items():
        offset, length = index[mix_id(name)]
        if archive[start+offset:start+offset+length] != body:
            raise ValueError(name)
    if font is not None:
        offset, length = index[mix_id("FULLFNT3.SHP")]
        if length != len(font) or archive[start+offset:start+offset+length] != font:
            raise ValueError("Briefing font mismatch")
    for name, bg in (("DLGSYSA.PCX", 254), ("DLGSYSI.PCX", 0)):
        offset, length = index[mix_id(name)]
        if offset + length > size:
            raise ValueError(name)
        verify_sheet(archive[start+offset:start+offset+length], slots, name, bg)
    reverse = {slot: char for char, slot in slots.items()}
    for key, label in labels.items():
        if key in NATIVE:
            if windows_bytes(strings[key]) != label.encode("gbk"):
                raise ValueError(f"Native list mismatch: {key}")
            continue
        decoded = "".join(reverse[b] for b in windows_bytes(strings[key]))
        if decoded != label + " " * (len(label) % 2):
            raise ValueError(f"Windows byte mismatch: {key}")


def keyboard_template(data):
    # Verified EA extended dialog, item 6 (1227). Match all fields including
    # position and size. Preserve ID and template length. No selection or sort.
    field = struct.Struct("<III4hIHHHH")
    original = field.pack(0, 32, 0x50000000, 29, 68, 127, 42, 1227, 65535, 130, 0, 0)
    if data[372:404] != original:
        raise ValueError("Unexpected keyboard description control")
    return data[:372] + field.pack(0, 0, 0x50004150, 29, 68, 127, 42, 1227, 65535, 131, 0, 0) + data[404:]


def generate(game, *, out=ROOT/"local"/"skirmish", font=None, dialog_files=None):
    if ctypes.windll.kernel32.GetACP() != 936:
        raise ValueError("The preview requires Windows ACP 936")
    source = game/"Language.dll"
    data = (game/"TIBSUN.MIX").read_bytes()
    if (hashlib.sha256(data).hexdigest() != ARCHIVE or
            hashlib.sha256(source.read_bytes()).hexdigest() != LANGUAGE):
        raise ValueError("Use the supported English game as input")
    labels = load_labels()
    slots, encoded = map_labels(labels, labels.keys())
    from tools.dialog_pages import standard_pages, sheets
    dialog_files = dict(dialog_files or {})
    for stem, extra, _ in standard_pages():
        dialog_files.update(sheets(data, stem, extra))
    files = {
        "DLGSYSA.PCX": make_sheet(data, 27965480, slots, True),
        "DLGSYSI.PCX": make_sheet(data, 27941112, slots, False),
    }
    if font is not None:
        files["FULLFNT3.SHP"] = font
    files.update(dialog_files or {})
    package = pack_mix(files)
    if out.resolve() == game.resolve():
        raise ValueError("Use a separate input directory")
    out.mkdir(exist_ok=True, parents=True)
    if font is not None:
        from tools.tutorial_live import weather
        _, warnings = weather()
        for label in warnings.values():
            if windows_bytes(label) != label.encode("gbk"):
                raise ValueError("Weather warning round trip failed")
        encoded.update(warnings)
    blocks = dict(resources(source))
    blocks[5, 163] = keyboard_template(blocks[5, 163])
    build(source, blocks, encoded, out/"Language.dll")
    (out/"ecache99.mix").write_bytes(package)
    verify_output(out, labels, slots, font, dialog_files)
    print(f"{len(labels)} labels, {len(slots)-1} glyphs in {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    generate(parser.parse_args().game)
