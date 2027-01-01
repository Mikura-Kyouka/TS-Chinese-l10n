"""Rank unassigned campaign text against local speech descriptions, offline only."""
import argparse
import json
import math
import re
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

from tools import tutorial
from tools.paths import CONFIG, ROOT, TRANSLATIONS
from tools.prompt_trace import campaign_trace, speech_table


def descriptions(path):
    # Read the local filename notes as data. Never execute the supplied file.
    pairs = re.findall(rb"(\d\d-\w\d{3}\.aud)\0([ -~]+)\0", path.read_bytes(), re.I)
    return {key.decode().upper(): value.decode() for key, value in pairs}


def words(text):
    text = re.sub(r"^(?:[\w ]{1,24}):\s*", "", text.lower())
    text = text.replace("philidelphia", "philadelphia").replace("evacuation", "evac")
    text = text.replace("hieroglyphics", "hieroglyphs").replace("traveller", "traveler")
    tokens = re.findall("[a-z0-9]+", text.replace("'", ""))
    skip = set("a an the at on for in by all it is are was that this of and has have be to "
               "we they them i our us can will you your with from as here there their do".split())
    return {w[:-1] if len(w) > 4 and w.endswith("s") and not w.endswith("ss") else w
            for w in tokens if w not in skip}


def ranker(notes):
    docs = {name: words(note) for name, note in notes.items()}
    freq = Counter(w for doc in docs.values() for w in doc)

    def weight(tokens):
        return sum(math.log((len(docs)+1)/(freq[w]+1))+1 for w in sorted(tokens))

    sizes = {name: weight(doc) for name, doc in docs.items()}

    def rank(text):
        query = words(text)
        size = weight(query)
        hits = []
        for name, doc in docs.items():
            shared = query & doc
            if shared:
                score = 2*weight(shared)/(size+sizes[name])
                hits.append((round(score, 4), name, sorted(shared)))
        return sorted(hits, key=lambda hit: (-hit[0], hit[1]))
    return rank


def spans(remaining, joins):
    unused = set(remaining)
    for group in joins:
        if not group or group != list(range(group[0], group[-1]+1)):
            raise ValueError("Nonconsecutive speech span")
        if unused.isdisjoint(group):
            continue
        if not unused.issuperset(group):
            raise ValueError("Split speech span")
        unused.difference_update(group)
        yield tuple(group)
    for i in sorted(unused):
        yield (i,)


def review(game, mixer):
    catalog = descriptions(mixer)
    table = speech_table(game)
    notes = {name: catalog[name] for name in table if name in catalog}
    rank = ranker(notes)
    drafts = {int(k): v for k, v in json.loads(
        (TRANSLATIONS / "tutorial.zh-CN.json").read_text("utf8")).items()}
    source = {int(k): v.decode("cp1252").strip() for k, v in
              tutorial.messages(tutorial.resources(game)[1]).items()}
    paths = defaultdict(list)
    known = defaultdict(set)
    remaining = {i for i in drafts if source[i]}
    for row in campaign_trace(game):
        remaining.discard(row.get("tutorial"))
        if "audio" in row:
            paths[row["audio"]].append([row["map"], row["trigger"], row["action"], row["speech"]])
        ids = row.get("candidate_ids") or row.get("scene_ids")
        if ids:
            known[tuple(ids)].add(row["audio"])
            remaining.difference_update(ids)
    if paths.keys() - notes.keys():
        raise ValueError("Missing descriptions for referenced speech")
    joins = json.loads((CONFIG / "speech-continuations.json").read_text("utf8"))
    for ids in sorted([*known, *spans(remaining, joins)]):
        text = " ".join(source[i] for i in ids)
        hits = rank(text)
        # Only compare against prior guesses after ranking. Do not give them a score bonus.
        expected = known.get(ids, set())
        position = next((i for i, hit in enumerate(hits, 1) if hit[1] in expected), None)
        yield dict(ids=ids, text=text, draft="".join(drafts[i] for i in ids),
                   prior=sorted(expected), position=position,
                   hits=[dict(score=s, audio=n, shared=w, paths=paths.get(n, []),
                              covered=len(w) >= 2 and set(w) == words(notes[n]))
                         for s, n, w in hits[:3]])


def strong(hit):
    return hit["score"] >= .7 or (hit["score"] >= .4 and hit["covered"])


