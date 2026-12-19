"""Agent O: how a Multi Player track (SRC node X04, index 0 = 1) points at its sample mapping.
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_O_mp_link.py <copy dir> [...] (copies only).
For each SRC node with machine 1 (Multi Player) or 2 (Subtracks): the value at index 7 and whether that id is a
sample_mappings id, and its kind and name. Also counts (mapping id, .elmulti loaded_from) pairs."""
import sys, os, re, collections
sys.path.insert(0, "/mnt/Storage/tonverk-ai/tools/research")
from decode_O_common import *

summary = collections.Counter()
pairs = collections.Counter()
for copy in sys.argv[1:]:
    name = os.path.basename(copy.rstrip("/"))
    kits = load(copy, "kits/")
    maps = load(copy, "sample_mappings/")
    info = {}
    for mk in {k.split("/")[1] for k in maps if k.count("/") >= 2}:
        p = f"sample_mappings/{mk}/data/"
        kind = text(maps[p + "kind/some/data/tag"]) if (p + "kind/some/data/tag") in maps else ("none" if (p + "kind/none") in maps else "?")
        lf = text(maps[p + "loaded_from/some"]) if (p + "loaded_from/some") in maps else None
        info[int(mk)] = (kind, text(maps.get(p + "name")), lf)
    vals = collections.defaultdict(dict)
    for k, v in kits.items():
        m = re.match(r"kits/(\d+)/data/presets/(\d+)/data/parameters/(\d+)/data/data$", k)
        if m: vals[(int(m.group(1)), int(m.group(2)))][int(m.group(3))] = f32(v)
    for (kit, node), pv in vals.items():
        if node % 100 != 4 or pv.get(0) not in (1.0, 2.0):
            continue
        mach = "MP" if pv[0] == 1.0 else "SUB"
        x = pv.get(7)
        summary[(name, mach)] += 1
        if x is None:
            summary[(mach, "param 7 absent")] += 1
            continue
        mid = int(x)
        if x != mid or mid not in info:
            summary[(mach, "param 7 not a mapping id")] += 1
            continue
        kind, mname, lf = info[mid]
        summary[(mach, "param 7 -> mapping kind " + kind)] += 1
        if mach == "MP" and lf:
            pairs[(name, kit, node // 100, mid, mname, os.path.basename(lf))] += 1
for k, n in sorted(summary.items(), key=lambda kv: str(kv[0])):
    print(k, n)
print("MP pairs (project, kit, track, mapping id, name, loaded_from file): count, first 20")
by_map = collections.Counter((k[3], k[4]) for k in pairs)
print("MP pairs by (mapping id, name):", by_map.most_common(12))
for k, n in list(pairs.items())[:20]:
    print("  ", k, n)
print("distinct MP pairs", len(pairs))
