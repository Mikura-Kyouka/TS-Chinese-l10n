import ctypes as c
import struct
from pathlib import Path

from tools.paths import ROOT, TRANSLATIONS

K = c.WinDLL("kernel32", use_last_error=True)
P = c.c_void_p
for name in ("LoadLibraryExW", "FindResourceW", "LoadResource", "LockResource", "BeginUpdateResourceW"):
    getattr(K, name).restype = P

def check(value):
    if not value:
        raise c.WinError(c.get_last_error())
    return value

def resources(file):
    h = P(check(K.LoadLibraryExW(str(file.resolve()), None, 0x22)))
    try:
        for kind in (5, 6):
            ids = []
            cb = c.WINFUNCTYPE(c.c_int, P, P, P, P)(lambda m,t,n,p: ids.append(n) or 1)
            check(K.EnumResourceNamesW(h, kind, cb, 0))
            for rid in ids:
                r = P(check(K.FindResourceW(h, rid, kind)))
                ptr = check(K.LockResource(P(check(K.LoadResource(h, r)))))
                yield (kind, rid), c.string_at(ptr, K.SizeofResource(h, r))
    finally:
        K.FreeLibrary(h)

def transform(key, data, edit):
    kind, rid = key
    out = bytearray()
    pos = 0
    def take(n):
        nonlocal pos
        chunk = data[pos:pos+n]
        if len(chunk) != n:
            raise ValueError(key)
        out.extend(chunk)
        pos += n
        return chunk
    def word():
        return struct.unpack_from("<H", data, pos)[0]
    def field(label=None):
        nonlocal pos
        if word() == 65535:
            take(4)
            return
        start = pos
        while word():
            pos += 2
        s = data[start:pos].decode("utf-16le")
        if label and s:
            s = edit(f"dialog.{rid}.{label}", s)
        out.extend(s.encode("utf-16le"))
        take(2)
    if kind == 6:
        for i in range(16):
            size = word()*2
            pos += 2
            raw = data[pos:pos+size]
            pos += size
            if raw:
                raw = edit(f"string.{16*(rid-1)+i}", raw.decode("utf-16le")).encode("utf-16le")
            out.extend(struct.pack("<H", len(raw)//2) + raw)
    else:
        extended = data[:4] == b"\x01\x00\xff\xff"
        header = take(26 if extended else 18)
        style, = struct.unpack_from("<I", header, 12 if extended else 0)
        count, = struct.unpack_from("<H", header, 16 if extended else 8)
        field()
        field()
        field("title")
        if style & 64:
            take(6 if extended else 2)
            field()
        for i in range(count):
            pos += -pos % 4
            out.extend(bytes(-len(out) % 4))
            item = take(24 if extended else 18)
            cid = int.from_bytes(item[20:] if extended else item[16:], "little")
            field()
            field(f"{i}.{cid}")
            n = word()
            take(2+n if extended else max(2,n))
    if pos > len(data) or any(data[pos:]):
        raise ValueError((key,pos,len(data)))
    return bytes(out) + data[pos:]

def catalog(blocks):
    result = {}
    for key, data in blocks.items():
        transform(key, data, lambda k,s: result.setdefault(k,s))
    return result

def build(source, blocks, translations, target):
    original = catalog(blocks)
    import shutil
    import tempfile
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        copy = Path(temp) / "Language.dll"
        shutil.copyfile(source, copy)
        handle = P(check(K.BeginUpdateResourceW(str(copy), False)))
        try:
            for (kind, rid), data in blocks.items():
                updated = transform((kind,rid), data, lambda k,s: translations.get(k,s))
                if updated != data:
                    check(K.UpdateResourceW(handle, kind, rid, 1033, updated, len(updated)))
        except BaseException:
            K.EndUpdateResourceW(handle, True)
            raise
        check(K.EndUpdateResourceW(handle, False))
        rebuilt = dict(resources(copy))
        if catalog(rebuilt) != catalog(blocks) | translations:
            raise ValueError("Resource verification failed")
        for key, data in blocks.items():
            if transform(key, rebuilt[key], lambda k,s: original[k]) != data:
                raise ValueError(f"Round trip failed: {key}")
        copy.replace(target)

if __name__ == "__main__":
    import argparse
    import hashlib
    import json
    import re
    parser = argparse.ArgumentParser()
    parser.add_argument("game", type=Path)
    args = parser.parse_args()
    source = args.game / "Language.dll"
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != "ab40933f572103663900afb4a1d93ca31d8dcf05752a612ca2e6e4c0ebe660e6":
        parser.error(f"Unsupported Language.dll SHA-256: {digest}")
    out = ROOT / "local"
    if out.resolve() == args.game.resolve():
        parser.error("Use a separate game directory")
    out.mkdir(exist_ok=True)
    blocks = dict(resources(source))
    original = catalog(blocks)
    (out / "en.json").write_text(json.dumps(original, ensure_ascii=False, indent=2), encoding="utf-8")
    translations = json.loads((TRANSLATIONS / "zh-CN.json").read_text(encoding="utf-8-sig"))
    for key, value in translations.items():
        if not value.strip() or "\0" in value:
            raise ValueError(key)
        value.encode("gbk")
        if re.findall(r"%[-+0-9.]*[a-zA-Z%]", value) != re.findall(r"%[-+0-9.]*[a-zA-Z%]", original[key]):
            raise ValueError(key)
    target = out / "Language.dll"
    build(source, blocks, translations, target)
    print(f"Verified {len(translations)}/{len(original)} entries, ACP {K.GetACP()}: {target}")
