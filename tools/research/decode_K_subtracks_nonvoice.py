"""Brute-force index search for the Subtracks non-voice gen_drum names (agent K). Paired nodes: machine 2, suffix 4, share >= 70 % of
distinctive values with a Subtracks preset. For each non-voice key and each index 0 to 160, count exact matches (defaults included).
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_K_subtracks_nonvoice.py <data.pkl>"""
import pickle, struct, sys
from collections import Counter
d = pickle.load(open(sys.argv[1], "rb"))
f32 = lambda s: struct.unpack("<f", struct.pack("<f", float(s)))[0]
def num(s):
    try: return f32(s)
    except ValueError: return None
dis = lambda v: v is not None and v not in (0.0, 1.0, 0.5, -1.0)
pre = [(fn, [(k, s) for k, s in p["kv"] if k.startswith("gen_drum_")]) for fn, p in d["presets"].items() if p["machine"] == 2]
keys = [k for k, _ in pre[0][1] if "voice" not in k]
pairs = []
for cp, nodes in d["nodes"].items():
    for (kit, node), par in nodes.items():
        if node % 100 != 4 or not (100 <= node <= 899) or par.get(0) != 2.0: continue
        pv = {v for v in par.values() if dis(v)}
        best = None
        for fn, kv in pre:
            vv = {num(s) for _, s in kv if dis(num(s))}
            if not vv: continue
            sc = len(pv & vv) / len(vv)
            if best is None or sc > best[0]: best = (sc, kv)
        if best and best[0] >= 0.7: pairs.append((par, best[1]))
print("paired Subtracks nodes:", len(pairs))
for k in keys:
    cnt = Counter(); n = 0
    for par, kv in pairs:
        val = dict(kv).get(k)
        if val is None or num(val) is None: continue
        n += 1
        for i in range(0, 161):
            if i in par and par[i] == num(val): cnt[i] += 1
    top = cnt.most_common(3)
    print(f"{k:34s} n={n:3d} top idx " + ", ".join(f"{i}:{c}" for i, c in top))
