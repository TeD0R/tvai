"""Agent T: load SRC node parameters, sample pool and wavetable records from project copies.

Usage (from the project root):
  vendor/rocksdb/.venv/bin/python -I tools/research/decode_T_load.py <out.pkl> <source project dir> [...]

Each source (a folder in backups/) is first copied to /tmp/claude-1000/decode-T/proj/<label>, and only the copy
is opened, read only. Sources are never opened in place. Output pickle:
  {label: {"nodes": {(kit, node): {idx: float}}, "samples": {id: path}, "wavetables": {id: path},
           "n_mappings": int, "tags": {(kit, node): {idx: nbytes}}}}
"""
import os, pickle, re, shutil, struct, sys
from rocksdict import Rdict, Options, AccessType

SCRATCH = "/tmp/claude-1000/decode-T/proj"
PAT = re.compile(rb"/project/data/kits/(\d+)/data/presets/(\d+)/data/parameters/(\d+)/data/data$")
SAMP = re.compile(rb"/project/data/samples/(\d+)/data/data$")
WAVE = re.compile(rb"/project/data/wavetables/(\d+)$")
MAPP = re.compile(rb"/project/data/sample_mappings/(\d+)/tag$")


def label_of(src):
    base = os.path.basename(src.rstrip("/"))
    parent = os.path.basename(os.path.dirname(src.rstrip("/")))
    return (parent + "__" + base).replace(" ", "_") if parent.startswith(("User-Projects", "FITTING", "AI")) else base.replace(" ", "_")


def scratch_copy(src):
    os.makedirs(SCRATCH, exist_ok=True)
    dst = os.path.join(SCRATCH, label_of(src))
    if not os.path.isdir(dst):
        shutil.copytree(src, dst)
    return dst


def load_project(path):
    db = Rdict(path, options=Options(raw_mode=True), access_type=AccessType.read_only())
    out = {"nodes": {}, "samples": {}, "wavetables": {}, "n_mappings": 0, "tags": {}}
    for k in db.keys(from_key=b"/project/data/"):
        if not k.startswith(b"/project/data/"):
            break
        m = PAT.match(k)
        if m:
            v = db[k]
            kit, node, idx = map(int, m.groups())
            out["tags"].setdefault((kit, node), {})[idx] = len(v)
            if len(v) == 4:
                out["nodes"].setdefault((kit, node), {})[idx] = struct.unpack("<f", v)[0]
            continue
        m = SAMP.match(k)
        if m:
            out["samples"][int(m.group(1))] = db[k].decode("utf-8", "replace")
            continue
        m = WAVE.match(k)
        if m:
            out["wavetables"][int(m.group(1))] = db[k].decode("utf-8", "replace") if isinstance(db[k], bytes) else str(db[k])
            continue
        if MAPP.match(k):
            out["n_mappings"] += 1
    db.close()
    return out


if __name__ == "__main__":
    out_pkl = sys.argv[1]
    data = {}
    for src in sys.argv[2:]:
        dst = scratch_copy(src)
        data[label_of(src)] = load_project(dst)
        d = data[label_of(src)]
        print(label_of(src), "nodes", len(d["nodes"]), "samples", len(d["samples"]),
              "wavetables", len(d["wavetables"]), "mappings", d["n_mappings"])
    with open(out_pkl, "wb") as f:
        pickle.dump(data, f)
    print("wrote", out_pkl)
