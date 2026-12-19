"""Count stored machine ids (index 0 of nodes X04, X05, X06) per track group (T1-8, BUS, SEND, MIX) in project copies. Read only (temp copy).
Usage: vendor/rocksdb/.venv/bin/python tools/research/machine_survey.py <project copy> ..."""
import sys, re, struct, shutil, tempfile, os
from collections import Counter, defaultdict
from rocksdict import Rdict, Options, AccessType
slot = {4:"SRC/FX1", 5:"FX1/FX2", 6:"FX2/mix"}
for pr in sys.argv[1:]:
    tmp = tempfile.mkdtemp(); shutil.copytree(pr, tmp + "/p")
    db = Rdict(tmp + "/p", options=Options(raw_mode=True), access_type=AccessType.read_only())
    c = Counter()
    pat = re.compile(rb"/project/data/kits/(\d+)/data/presets/(\d+)/data/parameters/0+/data/data$")
    for k in db.keys(from_key=b"/project/data/kits/"):
        if not k.startswith(b"/project/data/kits/"): break
        m = pat.match(k)
        if not m: continue
        node = int(m.group(2)); t, s = divmod(node, 100)
        if s not in (4, 5, 6): continue
        grp = "T1-8" if t <= 8 else "BUS" if t <= 12 else "SEND" if t <= 15 else "MIX"
        c[(grp, s, int(struct.unpack('<f', db[k])[0]))] += 1
    db.close(); shutil.rmtree(tmp)
    print(os.path.basename(pr), " ".join(f"{g}.{s}:{v}x{n}" for (g, s, v), n in sorted(c.items())))
