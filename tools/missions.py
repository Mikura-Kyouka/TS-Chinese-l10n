"""Join local English mission metadata with Chinese titles for review."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from tools.paths import ROOT, TRANSLATIONS

SOURCES = (
    ("TIBSUN.MIX", "23431290b211cd039315095e1987f1c411ecd3b6440861c4874572c92e5f6b2a",
     b"[GDI1A.MAP]", b"[MultiMaps]", 39),
    ("expand01.mix", "f1f37a7a9c14bc32dcd308474dcfa9ab7736d57b2a7cbf6e6be1d4d298af6cec",
     b"[FSGDI01.MAP]", b"; Enumeration of multiplayer maps", 18),
)


def parse(text):
    sections = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(";"):
            continue
        if line.startswith("[") and line.endswith("]"):
            name = line[1:-1].upper()
            if name in sections:
                raise ValueError(f"Duplicate section {name}")
            sections[name] = current = {}
        else:
            key, sep, value = line.partition("=")
            key = key.strip().lower()
            if not sep or key in current:
                raise ValueError(f"Invalid entry: {line}")
            current[key] = value.strip()

    records = {}
    for name, metadata in sections.items():
        if not name.endswith(".MAP"):
            continue
        ref = metadata["briefing"].upper()
        lines = sections[ref]
        if not lines or list(lines) != [str(i+1) for i in range(len(lines))]:
            raise ValueError(f"Unexpected briefing numbering: {ref}")
        records[name] = {"title": metadata["name"], "briefing": ref,
                         "lines": list(lines.values())}
    return records


def validate_briefing(lines, paragraphs):
    """Validate semantic paragraphs separately from Westwood's physical lines."""
    if not isinstance(paragraphs, list) or not paragraphs:
        raise ValueError("Missing briefing")
    for paragraph in paragraphs:
        if not paragraph.strip() or any(c in paragraph for c in "\r\n@"):
            raise ValueError("Invalid paragraph")
        paragraph.encode("gbk")
    source = " ".join(lines)
    ordinals = dict(zip(("One", "Two", "Three", "Four", "Five"), "一二三四五"))
    # NOD4A spells the first heading "Object One".
    source = source.replace("Object One:", "Objective One:")
    for ordinal, number in zip(("First", "Second", "Third", "Fourth", "Fifth"), ordinals):
        source = source.replace(f"{ordinal} Objective:", f"Objective {number}:")
    objectives = re.findall(r"Objective (\w+):", source)
    expected = [ordinals[n] for n in objectives]
    actual = [p[2] for p in paragraphs if re.match(r"^目标.：\S", p)]
    if actual != expected:
        raise ValueError(f"Objective mismatch: {actual} vs {expected}")
    # GDI9B separates its two objectives by a physical newline alone.
    intro = source.split("Objective One:", 1)[0].strip().strip("@")
    intro_count = len(intro.split("@@"))
    for ending, translation in (("END TRANSMISSION.", "传输结束。"),
                                ("DATA LINK CLOSED.", "数据链路已关闭。")):
        if intro.endswith(ending):
            if paragraphs[intro_count:intro_count+1] != [translation]:
                raise ValueError("Missing or incorrect transmission ending")
            intro_count += 1
    if len(paragraphs) != intro_count + len(expected):
        raise ValueError("Paragraph count mismatch")
    if any(not p.startswith("目标") for p in paragraphs[len(paragraphs)-len(expected):]):
        raise ValueError("Objectives must follow the briefing")


def attach_briefings(records, translations):
    expected = {r["briefing"] for r in records.values()}
    if translations.keys() != expected:
        raise ValueError(f"Briefing mismatch: {translations.keys() ^ expected}")
    for record in records.values():
        ref = record["briefing"]
        try:
            validate_briefing(record["lines"], translations[ref])
        except ValueError as e:
            raise ValueError(f"{ref}: {e}") from e
        record["zh_paragraphs"] = translations[ref]


def localize_titles(data, titles):
    """Change only map Name values. Briefing bytes may use a separate atlas."""
    records = parse(data.decode("latin1"))
    lines = data.splitlines(keepends=True)
    section = None
    changed = set()
    for i, line in enumerate(lines):
        body = line.rstrip(b"\r\n")
        if body.startswith(b"[") and body.endswith(b"]"):
            section = body[1:-1].decode("ascii").upper()
        elif section in records and body.lower().startswith(b"name="):
            title = titles[section]
            if not title.strip() or any(c in title for c in "\r\n@;\0"):
                raise ValueError(f"Invalid title: {section}")
            raw = title.encode("gbk")
            lines[i] = body[:5] + raw + line[len(body):]
            records[section]["title"] = raw.decode("latin1")
            changed.add(section)
    result = b"".join(lines)
    if changed != records.keys() or parse(result.decode("latin1")) != records:
        raise ValueError("Unexpected mission title changes")
    return result


def generate(game, *, preview=False):
    titles = json.loads((TRANSLATIONS / "mission-titles.zh-CN.json").read_text(encoding="utf8"))
    result = {}
    previews = {}
    for index, (filename, digest, first, last, expected) in enumerate(SOURCES):
        data = (game/filename).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unsupported {filename}")
        start = data.index(first)
        ini = data[start:data.index(last, start)]
        group = parse(ini.decode("cp1252"))
        if len(group) != expected or result.keys() & group.keys():
            raise ValueError(f"Unexpected mission list in {filename}")
        result.update(group)
        if preview:
            previews[("MISSION.INI", "MISSION1.INI")[index]] = ini
    if result.keys() != titles.keys():
        raise ValueError(f"Title mismatch: {result.keys() ^ titles.keys()}")
    for key, title in titles.items():
        if not title.strip() or any(c in title for c in "\r\n@"):
            raise ValueError(key)
        title.encode("gbk")
        result[key]["zh_title"] = title
    translations = json.loads((TRANSLATIONS / "briefings.zh-CN.json").read_text(encoding="utf8"))
    attach_briefings(result, translations)
    result["GDI10B.MAP"]["review_note"] = (
        "String 784 ends at recording the location. The full briefing also "
        "requires destroying the factory. Keep the second objective."
    )
    out = ROOT/"local"/"missions.json"
    out.parent.mkdir(exist_ok=True)
    for name, ini in previews.items():
        path = out.parent / "mission-titles" / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(localize_titles(ini, titles))
        for key, record in parse(path.read_bytes().decode("latin1")).items():
            if record["title"].encode("latin1").decode("gbk") != titles[key]:
                raise ValueError(f"Title readback failed: {key}")
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8")
    count = len({item["briefing"] for item in result.values()})
    print(f"{len(result)} maps and {count} briefing sections in {out}")
    print(f"{len(translations)} localized briefing sections")
    glyphs = {ref: {c for p in paragraphs for c in p if not c.isascii()}
              for ref, paragraphs in translations.items()}
    largest = max(glyphs, key=lambda ref: len(glyphs[ref]))
    print(f"{len(set().union(*glyphs.values()))} distinct non-ASCII characters, "
          f"peak {len(glyphs[largest])} in {largest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--titles", action="store_true", help="Build private mission title INIs")
    args = parser.parse_args()
    generate(args.game, preview=args.titles)
