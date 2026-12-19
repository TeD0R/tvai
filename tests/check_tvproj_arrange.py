#!/usr/bin/env python3
"""Regression test for tools/tvproj_arrange.py (Stage 2 fallback: one pattern per section). No card, no models.

    vendor/rocksdb/.venv/bin/python tests/check_tvproj_arrange.py

The sound sheet is built from specs/dub_techno_01.toml (--stage sound), then a user tweak is simulated in its
A01 kit (T1 insert FX 1, node 105, parameter 3 = 0.375) as if shaped on the device and saved.

1. arrange: exit 0 into a new temporary folder.
2. kits:    every section's kit equals the tweaked A01 kit key for key (the tweak included).
3. trigs:   every section's trig steps per track equal the spec's.
4. source:  the sound-sheet folder is unchanged (key for key).
5. check:   tools/tvproj_check.py PASS against the device-made copies (the tvai reference set).
6. override: with `override = true` the spec's A06 T7 LEV 127 is written, A06's kit then differs from A01's
            only in T7's mix node (707), and the plan file lists it as written.
7. refuse:  an existing destination is refused and left as it was.
8. named skip: A06 T5 [amp] dec 40 and [fx1] saturator delay TIME 24 without override: A06's kit equals A01's,
            and the plan lists the entry as skipped.
9. named override: the same with `override = true`, on a sheet whose T5 FX1 holds dirtshaper (id 13) with a value
            at index 3: A06 differs from A01 only in nodes 504 and 505, reads back amp.dec 40 and saturator delay
            TIME 24, index 3 is gone (a new machine starts from an empty slot), and tvproj_check passes.
10. named refuse: [amp] on a track the saved kit holds as Subtracks is refused and no folder is left.
11. sheet trigs: the user adds a chord trig on step 10 of the saved A01 (T6). With the default `--trigs sheet`
            every section that plays T6 has it, variants included (a variant is a difference from the sheet's
            part); with `sheet = false` on A02 T6 that section has the spec's T6 exactly; with `--trigs spec` no
            section has it.
12. variant merge: the user locks, nudges, re-pitches, deletes and adds hats (T2) in A01; A07 (full part) equals
            the saved track, A03 and A06 (variants) equal values worked out by hand (see variant_merge), the
            deleted trig's step lock is gone in A06, and tvproj_check passes.
"""
import glob
import json
import re
import shutil
import struct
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
from tvproj import Project  # noqa: E402
from tvproj_build import parse_trigs, pattern_index, sound_spec  # noqa: E402
from tvproj_diff import load  # noqa: E402

SPEC = ROOT / "specs/dub_techno_01.toml"
TEMPLATE = ROOT / "backups/card/User-Projects-2026-11-01-before-techno01/DELICATE PLAIN"
DEVICE_GLOBS = ["backups/card/User-Projects-2026-11-01/*", "backups/card/*-device-*",
                "backups/card/User-Projects-2026-11-01-before-techno01/DELICATE PLAIN"]
EVENT = re.compile(rb"^/project/data/sequences/(\d+)/data/events/(\d+)/data/group/some$")
KIT = re.compile(rb"^/project/data/kits/(\d{5})(/data/presets/.*)$")


def run(args):
    return subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True)


def kits(kv):
    out = {}
    for k, v in kv.items():
        m = KIT.match(k)
        if m:
            out.setdefault(int(m[1]), {})[m[2]] = v
    return out


