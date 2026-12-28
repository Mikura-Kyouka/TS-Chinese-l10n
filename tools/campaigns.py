"""Build an isolated campaign selector preview from supported English archives."""
import argparse
import hashlib
import json
from pathlib import Path

from tools.missions import SOURCES
from tools.paths import ROOT, TRANSLATIONS
from tools.skirmish import generate, windows_bytes

TABLES = {
    "BATTLE.INI": (("GDI1", "GDI1A"), ("NOD1", "NOD1A")),
    "BATTLEFS.INI": (("GDIFS", "FSGDI01"), ("NODFS", "FSNOD01")),
}


def titles():
    names = json.loads((TRANSLATIONS / "campaigns.zh-CN.json").read_text(encoding="utf8"))
    if names.keys() != {key for pairs in TABLES.values() for key, _ in pairs}:
        raise ValueError("Campaign keys do not match the supported game")
    for name in names.values():
        if not name.strip() or not name.isprintable() or any(c in name for c in ";=[]"):
            raise ValueError("Invalid campaign title")
    return names


def translate(data, pairs, names):
    # Keep the original ordering and all settings through the last campaign.
    start = data.index(b"[Battles]\r\n")
    last = data.index(f"[{pairs[-1][0]}]".encode(), start)
    boundary = b"\r\n;" if pairs == TABLES["BATTLE.INI"] else b"[Battles]"
    end = data.index(boundary, last)
    lines = data[start:end].rstrip().splitlines()
    for key, scenario in pairs:
        i = lines.index(f"[{key}]".encode()) + 1
        stop = next((j for j in range(i, len(lines)) if lines[j].startswith(b"[")), len(lines))
        if f"Scenario={scenario}.MAP".encode() not in lines[i:stop]:
            raise ValueError(f"Unexpected scenario for {key}")
        index, = (j for j in range(i, stop) if lines[j].startswith(b"Description="))
        lines[index] = b"Description=" + names[key].encode("gbk")
    return b"\r\n".join(lines) + b"\r\n"


def build(game):
    out = ROOT / "local" / "campaigns"
    generate(game, out=out)
    write_tables(game, out)


def write_tables(game, out):
    names = titles()
    for (filename, digest, *_), (target, pairs) in zip(SOURCES, TABLES.items()):
        data = (game / filename).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unsupported {filename}")
        path = out / target
        path.write_bytes(translate(data, pairs, names))
        actual = []
        for line in path.read_bytes().splitlines():
            if line.startswith(b"Description="):
                raw = line.split(b"=", 1)[1]
                if windows_bytes(raw.decode("gbk")) != raw:
                    raise ValueError(f"Windows byte mismatch in {target}")
                actual.append(raw.decode("gbk"))
        if actual != [names[key] for key, _ in pairs]:
            raise ValueError(f"Campaign readback failed for {target}")
        print(f"{target}: {len(actual)} titles verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    build(parser.parse_args().game)
