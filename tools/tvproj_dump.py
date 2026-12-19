"""Dump the keys (and value sizes, with a short preview) of a COPY of a Tonverk project.
Never point this at the card. Usage: vendor/rocksdb/.venv/bin/python tools/tvproj_dump.py <copy dir> [key-prefix]
It reads a temporary duplicate: rocksdict writes rocksdict-config.json into any folder it opens, even read only,
and that changed a byte-checked backup (2026-12-11)."""
import atexit
import shutil
import sys
import tempfile
from pathlib import Path

from rocksdict import Rdict, Options, AccessType

if str(Path(sys.argv[1]).resolve()).startswith("/run/media"):
    sys.exit("tvproj_dump: refusing a path on the card; dump a local backup")
tmp = tempfile.mkdtemp(prefix="tvdump-")
atexit.register(shutil.rmtree, tmp, True)
path = tmp + "/p"
shutil.copytree(sys.argv[1], path)
prefix = sys.argv[2].encode() if len(sys.argv) > 2 else b""
opt = Options(raw_mode=True)
db = Rdict(path, options=opt, access_type=AccessType.read_only())
n = 0
for k, v in db.items():
    if not k.startswith(prefix):
        continue
    n += 1
    prev = v[:60]
    printable = sum(32 <= c < 127 for c in prev) / max(1, len(prev))
    show = prev.decode("latin1") if printable > 0.9 else prev.hex()
    print(f"{k!r}\t{len(v)}\t{show}")
print(f"{n} keys", file=sys.stderr)
db.close()
