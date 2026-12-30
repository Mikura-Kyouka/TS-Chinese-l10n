"""Validate local WVQA subtitle tracks and export UTF-8 SubRip files."""
import argparse
import json
from pathlib import Path

from tools.paths import ROOT, TRANSLATIONS
from tools.pixel_font import pixel_mask
from tools.video_index import clips


def timestamp(frame, fps):
    seconds, ms = divmod((frame * 1000 + fps // 2) // fps, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


def subrip(track):
    fps = track["fps"]
    previous = 0
    blocks = []
    for number, (start, stop, text) in enumerate(track["cues"], 1):
        if not (type(start) is type(stop) is int and previous <= start < stop <= track["frames"]):
            raise ValueError(f"Invalid frame range at cue {number}")
        lines = text.split("\n")
        if r"\n" in text or len(lines) > 2 or any(not line.strip() or not line.isprintable() or
                                len(pixel_mask(line)[0]) > 576 for line in lines):
            raise ValueError(f"Invalid layout at cue {number}")
        blocks.append(f"{number}\n{timestamp(start, fps)} --> {timestamp(stop, fps)}\n{text}\n")
        previous = stop
    if not blocks:
        raise ValueError("Empty subtitle track")
    return "\n".join(blocks)


def reviewed_tracks():
    tracks = {}
    for path in sorted((TRANSLATIONS / "subtitles").glob("*.zh-CN.json")):
        track = json.loads(path.read_text("utf8"))
        digest = track["sha256"]
        if digest in tracks:
            raise ValueError("Duplicate movie translation")
        tracks[digest] = (path.stem, track, subrip(track))
    if not tracks:
        raise ValueError("No tracks")
    return tracks


def build(game):
    tracks = reviewed_tracks()
    out = ROOT / "local" / "subtitles"
    out.mkdir(parents=True, exist_ok=True)
    matches = set()
    lengths = {}
    for archive in sorted(game.glob("movies*.mix")) + sorted(game.glob("*.vqa")):
        for _, _, _, _, frames, fps, _, digest in clips(archive):
            lengths.setdefault(frames, set()).add(digest)
            if digest not in tracks:
                continue
            name, track, srt = tracks[digest]
            if (frames, fps) != (track["frames"], track["fps"]):
                raise ValueError(f"Timing mismatch for {name}")
            matches.add(digest)
    if matches != tracks.keys():
        raise ValueError(f"Missing matching movies: {tracks.keys() - matches}")
    for digest, (name, track, srt) in tracks.items():
        frames, fps = track["frames"], track["fps"]
        if lengths[frames] != {digest}:
            raise ValueError(f"Ambiguous frame count for {name}")
        target = out / (name + ".srt")
        target.write_text(srt, encoding="utf-8-sig")
        if target.read_text("utf-8-sig") != srt:
            raise ValueError("Subtitle readback failed")
        print(f"{name}: {len(track['cues'])} cues, {frames} frames at {fps} fps")
    return [track for _, track, _ in tracks.values()]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    build(parser.parse_args().game)
