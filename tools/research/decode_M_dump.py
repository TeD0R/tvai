"""Dump the sequence, pattern and kit-node keys of one project COPY to a pickle (read only).

Usage: vendor/rocksdb/.venv/bin/python tools/research/decode_M_dump.py <copy> <out.pkl> [--kits]
The copy is duplicated again into a temp dir before it is opened, so <copy> is never written.
Never point it at the card or at a backup.
"""
import pickle
import shutil
import sys
import tempfile

from rocksdict import AccessType, Options, Rdict

PREFIXES = [b"/project/data/sequences/", b"/project/data/patterns/", b"/project/data/tracks/"]


def dump(src, kits=False):
    tmp = tempfile.mkdtemp()
    try:
        shutil.copytree(src, tmp + "/p")
        db = Rdict(tmp + "/p", options=Options(raw_mode=True), access_type=AccessType.read_only())
        out = {}
        prefixes = PREFIXES + ([b"/project/data/kits/"] if kits else [])
        for pre in prefixes:
            for k in db.keys(from_key=pre):
                if not k.startswith(pre):
                    break
                out[k] = db[k]
        db.close()
    finally:
        shutil.rmtree(tmp)
    return out


if __name__ == "__main__":
    d = dump(sys.argv[1], kits="--kits" in sys.argv)
    with open(sys.argv[2], "wb") as f:
        pickle.dump(d, f)
    print(f"{len(d)} keys -> {sys.argv[2]}")
