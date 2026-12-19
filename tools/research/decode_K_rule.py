"""Test a position rule: index = base + 0-based position of the name in the paired preset's own key order (family prefix only).
Agent K. For every node paired with a preset of the same machine (>= 70 % distinctive values shared), each preset value is
compared with the node value at the predicted index: equal, differ (node holds another value there) or absent (no stored value).
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_K_rule.py <data.pkl> <machine> <prefixes> <base> [suffix] [min share 0.7]"""
import pickle, struct, sys
from collections import Counter, defaultdict
d = pickle.load(open(sys.argv[1], "rb"))
machine = float(sys.argv[2]); prefixes = tuple(sys.argv[3].split(",")); base = int(sys.argv[4])
suffix = int(sys.argv[5]) if len(sys.argv) > 5 else 4
THRESH = float(sys.argv[6]) if len(sys.argv) > 6 else 0.7
def f32(s):
    try:
        return struct.unpack("<f", struct.pack("<f", float(s)))[0]
    except ValueError:
        return None
distinct = lambda v: v is not None and v not in (0.0, 1.0, 0.5, -1.0)
pre = []
for fn, p in d["presets"].items():
    if p["machine"] == int(machine):
        kv = [(k, s) for k, s in p["kv"] if k.startswith(prefixes)]
        if kv:
            pre.append((fn, kv))
res = defaultdict(Counter); pairs = Counter(); per_name = defaultdict(list)
for cp, nodes in d["nodes"].items():
    for (kit, node), par in nodes.items():
        if node % 100 != suffix or not (100 <= node <= 899) or par.get(0) != machine:
            continue
        pv = {v for v in par.values() if distinct(v)}
        if len(pv) < 4:
            continue
        best = None
        for fn, kv in pre:
            vv = {f32(s) for _, s in kv if distinct(f32(s))}
            if vv:
                sc = len(pv & vv) / len(vv)
                if best is None or sc > best[0]:
                    best = (sc, fn, kv)
        if best is None or best[0] < THRESH:
            continue
        pairs[best[1]] += 1
        for pos, (k, s) in enumerate(best[2]):
            if s == "":
                continue
            v = f32(s); i = base + pos
            if v is None:
                continue
            if i not in par:
                res[k]["absent"] += 1
            elif par[i] == v:
                res[k]["equal"] += 1
            else:
                res[k]["differ"] += 1
print("paired nodes:", sum(pairs.values()), "distinct presets paired:", len(pairs))
tot = Counter()
for k, _ in pre[0][1]:
    c = res[k]; tot.update(c)
    if c:
        print(f"{k:40s} base+pos equal {c['equal']:3d} differ {c['differ']:3d} absent {c['absent']:3d}")
    else:
        print(f"{k:40s} no pairs")
print("TOTAL", dict(tot))
