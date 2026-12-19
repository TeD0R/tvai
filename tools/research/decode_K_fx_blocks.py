"""Index sets of insert FX nodes (X05 = FX1, X06 = FX2 on T1-8) per machine id. Agent K.
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_K_fx_blocks.py <data.pkl> [machine ids...]
Prints, per machine id: node count, copies, index range, and the sorted index list (first 60)."""
import pickle, sys
from collections import defaultdict
d = pickle.load(open(sys.argv[1], "rb"))
want = [float(x) for x in sys.argv[2:]] or None
rows = defaultdict(list)
for cp, nodes in d["nodes"].items():
    for (kit, node), par in nodes.items():
        t, s = divmod(node, 100)
        if s in (5, 6) and 1 <= t <= 8 and par.get(0) is not None:
            rows[(s, par[0])].append((cp, kit, t, sorted(i for i in par if i)))
for (s, m) in sorted(rows, key=lambda x: (x[0], x[1])):
    if want and m not in want: continue
    rs = rows[(s, m)]
    idx = sorted(set(i for *_, ix in rs for i in ix))
    cps = sorted(set(r[0] for r in rs))
    print(f"X0{s} machine {int(m)}: {len(rs)} nodes, copies {cps}")
    print(f"   index range {idx[0] if idx else '-'}..{idx[-1] if idx else '-'}, {len(idx)} distinct: {idx[:60]}")
