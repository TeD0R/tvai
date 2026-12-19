"""Exact-value test of LFO index hypotheses (agent K). For each preset key lfo<k>_<name> with a non-default numeric value v,
count LFO nodes (suffix k) that hold float32(v) at each candidate index. A hypothesis is supported when the non-default
preset values appear at the index in the nodes. Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_K_lfo_hyp.py <data.pkl>"""
import pickle, struct, sys
from collections import Counter, defaultdict
d = pickle.load(open(sys.argv[1], "rb"))
def f32(s):
    try: return struct.unpack("<f", struct.pack("<f", float(s)))[0]
    except ValueError: return None
for k in (1, 2):
    nodes = [par for cp, ns in d["nodes"].items() for (kit, node), par in ns.items() if node % 100 == k and 100 <= node <= 899]
    names = ["speed", "multiplier", "destination", "depth", "waveform", "start_phase", "trig_mode", "fade", "smoothing"]
    print(f"LFO{k}: {len(nodes)} nodes")
    for name in names:
        vals = Counter()
        for fn, p in d["presets"].items():
            for kk, s in p["kv"]:
                if kk == f"lfo{k}_{name}" and f32(s) is not None and f32(s) not in (0.0, 1.0, -1.0):
                    vals[f32(s)] += 1
        if not vals: print(f"  {name}: no non-default preset value"); continue
        res = Counter()
        for i in range(9):
            for par in nodes:
                for v, c in vals.items():
                    if par.get(i) == v: res[i] += c
        tot = sum(vals.values())
        print(f"  {name:12s} preset non-default values {tot}; exact hits by index: " + ", ".join(f"{i}:{res[i]}" for i in sorted(res, key=lambda x: -res[x])[:3]))
