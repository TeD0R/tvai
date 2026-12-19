"""Load kit parameter rows from read-only project copies and the factory presets into one pickle.

Agent K (decode wave 2026-11-02). Usage:
  vendor/rocksdb/.venv/bin/python tools/research/decode_K_load.py <out.pkl> <copy dir> [<copy dir> ...]
Copies must be scratch copies (rocksdict writes rocksdict-config.json into the folder). Factory presets are read from the card (read only).
Output: {"nodes": {copy name: {(kit, node): {idx: float}}}, "presets": {file: {"machine": int, "kv": [(key, str)]}}}
"""
import glob, os, pickle, re, shutil, struct, sys, tempfile
from rocksdict import Rdict, Options, AccessType

PRE = os.path.expandvars("/run/media/$USER/Tonverk/Elektron/Tonverk Factory Library/4-Presets")
PAT = re.compile(rb"/project/data/kits/(\d+)/data/presets/(\d+)/data/parameters/(\d+)/data/data$")


def load_copy(path):
    tmp = tempfile.mkdtemp(prefix="decodeK_")
    dst = os.path.join(tmp, "p")
    shutil.copytree(path, dst)
    db = Rdict(dst, options=Options(raw_mode=True), access_type=AccessType.read_only())
    nodes = {}
    for k in db.keys(from_key=b"/project/data/kits/"):
        if not k.startswith(b"/project/data/kits/"):
            break
        m = PAT.match(k)
        if not m:
            continue
        v = db[k]
        if len(v) != 4:
            continue
        kit, node, idx = map(int, m.groups())
        nodes.setdefault((kit, node), {})[idx] = struct.unpack("<f", v)[0]
    db.close()
    shutil.rmtree(tmp)
    return nodes


def load_presets():
    out = {}
    for p in sorted(glob.glob(PRE + "/*.tvpst")):
        txt = open(p, encoding="utf-8").read()
        m = re.search(r"^gen_machine = '(\d+)'", txt, re.M)
        kv = re.findall(r"^([a-z0-9_]+) = '([^']*)'", txt, re.M)
        out[os.path.basename(p)] = {"machine": int(m.group(1)) if m else None, "kv": kv}
    return out


if __name__ == "__main__":
    out_pkl = sys.argv[1]
    data = {"nodes": {}, "presets": load_presets()}
    for pth in sys.argv[2:]:
        name = os.path.basename(pth.rstrip("/"))
        data["nodes"][name] = load_copy(pth)
        print(name, len(data["nodes"][name]), "kit nodes")
    print("presets", len(data["presets"]))
    with open(out_pkl, "wb") as f:
        pickle.dump(data, f)
