#!/usr/bin/env python3
"""Regression test for the OS 1.5.0 (packed) writers in tools/tvproj.py and tools/build_rap_beat.py. No card.

    vendor/rocksdb/.venv/bin/python tests/check_tvproj_packed_write.py

Needs the local device backups (git-ignored) User-Projects-20261215-1508 (HEATED WIGGLE, the user's empty OS 1.5.0
save, and six other OS 1.5.0 saves) and User-Projects-20261211-2157 (the first three OS 1.5.0 saves).

1. round trip: every packed event in the OS 1.5.0 saves re-packs to its own bytes (pack_event), and every sample
               mapping re-packs unchanged (repack_mapping_samples with no change).
2. build:      build_rap_beat on HEATED WIGGLE: the source folder is unchanged; every sample decodes to a path under
               User/Wav Files/ with no macOS `._` file; T1 and T2 point at their samples; the drum-set zones hold
               exactly the planned samples and the rest stay empty; every track's events equal the plan (step,
               note, velocity, tick with micro timing); each event id sits in its own tick list only; T4 choke
               group A on subtracks 1 and 2 stored as in the user's save (index 160 and 161 = 1.0, no others).
3. check:      tools/tvproj_check.py PASS for the build against the OS 1.5.0 saves; FAIL when a sample value is
               corrupted (length byte wrong).
4. refuse:     the packed writers refuse an OS 1.4.x project.
"""
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import needs

needs.paths(needs.VENV, "backups/card/User-Projects-20261215-1508", "backups/card/User-Projects-20261211-2157")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_rap_beat as rb  # noqa: E402
from tvproj import (D, Project, pack_event, repack_mapping_samples, seq_id_for, unpack_event,  # noqa: E402
                    unpack_ids, unpack_mapping)

BK = ROOT / "backups/card/User-Projects-20261215-1508"
SRC = BK / "HEATED WIGGLE"
SAVES = [SRC] + [BK / n for n in ("111 KICK HATS", "111 LAYERED KIT 5PAT", "120 DRY HATS", "126 CHEAP TOY PERC",
                                   "126 DRY KIT CHORD WAVE", "136 HATS CYMBAL GRAINER")]
OLD_BK = ROOT / "backups/card/User-Projects-20261211-2157"
SAVES += [OLD_BK / n for n in ("CONFIDENT TRANSITION", "GRAINY GLORIFICATION", "INHOSPITABLE HINT")]
LEGACY = ROOT / "backups/card/User-Projects-20261215-1508/126 DRY KIT SOUNDS"
PY = str(ROOT / "vendor/rocksdb/.venv/bin/python")
fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f": {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)


def digest(folder):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(folder).iterdir())}


def copy(src, tmp):
    dst = Path(tmp) / src.name
    shutil.copytree(src, dst)
    return dst


def main():
    tmp = tempfile.mkdtemp()
    try:
        run(tmp)
    finally:
        shutil.rmtree(tmp)
    print(f"{'FAIL' if fails else 'PASS'}: {len(fails)} failed")
    sys.exit(1 if fails else 0)


