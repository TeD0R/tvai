"""Agent R topic 1: sample pool records and Single Player index 7 (X04) against pool ids.
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_R_pool.py
Reads the copies in /tmp/claude-1000/decode-R/copies (read only). Prints counts only."""
import sys, collections, re
sys.path.insert(0, "/mnt/Storage/tonverk-ai/tools/research")
from decode_R_common import *

REC = re.compile(r"samples/(\d{10})/")
MAP = re.compile(r"sample_mappings/(\d{10})/")
print("== A. Pool record shapes (all copies)")
shape_total = collections.Counter()
for c in copies():
    d = load_all(c)
    recs = collections.defaultdict(dict)
    for k, v in d.items():
        m = REC.match(k)
        if m:
            recs[int(m.group(1))][k[len(m.group(0)):]] = v
    if not recs:
        print(c, "no samples/ records")
        continue
    for i, r in recs.items():
        shape_total[tuple(sorted(r))] += 1
    print(c, "records", len(recs))
print("distinct record key-sets (count of records):")
for ks, n in shape_total.most_common():
    print(" ", n, ks)

print("\n== B. Pool ids: blocks and BUFFER (per copy)")
for c in copies():
    d = load_all(c)
    ids = sorted({int(m.group(1)) for k in d for m in [REC.match(k)] if m})
    if not ids:
        continue
    low = [i for i in ids if i < 4000]
    high = [i for i in ids if i >= 4000]
    buf = [i for i in ids if d.get("samples/%010d/data/data/data/name" % i) == b"BUFFER"]
    cap = [(u64(d.get("samples/%010d/data/data/data/capacity/data/secs" % i)), u32(d.get("samples/%010d/data/data/data/capacity/data/nanos" % i))) for i in buf]
    print(f"{c}: ids {len(ids)}; low (<4000) {len(low)} max {max(low) if low else None}; high (>=4000) {len(high)} min {min(high) if high else None}; BUFFER ids {buf} capacity (secs, nanos) {cap}")

print("\n== C. Single Player (X04 index 0 = 0) index 7 against pool ids and mapping ids")
tot = collections.Counter()
for c in copies():
    d = load_all(c)
    pool = {int(m.group(1)) for k in d for m in [REC.match(k)] if m}
    maps = {int(m.group(1)) for k in d for m in [MAP.match(k)] if m}
    rows = sp_refs(d)
    if not rows:
        continue
    cls = collections.Counter()
    for kit, trk, node, v in rows:
        if v is None or v != int(v):
            cls["non-integer"] += 1
        elif int(v) == 0:
            cls["zero"] += 1
        elif int(v) in pool:
            cls["pool hit"] += 1
        elif int(v) in maps:
            cls["mapping id only"] += 1
        else:
            cls["neither"] += 1
    tot.update(cls)
    print(c, "SP nodes", len(rows), dict(cls))
print("TOTAL", dict(tot))

print("\n== D. Details of the unresolved Single Player index 7 values")
for c in copies():
    d = load_all(c)
    pool = {int(m.group(1)) for k in d for m in [REC.match(k)] if m}
    for kit, trk, node, v in sp_refs(d):
        if v is None:
            print(f"  {c} kit {kit} node {node}: index 7 absent (default)")
        elif v != int(v) or int(v) == 0 or int(v) not in pool:
            print(f"  {c} kit {kit} node {node}: index 7 = {v!r}, in pool: {v == v and v == int(v) and int(v) in pool}")

print("\n== E. Pool id order against first use (Single Player, low block, kits in order, nodes in order)")
for c in copies():
    d = load_all(c)
    pool = {int(m.group(1)) for k in d for m in [REC.match(k)] if m}
    if not pool:
        continue
    first = []
    seen = set()
    for kit, trk, node, v in sorted(sp_refs(d), key=lambda r: (r[0], r[2])):
        if v is not None and v == int(v) and 0 < int(v) < 4000 and int(v) not in seen:
            seen.add(int(v)); first.append(int(v))
    inc = all(a < b for a, b in zip(first, first[1:]))
    print(f"{c}: distinct low ids used by Single Player {len(first)}; first-use order {first[:12]}; strictly increasing in first-use order: {inc}; ids in pool not used by SP: {sorted(i for i in pool if i < 4000 and i not in seen)[:12]}")

