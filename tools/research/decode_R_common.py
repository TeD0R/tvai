"""Agent R shared reader (project-level decode, 2026-11-02). Read only.
Opens COPIES only (never the card, never a folder in place). Copies live in /tmp/claude-1000/decode-R/copies/.
Import with: sys.path.insert(0, "/mnt/Storage/tonverk-ai/tools/research"); from decode_R_common import *
Run with: vendor/rocksdb/.venv/bin/python -I <script>"""
import os, re, struct, collections
from rocksdict import Rdict, Options, AccessType

COPIES = "/tmp/claude-1000/decode-R/copies"
ROOT = "/project/data/"


def copies():
    return sorted(os.listdir(COPIES))


def load_all(name):
    """{key relative to /project/data/ (str): bytes} for the whole project copy."""
    path = os.path.join(COPIES, name)
    db = Rdict(path, options=Options(raw_mode=True), access_type=AccessType.read_only())
    out = {}
    try:
        for k in db.keys():
            if k.startswith(ROOT.encode()):
                out[k.decode("utf-8", "replace")[len(ROOT):]] = db[k]
    finally:
        db.close()
    return out


def shape(rel):
    """Key with numeric segments replaced by N and 10-digit ids by ID."""
    parts = rel.split("/")
    out = []
    for p in parts:
        if re.fullmatch(r"\d{10}", p):
            out.append("ID")
        elif re.fullmatch(r"\d+", p):
            out.append("N")
        else:
            out.append(p)
    return "/".join(out)


def f32(b):
    return struct.unpack("<f", b)[0] if b is not None and len(b) == 4 else None


def u32(b):
    return struct.unpack("<I", b)[0] if b is not None and len(b) == 4 else None


def u64(b):
    return struct.unpack("<Q", b)[0] if b is not None and len(b) == 8 else None


def txt(b):
    return b.decode("utf-8", "replace") if b is not None else None


KIT_PAT = re.compile(r"kits/(\d+)/data/presets/(\d+)/data/parameters/(\d+)/data/data$")


def parse_kits(d):
    """{(kit, node): {idx: float32}} from load_all output (5-digit kit, node and index)."""
    nodes = {}
    for k, v in d.items():
        m = KIT_PAT.match(k)
        if m and len(v) == 4:
            kit, node, idx = map(int, m.groups())
            nodes.setdefault((kit, node), {})[idx] = f32(v)
    return nodes


def sp_refs(d):
    """Single Player (machine 0 at X04 index 0) nodes: list of (kit, track, node, index-7 float)."""
    rows = []
    for (kit, node), par in parse_kits(d).items():
        if node % 100 == 4 and node >= 100 and par.get(0) == 0.0:
            rows.append((kit, node // 100, node, par.get(7)))
    return rows
