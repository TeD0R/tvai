"""Census of SRC node (suffix 04) machine ids and node suffix counts per copy. Agent K.
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_K_census.py <data.pkl>"""
import pickle, sys
from collections import Counter
d = pickle.load(open(sys.argv[1], "rb"))
mach = Counter(); suf = Counter(); per_copy = {}
for cp, nodes in d["nodes"].items():
    for (kit, node), par in nodes.items():
        suf[node % 100] += 1
        if node % 100 == 4 and node < 2000:
            mach[(node // 100, par.get(0))] += 1
            per_copy.setdefault(cp, Counter())[(node // 100, par.get(0))] += 1
print("suffix counts (all rows):", sorted(suf.items()))
print("SRC node (track, machine id) counts:")
for k, v in sorted(mach.items(), key=lambda x: (x[0][0], str(x[0][1]))):
    print("  T%s machine %s: %d" % (k[0], k[1], v))
print("track 1-8 machine ids by copy:")
for cp, c in sorted(per_copy.items()):
    print(" ", cp, sorted(((t, m) for (t, m) in c if t <= 8 and m is not None)))
