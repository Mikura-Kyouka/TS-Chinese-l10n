"""Index static display-text actions in the supported English campaign archives."""
import hashlib
import re

from tools.missions import SOURCES, parse

EA_MAPS = tuple(f"FS{side}{i:02}.MAP" for side in ("GDI", "NOD") for i in range(1, 10))
EA_DIGEST = "761366bb823021df063a9f98d242fab9a724e4e51e7d3860f80ea8e130ab1ebc"


def loose_maps(game):
    """Accept only the complete English EA set, in deterministic filename order."""
    maps = {}
    digest = hashlib.sha256()
    for name in EA_MAPS:
        path = game / name
        if not path.is_file():
            raise ValueError(f"Missing Firestorm map {name}")
        raw = path.read_bytes()
        digest.update(hashlib.sha256(raw).digest())
        maps[name[:-4]], = split_maps(raw, 1)
    if digest.hexdigest() != EA_DIGEST:
        raise ValueError("Unsupported Firestorm map set")
    return maps


# These specific archives have Basic/Actions pairs in mission catalog order.
ARCHIVES = (
    ("MAPS01.MIX", "bdfb431276a84ab33ea6d49dfd66504ca96654d84a4ab92bb1fdc9910fbec608", 20),
    ("MAPS02.MIX", "4805410c63dabea61e237798fa6096826b947b67fb744c439fa02afbc8cd551d", 19),
    ("maps03.mix", "a915c125f68a6a293e6badfd1badedc33f54c1792e83ce29fb832eb3d1b790f2", 18),
)


def action_ids(section):
    ids = set()
    for line in section.splitlines():
        line = line.partition(b";")[0].strip()
        if not line:
            continue
        key, sep, body = line.partition(b"=")
        fields = body.split(b",")
        if not key or not sep or len(fields) != 1 + 8 * int(fields[0]):
            raise ValueError("Invalid map action count")
        for start in range(1, len(fields), 8):
            if int(fields[start]) == 11:
                ids.add(int(fields[start + 2]))
    return sorted(ids)


def split_maps(data, count):
    # Object overrides often precede Basic. Digest terminates each map.
    chunks = data.split(b"[Digest]\r\n")
    if len(chunks) != count + 1:
        raise ValueError("Unexpected map boundaries")
    for chunk in chunks[:-1]:
        first = re.search(rb"\[\w+\]\r\n", chunk)
        if not first or re.findall(rb"\[(Basic|Actions)\]", chunk) != [b"Basic", b"Actions"]:
            raise ValueError("Unexpected map sections")
        yield chunk[first.start():]


def campaign_maps(game):
    names = []
    for filename, digest, first, last, count in SOURCES:
        data = (game / filename).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unsupported {filename}")
        pos = data.index(first)
        records = parse(data[pos:data.index(last, pos)].decode("cp1252"))
        if len(records) != count:
            raise ValueError("Unexpected mission count")
        names.extend(key.removesuffix(".MAP") for key in records)
    groups = []
    for filename, digest, count in ARCHIVES:
        if filename == "maps03.mix" and not (game / filename).exists():
            maps = loose_maps(game)
            groups.extend(maps[key] for key in names[-count:])
            continue
        data = (game / filename).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unsupported {filename}")
        groups.extend(split_maps(data, count))
    if len(set(names)) != len(names):
        raise ValueError("Duplicate map name")
    return dict(zip(names, groups, strict=True))


def index_maps(game):
    return {name: action_ids(data.split(b"[Actions]\r\n", 1)[1].partition(b"[")[0])
            for name, data in campaign_maps(game).items()}
