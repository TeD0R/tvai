"""Decode L, step 3: per slot (bus FX1 = X04 T9-12, bus FX2 = X05 T9-12, send = X04 T13-15, send X05/X06, mix = 1604..)
group every stored kit node by machine id (index 0) and list the parameter indices that appear with it.
Usage: python3 tools/research/decode_L_slots.py /tmp/claude-1000/decode-L/nodes.json [slot ...]
Duplicates (d-FITTING_SILICA, f-Factory-pipe) are skipped. Counts are records (one project, one kit, one node)."""
import sys, json
from collections import Counter, defaultdict
d = json.load(open(sys.argv[1]))["projects"]
SKIP = {"d-FITTING_SILICA", "f-Factory-pipe"}
SLOTS = {
    "BUSFX1": (range(9, 13), 4), "BUSFX2": (range(9, 13), 5),
    "SEND04": (range(13, 16), 4), "SEND05": (range(13, 16), 5), "SEND06": (range(13, 16), 6),
    "MIX04": (range(16, 17), 4),
}
want = sys.argv[2:] or list(SLOTS)
def ranges(idx):
    idx = sorted(idx)
    if not idx: return "none"
    out = []; s = p = idx[0]
    for i in idx[1:]:
        if i == p + 1: p = i; continue
        out.append(f"{s}" if s == p else f"{s}-{p}"); s = p = i
    out.append(f"{s}" if s == p else f"{s}-{p}")
    return ",".join(out)
for name in want:
    tracks, suffix = SLOTS[name]
    by_id = defaultdict(list)
    for p in sorted(d):
        if p in SKIP: continue
        for kit, nodes in d[p]["kits"].items():
            for node, par in nodes.items():
                t, s = divmod(int(node), 100)
                if t in tracks and s == suffix and "0" in par:
                    by_id[round(par["0"], 4)].append((p, int(kit), t, par))
    print(f"== {name}: {sum(len(v) for v in by_id.values())} records")
    for mid in sorted(by_id, key=lambda x: (x != int(x), x)):
        recs = by_id[mid]
        projs = Counter(r[0] for r in recs)
        ic = Counter(i for r in recs for i in r[3] if i != "0")
        core = [int(i) for i, c in ic.items() if c >= max(2, 0.5 * len(recs))]
        print(f"  id {mid:g}: {len(recs)} records in {len(projs)} projects; indices in >=50% of records {ranges(core)}; any record {ranges(int(i) for i in ic)}")
        print("      projects: " + ", ".join(f"{p}x{c}" for p, c in projs.most_common()))
