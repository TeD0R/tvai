#!/usr/bin/env python3
"""Regression test for `tvproj_build.py --stage sound` (the sound sheet). No card, no models.

    vendor/rocksdb/.venv/bin/python tests/check_tvproj_stage.py

1. pick:    sound_spec takes every track from the fullest pattern; a track that does not play there takes the
            pattern where it has the most trigs; sound_from overrides the choice; a per-pattern sample swap is
            dropped (the sheet shows the track's own sample).
2. build:   specs/dub_techno_01.toml with --stage sound exits 0 into a temporary folder.
3. one:     the project holds one pattern (A01) and no trigs outside A01's sequences.
4. trigs:   each track's trigs in A01 equal its trigs in the source pattern named in the plan file.
5. check:   tools/tvproj_check.py PASS against the device-made copies.
"""
import glob
import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

import needs

needs.paths("backups/card/User-Projects-2026-11-01",
            "backups/card/User-Projects-2026-11-01-before-techno01/DELICATE PLAIN")

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable  # vendor/rocksdb/.venv/bin/python (rocksdict)
sys.path.insert(0, str(ROOT / "tools"))
from tvproj_build import sound_spec  # noqa: E402
from tvproj_diff import load  # noqa: E402

SPEC = ROOT / "specs/dub_techno_01.toml"
TEMPLATE = ROOT / "backups/card/User-Projects-2026-11-01-before-techno01/DELICATE PLAIN"
# The same reference set as `tvai project` (PROJ_REFERENCE): DELICATE PLAIN, the template, is device-made and
# holds the sample-mapping key the Subtracks drum set needs.
DEVICE_GLOBS = ["backups/card/User-Projects-2026-11-01/*", "backups/card/*-device-*",
                "backups/card/User-Projects-2026-11-01-before-techno01/DELICATE PLAIN"]
EVENT = re.compile(rb"^/project/data/sequences/(\d+)/data/events/(\d+)/data/group/some$")


def main():
    failed = []

    def result(name, ok, detail):
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
        if not ok:
            failed.append(name)

    toy = {"tracks": {"1": {}, "2": {}, "3": {}},
           "patterns": [{"id": "A01", "tracks": {"1": {"trigs": "1"}, "3": {"trigs": "1 2 3"}}},
                        {"id": "A02", "tracks": {"1": {"trigs": "1 5"}, "2": {"trigs": "1"}, "3": {"trigs": "4"}}},
                        {"id": "A03", "tracks": {"2": {"trigs": "1 2 3", "sample": "x.wav"}}}]}
    _, src = sound_spec(toy)
    over, src2 = sound_spec({**toy, "sound_from": "A01"})
    ok = (src == {"1": "A02", "2": "A02", "3": "A02"} and src2 == {"1": "A01", "2": "A03", "3": "A01"}
          and "sample" not in over["patterns"][0]["tracks"]["2"])
    result("pick", ok, f"fullest {src}, sound_from A01 {src2}")

    tmp = Path(tempfile.mkdtemp(prefix="check_tvproj_stage_"))
    try:
        out = tmp / "SHEET"
        r = subprocess.run([PY, "tools/tvproj_build.py", str(SPEC), str(TEMPLATE), str(out), "--stage", "sound"],
                           cwd=ROOT, capture_output=True, text=True)
        result("build", r.returncode == 0, f"exit {r.returncode}")
        if r.returncode:
            print(r.stdout[-2000:], r.stderr[-2000:], sep="\n")
            return finish(failed)

        kv = load(str(out), b"")
        pats = sorted({int(m[1]) for k in kv for m in [re.match(rb"/project/data/patterns/(\d+)/", k)] if m})
        trig_seqs = sorted({int(m[1]) for k in kv for m in [EVENT.match(k)] if m})
        result("one", pats == [0] and all(s < 16 for s in trig_seqs),
               f"patterns {pats}, sequences with trigs {trig_seqs}")

        plan = json.loads(Path(str(out) + ".plan.json").read_text())
        spec = tomllib.loads(SPEC.read_text())
        by_id = {p["id"]: p for p in spec["patterns"]}
        bad = []
        for n, pid in plan["sources"].items():
            want = sorted(int(t.split(":")[0].split("v")[0]) for t in by_id[pid]["tracks"][n]["trigs"].split())
            got = sorted(int.from_bytes(kv[k], "little") + 1 for k in kv
                         for m in [EVENT.match(k)] if m and int(m[1]) == int(n) - 1)
            if want != got:
                bad.append(f"T{n} want {want} got {got}")
        result("trigs", plan.get("stage") == "sound" and plan["sources"] and not bad,
               f"{len(plan['sources'])} tracks from {sorted(set(plan['sources'].values()))}; {bad or 'all equal'}")

        devices = sorted(p for g in DEVICE_GLOBS for p in glob.glob(str(ROOT / g)) if Path(p).is_dir())
        r = subprocess.run([PY, "tools/tvproj_check.py", str(out), *devices], cwd=ROOT, capture_output=True, text=True)
        last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
        result("check", r.returncode == 0 and "RESULT PASS" in last, f"{len(devices)} device copies: {last}")
        return finish(failed)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def finish(failed):
    print("RESULT", "FAIL" if failed else "PASS", f"(failed: {', '.join(failed) if failed else 'none'})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
