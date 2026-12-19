#!/usr/bin/env python3
"""Regression test for the OS 1.5.0 packed project layout (signal_flow_version 59). No card, no models.

    vendor/rocksdb/.venv/bin/python tests/check_tvproj_packed.py

Needs the local device backup (git-ignored) backups/card/User-Projects-20261211-2157: CONFIDENT TRANSITION,
GRAINY GLORIFICATION and INHOSPITABLE HINT, the user's first OS 1.5.0 saves (docs/findings.md, 2026-12-11 late).

1. decode:  every packed event, tick, sample and sample mapping in the three saves decodes; every tick re-packs to
            its own bytes; every event id sits in exactly the tick list of its own tick.
2. summary: CONFIDENT TRANSITION A01 reads as found by hand: trig counts 4 10 8 34 0 0 6 2 on T1 to T8, T1 to T5
            and T8 Subtracks, T7 Wavefinder, T1 the Dry Accurate kick four on the floor, T8 the "New" drum set
            with Voc Verk Csus4 on notes 60 and 62.
3. arrange: a plan with drops on T3 and T4 exits 0; the source folder is unchanged on disk; in the build, A01
            (pattern, kit 0, sequences 0 to 15) is byte-identical to the source; every section holds the trigs
            it should; ticks still match events after the drops; no event modifier is left without its event,
            and the modifiers of trigs that stay are kept.
4. check:   tools/tvproj_check.py PASS for the build against the OS 1.5.0 saves; FAIL (no reference in its
            layout) when given only OS 1.4.x saves.
5. refuse:  writers that build OS 1.4.x keys (add_note, set_param, add_sample, add_drumset) refuse a packed copy.
"""
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import needs

needs.paths(needs.VENV,
            "backups/card/User-Projects-20261211-2157",
            "backups/card/User-Projects-20261102-1911/CHARGING GREATCOAT")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from tvproj import D, Project, pack_ids, seq_id_for, unpack_event, unpack_ids  # noqa: E402
from tvproj_arrange import track_events  # noqa: E402
import tvproj_arrange_pattern as tap  # noqa: E402
import tvproj_pattern as tp  # noqa: E402

BK = ROOT / "backups/card/User-Projects-20261211-2157"
SRC = BK / "CONFIDENT TRANSITION"
SAVES = [SRC, BK / "GRAINY GLORIFICATION", BK / "INHOSPITABLE HINT"]
OLD = ROOT / "backups/card/User-Projects-20261102-1911/CHARGING GREATCOAT"
PY = str(ROOT / "vendor/rocksdb/.venv/bin/python")
PLAN = {"name": "CT TEST", "source": "A01", "sections": [
    {"label": "INTRO", "bars": 16, "play": [4, 8], "drop": {"4": [65]}},
    {"label": "BREAK", "bars": 8, "play": [3, 4, 7, 8], "drop": {"3": [62], "4": [65]}},
    {"label": "DROP", "bars": 32, "play": [1, 2, 3, 4, 7, 8]}]}
fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f": {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)


def digest(folder):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(folder).iterdir())}


def ticks_consistent(p):
    """Problems: an event not in its tick's list, an id listed under a tick it does not sit on or not at all."""
    bad = []
    for k in list(p.keys(D + b"sequences/")):
        m = re.match(rb".*/sequences/(\d+)/data/events/(\d{10})$", k)
        if m:
            sid, eid = int(m[1]), int(m[2])
            tick = unpack_event(p.db[k])[3]
            t = D + b"sequences/%05d/data/ticks/%010d" % (sid, tick)
            if t not in p.db or eid not in unpack_ids(p.db[t]):
                bad.append(f"seq {sid} event {eid} not in tick {tick}")
        m = re.match(rb".*/sequences/(\d+)/data/ticks/(\d{10})$", k)
        if m:
            sid, tick = int(m[1]), int(m[2])
            for eid in unpack_ids(p.db[k]):
                e = D + b"sequences/%05d/data/events/%010d" % (sid, eid)
                if e not in p.db or unpack_event(p.db[e])[3] != tick:
                    bad.append(f"seq {sid} tick {tick} lists event {eid}, which is not there")
    return bad


def open_ro(src):
    return tp.open_copy(src)


# 1. decode
for save in SAVES:
    p, tmp = open_ro(save)
    try:
        n_ev = n_tick = 0
        errors = []
        repack = True
        for k in list(p.keys(D + b"sequences/")):
            try:
                if re.match(rb".*/data/events/\d{10}$", k):
                    unpack_event(p.db[k])
                    n_ev += 1
                elif re.match(rb".*/data/ticks/\d{10}$", k):
                    repack &= pack_ids(unpack_ids(p.db[k])) == p.db[k]
                    n_tick += 1
            except ValueError as e:
                errors.append(str(e))
        try:
            samples, mappings = p.samples(), p.mappings()
        except ValueError as e:
            samples, mappings = {}, {}
            errors.append(str(e))
        check(f"decode {save.name}: {n_ev} events, {n_tick} ticks, {len(samples)} samples, {len(mappings)} mappings",
              p.packed and not errors and n_ev > 0 and repack and samples and mappings, "; ".join(errors[:3]))
        bad = ticks_consistent(p)
        check(f"decode {save.name}: ticks match events", not bad, "; ".join(bad[:3]))
    finally:
        p.close()
        shutil.rmtree(tmp)

# 2. summary
p, tmp = open_ro(SRC)
try:
    s = tp.summarise(p, 0)
finally:
    p.close()
    shutil.rmtree(tmp)
