"""Print every key shape of a project copy (numbers replaced by N) with its count. Read only: opens a temp copy.
Usage: vendor/rocksdb/.venv/bin/python tools/research/key_shapes.py <project copy> > docs/data/factory-key-shapes.txt"""
import sys, re, shutil, tempfile
from collections import Counter, defaultdict
from rocksdict import Rdict, Options, AccessType
tmp = tempfile.mkdtemp(); shutil.copytree(sys.argv[1], tmp + "/p")
db = Rdict(tmp + "/p", options=Options(raw_mode=True), access_type=AccessType.read_only())
c = Counter(); ex = {}
for k in db.keys():
    s = re.sub(rb"/\d+", b"/N", k)
    s = re.sub(rb"(kits/N/data/presets/N/data/parameters)/N", rb"\1/N", s)
    c[s] += 1; ex.setdefault(s, k)
for s, n in sorted(c.items()):
    print(n, s.decode(errors="replace"))
db.close(); shutil.rmtree(tmp)
