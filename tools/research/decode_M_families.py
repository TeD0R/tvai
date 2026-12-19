"""Per lock family: count of none and some records, value and unlock encodings, value ranges (read only).

Usage: vendor/rocksdb/.venv/bin/python tools/research/decode_M_families.py <dump.pkl> [<dump.pkl> ...]
Input: pickles from decode_M_dump.py. Works on event_modifiers, group_modifiers and pitch_modifiers records.
Float32 values are decoded as little-endian floats when the value is 4 bytes; 1-byte values are shown as ints.
"""
import pickle
import re
import struct
import sys
from collections import Counter, defaultdict

REC = re.compile(rb"^/project/data/sequences/(\d+)/data/(event_modifiers|group_modifiers|pitch_modifiers)/(\d+)/data/(.*)$")
FAM = re.compile(rb"^plock_([a-z_]+)/(none|some)(/.*)?$")
ASCII = re.compile(rb"^[\x20-\x7e]+$")


def txt(b):
    return b.decode() if b and ASCII.match(b) else b.hex()


def main(paths):
    fam_counts = Counter()
    shapes = Counter()
    values = defaultdict(list)
    unlock = Counter()
    valenc = Counter()
    for p in paths:
        d = pickle.load(open(p, "rb"))
        for k, v in d.items():
            m = REC.match(k)
            if not m:
                continue
            kind = m[2].decode()
            fm = FAM.match(m[4])
            if not fm:
                continue
            fam, state, sub = fm[1].decode(), fm[2].decode(), (fm[3] or b"").decode()
            if state == "none":
                fam_counts[(kind, fam, "none")] += 1
                continue
            fam_counts[(kind, fam, "some")] += 1
            shapes[(kind, fam, re.sub(r"/[0-9]+", "/N", sub))] += 1
            if sub == "/data/value/data/data":
                values[(kind, fam)].append(v)
            if sub == "/data/unlock_condition/data/data":
                unlock[(kind, fam, "data-only", len(v), v.hex())] += 1
            if sub == "/data/unlock_condition/data/tag":
                unlock[(kind, fam, "variant", txt(v))] += 1
            if sub == "/data/value/data/tag":
                valenc[(kind, fam, txt(v))] += 1
    print("== record states (kind, family, none|some)")
    for key in sorted(fam_counts):
        print(f"{fam_counts[key]:7d} {key[0]:16s} {key[1]:20s} {key[2]}")
    print("== some-branch shapes (kind, family, shape)")
    for key in sorted(shapes):
        print(f"{shapes[key]:7d} {key[0]:16s} {key[1]:20s} {key[2]}")
    print("== value inner tags")
    for key in sorted(valenc):
        print(f"{valenc[key]:7d} {key}")
    print("== unlock conditions")
    for key in sorted(unlock, key=str):
        print(f"{unlock[key]:7d} {key}")
    print("== value ranges (decoded from the value bytes)")
    for key in sorted(values):
        vs = values[key]
        if all(len(x) == 4 for x in vs):
            f = [struct.unpack("<f", x)[0] for x in vs]
            print(f"{len(f):6d} {key[0]:16s} {key[1]:20s} min {min(f):.6g} max {max(f):.6g} distinct {len(set(f))}")
        else:
            c = Counter(len(x) for x in vs)
            print(f"{len(vs):6d} {key[0]:16s} {key[1]:20s} lengths {dict(c)}")


if __name__ == "__main__":
    main(sys.argv[1:])
