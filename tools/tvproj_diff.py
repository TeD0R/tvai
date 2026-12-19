"""Key-by-key diff of two COPIES of Tonverk projects (never the card).

Usage: vendor/rocksdb/.venv/bin/python tools/tvproj_diff.py <copy A> <copy B> [key-prefix] [--ignore-sequences]
Prints '-' for keys only in A, '+' for keys only in B, '~' for changed values (A -> B), with values in hex
(or text when printable). Each copy is opened read only from a temporary copy, so RocksDB never writes to it.
"""
import shutil
import sys
import tempfile

from rocksdict import AccessType, Options, Rdict


def load(path, prefix):
    tmp = tempfile.mkdtemp()
    shutil.copytree(path, tmp + "/p")
    db = Rdict(tmp + "/p", options=Options(raw_mode=True), access_type=AccessType.read_only())
    out = {k: v for k, v in db.items() if k.startswith(prefix)}
    db.close()
    shutil.rmtree(tmp)
    return out


def show(v):
    if len(v) and all(32 <= c < 127 for c in v):
        return v.decode()
    return v.hex() if len(v) <= 40 else v[:40].hex() + f"...({len(v)} bytes)"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    a, b = args[:2]
    prefix = args[2].encode() if len(args) > 2 else b""
    A, B = load(a, prefix), load(b, prefix)
    n = {"-": 0, "+": 0, "~": 0}
    for k in sorted(set(A) | set(B)):
        if k not in B:
            print("-", k.decode(errors="replace"), show(A[k]))
            n["-"] += 1
        elif k not in A:
            print("+", k.decode(errors="replace"), show(B[k]))
            n["+"] += 1
        elif A[k] != B[k]:
            print("~", k.decode(errors="replace"), show(A[k]), "->", show(B[k]))
            n["~"] += 1
    print(f"only in A {n['-']}, only in B {n['+']}, changed {n['~']}", file=sys.stderr)


if __name__ == "__main__":
    main()
