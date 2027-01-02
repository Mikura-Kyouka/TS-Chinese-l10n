"""Audit unit names in the pinned English rules without installing overrides."""
import argparse
import hashlib
import json
from pathlib import Path

from tools.map_messages import campaign_maps
from tools.missions import SOURCES
from tools.paths import ROOT, TRANSLATIONS

TYPES = ("InfantryTypes", "VehicleTypes", "AircraftTypes", "BuildingTypes", "SuperWeaponTypes")


def sections(data, *, encoding="cp1252"):
    result = {}
    current = None
    for raw in data.decode(encoding).split("\n"):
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


def validate_name(text):
    if not text.strip() or not text.isprintable() or ";" in text:
        raise ValueError(f"Invalid unit name: {text!r}")
    text.encode("gbk")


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
        validate_name(text)
    result = {}
    for version, entries, labels in (("base", base, names),
                                     ("firestorm", expansion, names | overrides)):
        result[version] = {key: {**entry, "zh": labels.get(key)} for key, entry in entries.items()}
    return result


def mission_names(data, defaults):
    # Some unrelated map sections contain binary identifiers. Decode only
    # the selected names as Windows text.
    result = {}
    for ident, fields in sections(data, encoding="latin1").items():
        if ident not in defaults:
            continue
        name = dict(fields).get("NAME")
        if name is not None:
            name = name.encode("latin1").decode("cp1252")
            if name != defaults[ident]["name"]:
                result[ident] = name
    return result


def mission_review(maps, catalogs, translations):
    result = {}
    for key, data in maps.items():
        defaults = catalogs["firestorm" if key.startswith("FS") else "base"]
        names = mission_names(data, defaults)
        if not names:
            continue
        labels = translations.get(key, {})
        if names.keys() != labels.keys():
            raise ValueError(f"Unexpected overrides for {key}: {names.keys() ^ labels.keys()}")
        result[key] = {}
        for ident, name in names.items():
            text = labels[ident]
            validate_name(text)
            result[key][ident] = {"name": name, "zh": text}
    if translations.keys() != result.keys():
        raise ValueError("Unexpected mission in unit translations")
    return result


def reviewed_catalogs(game):
    base, second, expansion = read_catalogs(game)
    if base != second or (len(base), len(expansion)) != (243, 272):
        raise ValueError("Unexpected rules catalogs")
    translations = json.loads((TRANSLATIONS / "units.zh-CN.json").read_text("utf8"))
    result = review(base, expansion, translations)
    labels = json.loads((TRANSLATIONS / "mission-units.zh-CN.json").read_text("utf8"))
    result["missions"] = mission_review(campaign_maps(game), result, labels)
    return result


def tooltip_index(catalogs, maps):
    shared = {item["name"]: item["zh"] for item in catalogs["base"].values() if item["name"]}
    for item in catalogs["firestorm"].values():
        name = item["name"]
        if name in shared and shared[name] != item["zh"]:
            raise ValueError(f"Ambiguous skirmish name: {name}")
    for key in sorted([*maps, "SKIRMISH", "FS_SKIRMISH"]):
        defaults = catalogs["firestorm" if key.startswith("FS") else "base"]
        active = defaults | catalogs["missions"].get(key, {})
        names = {}
        for ident, item in active.items():
            name = item["name"]
            if not name:
                continue
            previous = names.setdefault(name, ident)
            if active[previous]["zh"] != item["zh"]:
                raise ValueError(f"Ambiguous tooltip in {key}: {name}")
        for name in sorted(names, key=lambda s: s.encode("cp1252")):
            yield key, name, names[name]


def build(game):
    result = reviewed_catalogs(game)
    translations = result["firestorm"]
    path = ROOT / "local" / "units.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8")
    count = sum(map(len, result["missions"].values()))
    named = sum(bool(item["name"]) for item in translations.values())
    print(f"Verified {named} names and {count} overrides in {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    build(parser.parse_args().game)
