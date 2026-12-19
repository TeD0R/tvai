"""Check whether an SRC index holds a sample-mapping id (sample_mappings/<id>) or a pool id (samples/<id>). Agent K.
For each copy: the set of mapping ids and sample ids, then for each X04 node (T1-8) the value at the given index, and whether it is a mapping id.
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_K_mapping_ids.py <data.pkl> <index> <machine>  (copies read from /tmp/claude-1000/decode-K/proj)"""
import glob, os, pickle, re, shutil, sys, tempfile
from collections import Counter
from rocksdict import Rdict, Options, AccessType
d = pickle.load(open(sys.argv[1], "rb")); idx = int(sys.argv[2]); mach = float(sys.argv[3])
tot = Counter()
for cp, nodes in d["nodes"].items():
    src = "/tmp/claude-1000/decode-K/proj/" + cp
    if not os.path.isdir(src):
        continue
    tmp = tempfile.mkdtemp(prefix="decodeK_"); dst = os.path.join(tmp, "p"); shutil.copytree(src, dst)
    db = Rdict(dst, options=Options(raw_mode=True), access_type=AccessType.read_only())
    maps = set(); 
    for k in db.keys(from_key=b"/project/data/sample_mappings/"):
        if not k.startswith(b"/project/data/sample_mappings/"): break
        m = re.match(rb"/project/data/sample_mappings/(\d+)/", k)
        if m: maps.add(int(m.group(1)))
    db.close(); shutil.rmtree(tmp)
    hit = miss = 0; vals = []
    for (kit, node), par in nodes.items():
        if node % 100 != 4 or not (100 <= node <= 899) or par.get(0) != mach or idx not in par:
            continue
        v = int(par[idx]) if par[idx] == int(par[idx]) else None
        vals.append(v)
        if v in maps: hit += 1
        else: miss += 1
    tot.update({"hit": hit, "miss": miss})
    print(f"{cp}: mapping ids {sorted(maps)[:12]}{'...' if len(maps)>12 else ''} ; nodes hit {hit} miss {miss}; values {sorted(set(x for x in vals if x is not None))[:15]}")
print("TOTAL", dict(tot))
