#!/usr/bin/env python3
"""Regression test for tools/tvproj_render.py read_tracks on a device-made project. No card, no audio.

    python3 tests/check_tvproj_render_tracks.py

CHARGING GREATCOAT (device save, backup 2026-11-02 19:11), pattern A01: Subtracks tracks name their drum set at
SRC index 168 (docs/tonverk-project-format.md, "Subtracks drum set link"); index 7 is 0 on every one of them.
1. no crash: drum sets with empty zones (pool id 0, no sample) are read without a KeyError (premortem 2026-12-11).
2. T1 plays "Cheap Toy" (mapping 1): zone 60 is CheapToy_1.wav, 8 zones.
3. T4 plays mapping 4: zones 60 62 67 69 only (PC Conga Mute, RS Bitbox, PC Qosmiq, PC Conga Latin low).
4. T3 plays mapping 0: zones 60 and 67 only (CP Kosmik, SD Kosmik); its empty zones are left out.
"""
import sys
from pathlib import Path

import needs

needs.paths(needs.VENV, "backups/card/User-Projects-20261102-1911/CHARGING GREATCOAT")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import tvproj_render as R  # noqa: E402

SRC = ROOT / "backups/card/User-Projects-20261102-1911/CHARGING GREATCOAT"
fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f": {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)


kv = R.load_project(SRC)
try:
    tr = R.read_tracks(kv, 0)
    check("1 no crash", True)
except KeyError as e:
    check("1 no crash", False, f"KeyError {e}")
    tr = None
if tr:
    names = {t: {n: z.rsplit("/", 1)[-1] for n, z in tr[t]["zones"].items()} for t in (1, 3, 4)}
    check("2 T1 Cheap Toy", len(names[1]) == 8 and names[1].get(60) == "CheapToy_1.wav", f"{names[1]}")
    check("3 T4 mapping 4", names[4] == {60: "PC Conga Mute.wav", 62: "RS Bitbox.wav", 67: "PC Qosmiq.wav",
                                         69: "PC Conga Latin low.wav"}, f"{names[4]}")
    check("4 T3 mapping 0", names[3] == {60: "CP Kosmik.wav", 67: "SD Kosmik.wav"}, f"{names[3]}")
print("RESULT", "FAIL" if fails else "PASS", f"(failed: {', '.join(fails) if fails else 'none'})")
sys.exit(1 if fails else 0)
