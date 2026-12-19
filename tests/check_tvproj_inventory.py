#!/usr/bin/env python3
"""Test of tools/tvproj_inventory.py on the device backup of 2026-12-15 (git-ignored). No card.

    vendor/rocksdb/.venv/bin/python tests/check_tvproj_inventory.py

Checks verdicts and counts that were read by hand: Factory is the factory demo, FITTING SILICA a tvai build with no
trigs, PRESUMABLE EQUIPMENTB the most edited user project, GRINNING PHOTOCATHODE a sketch, the mute fault count of
SMASHING PINE is 5, and the backup folder is not written.
"""
import csv
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

import needs

needs.paths(needs.VENV, "backups/card/User-Projects-20261215-1434")

ROOT = Path(__file__).resolve().parent.parent
BK = ROOT / "backups/card/User-Projects-20261215-1434"
fails = []


def ok(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def digest(folder):
    h = hashlib.sha256()
    for f in sorted(Path(folder).rglob("*")):
        if f.is_file():
            h.update(str(f.relative_to(folder)).encode() + f.read_bytes())
    return h.hexdigest()


before = digest(BK)
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "inv.csv"
    r = subprocess.run([str(ROOT / "vendor/rocksdb/.venv/bin/python"), str(ROOT / "tools/tvproj_inventory.py"), str(BK),
                        "--csv", str(out)], capture_output=True, text=True)
    ok(r.returncode == 0, f"exit 0 ({r.stderr.strip()[-200:]})")
    rows = {x["project"]: x for x in csv.DictReader(out.open())}
ok(len(rows) == 41, f"41 projects ({len(rows)})")
ok(rows["Factory"]["verdict"] == "factory demo", "Factory: factory demo")
ok(rows["FITTING SILICA"]["verdict"] == "tvai build" and rows["FITTING SILICA"]["trigs"] == "0", "FITTING SILICA")
user = [x for x in rows.values() if x["verdict"] not in ("factory demo", "tvai build")]
top = max(user, key=lambda x: int(x["edits"]))
ok(top["project"] == "PRESUMABLE EQUIPMENTB", f"most edited: {top['project']}")
ok(rows["GRINNING PHOTOCATHODE"]["verdict"] == "sketch", "GRINNING PHOTOCATHODE: sketch")
ok(rows["SMASHING PINE"]["mute_fault_tracks"].count(" T") == 5 and rows["SMASHING PINE"]["verdict"].startswith(
    "replaced by SMASHING PINE MFIX"), f"SMASHING PINE: 5 faults, replaced ({rows['SMASHING PINE']['verdict']})")
ok(digest(BK) == before, "backup unchanged")
print("FAIL" if fails else "PASS", f"({len(fails)} failures)")
sys.exit(1 if fails else 0)
