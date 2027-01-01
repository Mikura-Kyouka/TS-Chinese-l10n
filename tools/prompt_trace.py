"""Trace campaign text and dialogue candidates without equating their IDs."""
import argparse
import json
from pathlib import Path

from tools.map_messages import campaign_maps


def trace(data):
    sections = {}
    current = {}
    for line in data.decode("latin1").splitlines():
        line = line.partition(";")[0].strip()
        if line.startswith("[") and line.endswith("]"):
            current = sections.setdefault(line[1:-1], {})
        elif "=" in line:
            key, value = line.split("=", 1)
            current[key.strip()] = value.strip()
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
            elif action == 4:
                team = sections.get(arg, {})
                script = sections.get(team.get("Script"), {})
                for step, command in script.items():
                    if step.isdigit() and command.startswith("24,"):
                        yield dict(row, team=team.get("Name"), script=script.get("Name"),
                                   step=step, command=command)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    args = parser.parse_args()
    for name, data in campaign_maps(args.game).items():
        for row in trace(data):
            print(json.dumps(dict(map=name, **row)))
