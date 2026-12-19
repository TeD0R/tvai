"""Record-level recount of lock families (decode M).

For each source (event_mod, group_mod, pitch_mod) and family, count the records
(one event/group/pitch id within a sequence) that hold at least one key
`data/plock_<family>/some/...`. The earlier census counted keys, not records.
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_M_record_states.py [dumps dir]
Read only; dumps are the scratch pickles from decode_M_dump.py.
"""
import glob
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode_M_parse import load  # noqa: E402

DUMPS = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-1000/decode-M/dumps"
FAM = re.compile(r"^data/plock_([a-z_]+)/some/")
total = Counter()   # (source, family) -> records with the family set
seen = Counter()    # (source) -> records in total
for path in sorted(glob.glob(os.path.join(DUMPS, "*.pkl"))):
    if path.endswith(".kits.pkl"):
        continue
    for s, r in load(path).items():
        for src in ("event_mod", "group_mod", "pitch_mod"):
            for rid, rec in r[src].items():
                seen[src] += 1
                fams = {m[1] for k in rec for m in [FAM.match(k)] if m}
                for f in fams:
                    total[(src, f)] += 1
for src in ("event_mod", "group_mod", "pitch_mod"):
    print(f"{src}: {seen[src]} records")
for (src, f), n in sorted(total.items()):
    print(f"  {src:10s} {f:22s} some={n:5d} none={seen[src]-n:5d}")