def classify(entries):
    owners = defaultdict(set)
    for row in entries:
        for name in row["prior"]:
            owners[name].add(row["ids"])
        if row["hits"] and strong(row["hits"][0]):
            owners[row["hits"][0]["audio"]].add(row["ids"])
    for row in entries:
        best = row["hits"][0] if row["hits"] else None
        keys = set(row["prior"])
        if best and strong(best):
            keys.add(best["audio"])
        others = set().union(*(owners[k] for k in keys)) - {row["ids"]}
        if others or (row["prior"] and row["position"] != 1):
            bucket = "冲突待复听"
        elif row["prior"]:
            bucket = "已有候选"
        elif not best or not strong(best):
            bucket = "线索较弱"
        elif not best["paths"]:
            bucket = "未找到地图引用"
        else:
            bucket = "优先核对"
        yield dict(row, bucket=bucket, overlaps=sorted(others))


def report(rows):
    def span(ids):
        return str(ids[0]) if len(ids) == 1 else f"{ids[0]}–{ids[-1]}"

    html = ["""<!doctype html><meta charset="utf-8"><title>战场语音排查</title>
    <style>body{font:16px/1.6 system-ui;max-width:960px;margin:32px auto;padding:0 16px;
    background:#111b22;color:#edf2ef}article{background:#1b2b34;margin:14px 0;padding:12px 20px}
    b,a{color:#83e1bf}small{color:#bed0d9}strong{color:#ffcb74}
    nav{position:sticky;top:0;background:#111b22;padding:10px 0}input,select{font:inherit;padding:5px}
    article{scroll-margin-top:80px}</style><h1>战场语音排查</h1>
    <p>英文来自任务提示表。分数衡量提示与本地语音说明的词汇重合度，不代表复听结果。
    下方列出前三项，展开可看地图、触发器、动作和语音编号。地图引用也可能未实际触发。</p>
    <nav><input id="query" placeholder="搜索译文、地图或文件名">
    <select id="filterBy"><option value="">全部</option>"""]
    for label in ("优先核对", "冲突待复听", "未找到地图引用", "线索较弱", "已有候选"):
        count = sum(len(r["ids"]) for r in rows if r["bucket"] == label)
        html.append(f'<option value="{label}">{label} · {count} 条</option>')
    html.append('</select> <label><input type="checkbox" id="fresh">仅看此前未配对</label></nav>')
    for row in rows:
        label = row["bucket"]
        html.append(f'<article data-label="{label}" data-old="{int(bool(row["prior"]))}">'
                    f'<b>#{span(row["ids"])}　{label}</b><p>{escape(row["text"])}<br>'
                    f'{escape(row["draft"])}</p>')
        if row["prior"]:
            html.append('<small>原候选 ' + escape(", ".join(row["prior"])) + '</small><br>')
        if row["overlaps"]:
            html.append('<strong>同一语音另见 ' + "、".join(map(span, row["overlaps"])) + '</strong>')
        for hit in row["hits"]:
            maps = sorted({p[0] for p in hit["paths"]})
            html.append(f'<details><summary>{escape(hit["audio"])} · {hit["score"]:.2f} · '
                        f'{escape(", ".join(maps)) or "未找到地图引用"}</summary>')
            for name, trigger, action, index in hit["paths"]:
                html.append(f'<div>{escape(name)} · {escape(trigger)} · 动作 {action} · 语音 {index}</div>')
            html.append('</details>')
        html.append('</article>')
    html.append("""<script>
    const q=document.querySelector('#query'), f=document.querySelector('#filterBy'),
          fresh=document.querySelector('#fresh');
    document.oninput=()=>document.querySelectorAll('article').forEach(a=>{
      a.hidden=(fresh.checked && a.dataset.old==='1') || (f.value && a.dataset.label!==f.value)
        || !a.textContent.toLowerCase().includes(q.value.trim().toLowerCase());
    });</script>""")
    return "\n".join(html)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("mixer", type=Path)
    parser.add_argument("--html", action="store_true")
    args = parser.parse_args()
    entries = list(classify(list(review(args.game, args.mixer))))
    if args.html:
        target = ROOT / "local/speech-review.html"
        target.parent.mkdir(exist_ok=True)
        target.write_text(report(entries), "utf8")
        print(target)
    else:
        for entry in entries:
            print(json.dumps(entry))
