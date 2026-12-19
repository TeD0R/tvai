"""Agent O shared reader (project-level decode, 2026-11-02). Read only: open COPIES, never the card or an original.
Import with: sys.path.insert(0, "/mnt/Storage/tonverk-ai/tools/research"); from decode_O_common import *"""
import struct
from rocksdict import Rdict, Options, AccessType

ROOT = "/project/data/"


def load(path, prefix=""):
    """{key relative to /project/data/ (str): bytes} for keys under prefix (for example 'sample_mappings/')."""
    db = Rdict(path, options=Options(raw_mode=True), access_type=AccessType.read_only())
    p = (ROOT + prefix).encode()
    out = {}
    try:
        for k in db.keys(from_key=p):
            if not k.startswith(p):
                break
            out[k.decode("utf-8", "replace")[len(ROOT):]] = db[k]
    finally:
        db.close()
    return out


def text(b):
    return b.decode("utf-8", "replace") if b is not None else None


def u8(b):
    return b[0] if b and len(b) == 1 else None


def u32(b):
    return struct.unpack("<I", b)[0] if b and len(b) == 4 else None


def f32(b):
    return struct.unpack("<f", b)[0] if b and len(b) == 4 else None


def children(d, prefix):
    """Child names directly under prefix (prefix ends with '/')."""
    out = set()
    for k in d:
        if k.startswith(prefix):
            rest = k[len(prefix):]
            if rest:
                out.add(rest.split("/", 1)[0])
    return out


def opt(d, base):
    """Option state of key base: ('some', value_or_None) / ('none', None) / ('absent', None)."""
    if base + "/some" in d:
        return "some", d[base + "/some"]
    if base + "/some/tag" in d:
        return "some", None  # nested option (for example loop_mode/some/data/tag)
    if base + "/none" in d:
        return "none", None
    return "absent", None