def run(tmp):
    # 1. round trip
    n_ev = n_map = bad_ev = bad_map = 0
    for s in SAVES:
        with Project(copy(s, tmp + "/rt")) as p:
            for k in p.keys(D + b"sequences/"):
                if re.match(rb".*/events/\d+$", k):
                    try:
                        step, pitch, vel, tick = unpack_event(p.db[k])
                    except ValueError:
                        continue  # the undecoded six-byte shape (docs/findings.md, 2026-12-15)
                    n_ev += 1
                    bad_ev += pack_event(step, pitch, vel, tick) != p.db[k]
            for k in p.keys(D + b"sample_mappings/"):
                if re.match(rb".*/sample_mappings/\d+$", k):
                    n_map += 1
                    bad_map += repack_mapping_samples(p.db[k], {}) != p.db[k]
        shutil.rmtree(tmp + "/rt")
    check(f"round trip: {n_ev} events re-pack to their bytes", n_ev > 300 and bad_ev == 0, f"{bad_ev} differ")
    check(f"round trip: {n_map} mappings re-pack unchanged", n_map > 10 and bad_map == 0, f"{bad_map} differ")

    # 2. build
    before = digest(SRC)
    out = Path(tmp) / "BUILD"
    rb.build(SRC, out)
    check("build: source folder unchanged", digest(SRC) == before)
    with Project(out) as p:
        samples = p.samples()
        check("build: every sample under User/Wav Files/, no ._ file",
              all(v.startswith("User/Wav Files/") and "/._" not in v for v in samples.values())
              and len(samples) == 2 + len(rb.T3_ZONES) + len(rb.T4_ZONES), str(samples))
        for t, path in ((1, rb.KICK), (2, rb.BASS)):
            sid = int(p.node_params(0, t * 100 + 4).get(7, -1))
            check(f"build: T{t} Single Player plays {path.rsplit('/', 1)[1]}", samples.get(sid) == path, str(sid))
        maps = p.mappings()
        for t, zones in ((3, rb.T3_ZONES), (4, rb.T4_ZONES)):
            mid = int(p.node_params(0, t * 100 + 4)[168])
            got = {n: samples.get(s) for n, s in maps[mid]["zones"] if s}
            check(f"build: T{t} drum set {mid} zones", got == zones, str(got))
        for t, trigs in rb.TRIGS.items():
            sid = seq_id_for(0, t)
            base = D + b"sequences/%05d/data/" % sid
            ev = {int(m[1]): unpack_event(p.db[k]) for k in p.keys(base + b"events/")
                  if (m := re.match(rb".*/events/(\d+)$", k))}
            want = sorted((s, n, rb.vel(v), (s - 1) * 120 + mt) for s, n, v, mt in trigs)
            check(f"build: T{t} events as planned ({len(want)})", sorted(ev.values()) == want)
            listed = {}
            for k in p.keys(base + b"ticks/"):
                if (m := re.match(rb".*/ticks/(\d+)$", k)):
                    for i in unpack_ids(p.db[k]):
                        listed.setdefault(i, []).append(int(m[1]))
            check(f"build: T{t} each event in its own tick only",
                  all(listed.get(i) == [e[3]] for i, e in ev.items()) and set(listed) == set(ev))
        node = p.node_params(0, 404)
        check("build: T4 choke A on subtracks 1 and 2, as the user's save stores it",
              p.read_choke(0, 4) == {"a": [1, 2], "b": []} and node.get(160) == 1.0 and node.get(161) == 1.0
              and not any(i in node for i in range(162, 168)), str(p.read_choke(0, 4)))
        check("build: T2 notes 3 steps long", p.get(D + b"sequences/00001/data/default_note_duration")
              == (360).to_bytes(4, "little"))

    # 3. check
    refs = [str(s) for s in SAVES]
    r = subprocess.run([PY, str(ROOT / "tools/tvproj_check.py"), str(out), *refs], capture_output=True, text=True)
    check("check: PASS against the OS 1.5.0 saves", r.returncode == 0 and "RESULT PASS" in r.stdout, r.stdout[-400:])
    broken = Path(tmp) / "BROKEN"
    shutil.copytree(out, broken)
    with Project(broken) as p:
        k = D + b"samples/%010d" % 1
        p.put(k, p.db[k][:1] + b"\x7f" + p.db[k][2:])
    r = subprocess.run([PY, str(ROOT / "tools/tvproj_check.py"), str(broken), *refs], capture_output=True, text=True)
    check("check: FAIL on a corrupt sample value", r.returncode == 1 and "does not decode" in r.stdout, r.stdout[-300:])

    # 4. refuse
    with Project(copy(LEGACY, tmp + "/old")) as p:
        refused = 0
        for call in (lambda: p.packed_add_sample("User/x.wav"), lambda: p.packed_set_param(0, 104, 7, 1),
                     lambda: p.packed_ensure_sequence(0), lambda: p.packed_set_zones(0, {})):
            try:
                call()
            except SystemExit:
                refused += 1
        check("refuse: packed writers on an OS 1.4.x project", refused == 4, f"{refused} of 4")


if __name__ == "__main__":
    main()
