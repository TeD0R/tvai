"""Decode L, step 2: inventory of kit nodes on tracks 9 to 16 (bus, send, mix) and of which projects hold them.
Usage: python3 tools/research/decode_L_inventory.py /tmp/claude-1000/decode-L/nodes.json
Prints per track: node suffix counts (kit records), then the machine (index 0) values per track and suffix.
Also checks whether the copies are duplicates (same node data)."""
import sys, json
from collections import Counter, defaultdict
d = json.load(open(sys.argv[1]))["projects"]
dup = {}
names = sorted(d)
for a in names:
    for b in names:
        if a < b and d[a] == d[b]:
            dup.setdefault(a, []).append(b)
print("identical copies:", dup or "none")
suffix = defaultdict(Counter)   # track -> suffix -> records
machine = defaultdict(Counter)  # (track, suffix) -> index0 value -> records
recs = 0
SKIP = {"d-FITTING_SILICA", "f-Factory-pipe"}  # duplicates of u-FITTING_SILICA and u-Factory
for p in names:
    if p in SKIP:
        continue
    for kit, nodes in d[p]["kits"].items():
        for node, par in nodes.items():
            n = int(node)
            t, s = divmod(n, 100)
            if not (9 <= t <= 16):
                continue
            recs += 1
            suffix[t][s] += 1
            if "0" in par:
                machine[(t, s)][round(par["0"], 4)] += 1
print("records on tracks 9-16:", recs)
for t in range(9, 17):
    print(f"T{t}: suffixes " + ", ".join(f"{s:02d}x{c}" for s, c in sorted(suffix[t].items())))
print("index 0 values (machine ids) per track and suffix:")
for t in range(9, 17):
    for s in sorted(suffix[t]):
        if (t, s) in machine:
            print(f"  T{t} {s:02d}: " + ", ".join(f"{v:g}x{c}" for v, c in sorted(machine[(t, s)].items())))
