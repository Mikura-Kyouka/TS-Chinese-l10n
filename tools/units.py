"""Audit unit names in the pinned English rules without installing overrides."""
import argparse
import hashlib
import json
from pathlib import Path

from tools.missions import SOURCES
from tools.paths import ROOT, TRANSLATIONS

TYPES = ("InfantryTypes", "VehicleTypes", "AircraftTypes", "BuildingTypes")


def sections(data):
    result = {}
    current = None
    for raw in data.decode("cp1252").splitlines():
        line = raw.partition(";")[0].strip()
        if line.startswith("[") and line.endswith("]"):
            current = result.setdefault(line[1:-1].upper(), [])
        elif current is not None and "=" in line:
            key, value = line.split("=", 1)
            current.append((key.strip().upper(), value.strip()))
    return result


def catalog(*layers):
    types, names = {}, {}
    for layer in layers:
        for category in TYPES:
            for key, value in layer.get(category.upper(), []):
                if not key.isdigit():
                    raise ValueError(f"Bad {category} entry: {key}")
                ident = value.upper()
                if types.setdefault(ident, category) != category:
                    raise ValueError(f"Conflicting categories for {ident}")
        for ident in types:
            fields = dict(layer.get(ident, []))
            if "NAME" in fields:
                names[ident] = fields["NAME"]
    return {key: {"type": kind, "name": names.get(key)} for key, kind in types.items()}


def read_catalogs(game):
    layers = []
    for filename, digest, *_ in SOURCES:
        data = (game / filename).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unsupported {filename}")
        start = data.index(b"; RULE*.INI")
        layers.append(sections(data[start:data.index(b"[VariableNames]", start)]))
    start = data.index(b"[General]\r\nName=Tiberian Sun - Firestorm")
    extra = sections(data[start:data.index(b"[SoundList]", start)])
    return catalog(layers[0]), catalog(layers[1]), catalog(layers[1], extra)


def review(base, expansion, translations):
    names = translations["names"]
    overrides = translations["firestorm"]
    expected = {key for key, entry in expansion.items() if entry["name"]}
    if names.keys() != expected:
        raise ValueError(f"Unexpected unit coverage: {sorted(names.keys() ^ expected)}")
    changed = {key for key in base if base[key]["name"] != expansion[key]["name"]}
    if not overrides.keys() <= changed:
        raise ValueError("Unexpected Firestorm override")
    for text in (*names.values(), *overrides.values()):
        if not text.strip() or not text.isprintable() or ";" in text:
            raise ValueError(f"Invalid unit name: {text!r}")
        text.encode("gbk")
    result = {}
    for version, entries, labels in (("base", base, names),
                                     ("firestorm", expansion, names | overrides)):
        result[version] = {key: {**entry, "zh": labels.get(key)} for key, entry in entries.items()}
    return result


def build(game):
    base, second, expansion = read_catalogs(game)
    if base != second or (len(base), len(expansion)) != (237, 265):
        raise ValueError("Unexpected rules catalogs")
    translations = json.loads((TRANSLATIONS / "units.zh-CN.json").read_text("utf8"))
    result = review(base, expansion, translations)
    path = ROOT / "local" / "units.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8")
    print(f"Verified {len(translations['names'])} names in {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    build(parser.parse_args().game)
