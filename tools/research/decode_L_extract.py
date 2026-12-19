"""Decode L, step 1: extract every kit node parameter of the evidence projects into one JSON file.
Read only: each project is copied to a temp dir first, so the source folder is never written.
Usage: vendor/rocksdb/.venv/bin/python tools/research/decode_L_extract.py <out.json> <project dir> ...
Output: {"projects": {name: {"kits": {kit: {node: {idx: float or [len, hex]}}}}}, "lengths": {len: count}}
Findings: docs/data/agent-L-bus-send-mix-fx.md."""
import sys, os, re, json, shutil, struct, tempfile
from collections import Counter
from rocksdict import Rdict, Options, AccessType
out_path, projs = sys.argv[1], sys.argv[2:]
pat = re.compile(rb"/project/data/kits/(\d+)/data/presets/(\d+)/data/parameters/(\d+)/data/data$")
res, lengths = {}, Counter()
for pr in projs:
    tmp = tempfile.mkdtemp()
    shutil.copytree(pr, tmp + "/p")
    db = Rdict(tmp + "/p", options=Options(raw_mode=True), access_type=AccessType.read_only())
    kits = {}
    for k in db.keys(from_key=b"/project/data/kits/"):
        if not k.startswith(b"/project/data/kits/"):
            break
        m = pat.match(k)
        if not m:
            continue
        v = db[k]
        lengths[len(v)] += 1
        kit, node, idx = map(int, m.groups())
        if len(v) == 4:
            val = struct.unpack("<f", v)[0]
        else:
            val = [len(v), v.hex()]
        kits.setdefault(kit, {}).setdefault(node, {})[idx] = val
    db.close(); shutil.rmtree(tmp)
    res[os.path.basename(pr.rstrip("/"))] = {"kits": kits}
    print(os.path.basename(pr.rstrip("/")), "kits", len(kits), "nodes", sum(len(v) for v in kits.values()))
json.dump({"projects": res, "lengths": dict(lengths)}, open(out_path, "w"))
print("value byte lengths:", dict(lengths))
