"""Build an isolated campaign selector preview from supported English archives."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from missions import SOURCES
from skirmish import BLANK, ROOT, SLOTS, generate, load_labels, map_labels, windows_bytes

PROFILE = ROOT / "campaign-preview.json"
TABLES = {
    "BATTLE.INI": (("GDI1", "GDI1A"), ("NOD1", "NOD1A")),
    "BATTLEFS.INI": (("GDIFS", "FSGDI01"), ("NODFS", "FSNOD01")),
}


def titles():
    names = json.loads((ROOT / "campaigns.zh-CN.json").read_text(encoding="utf8"))
    if names.keys() != {key for pairs in TABLES.values() for key, _ in pairs}:
        raise ValueError("Campaign keys do not match the supported game")
    for name in names.values():
        if not name.strip() or not name.isprintable() or any(c in name for c in ";=[]"):
            raise ValueError("Invalid campaign title")
    return names


def title_chunks(name):
    """Keep ASCII literal and pair extended characters within each run."""
    for run in re.findall(r"[\x00-\x7f]+|[^\x00-\x7f]+", name):
        if run.isascii():
            yield run
        else:
            for i in range(0, len(run), 2):
                yield run[i:i+2].ljust(2)


def plan_shared_slots(names):
    """Try a fixed-title extension without changing any dialog assignments."""
    labels = load_labels()
    slots, _ = map_labels(labels, labels)
    pairs = list(dict.fromkeys(chunk for name in names.values()
                              for chunk in title_chunks(name) if not chunk.isascii()))
    # Only the actual pairs need to work. Reserve flexible bytes for leads
    # and use 0xA1..0xAF and 0xF8 for constrained pairs.
    free = [b for b in (*SLOTS, *range(161, 176), 248) if b not in slots.values()]
    leads = list(dict.fromkeys(a for a, _ in pairs if a not in slots))
    lead_order = sorted(free, key=lambda a: -sum(valid_pair(a, b) for b in free))
    for char in leads:
        for byte in lead_order:
            if all(valid_pair(byte, slots.get(b, byte)) for a, b in pairs
                   if a == char and (b in slots or b == char)):
                slots[char] = byte
                free.remove(byte)
                lead_order.remove(byte)
                break
        else:
            raise ValueError("No compatible lead slot for " + char)
    for a, b in pairs:
        if b not in slots:
            for byte in free:
                if all(valid_pair(slots[x], byte) for x, y in pairs if y == b):
                    slots[b] = byte
                    free.remove(byte)
                    break
            else:
                raise ValueError("No compatible trail slot for " + b)
        if not valid_pair(slots[a], slots[b]):
            raise ValueError("Invalid fixed pair " + a + b)
    return slots


def valid_pair(a, b):
    raw = bytes((a, b))
    try:
        return raw.decode("gbk").encode("gbk") == raw
    except UnicodeError:
        return False


def encode_title(name, slots):
    raw = bytearray()
    for run in title_chunks(name):
        if run.isascii():
            raw.extend(run.encode("ascii"))
        else:
            raw.extend(BLANK if c == " " else slots[c] for c in run)
    if raw.decode("gbk").encode("gbk") != raw:
        raise ValueError("Invalid campaign title encoding")
    return bytes(raw)


def translate(data, pairs, names, slots):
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
        lines[index] = b"Description=" + encode_title(names[key], slots)
    return b"\r\n".join(lines) + b"\r\n"


def build(game, *, shared=False):
    out = ROOT / "local" / ("campaigns-shared" if shared else "campaigns")
    names = titles()
    if shared:
        slots = generate(game, out=out, planned=plan_shared_slots(names))
    else:
        extra = "".join(c for name in names.values() for c in name if not c.isascii())
        slots = generate(game, out=out, profile=PROFILE, extra=extra)
    reverse = {v: k for k, v in slots.items()}
    for (filename, digest, *_), (target, pairs) in zip(SOURCES, TABLES.items()):
        data = (game / filename).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unsupported {filename}")
        path = out / target
        path.write_bytes(translate(data, pairs, names, slots))
        actual = []
        for line in path.read_bytes().splitlines():
            if line.startswith(b"Description="):
                raw = line.split(b"=", 1)[1]
                if windows_bytes(raw.decode("gbk")) != raw:
                    raise ValueError(f"Windows byte mismatch in {target}")
                actual.append("".join(chr(b) if b < 128 else reverse[b]
                                      for b in raw if b != BLANK))
        if actual != [names[key] for key, _ in pairs]:
            raise ValueError(f"Campaign readback failed for {target}")
        print(f"{target}: {len(actual)} titles verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--shared", action="store_true",
                        help="Check the experimental shared atlas offline")
    args = parser.parse_args()
    build(args.game, shared=args.shared)
