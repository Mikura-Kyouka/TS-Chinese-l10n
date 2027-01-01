"""Compile player data from project translations and fonts, without EA files."""
import base64
import json
import struct
import xml.etree.ElementTree as ET
import zlib

from tools import briefing_live, briefing_probe as probe, campaigns, install, menu
from tools import map_messages, missions, skirmish, tutorial, tutorial_live as live
from tools.paths import CONFIG, TRANSLATIONS
from tools.pixel_font import glyph


def load(name):
    return json.loads((TRANSLATIONS / (name + ".zh-CN.json")).read_text("utf8"))


def add(parent, tag, data=b"", **attrs):
    node = ET.SubElement(parent, tag, {k: str(v) for k, v in attrs.items()})
    if data:
        node.text = base64.b64encode(data).decode("ascii")
    return node


def font(root, name, start, size, ranges, body):
    node = add(root, "font", id=menu.mix_id(name), start=start, size=size)
    for pos, length in ranges:
        add(node, "write", body[pos:pos+length], at=pos)
    add(node, "append", body[size:])
    return node


def briefings(root, maps):
    texts, titles = load("briefings"), load("mission-titles")
    directory, pixels = bytearray(), bytearray()
    banks = {}
    original = bytes(71960)
    for name in maps:
        ref = "GDI5B" if name == "GDI5C" else name
        add(root, "mission", titles[name+".MAP"].encode("gbk"), name=name)
        if ref not in banks:
            banks[ref] = len(banks)
            codes = probe.mapping(texts[ref])
            lines = probe.screen_lines(texts[ref])
            body = "\r\n".join(f"{i}="+s.translate(str.maketrans(codes))+
                               ("@" if i < len(lines) else "") for i, s in enumerate(lines, 1))
            add(root, "brief", body.encode("latin1"), name=ref)
            frames = probe.write_frames(original, codes)
            probe.verify_frames(frames, codes)
            pixels.extend(frames[len(original):].ljust(briefing_live.BANK, b"\0"))
        directory.extend(struct.pack("<16sI", (name+".MAP").encode(), banks[ref]))
    if len(banks) != 56 or len(directory) != 1140 or len(pixels) != 56*briefing_live.BANK:
        raise ValueError("Invalid briefing banks")
    chars = sorted({c for v in texts.values() for c in probe.mapping(v)})
    header = probe.write_frames(original, dict(zip(chars, probe.SLOTS)))[:len(original)]
    font(root, "FULLFNT3.SHP", 40076888, len(original),
         [(8+72*(ord(c)-33), 72) for c in probe.SLOTS],
         header+bytes(briefing_live.BANK)+briefing_live.TAG+directory+pixels)


def prompts(root, groups):
    # Blank layout, with no original artwork. Emit only the modified ranges.
    base = bytearray(26624+14796)
    struct.pack_into("<7H4xBB", base, 26624, 14796, 2, 14, 20, 530, 1295, 785, 12, 12)
    ids = sorted(set().union(*groups.values()))
    if len(ids) != 246 or sum(map(len, groups.values())) != 262:
        raise ValueError("Review campaign prompt selectors")
    rows = b"\r\n".join(str(i).encode()+b"=" for i in ids)
    data, bank = live.assemble(groups, load("tutorial"), rows, base)
    for key, value in tutorial.messages(data).items():
        add(root, "prompt", value, id=int(key))
    ranges = [(0, 2), (18, 2)]
    for slot in live.SLOTS:
        ranges.extend(((20+slot*2, 2), (530+slot, 1), (785+slot*2, 2)))
    node = font(root, "GRAD6FNT.FNT", 26624, 14796, ranges, bank)
    # ASCII offsets are relative to the player's font, absent in CI.
    node.set("alignAscii", "1")


