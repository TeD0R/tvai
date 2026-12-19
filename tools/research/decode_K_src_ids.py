"""Per SRC machine id (X04 index 0) on tracks 1-8: how many nodes, which copies, index range and the index set. Agent K.
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_K_src_ids.py <data.pkl>"""
import pickle, sys
from collections import defaultdict
d = pickle.load(open(sys.argv[1], "rb"))
rows = defaultdict(list)
for cp, nodes in d["nodes"].items():
    for (kit, node), par in nodes.items():
        if node % 100 == 4 and 100 <= node <= 899 and par.get(0) is not None:
            rows[int(par[0])].append((cp, kit, node // 100, sorted(par)))
for m in sorted(rows):
    rs = rows[m]
    idx = set(i for _, _, _, ix in rs for i in ix)
    copies = sorted(set(c for c, _, _, _ in rs))
    print(f"machine {m}: {len(rs)} nodes, {len(copies)} copies, max index {max(idx)}, n distinct indices {len(idx)}")
    print("   copies:", ", ".join(copies))
    print("   tracks:", sorted(set(t for _, _, t, _ in rs)))
    if m in (3, 4, 5, 6):
        for cp, kit, t, ix in rs[:2]:
            print("   example", cp, "kit", kit, "T", t, "indices", ix[:40])
