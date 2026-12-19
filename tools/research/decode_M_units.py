"""Unit checks for lock values: does value x scale give whole numbers? (read only)

Usage: vendor/rocksdb/.venv/bin/python tools/research/decode_M_units.py <dump.pkl> [<dump.pkl> ...]
Prints, per family and source, how many distinct values are whole numbers after x127, x255, x480, x128 (within 1e-4).
Input: pickles from decode_M_dump.py (not the kits ones).
"""
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode_M_parse import f32, load  # noqa: E402
import re  # noqa: E402

FAMRE = re.compile(r"^data/plock_([a-z_]+)/some/data/value/data/data$")
SCALES = [127, 255, 480, 128, 100]


def main(paths):
    seen = defaultdict(set)
    for p in paths:
        seqs = load(p)
        for s, r in seqs.items():
            for src in ("event_mod", "group_mod", "pitch_mod"):
                for rid, rec in r[src].items():
                    for k, v in rec.items():
                        m = FAMRE.match(k)
                        if m and len(v) == 4:
                            seen[(src, m[1])].add(round(f32(v), 7))
    for key in sorted(seen):
        vals = seen[key]
        row = []
        for sc in SCALES:
            whole = sum(1 for x in vals if abs(x * sc - round(x * sc)) < 1e-4 * max(1, sc / 100))
            row.append(f"x{sc} whole {whole}/{len(vals)}")
        print(f"{key[0]:12s} {key[1]:18s} distinct {len(vals):3d} | " + " | ".join(row))


if __name__ == "__main__":
    main(sys.argv[1:])