def buttons(root):
    labels = load("menu")
    for group, pos in menu.BACKGROUNDS.items():
        row = 0
        for key, stem in (("NewCampaign", "nc"), ("LoadMission", "lm"), ("LAN", "l"),
                          ("Internet", "i"), ("SerialModem", "sm"), ("Skirmish", "s"),
                          ("WDT", "wdt"), ("Options", "o"), ("Back", "b"), ("Exit", "e"),
                          ("SneakPeak", "isp")):
            if group == "MainMenu" and key != "Exit":
                continue
            if key == "WDT" and group != "Firestorm" or key == "SneakPeak" and group != "TiberianSun":
                continue
            x, y, w, h = (164, 145+30*row, 312, 30)
            color = (60, 235, 255)
            if group == "MainMenu":
                row, color = 11, (255, 178, 68)
                x, y, w, h = 0, 0, 140, 25
            elif key == "Back":
                x, y, w, h, color = 0, 0, 140, 25, (100, 255, 90)
            elif key == "Exit":
                x, y, w, h = 39, 321, 97, 79
            elif key == "SneakPeak":
                x, y, w, h = 480, 28, 151, 58
            row += 1
            stem = ("TB" if group == "TiberianSun" else "B") + f"{row:02}" + stem
            ink = b"".join(struct.pack("<HBB", j*w+i, a, t)
                           for i, j, a, t in menu.layers(w, h, labels[key], key == "Back"))
            node = add(root, "button", start=pos, x=x, y=y, w=w, h=h)
            add(node, "pixels", ink)
            for suffix, rgb in [("", color), ("-h", (255,)*3), ("-g", (142, 153, 156))]:
                if suffix != "-g" or key == "LoadMission":
                    add(node, "state", bytes(rgb), id=menu.mix_id(stem+suffix+".PCX"))


def compile_data():
    root = ET.Element("patch", format="1", maps=map_messages.EA_DIGEST)
    groups = json.loads((CONFIG / "campaign-prompts.json").read_text("utf8"))
    if [k+".MAP" for k in groups] != list(load("mission-titles")):
        raise ValueError("Unexpected campaign order")
    for name, digest in [(s[0], s[1]) for s in (*missions.SOURCES, *map_messages.ARCHIVES[:2])] + [
            ("Game.exe", install.GAME_HASH), ("Language.dll", skirmish.LANGUAGE),
            ("GMENU.MIX", menu.DIGEST),
            ("MOVIES01.MIX", "dbe27610b14e1543b6b795996bed832d5aa28417d9c9030cd6cfe17a7e79ceae"),
            ("MOVIES02.MIX", "5297141836f500e8bf83b6b870b2a58a74cb4d857389a9f234e3a2c33c1117e1"),
            *install.LIBRARIES.items()]:
        add(root, "input", name=name, sha=digest.lower(), optional=int(name.lower() in install.LIBRARIES
                                                                        and name.lower() != "blowfish.dll"))
    for k, v in campaigns.titles().items():
        add(root, "campaign", v.encode("gbk"), name=k)
    labels = skirmish.load_labels()
    slots, encoded = skirmish.map_labels(labels, labels)
    for key, text in (encoded | live.weather()[1]).items():
        add(root, "label", text.encode("utf-16le"), key=key)
    from tools.dialog_pages import combo_page
    stem, extra, _ = combo_page()
    for page, cells in (("dlgsys", slots), (stem, extra)):
        for char, slot in cells.items():
            add(root, "tile", b"".join(glyph(char)) if char != " " else bytes(144),
                slot=slot, page=page)
        for suffix, pos, bg in [("a", 27965480, 254), ("i", 27941112, 0)]:
            add(root, "sheet", start=pos, bg=bg, id=menu.mix_id(page+suffix+".pcx"), page=page)
    briefings(root, groups)
    prompts(root, groups)
    buttons(root)
    if len(root.findall("button/state")) != 44:
        raise ValueError("Missing menu state")
    return zlib.compress(ET.tostring(root), 9)[2:-4]
