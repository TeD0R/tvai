"""Track LFO nodes (X01 = LFO 1, X02 = LFO 2 on any track) against factory presets: index per preset key, and the value each
string option (destination, waveform, trig mode) is stored as. Agent K.
Pairing: a node is paired with the factory preset whose numeric lfo<k>_* values share the most exact values with the node
(at least 3 shared distinctive values and 70 % of the preset's distinctive values). Votes: a preset value votes for index i when the node
holds that value at exactly one index. String options: the stored value at the index voted for the key.
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_K_lfo.py <data.pkl> <k: 1 or 2>"""
import pickle, struct, sys
from collections import Counter, defaultdict
d = pickle.load(open(sys.argv[1], "rb")); k = int(sys.argv[2]); suffix = k
def num(s):
    try:
        return struct.unpack("<f", struct.pack("<f", float(s)))[0]
    except ValueError:
        return None
dis = lambda v: v is not None and v not in (0.0, 1.0, 0.5, -1.0)
pre = []
for fn, p in d["presets"].items():
    kv = [(kk, s) for kk, s in p["kv"] if kk.startswith(f"lfo{k}_")]
    if kv: pre.append((fn, kv))
print(len(pre), f"factory presets with lfo{k}_* keys")
def pair(par):
    pv = {v for v in par.values() if dis(v)}
    best = None
    for fn, kv in pre:
        vv = {num(s) for _, s in kv if dis(num(s))}
        if len(vv) < 3: continue
        ov = len(pv & vv)
        if ov >= 3 and ov / len(vv) >= 0.7 and (best is None or ov > best[0]):
            best = (ov, fn, kv)
    return best
votes = defaultdict(Counter); strs = defaultdict(Counter); nodes_n = 0; paired = 0
allnodes = []
for cp, nodes in d["nodes"].items():
    for (kit, node), par in nodes.items():
        if node % 100 != suffix or not (100 <= node <= 899): continue
        nodes_n += 1
        b = pair(par)
        if b: allnodes.append((par, b[2])); paired += 1
for par, kv in allnodes:
    cnt = Counter(par.values())
    for kk, s in kv:
        v = num(s)
        if v is None or not dis(v) or cnt[v] != 1: continue
        votes[kk][[i for i, x in par.items() if x == v][0]] += 1
print("LFO nodes", nodes_n, "paired", paired)
best_idx = {}
for kk, _ in pre[0][1]:
    if votes[kk]:
        (i, c), = votes[kk].most_common(1); best_idx[kk] = i
        print(f"{kk:28s} idx {i:3d} votes {c}/{sum(votes[kk].values())}")
    else:
        print(f"{kk:28s} --")
for par, kv in allnodes:
    for kk, s in kv:
        if num(s) is None and kk in best_idx:
            strs[(kk, s)][par.get(best_idx[kk])] += 1
print("string options -> stored value at the voted index (value: count)")
for (kk, s), c in sorted(strs.items()):
    print(f"  {kk:24s} {s:18s} {dict(c.most_common(8))}")