t = {x["n"]: x for x in s["tracks"]}
counts = [len(t[n]["trigs"]) for n in range(1, 9)]
check("summary: trig counts T1 to T8", counts == [4, 10, 8, 34, 0, 0, 6, 2], str(counts))
check("summary: machines", [t[n]["machine"] for n in range(1, 9)] ==
      ["Subtracks"] * 5 + ["none", "Wavefinder", "Subtracks"], str([t[n]["machine"] for n in range(1, 9)]))
kick = [v for v in t[1]["voices"] if v["trigs"]]
check("summary: T1 Dry Accurate kick, four on the floor", t[1]["sound"] == "Dry Accurate" and len(kick) == 1 and
      kick[0]["sample"].endswith("1_Kick_DryAccurate.wav") and kick[0]["rhythm"] == "four on the floor", str(kick))
voc = {v["note"]: v["sample"].rsplit("/", 1)[-1] for v in t[8]["voices"] if v["trigs"]}
check("summary: T8 New with Voc Verk Csus4", t[8]["sound"] == "New" and
      voc == {60: "Voc Verk Csus4.wav", 62: "Voc Verk Csus4.wav"}, str(voc))

# 3. arrange
work = Path(tempfile.mkdtemp(prefix="ctpacked-"))
dest = work / "CT TEST"
before = digest(SRC)
try:
    d, out = tap.arrange_pattern(SRC, PLAN, dest)
    ok = True
except SystemExit as e:
    ok, out = False, str(e)
check("arrange: exits 0", ok, str(out))
check("arrange: source folder unchanged", digest(SRC) == before)
if ok:
    src_kv, tmp = {}, None
    p, tmp = open_ro(SRC)
    try:
        src_events = {n: track_events(p, seq_id_for(0, n)) for n in range(1, 17)}
        src_mods = {n: {k: p.db[k] for k in p.keys(D + b"sequences/%05d/data/event_modifiers/" % seq_id_for(0, n))}
                    for n in range(1, 17)}
        for pre in [D + b"patterns/00000/", D + b"kits/00000/"] + [D + b"sequences/%05d/" % s for s in range(16)]:
            src_kv.update({k: p.db[k] for k in p.keys(pre)})
    finally:
        p.close()
        shutil.rmtree(tmp)
    p, tmp = open_ro(dest)
    try:
        got_kv = {}
        for pre in [D + b"patterns/00000/", D + b"kits/00000/"] + [D + b"sequences/%05d/" % s for s in range(16)]:
            got_kv.update({k: p.db[k] for k in p.keys(pre)})
        check(f"arrange: A01 byte-identical in the build ({len(src_kv)} keys)", got_kv == src_kv)
        wrong = []
        for sec, i in zip(PLAN["sections"], tap.targets(PLAN)):
            for n in range(1, 17):
                drop = set(sec.get("drop", {}).get(str(n), []))
                want = sorted((st, no, ve) for st, no, ve, _ in src_events[n].values()
                              if n in sec["play"] and no not in drop)
                got = sorted((st, no, ve) for st, no, ve, _ in track_events(p, seq_id_for(i, n)).values())
                if got != want:
                    wrong.append(f"{tp.pattern_name(i)} T{n}")
        check("arrange: section trigs (play and drop)", not wrong, ", ".join(wrong[:5]))
        bad = ticks_consistent(p)
        check("arrange: ticks match events after the drops", not bad, "; ".join(bad[:3]))
        orphans, lost = [], []
        for sec, i in zip(PLAN["sections"], tap.targets(PLAN)):
            for n in range(1, 17):
                sid = seq_id_for(i, n)
                ev = track_events(p, sid)
                for k in p.keys(D + b"sequences/%05d/data/event_modifiers/" % sid):
                    m = re.match(rb".*/event_modifiers/(\d{10})$", k)
                    if m and int(m[1]) not in ev:
                        orphans.append(f"{tp.pattern_name(i)} T{n} {int(m[1])}")
                for k, v in src_mods[n].items():
                    eid = int(k.rsplit(b"/", 1)[1])
                    k2 = D + b"sequences/%05d/data/event_modifiers/%010d" % (sid, eid)
                    if eid in ev and p.db.get(k2) != v:
                        lost.append(f"{tp.pattern_name(i)} T{n} {eid}")
        check("arrange: no orphan event modifiers", not orphans, ", ".join(orphans[:5]))
        check("arrange: modifiers of kept trigs kept", not lost, ", ".join(lost[:5]))
    finally:
        p.close()
        shutil.rmtree(tmp)

    # 4. check
    r = subprocess.run([PY, str(ROOT / "tools/tvproj_check.py"), str(dest)] + [str(x) for x in SAVES],
                       capture_output=True, text=True)
    check("check: PASS against the OS 1.5.0 saves", r.returncode == 0 and "RESULT PASS" in r.stdout, r.stdout[-400:])
    r = subprocess.run([PY, str(ROOT / "tools/tvproj_check.py"), str(dest), str(OLD)], capture_output=True, text=True)
    check("check: FAIL with only OS 1.4.x references", r.returncode == 1 and "no device-made project" in r.stdout,
          r.stdout[-300:])

# 5. refuse
copy = work / "refuse"
shutil.copytree(SRC, copy)
with Project(copy) as p:
    for name, call in [("add_note", lambda: p.add_note(0, 5, 1)), ("set_param", lambda: p.set_param(0, 504, 0, 0)),
                       ("add_sample", lambda: p.add_sample("x.wav")),
                       ("add_drumset", lambda: p.add_drumset("X", [None] * 8))]:
        try:
            call()
            refused = False
        except SystemExit as e:
            refused = "OS 1.5.0" in str(e)
        check(f"refuse: {name} on a packed copy", refused)
shutil.rmtree(work)

print("RESULT", "FAIL" if fails else "PASS", f"(failed: {', '.join(fails) or 'none'})")
sys.exit(1 if fails else 0)