def main():
    failed = []

    def result(name, ok, detail):
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
        if not ok:
            failed.append(name)

    tmp = Path(tempfile.mkdtemp(prefix="check_tvproj_arrange_"))
    try:
        sheet, out = tmp / "SHEET", tmp / "ARR"
        r = run(["tools/tvproj_build.py", str(SPEC), str(TEMPLATE), str(sheet), "--stage", "sound"])
        if r.returncode:
            print(r.stdout[-2000:], r.stderr[-2000:], sep="\n")
            result("arrange", False, "sound sheet build failed")
            return finish(failed)
        with Project(sheet) as p:
            p.set_param(0, 105, 3, 0.375)
        before = load(str(sheet), b"")

        r = run(["tools/tvproj_arrange.py", str(sheet), str(SPEC), str(out)])
        result("arrange", r.returncode == 0, f"exit {r.returncode}")
        if r.returncode:
            print(r.stdout[-2000:], r.stderr[-2000:], sep="\n")
            return finish(failed)
        kv = load(str(out), b"")
        spec = tomllib.loads(SPEC.read_text())
        ids = [pattern_index(p["id"]) for p in spec["patterns"]]

        k = kits(kv)
        tweak = b"/data/presets/00105/data/parameters/00003/data/data"
        bad = [i for i in ids if k.get(i) != k[0]]
        result("kits", not bad and tweak in k[0], f"{len(ids)} sections, kits differing from A01 {bad or 'none'}, "
                                                   f"tweak in A01 {tweak in k[0]}")

        got = {}
        for key, v in kv.items():
            m = EVENT.match(key)
            if m:
                sid = int(m[1])
                got.setdefault((sid // 16, sid % 16 + 1), []).append(int.from_bytes(v, "little") + 1)
        want = {}
        for p in spec["patterns"]:
            for n, t in p.get("tracks", {}).items():
                steps = [int(x.split(":")[0].split("v")[0]) for x in t.get("trigs", "").split()]
                if steps:
                    want[(pattern_index(p["id"]), int(n))] = sorted(steps)
        diff = sorted(set(want) ^ {x for x in got}) + [x for x in want if x in got and sorted(got[x]) != want[x]]
        result("trigs", not diff, f"{len(want)} pattern tracks with trigs; mismatches {diff[:5] or 'none'}")

        after = load(str(sheet), b"")
        result("source", after == before, f"{sum(1 for x in set(before) | set(after) if before.get(x) != after.get(x))}"
                                          " keys of the sheet changed")

        devices = sorted(p for g in DEVICE_GLOBS for p in glob.glob(str(ROOT / g)) if Path(p).is_dir())
        r = run(["tools/tvproj_check.py", str(out), *devices])
        last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
        result("check", r.returncode == 0 and "RESULT PASS" in last, f"{len(devices)} device copies: {last}")

        # 6. override: only A06 T7 opts in, so A06's kit differs from A01's in node 707 only.
        text = SPEC.read_text().replace('trigs = "1"\nlength = 64\nlev = 127\n', 'trigs = "1"\nlength = 64\nlev = 127\noverride = true\n')
        ospec = tmp / "override.toml"
        ospec.write_text(text)
        oout = tmp / "OVR"
        r = run(["tools/tvproj_arrange.py", str(sheet), str(ospec), str(oout)])
        ok = r.returncode == 0 and text != SPEC.read_text()
        detail = f"exit {r.returncode}"
        if ok:
            ok_k = kits(load(str(oout), b""))
            nodes = {re.match(rb"/data/presets/(\d{5})", x)[1] for x in set(ok_k[5]) | set(ok_k[0])
                     if ok_k[5].get(x) != ok_k[0].get(x)}
            plan = json.loads(Path(str(oout) + ".plan.json").read_text())
            ok = nodes == {b"00707"} and plan["written"] == ["A06 T7 LEV 127 SND3 70"]
            detail += f", A06 nodes differing from A01 {sorted(nodes)}, written {plan['written']}"
        result("override", ok, detail)

        # 8 to 10: named pages and insert FX.
        named = 'trigs = "3:57v150 11:57v150"\n'
        assert SPEC.read_text().count(named) == 1
        amp_fx = '[patterns.tracks.5.amp]\ndec = 40\n[patterns.tracks.5.fx1]\nmachine = "saturator delay"\ntime = 24\n'
        nspec, ospec2 = tmp / "named.toml", tmp / "named_override.toml"
        nspec.write_text(SPEC.read_text().replace(named, named + amp_fx))
        ospec2.write_text(SPEC.read_text().replace(named, named + "override = true\n" + amp_fx))
        nout = tmp / "NAMED"
        r = run(["tools/tvproj_arrange.py", str(sheet), str(nspec), str(nout)])
        detail = f"exit {r.returncode}"
        ok = r.returncode == 0
        if ok:
            nk = kits(load(str(nout), b""))
            plan = json.loads(Path(str(nout) + ".plan.json").read_text())
            want = "A06 T5 amp.dec 40 fx1 saturator delay(time 24)"
            ok = nk[5] == nk[0] and want in plan["skipped"] and not plan["written"]
            detail += f", A06 kit equals A01 {nk[5] == nk[0]}, skipped has it {want in plan['skipped']}"
        else:
            print(r.stdout[-2000:], r.stderr[-2000:], sep="\n")
        result("named skip", ok, detail)

        sheet2 = tmp / "SHEET2"
        shutil.copytree(sheet, sheet2)
        with Project(sheet2) as p:
            p.set_param(0, 505, 0, 13.0)
            p.set_param(0, 505, 3, 0.5)
        oout2 = tmp / "NAMED_OVR"
        r = run(["tools/tvproj_arrange.py", str(sheet2), str(ospec2), str(oout2)])
        detail = f"exit {r.returncode}"
        ok = r.returncode == 0
        if ok:
            ok_k = kits(load(str(oout2), b""))
            nodes = {re.match(rb"/data/presets/(\d{5})", x)[1] for x in set(ok_k[5]) | set(ok_k[0])
                     if ok_k[5].get(x) != ok_k[0].get(x)}
            idx3 = b"/data/presets/00505/data/parameters/00003/data/data"
            with Project(oout2) as p:
                got = p.read_named(5, 5)
            r2 = run(["tools/tvproj_check.py", str(oout2), *sorted(p for g in DEVICE_GLOBS
                                                                  for p in glob.glob(str(ROOT / g)) if Path(p).is_dir())])
            ok = (nodes == {b"00504", b"00505"} and got["single"].get("amp.dec") == 40
                  and got["fx1"] == ("saturator delay", {"time": 24}) and idx3 not in ok_k[5] and idx3 in ok_k[0]
                  and r2.returncode == 0)
            detail += (f", A06 nodes differing {sorted(nodes)}, amp.dec {got['single'].get('amp.dec')}, "
                       f"fx1 {got['fx1']}, old index 3 cleared {idx3 not in ok_k[5]}, check exit {r2.returncode}")
        else:
            print(r.stdout[-2000:], r.stderr[-2000:], sep="\n")
        result("named override", ok, detail)

        sheet3 = tmp / "SHEET3"
        shutil.copytree(sheet, sheet3)
        with Project(sheet3) as p:
            p.set_param(0, 504, 0, 2.0)  # the user turned T5 into Subtracks
        rout3 = tmp / "NAMED_REFUSE"
        r = run(["tools/tvproj_arrange.py", str(sheet3), str(ospec2), str(rout3)])
        result("named refuse", r.returncode != 0 and "Single Player" in r.stderr + r.stdout and not rout3.exists(),
               f"exit {r.returncode}, folder left {rout3.exists()}")

        # 11. the user's pattern edit in A01 reaches the sections that play the full part (T6, the chord: two
        # sections play the sheet's rhythm, five play variants).
        N, EXTRA = 6, 10
        sheet4 = tmp / "SHEET4"
        shutil.copytree(sheet, sheet4)
        with Project(sheet4) as p:
            p.add_note(0, N, EXTRA, 60)
        base = sound_spec(spec)[0]["patterns"][0]

        def shape(entry, steps):
            return sorted(parse_trigs(entry.get("trigs", ""), 60)), entry.get("length", steps)
        full = shape(base["tracks"][str(N)], base.get("steps", 16))
        plays = [p for p in spec["patterns"] if str(N) in p.get("tracks", {})]
        same = [p["id"] for p in plays if shape(p["tracks"][str(N)], p.get("steps", 16)) == full]
        other = [p["id"] for p in plays if p["id"] not in same]
        ws = {p["id"]: sorted(x[0] for x in parse_trigs(p["tracks"][str(N)]["trigs"], 60)) for p in plays}

        def steps_of(folder):
            out = {}
            for key, v in load(str(folder), b"").items():
                m = EVENT.match(key)
                if m and int(m[1]) % 16 == N - 1:
                    out.setdefault(int(m[1]) // 16, []).append(int.from_bytes(v, "little") + 1)
            return {i: sorted(x) for i, x in out.items()}
        optout = 'trigs = "3:60v170"\nsnd2 = 50\n'  # A02 T6, one chord stab
        assert SPEC.read_text().count(optout) == 1 and all(EXTRA not in x for x in ws.values())
        ospec3 = tmp / "sheet_false.toml"
        ospec3.write_text(SPEC.read_text().replace(optout, optout + "sheet = false\n"))
        res = {}
        for mode, sp in (("sheet", SPEC), ("spec", SPEC), ("sheet", ospec3)):
            o = tmp / f"T_{mode}_{sp.stem}"
            r = run(["tools/tvproj_arrange.py", str(sheet4), str(sp), str(o), "--trigs", mode])
            res[(mode, sp)] = (r.returncode, steps_of(o) if r.returncode == 0 else {})
        got_s, got_o = res[("sheet", SPEC)], res[("sheet", ospec3)]
        sheet_ok = got_s[0] == 0 and all(got_s[1].get(pattern_index(x)) == sorted(ws[x] + [EXTRA]) for x in same + other)
        spec_ok = (res[("spec", SPEC)][0] == 0
                   and all(res[("spec", SPEC)][1].get(pattern_index(x)) == ws[x] for x in same + other))
        optout_ok = got_o[0] == 0 and all(got_o[1].get(pattern_index(x)) ==
                                          (ws[x] if x == "A02" else sorted(ws[x] + [EXTRA])) for x in same + other)
        result("sheet trigs", bool(same) and bool(other) and sheet_ok and spec_ok and optout_ok,
               f"T{N}: {len(same)} sections play the sheet's part ({', '.join(same)}), {len(other)} variants "
               f"({', '.join(other)}); the added trig in every section {sheet_ok}, spec mode {spec_ok}, "
               f"A02 sheet = false keeps the spec {optout_ok}")

        # 12. variant merge: edits of every kind on the saved A01 hats (T2) reach the variants as differences.
        result("variant merge", *variant_merge(tmp, sheet, spec))

        # 13. orphan modifiers: a variant that drops the only locked trig leaves no orphan or empty modifier.
        result("orphan modifiers", *orphan_modifiers(tmp, sheet))

        marker = out / "IDENTITY"
        stamp = marker.read_bytes()
        r = run(["tools/tvproj_arrange.py", str(sheet), str(SPEC), str(out)])
        result("refuse", r.returncode != 0 and marker.read_bytes() == stamp,
               f"exit {r.returncode}, existing folder kept {marker.read_bytes() == stamp}")
        return finish(failed)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


GM = b"/project/data/sequences/%05d/data/group_modifiers/%05d/"
NONE_FIELDS = (b"chance", b"condition", b"plock_bpm", b"plock_chance", b"plock_duration", b"plock_note",
               b"plock_quantization_depth", b"plock_quantization_grid", b"plock_repeat_enabled",
               b"plock_repeat_euclid_density", b"plock_repeat_euclid_length", b"plock_repeat_time",
               b"plock_repeat_velocity")


def step_vel_lock(p, sid, step, byte):
    """A velocity lock on one step, key for key as GEOLOGIC SOUFFLE (device save 19:49) holds VEL 127 on T1 step 1."""
    g = GM % (sid, step - 1)
    for f in NONE_FIELDS:
        p.put(g + b"data/" + f + b"/none")
    v = g + b"data/plock_velocity/some/"
    for k, val in [(v + b"data/unlock_condition/data/tag", b"NextEvent"),
                   (v + b"data/unlock_condition/tag", b"UnlockConditionV2"),
                   (v + b"data/value/data/data", struct.pack("<f", byte / 255)),
                   (v + b"data/value/data/tag", b"Constant"), (v + b"data/value/tag", b"ParameterLockValueV1"),
                   (v + b"tag", b"ParameterLockDataV1"), (g + b"data/plocks_by_destination", b""),
                   (g + b"tag", b"ModifiersV1")]:
        p.put(k, val)


def playing(kv, sid):
    """{(step, note): (velocity byte as it plays, tick)} of one sequence, read from raw keys: a step velocity lock,
    else the event byte, else 201."""
    P = b"/project/data/sequences/%05d/data/" % sid
    out = {}
    for k, v in kv.items():
        m = re.match(re.escape(P) + rb"events/(\d{10})/data/group/some$", k)
        if not m:
            continue
        e = P + b"events/" + m[1] + b"/data/"
        step = int.from_bytes(v, "little") + 1
        lock = kv.get(GM % (sid, step - 1) + b"data/plock_velocity/some/data/value/data/data")
        vel = round(struct.unpack("<f", lock)[0] * 255) if lock else kv.get(e + b"data/data/data/data/velocity/some",
                                                                            bytes([201]))[0]
        out[(step, kv[e + b"data/data/data/data/pitch/some"][0])] = (vel, struct.unpack("<I", kv[e + b"schedule"])[0])
    return out


def variant_merge(tmp, sheet, spec):
    """The user edits the saved A01 hats (T2, built from A07): step 3 VEL locked to byte 140, step 11 nudged 5 ticks
    late, step 13 changed from note 65 to 64, step 16 deleted, a new trig 5:67 at byte 60. Expected per section,
    worked out by hand from the spec (velocity bytes):
    A07, the full part: exactly the user's track.
    A03 (sheet minus 10 on steps 3 11 13 15, step 7 note 64 v150 -> 62 v180): 3 at 130 in the lock, 11 at 170 still
        5 ticks late, 13 on note 64 at 140, 7 a new 62 at 180, 5:67 kept, no 16.
    A06 (five shaker trigs): 3 7 11 15 on note 67 at 80 80 80 90 on the grid, 5:67 kept, step 3's lock gone with the
        trig it belonged to, 13 gone (the user's 64 counts as the sheet's 65), no 16 (the user deleted it).
    The arranged folder must also pass tvproj_check."""
    N = 2
    s5 = tmp / "SHEET5"
    shutil.copytree(sheet, s5)
    sid0 = N - 1
    with Project(s5) as p:
        P = b"/project/data/sequences/%05d/data/" % sid0
        ev = {}
        for k in p.keys(P + b"events/"):
            if k.endswith(b"/data/group/some"):
                eid = int(k.split(b"/")[-4])
                ev[(int.from_bytes(p.db[k], "little") + 1,
                    p.db[P + b"events/%010d/data/data/data/data/data/pitch/some" % eid][0])] = eid
        step_vel_lock(p, sid0, 3, 140)
        e11 = ev[(11, 62)]  # micro timing: move the event and its tick entry from 1200 to 1205
        p.put(P + b"events/%010d/data/schedule" % e11, struct.pack("<I", 1205))
        for k in list(p.keys(P + b"ticks/0000001200/")):
            del p.db[k]
        for k, v in [(b"data/events", b""), (b"data/events/%010d" % e11, b""), (b"tag", b"TickV1")]:
            p.put(P + b"ticks/0000001205/" + k, v)
        p.put(P + b"events/%010d/data/data/data/data/data/pitch/some" % ev[(13, 65)], bytes([64]))
        e16 = ev[(16, 71)]
        for k in list(p.keys(P + b"events/%010d/" % e16)):
            del p.db[k]
        for k in list(p.keys(P + b"ticks/%010d/" % (15 * 120))):
            del p.db[k]
        p.set_velocity(0, N, p.add_note(0, N, 5, 67), 60)
    user = playing(load(str(s5), b""), sid0)
    out = tmp / "MERGE"
    r = run(["tools/tvproj_arrange.py", str(s5), str(SPEC), str(out)])
    if r.returncode:
        print(r.stdout[-2000:], r.stderr[-2000:], sep="\n")
        return False, f"exit {r.returncode}"
    kv = load(str(out), b"")
    g = {i: playing(kv, i * 16 + sid0) for i in (2, 5, 6)}
    want = {6: user,
            2: {(2, 67): (90, 120), (3, 62): (130, 240), (4, 67): (120, 360), (5, 67): (60, 480), (6, 67): (90, 600),
                (7, 62): (180, 720), (8, 67): (120, 840), (10, 67): (90, 1080), (11, 62): (170, 1205),
                (12, 67): (120, 1320), (13, 64): (140, 1440), (14, 67): (90, 1560), (15, 62): (180, 1680)},
            5: {(3, 67): (80, 240), (5, 67): (60, 480), (7, 67): (80, 720), (11, 67): (80, 1200), (15, 67): (90, 1680)}}
    bad = {i: sorted(set(g[i].items()) ^ set(w.items())) for i, w in want.items() if g[i] != w}
    a06_lock = any(k.startswith(GM % (5 * 16 + sid0, 2)) for k in kv)
    devices = sorted(p for gl in DEVICE_GLOBS for p in glob.glob(str(ROOT / gl)) if Path(p).is_dir())
    r = run(["tools/tvproj_check.py", str(out), *devices])
    plan = json.loads(Path(str(out) + ".plan.json").read_text())
    ok = (not bad and not a06_lock and r.returncode == 0 and len(user) == 13
          and "A07 T2" in plan["trigs_from_sheet"] and {"A03 T2", "A06 T2"} <= set(plan["trigs_merged"]))
    return ok, (f"A07 {'as saved' if 6 not in bad else 'differs'}, A03 and A06 mismatches {bad or 'none'}, "
                f"A06 step 3 lock left {a06_lock}, check exit {r.returncode}, merged {len(plan['trigs_merged'])}")


MOD = b"/project/data/sequences/%05d/data/event_modifiers/%010d/"


def modifier(p, sid, eid, dest, lock=None):
    """One event_modifiers entry key for key as CHARGING GREATCOAT T5 holds them (device save): every field none,
    one destination node, and with `lock` a node_plocks value on parameter 561 (entry 39 there)."""
    m = MOD % (sid, eid)
    for f in NONE_FIELDS + (b"plock_velocity",):
        p.put(m + b"data/" + f + b"/none")
    d = m + b"data/plocks_by_destination/%05d/" % dest
    for k, v in [(m + b"data/plocks_by_destination", b""), (d + b"data/node_plocks", b""),
                 (d + b"tag", b"ParameterIdPlocksV1"), (m + b"tag", b"ModifiersV1")]:
        p.put(k, v)
    if lock is not None:
        n = d + b"data/node_plocks/00561/"
        for k, v in [(n + b"data/unlock_condition/data/data", b"G"),
                     (n + b"data/unlock_condition/data/tag", b"NextEventOfPitch"),
                     (n + b"data/unlock_condition/tag", b"UnlockConditionV2"),
                     (n + b"data/value/data/data", struct.pack("<f", lock)),
                     (n + b"data/value/data/tag", b"Constant"), (n + b"data/value/tag", b"ParameterLockValueV1"),
                     (n + b"tag", b"ParameterLockDataV1")]:
            p.put(k, v)


def orphan_modifiers(tmp, sheet):
    """A01 T2 gets a real lock on its first trig (A06's variant drops every sheet trig on T2) and an orphan,
    empty entry on an event id no event has. A06 T2 must keep no modifier without an event or a lock."""
    N, s6 = 2, tmp / "SHEET6"
    shutil.copytree(sheet, s6)
    sid0 = N - 1
    with Project(s6) as p:
        P = b"/project/data/sequences/%05d/data/" % sid0
        eids = sorted({int(k.split(b"/")[7]) for k in p.keys(P + b"events/")})
        modifier(p, sid0, eids[0], 204, lock=0.49)
        modifier(p, sid0, max(eids) + 50, 204)
    out = tmp / "ORPHAN"
    r = run(["tools/tvproj_arrange.py", str(s6), str(SPEC), str(out)])
    if r.returncode:
        print(r.stdout[-2000:], r.stderr[-2000:], sep="\n")
        return False, f"exit {r.returncode}"
    kv = load(str(out), b"")
    P = b"/project/data/sequences/%05d/data/" % (5 * 16 + sid0)
    ev = {k.split(b"/")[7] for k in kv if k.startswith(P + b"events/")}
    mods = {k.split(b"/")[7] for k in kv if k.startswith(P + b"event_modifiers/") and len(k.split(b"/")) > 8}
    locked = {k.split(b"/")[7] for k in kv if k.startswith(P + b"event_modifiers/") and b"/node_plocks/" in k}
    bad = sorted(mods - ev) + sorted((mods & ev) - locked)
    devices = sorted(p for gl in DEVICE_GLOBS for p in glob.glob(str(ROOT / gl)) if Path(p).is_dir())
    c = run(["tools/tvproj_check.py", str(out), *devices])
    last = c.stdout.strip().splitlines()[-1] if c.stdout.strip() else ""
    if c.returncode:
        print(c.stdout[-3000:])
    return not bad and c.returncode == 0, f"A06 T2 orphan or empty modifiers {bad or 'none'}, check: {last}"


def finish(failed):
    print("RESULT", "FAIL" if failed else "PASS", f"(failed: {', '.join(failed) if failed else 'none'})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
