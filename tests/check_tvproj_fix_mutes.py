#!/usr/bin/env python3
"""Regression test for tools/tvproj_fix_mutes.py (subtrack mutes flag). No card, no models.

    vendor/rocksdb/.venv/bin/python tests/check_tvproj_fix_mutes.py

Needs the local device backups (git-ignored) backups/card/User-Projects-20261215-1409 and
backups/card/User-Projects-2026-11-01-before-techno01. Works on temporary copies only.

1. scan:    Factory has every Subtracks pattern track flagged on; SMASHING PINE (OS 1.5.0) has T2 to T6 off and
            T1 on; INDIFFERENT VERGE (OS 1.4.x) has T2 to T4 off.
2. fix:     `fix` writes a new folder in which every Subtracks track is on, the source is byte-unchanged, and the
            only change is one byte per fixed packed track (or the one u8 key in the old layout).
3. refuse:  `fix` refuses a target that exists and any path under /run/media.
4. builder: set_subtracks turns the flag on in an OS 1.4.x copy (DELICATE PLAIN T2).
"""
import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import needs

needs.paths(needs.VENV,
            "backups/card/User-Projects-20261215-1409",
            "backups/card/User-Projects-2026-11-01-before-techno01/DELICATE PLAIN")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tvproj  # noqa: E402
import tvproj_fix_mutes as fm  # noqa: E402

BK = ROOT / "backups/card/User-Projects-20261215-1409"
DELICATE = ROOT / "backups/card/User-Projects-2026-11-01-before-techno01/DELICATE PLAIN"
PY = str(ROOT / "vendor/rocksdb/.venv/bin/python")
TOOL = str(ROOT / "tools/tvproj_fix_mutes.py")
fails = []


def ok(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def digest(folder):
    h = hashlib.sha256()
    for f in sorted(Path(folder).iterdir()):
        h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()


def flags(path):
    p = tvproj.Project(path)
    try:
        return {(pat, t): flag for pat, t, _, flag, sub in fm.scan(p) if sub}, dict(p.db.items())
    finally:
        p.close()


tmp = Path(tempfile.mkdtemp())
try:
    for name in ("Factory", "SMASHING PINE", "INDIFFERENT VERGE"):
        shutil.copytree(BK / name, tmp / name)

    # 1. scan
    f, _ = flags(tmp / "Factory")
    ok(len(f) == 58 and all(v == 1 for v in f.values()), f"Factory: 58 Subtracks tracks all on ({len(f)})")
    f, _ = flags(tmp / "SMASHING PINE")
    ok(f == {(0, 1): 1, (0, 2): 0, (0, 3): 0, (0, 4): 0, (0, 5): 0, (0, 6): 0}, f"SMASHING PINE flags {f}")
    f, _ = flags(tmp / "INDIFFERENT VERGE")
    ok(f == {(0, 1): 1, (0, 2): 0, (0, 3): 0, (0, 4): 0}, f"INDIFFERENT VERGE flags {f}")

    # 2. fix, both layouts
    for name, nfix in (("SMASHING PINE", 5), ("INDIFFERENT VERGE", 3)):
        src = tmp / name
        before = digest(src)
        r = subprocess.run([PY, TOOL, "fix", str(src), str(tmp / (name + " FIX"))], capture_output=True, text=True)
        ok(r.returncode == 0 and f"{nfix} pattern tracks fixed" in r.stdout, f"{name}: fix exit 0, {nfix} fixed")
        ok(digest(src) == before, f"{name}: source byte-unchanged")
        _, a = flags(src)
        fb, b = flags(tmp / (name + " FIX"))
        ok(all(v == 1 for v in fb.values()), f"{name}: every Subtracks track on after fix")
        ok(a.keys() == b.keys(), f"{name}: same key set")
        changed = [k for k in a if a[k] != b[k]]
        one_byte = all(len(a[k]) == len(b[k]) and sum(x != y for x, y in zip(a[k], b[k])) == 1 for k in changed)
        ok(len(changed) == nfix and one_byte, f"{name}: {len(changed)} values changed, one byte each")
        r = subprocess.run([PY, TOOL, "check", str(tmp / (name + " FIX"))], capture_output=True, text=True)
        ok(r.returncode == 0, f"{name}: check of the fixed copy exits 0")

    # 3. refuse
    r = subprocess.run([PY, TOOL, "fix", str(tmp / "SMASHING PINE"), str(tmp / "SMASHING PINE FIX")],
                       capture_output=True, text=True)
    ok(r.returncode != 0 and "exists" in r.stderr, "refuses an existing target")
    r = subprocess.run([PY, TOOL, "fix", str(tmp / "SMASHING PINE"), "/run/media/x/Tonverk/User/Projects/X"],
                       capture_output=True, text=True)
    ok(r.returncode != 0 and "local copies" in r.stderr, "refuses a card path")

    # 4. builder
    shutil.copytree(DELICATE, tmp / "DP")
    key = tvproj.D + b"patterns/00000/data/tracks/00001/data/note_mutes_enabled"
    with tvproj.Project(tmp / "DP") as p:
        was = p.get(key)
        node = [(k[len(tvproj.D + b"kits/00000/data/presets/00104/"):], p.db[k])
                for k in p.keys(tvproj.D + b"kits/00000/data/presets/00104/")]
        p.set_subtracks(0, 2, 0, node)
        now = p.get(key)
    ok(was == b"\x00" and now == b"\x01", f"set_subtracks sets the flag on T2 ({was!r} -> {now!r})")
finally:
    shutil.rmtree(tmp)

print("FAIL" if fails else "PASS", f"({len(fails)} failures)")
sys.exit(1 if fails else 0)
