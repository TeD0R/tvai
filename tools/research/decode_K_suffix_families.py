"""Which preset key family appears in which node suffix (agent K). For each factory preset and each node suffix s (all tracks,
all copies), count the preset's distinctive numeric values (not 0, 1, 0.5, -1) that occur in some node with suffix s at any index,
and the share of them found. Reports, per family prefix, the suffix with the highest mean share and the number of presets.
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_K_suffix_families.py <data.pkl>"""
import pickle, struct, sys
from collections import Counter, defaultdict
d = pickle.load(open(sys.argv[1], "rb"))
def num(s):
    try: return struct.unpack("<f", struct.pack("<f", float(s)))[0]
    except ValueError: return None
dis = lambda v: v is not None and v not in (0.0, 1.0, 0.5, -1.0)
by_suf = defaultdict(list)
for cp, ns in d["nodes"].items():
    for (kit, node), par in ns.items():
        if 100 <= node <= 1699: by_suf[node % 100].append(set(par.values()))
share = defaultdict(lambda: defaultdict(list))
for fn, p in d["presets"].items():
    fam_vals = defaultdict(set)
    for kk, s in p["kv"]:
        v = num(s)
        if dis(v): fam_vals[kk.split("_")[0]].add(v)
    for fam, vals in fam_vals.items():
        if len(vals) < 3: continue
        for suf in range(17):
            hit = 0
            for nset in by_suf.get(suf, []):
                pass
            # count presets values present in any node of suffix suf
            union = set().union(*by_suf[suf]) if by_suf.get(suf) else set()
            sh = len(vals & union) / len(vals)
            share[fam][suf].append(sh)
for fam in sorted(share, key=lambda f: -len(share[f][0])):
    means = {s: sum(v) / len(v) for s, v in share[fam].items() if v}
    best = sorted(means.items(), key=lambda x: -x[1])[:3]
    print(f"{fam:14s} presets {len(share[fam][0]):3d}  best suffixes: " + ", ".join(f"{s:02d}={m:.2f}" for s, m in best))
