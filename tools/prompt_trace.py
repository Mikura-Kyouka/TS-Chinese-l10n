"""Trace campaign text and dialogue candidates without equating their IDs."""
import argparse
import hashlib
import json
import re
import struct
from pathlib import Path

from tools.install import GAME_HASH
from tools.map_messages import campaign_maps
from tools.paths import CONFIG, TRANSLATIONS

TEAM_ACTIONS = (4, 7, 80)


def speech_table(game):
    exe = (game / "Game.exe").read_bytes()
    if hashlib.sha256(exe).hexdigest() != GAME_HASH:
        raise ValueError("Expected ModDB EA English 2.03")
    # Action 21 is one-based, team script 24 is zero-based.
    for slot, handler, call in ((0x21A9D4 + 20*4, 0x619F1B, 0x219F20),
                                (0x223284 + 24*4, 0x622E73, 0x222E75)):
        if (struct.unpack_from("<I", exe, slot)[0] != handler or exe[call] != 0xE8
                or call + 5 + struct.unpack_from("<i", exe, call+1)[0] != 0x265800):
            raise ValueError("Unexpected speech dispatch")
    table = []
    for address in struct.unpack_from("<575I", exe, 0x311D14):
        start = address - 0x400000
        stem = exe[start:start+8]
        if not re.fullmatch(rb"\d\d-\w\d{3}\x00", stem):
            raise ValueError("Invalid speech name")
        table.append(stem[:-1].decode("ascii") + ".AUD")
    return table


def speech(row, table):
    if row["action"] == 21:
        index = int(row["arg"])
    elif row["action"] in TEAM_ACTIONS and row.get("command", "").startswith("24,"):
        index = int(row["command"][3:])
    else:
        return {}
    if not 0 <= index < len(table):
        raise ValueError("Invalid speech index")
    return dict(speech=index, audio=table[index])


def sections_of(data):
    sections = {}
    current = {}
    for line in data.decode("latin1").splitlines():
        line = line.partition(";")[0].strip()
        if line.startswith("[") and line.endswith("]"):
            current = sections.setdefault(line[1:-1], {})
        elif "=" in line:
            key, value = line.split("=", 1)
            current[key.strip()] = value.strip()
    return sections


def detached_scripts(data):
    sections = sections_of(data)
    used = {record.get("Script") for record in sections.values()}
    for key in sections.get("ScriptTypes", {}).values():
        if key in used:
            continue
        for step, command in sections.get(key, {}).items():
            if step.isdigit() and command.startswith("24,"):
                yield dict(script_id=key, step=step, detached_speech=int(command[3:]))


def trace(data):
    sections = sections_of(data)
    for key, raw in sections["Actions"].items():
        trigger = sections.get("Triggers", {}).get(key, "").split(",")
        parts = raw.split(",")
        if len(parts) != 1 + int(parts[0])*8:
            raise ValueError(key)
        for i in range(1, len(parts), 8):
            action, arg = int(parts[i]), parts[i+2]
            row = dict(trigger=key, name=trigger[2] if len(trigger) > 2 else "",
                       events=sections.get("Events", {}).get(key), action=action, arg=arg)
            if action == 11:
                yield dict(row, tutorial=int(arg))
            elif action in (21, 32):
                yield row
            elif action in TEAM_ACTIONS:
                team = sections.get(arg, {})
                script = sections.get(team.get("Script"), {})
                for step, command in script.items():
                    if step.isdigit() and command.startswith("24,"):
                        following = script.get(str(int(step)+1), "")
                        extra = {}
                        if following.startswith("39,"):
                            flag = following[3:]
                            extra = dict(sets_local=flag, variable=sections.get(
                                "VariableNames", {}).get(flag, "").partition(",")[0])
                        yield dict(row, team=team.get("Name"), script=script.get("Name"),
                                   step=step, command=command, **extra)


def validate_pairs(rows):
    """Require an immediate local flag write and a matching timed reply."""
    seen = set()
    for row in rows:
        ids = row["candidate_ids"]
        if not ids or seen.intersection(ids) or ids != list(range(ids[0], ids[-1]+1)):
            raise ValueError("Invalid candidate span")
        seen.update(ids)
        if "sets_local" in row:
            prefix = "2,36,0," + row["sets_local"] + ",13,0,"
            if row["variable"] and any(other["map"] == row["map"] and
                                       other["candidate_ids"][0] == ids[-1]+1 and
                                       (other["events"] or "").startswith(prefix)
                                       for other in rows):
                continue
        elif any(other["map"] == row["map"] and "sets_local" in other and
                 other["candidate_ids"][-1] == ids[0]-1 for other in rows):
            continue
        raise ValueError("Missing dialogue link for " + row["trigger"])


def campaign_trace(game):
    table = speech_table(game)
    drafts = json.loads((TRANSLATIONS / "tutorial.zh-CN.json").read_text("utf8"))
    candidates = json.loads((CONFIG / "speech-candidates.json").read_text("utf8"))
    scenes = json.loads((CONFIG / "speech-scenes.json").read_text("utf8"))
    unseen = {(name, index) for name, group in scenes.items() for index in group}
    linked = []
    entries = []
    for name, data in campaign_maps(game).items():
        for item in detached_scripts(data):
            entries.append(dict(item, map=name))
        for row in trace(data):
            entry = dict(row, map=name, **speech(row, table))
            key = (name, row["trigger"], str(entry.get("speech")))
            group = candidates.get(key[0], {}).get(key[1], {})
            if key[2] in group:
                ids = group.pop(key[2])
                entry.update(candidate_ids=ids, unverified_text=[drafts[str(i)] for i in ids])
                linked.append(entry)
            if key[2] in scenes.get(name, {}):
                if "candidate_ids" in entry:
                    raise ValueError("Conflicting scene and dialogue pair")
                unseen.discard((name, key[2]))
                ids = scenes[name][key[2]]
                entry.update(scene_ids=ids, unverified_text=[drafts[str(i)] for i in ids])
            entries.append(entry)
    if unseen:
        raise ValueError("Unknown speech scene")
    used = {r["tutorial"] for r in entries if "tutorial" in r}
    if any(used.intersection(r.get("candidate_ids", r.get("scene_ids", []))) for r in entries):
        raise ValueError("Speech draft already has a tutorial action")
    if any(group for triggers in candidates.values() for group in triggers.values()):
        raise ValueError("Unmatched dialogue candidate")
    validate_pairs(linked)
    yield from entries


def transitions(lines, table):
    """Decode observations without treating channel flags as an audio clock."""
    for line in lines:
        ms, pending, current, flags = map(int, line.split())
        if (ms < 0 or not 0 <= flags < 1024 or (current == -1 and flags)
                or not all(-1 <= i < len(table) for i in (pending, current))):
            raise ValueError("Invalid speech observation")
        yield dict(ms=ms, pending=pending, current=current, flags=flags,
                   audio=table[current] if current >= 0 else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--observations", type=Path)
    args = parser.parse_args()
    rows = (transitions(args.observations.read_text("ascii").splitlines(), speech_table(args.game))
            if args.observations else campaign_trace(args.game))
    for row in rows:
        print(json.dumps(row))
