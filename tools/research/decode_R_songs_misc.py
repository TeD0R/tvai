"""Agent R topics 3 and 4: songs, auto_channels, kits/<k>/tag, ui_settings/data/subtracks/N against Subtracks machines.
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_R_songs_misc.py   (copies only, read only)"""
import sys, collections
sys.path.insert(0, "/mnt/Storage/tonverk-ai/tools/research")
from decode_R_common import *

print("== 3. songs")
for c in copies():
    d = load_all(c)
    sk = [k for k in d if k == "songs" or k.startswith("songs/")]
    keys = collections.Counter(shape(k) for k in sk if k != "songs")
    print(f"{c}: songs key {'present' if 'songs' in d else 'absent'}, rows/keys under songs/: {sum(keys.values())}", dict(keys) if keys else "")
print("\n== 4a. auto_channels")
for c in copies():
    d = load_all(c)
    ak = [k for k in d if k.startswith("auto_channels/")]
    tags = collections.Counter(txt(d[k]) for k in ak if k.endswith("/data/tag"))
    shapes = collections.Counter(shape(k) for k in ak)
    print(f"{c}: ids {sum(1 for k in ak if k.endswith('/tag') and k.count('/')==2)}, shapes {dict(shapes)}, values {dict(tags)}")
print("\n== 4b. kits/<k>/tag")
tags = collections.Counter()
for c in copies():
    d = load_all(c)
    kt = [txt(v) for k, v in d.items() if k.startswith("kits/") and k.count("/") == 2 and k.endswith("/tag")]
    tags.update(kt)
    print(f"{c}: kit tags {len(kt)}, values {dict(collections.Counter(kt))}")
print("TOTAL", dict(tags))
print("\n== 4c. ui_settings/data/subtracks/N against Subtracks machines (X04 index 0 = 2) on tracks 1 to 8")
agree = disagree = 0
for c in copies():
    d = load_all(c)
    sub = {int(k.rsplit("/", 1)[1]): d[k][0] for k in d if k.startswith("ui_settings/data/subtracks/") and len(d[k]) == 1}
    if not sub:
        continue
    nodes = parse_kits(d)
    machines = collections.defaultdict(set)
    for (kit, node), par in nodes.items():
        if node % 100 == 4 and node >= 100 and par.get(0) is not None:
            machines[node // 100].add(int(par[0]))
    rows = []
    for i in sorted(sub):
        trk = i + 1
        is_sub = 2 in machines.get(trk, set())
        rows.append((i, sub[i], sorted(machines.get(trk, [])), is_sub))
    print(f"{c}: subtracks entries {len(sub)}, values {dict(collections.Counter(sub.values()))}")
    for i, v, ms, s in rows:
        print(f"   index {i} (track {i+1}): value {v}, machine ids seen on track {sorted(ms)}, has Subtracks {s}")
        if v != 0 and s: agree += 1
        elif v == 0 and not s: agree += 1
        else: disagree += 1
print(f"subtracks index vs track check: agree {agree}, disagree {disagree} (agree = value 0 with no Subtracks, or non-zero with Subtracks)")
