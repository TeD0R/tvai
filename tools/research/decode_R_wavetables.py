"""Agent R topic 2: wavetable records and a probe for the SRC index that holds the wavetable slot.
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_R_wavetables.py   (copies only, read only)"""
import sys, os, collections
sys.path.insert(0, "/mnt/Storage/tonverk-ai/tools/research")
from decode_R_common import *

CARD = os.path.expandvars("/run/media/$USER/Tonverk/")
print("== A. Record shape per copy")
all_names = set()
shape_c = collections.Counter()
projects = 0
for c in copies():
    d = load_all(c)
    wk = sorted(k for k in d if k.startswith("wavetables/") and k.count("/") == 1)
    other = [k for k in d if k.startswith("wavetables/") and k.count("/") > 1]
    shape_c[tuple(sorted(shape(k) for k in d if k.startswith("wavetables")))] += 1
    if not wk:
        continue
    projects += 1
    ids = [int(k.split("/")[1]) for k in wk]
    names = [txt(d[k]) for k in wk]
    all_names.update(names)
    print(f"{c}: records {len(wk)}, ids {ids[0]}..{ids[-1]} contiguous {ids == list(range(1, len(ids) + 1))}, other keys under wavetables/ {len(other)}")
print("key shapes under wavetables (count of copies):", dict(shape_c))
print(f"projects with wavetable records {projects}; distinct paths {len(all_names)}")
found = [n for n in all_names if os.path.isfile(CARD + n)]
print(f"distinct paths found on the card (read only) {len(found)} of {len(all_names)}")
print("suffix _wt in names:", sum("_wt" in n for n in all_names))

print("\n== B. Probe: SRC nodes, indices holding an exact integer in 1..N, by machine id (copies with wavetables)")
for c in copies():
    d = load_all(c)
    n = len([k for k in d if k.startswith("wavetables/") and k.count("/") == 1])
    if not n:
        continue
    nodes = parse_kits(d)
    slot3 = slot11 = 0
    for (kit, node), par in nodes.items():
        if node % 100 != 4 or node < 100:
            continue
        for idx in (3, 11):
            v = par.get(idx)
            if v is not None and v == int(v) and 1 <= int(v) <= n:
                if idx == 3: slot3 += 1
                else: slot11 += 1
    print(f"{c}: N={n}; nodes with index 3 in 1..N: {slot3}; index 11 in 1..N: {slot11}")

print("\n== C. Indices with at least 2 distinct wavetable-range integers, per machine id (copies with wavetables)")
res = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
for c in copies():
    d = load_all(c)
    n = len([k for k in d if k.startswith("wavetables/") and k.count("/") == 1])
    if not n:
        continue
    for (kit, node), par in parse_kits(d).items():
        if node % 100 != 4 or node < 100 or par.get(0) is None:
            continue
        m = int(par[0])
        for i, v in par.items():
            if v is not None and v == int(v) and 1 <= int(v) <= n:
                res[m][i][(c, int(v))] += 1
for m in sorted(res):
    rows = []
    for i, cnt in res[m].items():
        vals = {v for (_, v) in cnt}
        cs = {c for (c, _) in cnt}
        if len(vals) >= 2:
            rows.append((len(cs), i, sorted(vals)[:6]))
    rows.sort(reverse=True)
    if rows:
        print(f"machine {m}: (copies, index, distinct values) {rows[:4]}")
