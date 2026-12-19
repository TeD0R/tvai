"""Vote preset parameter names onto kit node indices for one SRC family. Agent K.
Pairing: a node (suffix 04 on T1-8, index 0 = machine) is paired with the preset of the same machine that shares
at least 70 % of its distinctive values (not 0, 1, 0.5, -1). A preset value votes for index i when the node holds that value at i
and nowhere else (unique match only). Position rule test: vote index minus the 0-based position of the name in the preset file order
(keys with the family prefix only). Usage:
  vendor/rocksdb/.venv/bin/python -I tools/research/decode_K_vote.py <data.pkl> <machine> <prefix1,prefix2> [<suffix>]
Output: per key the top index, votes, and the position offset histogram."""
import pickle, struct, sys
from collections import Counter, defaultdict
d = pickle.load(open(sys.argv[1], "rb"))
machine = float(sys.argv[2]); prefixes = tuple(sys.argv[3].split(","))
suffix = int(sys.argv[4]) if len(sys.argv) > 4 else 4

def f32(s):
    try:
        return struct.unpack("<f", struct.pack("<f", float(s)))[0]
    except ValueError:
        return None

def distinct(v):
    return v is not None and v not in (0.0, 1.0, 0.5, -1.0)

pre = []
for fn, p in d["presets"].items():
    if p["machine"] != int(machine):
        continue
    kv = [(k, s) for k, s in p["kv"] if k.startswith(prefixes)]
    if kv:
        pre.append((fn, kv))
print(len(pre), "presets with machine", int(machine), "and prefixes", prefixes)
votes = defaultdict(Counter); offs = defaultdict(Counter); pairs = 0; nodes_seen = 0
for cp, nodes in d["nodes"].items():
    for (kit, node), par in nodes.items():
        if node % 100 != suffix or not (100 <= node <= 899) or par.get(0) != machine:
            continue
        nodes_seen += 1
        pv = {v for v in par.values() if distinct(v)}
        if len(pv) < 4:
            continue
        best = None
        for fn, kv in pre:
            vv = {f32(s) for _, s in kv if distinct(f32(s))}
            if not vv:
                continue
            sc = len(pv & vv) / len(vv)
            if best is None or sc > best[0]:
                best = (sc, fn, kv, vv)
        if best is None or best[0] < 0.7:
            continue
        pairs += 1
        sc, fn, kv, vv = best
        pos = {k: i for i, (k, _) in enumerate(kv)}
        cnt = Counter(par.values())
        for k, s in kv:
            v = f32(s)
            if not distinct(v) or cnt[v] != 1:
                continue
            idx = [i for i, x in par.items() if x == v][0]
            votes[k][idx] += 1
            offs[k][idx - pos[k]] += 1
print("nodes at machine", int(machine), "suffix", suffix, ":", nodes_seen, "; paired:", pairs)
for k, _ in pre[0][1]:
    if votes[k]:
        (i, c), = votes[k].most_common(1)
        o = offs[k].most_common(1)[0]
        print(f"{k:40s} idx {i:4d} votes {c}/{sum(votes[k].values())}  pos-offset {o[0]} ({o[1]})")
    else:
        print(f"{k:40s} --")
