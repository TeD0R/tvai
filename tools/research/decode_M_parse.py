"""Shared parser for decode M scripts: groups the sequence keys of a dump (decode_M_dump.py) by sequence and record.

Keys are relative to the record, for example `data/plock_chance/some/tag`. Read only.
"""
import pickle
import re
import struct
from collections import defaultdict

SEQ = re.compile(rb"^/project/data/sequences/(\d+)/data/(.*)$")
KIND = {"event_modifiers": "event_mod", "group_modifiers": "group_mod", "pitch_modifiers": "pitch_mod"}


def load(path):
    """Return {sequence number: {'events': {id: {key: value}}, 'event_mod': ..., 'group_mod': ..., 'pitch_mod': ..., 'ticks': ..., 'other': {key: value}}}."""
    d = pickle.load(open(path, "rb"))
    seqs = defaultdict(lambda: {"events": {}, "event_mod": {}, "group_mod": {}, "pitch_mod": {}, "ticks": {}, "other": {}})
    for k, v in d.items():
        m = SEQ.match(k)
        if not m:
            continue
        s = int(m[1])
        parts = m[2].decode(errors="replace").split("/")
        if parts[0] == "events" and len(parts) >= 2:
            seqs[s]["events"].setdefault(int(parts[1]), {})["/".join(parts[2:])] = v
        elif parts[0] in KIND and len(parts) >= 2:
            seqs[s][KIND[parts[0]]].setdefault(int(parts[1]), {})["/".join(parts[2:])] = v
        elif parts[0] == "ticks" and len(parts) >= 2:
            seqs[s]["ticks"].setdefault(int(parts[1]), {})["/".join(parts[2:])] = v
        else:
            seqs[s]["other"]["/".join(parts)] = v
    return seqs


def u8(b):
    return b[0] if b and len(b) == 1 else None


def u16(b):
    return struct.unpack("<H", b)[0] if b and len(b) == 2 else None


def f32(b):
    return struct.unpack("<f", b)[0] if b and len(b) == 4 else None
