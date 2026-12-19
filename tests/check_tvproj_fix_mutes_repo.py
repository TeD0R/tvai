#!/usr/bin/env python3
"""Regression test for tools/tvproj_fix_mutes.py on projects in this repository, so that it runs on a fresh clone.

    vendor/rocksdb/.venv/bin/python tests/check_tvproj_fix_mutes_repo.py

Needs rocksdict (README, Setup, step 2) and nothing else. Works on temporary copies of out-projects/ only. The
maintainer's test on device saves is tests/check_tvproj_fix_mutes.py.

1. OS 1.5.0 layout: SMASHING PINE MFIX is a repaired copy with the flag on for T1 to T6. Switch it off on T2 to T6, as
   in the faulty device save; `check` names those five tracks, and `fix` gives back every value of the original.
2. OS 1.4.x layout: DUB TECHNO 01 V2 has the flag off on T2 in A01 to A09. `fix` switches on those nine keys only.
3. Nothing to do: `fix` on a healthy project changes no value and reports 0 fixed.
4. The source folder is byte-unchanged by `check` and `fix`, and `fix` refuses a target that exists and a card path.
"""
import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import needs

PINE, DUB = "SMASHING PINE MFIX", "DUB TECHNO 01 V2"
needs.paths(needs.VENV, f"out-projects/{PINE}", f"out-projects/{DUB}")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tvproj  # noqa: E402
import tvproj_fix_mutes as fm  # noqa: E402

fails = []


def ok(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def tool(*args):
    return subprocess.run([sys.executable, str(ROOT / "tools/tvproj_fix_mutes.py"), *map(str, args)],
                          capture_output=True, text=True)


def digest(folder):
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(Path(folder).iterdir())}


def read(path):
    """({(pattern, track): flag} of the Subtracks tracks, every key and value)."""
    p = tvproj.Project(path)
    try:
        return {(pat, t): flag for pat, t, _, flag, sub in fm.scan(p) if sub}, dict(p.db.items())
    finally:
        p.close()


def switch_off(path, tracks):
    p = tvproj.Project(path)
    try:
        for _, t, k, _, sub in fm.scan(p):
            if sub and t in tracks:
                v = bytearray(p.db[k])
                v[fm.packed_flag_index(v)] = 0
                p.put(k, bytes(v))
    finally:
        p.close()


tmp = Path(tempfile.mkdtemp(prefix="check-mutes-"))
try:
    good, bad, dub = tmp / "good", tmp / "bad", tmp / "dub"
    shutil.copytree(ROOT / "out-projects" / PINE, good)
    shutil.copytree(ROOT / "out-projects" / PINE, bad)
    shutil.copytree(ROOT / "out-projects" / DUB, dub)

    # 1. OS 1.5.0
    flags, want = read(good)
    ok(flags == {(0, t): 1 for t in range(1, 7)}, f"1 {PINE}: T1 to T6 on ({flags})")
    switch_off(bad, range(2, 7))
    before = digest(bad)
    r = tool("check", bad)
    named = [t for t in range(1, 17) if f"A01 T{t} Subtracks with subtrack mutes OFF" in r.stdout]
    ok(r.returncode == 1 and named == [2, 3, 4, 5, 6], f"1 check exits 1 and names T2 to T6 ({named})")
    r = tool("fix", bad, tmp / "bad fixed")
    ok(r.returncode == 0 and "5 pattern tracks fixed" in r.stdout, f"1 fix: 5 fixed {r.stderr[-200:]}")
    ok(read(tmp / "bad fixed")[1] == want, "1 every value equals the repaired project")
    ok(tool("check", tmp / "bad fixed").returncode == 0, "1 check of the result exits 0")
    ok(digest(bad) == before, "4 OS 1.5.0 source byte-unchanged")

    # 2. OS 1.4.x
    before = digest(dub)
    r = tool("fix", dub, tmp / "dub fixed")
    ok(r.returncode == 0 and "9 pattern tracks fixed" in r.stdout, f"2 {DUB}: 9 fixed {r.stderr[-200:]}")
    ok(digest(dub) == before, "4 OS 1.4.x source byte-unchanged")
    (fa, a), (fb, b) = read(dub), read(tmp / "dub fixed")
    ok(fa == {(p, 2): 0 for p in range(9)} and fb == {(p, 2): 1 for p in range(9)}, "2 T2 off before, on after")
    changed = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    keys = [tvproj.D + b"patterns/%05d/data/tracks/00001/data/note_mutes_enabled" % p for p in range(9)]
    ok(changed == keys, f"2 only the nine flag keys changed ({len(changed)})")

    # 3. nothing to do
    r = tool("fix", good, tmp / "good fixed")
    ok(r.returncode == 0 and "0 pattern tracks fixed" in r.stdout and read(tmp / "good fixed")[1] == want,
       "3 a healthy project is copied without a change")

    # 4. refusals
    before = digest(tmp / "dub fixed")
    r = tool("fix", bad, tmp / "dub fixed")
    ok(r.returncode != 0 and "exists" in r.stderr and digest(tmp / "dub fixed") == before, "4 refuses an existing target")
    r = tool("fix", bad, "/run/media/x/Tonverk/User/Projects/X")
    ok(r.returncode != 0 and "local copies" in r.stderr, "4 refuses a card path")
finally:
    shutil.rmtree(tmp)

print("FAIL" if fails else "PASS", f"({len(fails)} failures)")
sys.exit(1 if fails else 0)
