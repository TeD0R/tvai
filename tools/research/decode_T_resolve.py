"""Agent T: resolve index 7 of SRC nodes with machine ids 3, 4, 5 against the project's sample pool and wavetable table,
and count integer values in wavetable range (a Wavefinder SLOT would repeat across nodes with a wavetable loaded).
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_T_resolve.py <data.pkl>
Input pickle from tools/research/decode_T_load.py."""
import pickle, sys
from collections import Counter

d = pickle.load(open(sys.argv[1], "rb"))
for m in (3, 4, 5):
    print(f"== id {m}")
    slot_hits = Counter()
    for label, p in d.items():
        nwt = len(p["wavetables"])
        for (kit, node), par in sorted(p["nodes"].items()):
            if not (100 <= node <= 899 and node % 100 == 4 and 0 in par and int(round(par[0])) == m):
                continue
            v = par.get(7)
            sample = p["samples"].get(int(round(v))) if v is not None else None
            if v is not None and v > 0:
                slot_hits["nonzero"] += 1
                slot_hits["resolves_to_sample" if sample else "no_sample_record"] += 1
                slot_hits["beyond_wavetable_count" if v > nwt else "within_wavetable_count"] += 1
            ints = [i for i, x in sorted(par.items()) if x == int(x) and 1 <= x <= nwt and i > 0]
            print(f"  T{node // 100} {label[:32]:32s} kit{kit} idx7={v} sample={sample!r:.48} wt_count={nwt} "
                  f"int_in_wt_range_idx={ints[:10]}")
    print("  index 7 summary:", dict(slot_hits))
