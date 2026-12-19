"""Agent T: per SRC machine id (parameter 0 of track nodes N04, tracks 1 to 8), the index set with node counts and value ranges.

Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_T_survey.py <data.pkl> [id ...]
Default ids: 0 1 2 3 4 5 6 7 (the ids seen on track SRC nodes). Prints, per id: nodes, copies, tracks, the index set and,
per index: nodes that store it, min, max, distinct values (rounded to 6 places), and count of values that are exact integers."""
import collections, pickle, sys

d = pickle.load(open(sys.argv[1], "rb"))
want = [int(a) for a in sys.argv[2:]] or list(range(8))
rows = collections.defaultdict(list)
for label, p in d.items():
    for (kit, node), par in p["nodes"].items():
        if 100 <= node <= 899 and node % 100 == 4 and 0 in par:
            rows[int(round(par[0]))].append((label, kit, node // 100, par))
for m in want:
    rs = rows.get(m, [])
    if not rs:
        print(f"id {m}: no nodes")
        continue
    copies = sorted(set(r[0] for r in rs))
    tracks = sorted(set(r[2] for r in rs))
    idx = collections.defaultdict(list)
    for _, _, _, par in rs:
        for i, v in par.items():
            idx[i].append(v)
    print(f"id {m}: {len(rs)} nodes, {len(copies)} copies, tracks {tracks}, {len(idx)} indices, index range {min(idx)}..{max(idx)}")
    print("  copies:", ", ".join(copies))
    for i in sorted(idx):
        vs = idx[i]
        dv = sorted(set(round(v, 6) for v in vs))
        ints = sum(1 for v in vs if v == int(v))
        print(f"  idx {i:3d}: nodes {len(vs):3d} min {min(vs):12.6f} max {max(vs):12.6f} distinct {len(dv):3d} int {ints:3d}")
