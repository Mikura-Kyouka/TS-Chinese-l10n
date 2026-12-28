"""Join tracked English listening drafts with Chinese cues for offline review."""
import csv
import json
from html import escape

from tools.paths import ROOT, TRANSLATIONS
from tools.subtitles import timestamp


def aligned_rows():
    rows = []
    movies = []
    for path in sorted((TRANSLATIONS / "subtitles").glob("*.zh-CN.json")):
        name = path.name.removesuffix(".zh-CN.json")
        track = json.loads(path.read_text("utf8"))
        notes = json.loads(path.with_name(name + ".en.json").read_text("utf8"))
        movies.append(name)
        for i, (cue, line) in enumerate(zip(track["cues"], notes, strict=True), 1):
            a, b, zh = cue
            if line[:2] != [a, b] or len(line) not in (3, 4) or not line[2].strip():
                raise ValueError(f"Check alignment: {name} #{i}")
            timing = " – ".join(timestamp(f, track["fps"]) for f in (a, b))
            rows.append([name, str(i), timing, f"[{a}, {b})", line[2], zh,
                         line[3] if len(line) == 4 else ""])
    if set(movies) != {p.name.removesuffix(".en.json")
                       for p in (TRANSLATIONS / "subtitles").glob("*.en.json")}:
        raise ValueError("Unpaired English subtitle track")
    return movies, rows


def build():
    movies, rows = aligned_rows()
    out = ROOT / "local/dialogue"
    out.mkdir(parents=True, exist_ok=True)
    headers = ["影片", "#", "时间码", "帧", "English · 听写", "简体中文", "待核对"]
    with (out / "review.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        csv.writer(stream).writerows([headers, *rows])
    page = """<!doctype html><meta charset="utf-8"><title>TS · 字幕校对</title>
<style>body{margin:2%;background:#10171c;color:#edf1f3;font:16px/1.55 system-ui}
header{position:sticky;top:0;background:#10171c;padding:12px 0}
input,select{font:inherit;margin:0 12px;padding:4px}table{border-collapse:collapse;width:100%}
td,th{padding:10px;text-align:left;border-bottom:1px solid #425560;white-space:pre-line}
td:nth-child(-n+4){font:13px monospace;color:#96cccb}td:nth-child(5),td:nth-child(6){width:27%}
td:last-child{color:#ffc87d}tr:hover{background:#203239}</style>
<header>泰伯利亚之日 · 听译校对草稿
<select id="movie"><option value="">全部影片</option>"""
    page += "".join(f"<option>{escape(name)}</option>" for name in movies)
    page += """</select><input id="query" placeholder="搜索中英文">
<label><input type="checkbox" id="flag">只看待核对</label>　<output id="total"></output>
</header><table><thead><tr>"""
    page += "".join(f"<th>{h}</th>" for h in headers) + "</tr></thead><tbody>"
    for row in rows:
        page += "<tr>" + "".join(f"<td>{escape(v)}</td>" for v in row) + "</tr>"
    page += """</tbody></table><script>
function filterRows(){
 let n=0;
 for(const row of document.querySelectorAll('tbody tr')){
   row.hidden=(movie.value && row.cells[0].textContent!==movie.value) ||
     (flag.checked && !row.cells[6].textContent) ||
     !row.textContent.toLowerCase().includes(query.value.toLowerCase());
   if(!row.hidden)n++;
 }
 total.textContent=n+' 条';
}
document.addEventListener('input',filterRows);filterRows();
</script>"""
    (out / "review.html").write_text(page, encoding="utf8")
    print(f"{len(movies)} movies, {len(rows)} cues, {sum(bool(r[-1]) for r in rows)} flagged")


if __name__ == "__main__":
    build()
