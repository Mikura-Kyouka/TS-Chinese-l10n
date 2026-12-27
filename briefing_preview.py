"""Build standalone 640x400 briefing layout proofs with the bundled face."""
import json
import re
import struct
import zlib

from menu import ROOT, mask
from missions import validate_briefing

WIDTH, HEIGHT = 640, 400
LEFT, TOP, BOTTOM = 48, 64, 340
BODY = WIDTH - 2*LEFT
ENDINGS = ("传输结束。", "数据链路已关闭。")
TOKEN = re.compile(
    r'(?:“[^”]{1,10}”|“*(?:特拉托斯|乌玛贡|奥克萨娜|杰克·麦克尼尔|麦克尼尔|布德罗|哈桑|凯恩|维加|所罗门|'
    r'科迪亚克号|费城号|蒙托克号|塔西佗|泰伯利亚|猛犸二型|女妖战机|生化突击队员|'
    r'变色龙间谍|幽灵追踪者|奥卡运输机|基地车|火风暴|[0-9]+ [座名处个]|[A-Za-z0-9]+|.))'
    r'[，、：！。”…·]*'
)


def wrap(text, columns):
    """Count ASCII conservatively, keeping words and attached punctuation intact."""
    line = ""
    for token in TOKEN.findall(text):
        if len(line + token) > columns:
            if line.strip():
                yield line.rstrip()
            line = ""
        line = (line + token).lstrip()
        if len(line) > columns:
            raise ValueError(f"Token too wide: {token}")
    if line:
        yield line.rstrip()


def layout(paragraphs):
    for size in (18, 17, 16, 15):
        lines = []
        y = TOP
        for paragraph in paragraphs:
            role = ("objective" if paragraph.startswith("目标") else
                    "ending" if paragraph in ENDINGS else "body")
            for line in wrap(paragraph, BODY//size):
                lines.append((y, role, line))
                y += size + 5
            y += 4
        if y - 4 <= BOTTOM:
            return size, lines
    raise ValueError("Briefing would overlap the resume area")


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data)))


def render(ref, title, paragraphs):
    size, lines = layout(paragraphs)
    accent = (255, 125, 104) if "NOD" in ref else (110, 217, 255)
    colors = {"body": (217, 227, 226), "ending": (145, 170, 175),
              "objective": (255, 219, 139)}
    rows = [bytearray(bytes((12, 21, 26))*WIDTH) for _ in range(HEIGHT)]

    def label(text, y, pixels, color, limit, centered=False):
        ink = mask(text, pixels, BODY+48, pixels*2)
        width = len(ink[0])
        if width > BODY or len(ink) > limit:
            raise ValueError(f"{ref}: ink overflow in {text}")
        x0 = (WIDTH-width)//2 if centered else LEFT
        y0 = y + (limit-len(ink))//2
        for dy, row in enumerate(ink):
            target = rows[y0+dy]
            for x, alpha in enumerate(row, x0):
                if alpha:
                    for i, component in enumerate(color, 3*x):
                        target[i] += (component-target[i])*alpha//255

    label(title, 16, 22, accent, 30)
    for y, role, text in lines:
        label(text, y, size, colors[role], size+5)
    for y in (53, 349):
        rows[y][3*LEFT:3*(WIDTH-LEFT)] = bytes((57, 77, 83))*BODY
    label("继续任务", 358, 17, accent, 26, True)
    data = b"".join(b"\0"+row for row in rows)
    header = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(data)) + chunk(b"IEND", b""))


def build():
    records = json.loads((ROOT/"local/missions.json").read_text(encoding="utf8"))
    translations = json.loads((ROOT/"briefings.zh-CN.json").read_text(encoding="utf8"))
    out = ROOT/"local/briefings"
    out.mkdir(exist_ok=True)
    seen = set()
    for record in records.values():
        ref = record["briefing"]
        if ref in seen:
            continue
        paragraphs = translations[ref]
        validate_briefing(record["lines"], paragraphs)
        image = render(ref, record["zh_title"], paragraphs)
        (out/f"{ref}.png").write_bytes(image)
        seen.add(ref)
    if seen != translations.keys():
        raise ValueError("Rebuild the mission index")
    print(f"Rendered {len(seen)} briefing proofs in {out}")


if __name__ == "__main__":
    build()