print("\n== F. Reference census: each pool id against Single Player index 7, mapping sample_slot, and other")
SLOT = re.compile(r"sample_mappings/(\d{10})/.*/sample_slots/(\d+)/data/sample_slot/data/data$")
SLOT2 = re.compile(r"sample_mappings/\d{10}/.*sample_slot.*")
for c in copies():
    d = load_all(c)
    pool = {int(m.group(1)) for k in d for m in [REC.match(k)] if m}
    if not pool:
        continue
    sp = {int(v) for _, _, _, v in sp_refs(d) if v is not None and v == int(v) and int(v) > 0}
    slot_keys = [k for k in d if k.startswith("sample_mappings/") and k.endswith("/sample_slot/data/data")]
    mp = {}
    for k in slot_keys:
        mp[k] = d[k]
    mapping_refs = set()
    for k, v in d.items():
        if k.startswith("sample_mappings/") and k.endswith("/sample_slots/%s/data/sample_slot" % k.split("/sample_slots/")[-1].split("/")[0]) and len(v) == 4:
            mapping_refs.add(u32(v))
    cnt = collections.Counter()
    for i in pool:
        if i in sp and i in mapping_refs: cnt["SP and mapping"] += 1
        elif i in sp: cnt["SP only"] += 1
        elif i in mapping_refs: cnt["mapping only"] += 1
        else: cnt["no reference found"] += 1
    print(c, "pool", len(pool), dict(cnt), "| mapping slot refs not in pool:", len(mapping_refs - pool))

print("\n== G. Index 7 of every X04 node by machine id (exact integer that is a pool id, or a mapping id)")
G = collections.defaultdict(collections.Counter)
for c in copies():
    d = load_all(c)
    pool = {int(m.group(1)) for k in d for m in [REC.match(k)] if m}
    maps = {int(m.group(1)) for k in d for m in [MAP.match(k)] if m}
    for (kit, node), par in parse_kits(d).items():
        if node % 100 != 4 or node < 100 or par.get(0) is None:
            continue
        m = int(par[0])
        v = par.get(7)
        if v is None:
            G[m]["index 7 absent"] += 1
        elif v != int(v):
            G[m]["non-integer"] += 1
        else:
            iv = int(v)
            G[m][("in pool" if iv in pool else "not in pool") + ", " + ("in mappings" if iv in maps else "not in mappings") + (", zero" if iv == 0 else "")] += 1
for m in sorted(G):
    print(f"machine {m}:", dict(G[m]))

print("\n== H. Mapping-referenced pool ids: per mapping, the id range and order (high block rule)")
for c in copies():
    d = load_all(c)
    pool = {int(m.group(1)) for k in d for m in [REC.match(k)] if m}
    if not pool:
        continue
    per = collections.defaultdict(list)
    for k, v in d.items():
        m = re.match(r"sample_mappings/(\d{10})/data/key_zones/(\d+)/data/velocity_layers/(\d+)/data/sample_slots/(\d+)/data/sample_slot$", k)
        if m and len(v) == 4:
            per[int(m.group(1))].append((int(m.group(2)), int(m.group(3)), int(m.group(4)), u32(v)))
    if not per:
        continue
    desc = 0; contiguous = 0; rows = []
    for mid in sorted(per):
        ids = [x[3] for x in sorted(per[mid])]
        uniq = []
        for i in ids:
            if i not in uniq: uniq.append(i)
        ok = len(uniq) > 1 and all(b == a - 1 for a, b in zip(uniq, uniq[1:]))
        contiguous += ok
        rows.append((mid, min(uniq), max(uniq), len(uniq), ok))
    print(f"{c}: mappings with slots {len(per)}; of these, distinct ids run contiguously downward (step -1) {contiguous}")
    for r in rows[:4]:
        print("   mapping %d: ids %d..%d (%d distinct) contiguous %s" % r)

print("\n== I. Empty mapping slots (sample_slot = 0) per copy")
for c in copies():
    d = load_all(c)
    vals = [u32(v) for k, v in d.items() if re.match(r"sample_mappings/\d{10}/data/key_zones/\d+/data/velocity_layers/\d+/data/sample_slots/\d+/data/sample_slot$", k) and len(v) == 4]
    if vals:
        print(f"{c}: slots {len(vals)}, zero {sum(1 for x in vals if x == 0)}")
