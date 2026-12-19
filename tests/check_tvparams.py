#!/usr/bin/env python3
"""Regression test for tools/tvparams.py and the named writer in tools/tvproj.py. No card, no models.

    vendor/rocksdb/.venv/bin/python tests/check_tvparams.py

1. table:     no two Single Player keys share an index; every insert FX block lies inside its machine's range
              and no two machines share an index.
2. roundtrip: decode(encode(v)) == v for every scale at its ends and middle.
3. device:    the stored defaults of the device projects decode to the screen defaults the manual names
              (LFO SPD 32 is 0.75, TUNE 0 is 0.5, FADE 0 is 0.5).
4. refuse:    set_single and set_insert_fx raise without unchecked=True on keys not in CHECKED, and write nothing.
5. write:     on a scratch copy of DELICATE PLAIN, T1 made a Single Player, AMP, SRC, LFO 1 and a Saturator Delay on T1 FX1, read back
              by name, equal the screen values written.
6. check:     tools/tvproj_check.py PASS on that copy against the device-made copies.
7. readdev:   the device save of AI TECHNO 01 (A06, T1 FX1) reads back by name as Dirtshaper.
8. spec:      tools/tvproj_build.py with spec format v2 ([tracks.1.amp], [tracks.1.fx1], an A02 override of fx1):
              refused without `unchecked = true`; with it, kit 0 and kit 1 read back by name as written, and
              tools/tvproj_check.py PASS.
9. decode:    the DECODE TEST save (GEOLOGIC SOUFFLE, 19:49) reads back by name as the user set it: T1 AMP ATK 10,
              HOLD 20, DEC 64, mode AHD, LFO 1 square, TRIG, to FLTR FREQ; FX T1 Chrono Pitch and Daisy Delay, T3
              Filter Folder and Frequency Warper, T4 Low-pass Filter and Phase 98, T5 Saturator Delay TIME 24; T2
              choke A = subtracks 2 and 3, B = 6; T7 machine MIDI.
10. choke:    a spec with `choke = { a = [2, 3], b = [6] }` on a Subtracks track reads back the same in kit 0 and in
              A02's kit; choke on a Single Player track and a subtrack in two groups are refused; tvproj_check PASS.
              Also mapping compaction: the template's unused drum set (DELICATE PLAIN "AI Dub Kit 2") is gone and the
              spec's drum set is mapping 0, which every kit's T2 points at (DUB TECHNO 01 lost mapping 1 on a SAVE).
"""
import glob
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import needs

needs.paths("backups/card/User-Projects-2026-11-01",
            "backups/card/User-Projects-2026-11-01-before-techno01/DELICATE PLAIN",
            "backups/card/AI TECHNO 01-device-20261102-0234",
            "backups/card/GEOLOGIC SOUFFLE-device-20261102-1949")

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
sys.path.insert(0, str(ROOT / "tools"))
import tvparams  # noqa: E402
from tvproj import SINGLE_PLAYER, Project, clone_project  # noqa: E402

KICK = "Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/1-Bass drums/2-Synthetic/BD Hybrid Bullet.wav"
TEMPLATE = ROOT / "backups/card/User-Projects-2026-11-01-before-techno01/DELICATE PLAIN"
DEVICE_SAVE = ROOT / "backups/card/AI TECHNO 01-device-20261102-0234"
DEVICE_GLOBS = ["backups/card/User-Projects-2026-11-01/*", "backups/card/*-device-*",
                "backups/card/User-Projects-2026-11-01-before-techno01/DELICATE PLAIN"]  # tvai.py PROJ_REFERENCE
failed = []


def result(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    if not ok:
        failed.append(name)


# 1. table
idx = [i for page in tvparams.SINGLE.values() for i, _ in page.values()]
dup = sorted({i for i in idx if idx.count(i) > 1})
fx_idx = [i for m in tvparams.FX.values() for i, _ in m.values()]
fx_dup = sorted({i for i in fx_idx if fx_idx.count(i) > 1})
result("table", not dup and not fx_dup and set(tvparams.FX) == set(tvparams.FX_IDS),
       f"{len(idx)} Single Player keys, duplicates {dup}; {len(fx_idx)} FX keys, duplicates {fx_dup}")

# 2. roundtrip
cases = {"u127": [0, 64, 127], "bi128": [-64, 0, 32, 63], "scf": [-64, -14, 63], "tune": [-60, -12, 0, 60],
         "frac": [0, 0.25, 1], "d99": [0, 20, 99], "ratio": [1.5, 4.0, 20.0], "lfo_wave": list(tvparams.LFO_WAVE),
         "lfo_trig": list(tvparams.LFO_TRIG), "time128": [1, 2.67, 24, 128], "amp_mode": ["ahd"]}
bad = [(s, v, tvparams.decode(s, tvparams.encode(s, v))) for s, vs in cases.items() for v in vs
       if tvparams.decode(s, tvparams.encode(s, v)) != v]
result("roundtrip", not bad, f"{sum(map(len, cases.values()))} values, mismatches {bad}")

# 3. device defaults
dd = [tvparams.decode("bi128", 0.75), tvparams.decode("tune", 0.5), tvparams.decode("bi128", 0.5)]
result("device", dd == [32, 0, 0], f"SPD {dd[0]} TUNE {dd[1]} FADE {dd[2]} (expect 32 0 0)")

with tempfile.TemporaryDirectory() as tmp:
    d = clone_project(TEMPLATE, Path(tmp) / "PARAM TEST")
    # 4. refuse
    with Project(d) as p:
        p.clear_track_nodes(0, 1)  # T1 is Subtracks in DELICATE PLAIN; make it a Single Player as the builder does
        p.set_machine(0, 1, SINGLE_PLAYER, p.add_sample(KICK))
        before = p.node_params(0, 104)
        errs = 0
        for call in (lambda: p.set_single(0, 1, "amp", {"sus": 64}),
                     lambda: p.set_insert_fx(0, 1, 1, "saturator delay", {"fdbk": 40})):
            try:
                call()
            except ValueError:
                errs += 1
        result("refuse", errs == 2 and p.node_params(0, 104) == before and not p.node_params(0, 105),
               f"{errs} of 2 raised, node 104 unchanged, node 105 empty")
        # 5. write
        amp = {"atk": 10, "hold": 20, "dec": 64, "pan": -20}
        src = {"strt": 0.0, "end": 0.4, "tune": -12}
        lfo = {"spd": 16, "wave": "square", "mode": "one", "dep": 30}
        sat = {"time": 24, "fdbk": 40, "hpf": 30, "lpf": 90, "mix": 50}
        p.set_single(0, 1, "amp", amp, unchecked=True)
        p.set_single(0, 1, "src", src, unchecked=True)
        p.set_single(0, 1, "lfo1", lfo, unchecked=True)
        p.set_insert_fx(0, 1, 1, "saturator delay", sat, unchecked=True)
        r = p.read_named(0, 1)
    want = {**{f"amp.{k}": v for k, v in amp.items()}, **{f"src.{k}": v for k, v in src.items()},
            **{f"lfo1.{k}": v for k, v in lfo.items()}}
    got = {k: r["single"].get(k) for k in want} if r["single"] else {}
    result("write", got == want and r["fx1"] == ("saturator delay", sat),
           f"{len(want)} Single Player keys equal {got == want}; FX1 {r['fx1']}")
    # 6. check
    refs = [x for g in DEVICE_GLOBS for x in sorted(glob.glob(str(ROOT / g)))]
    c = subprocess.run([PY, str(ROOT / "tools/tvproj_check.py"), str(d), *refs], capture_output=True, text=True)
    last = (c.stdout.strip().splitlines() or ["(no output)"])[-1]
    result("check", c.returncode == 0 and "PASS" in last, f"{len(refs)} device copies: {last}")

# 7. readdev (read-only: a temporary copy)
with tempfile.TemporaryDirectory() as tmp:
    d = clone_project(DEVICE_SAVE, Path(tmp) / "DEV")
    with Project(d) as p:
        fx = p.read_named(5, 1)["fx1"]
    result("readdev", fx is not None and fx[0] == "dirtshaper", f"A06 T1 FX1 {fx}")

# 8. spec format v2 through the builder
import tomllib  # noqa: E402
import tvproj_build  # noqa: E402

SPEC = f"""
name = "PARAM SPEC TEST"
bpm = 125
[tracks.1]
machine = "single"
sample = "{KICK}"
amp = {{ atk = 0, hold = 20, dec = 40 }}
fx1 = {{ machine = "saturator delay", time = 24, fdbk = 40, mix = 30 }}
[[patterns]]
id = "A01"
[patterns.tracks.1]
trigs = "1 5 9 13"
[[patterns]]
id = "A02"
[patterns.tracks.1]
trigs = "1 5 9 13"
fx1 = {{ machine = "dirtshaper", drive = 30, mix = 64 }}
"""
with tempfile.TemporaryDirectory() as tmp:
    try:
        tvproj_build.build(tomllib.loads(SPEC), TEMPLATE, Path(tmp) / "REFUSED")
        refused = False
    except SystemExit as e:
        refused = "unchecked" in str(e)
    spec = tomllib.loads("unchecked = true\n" + SPEC)
    d = tvproj_build.build(spec, TEMPLATE, Path(tmp) / "PARAM SPEC TEST")
    with Project(d) as p:
        k0, k1 = p.read_named(0, 1), p.read_named(1, 1)
    want0 = ("saturator delay", {"time": 24, "fdbk": 40, "mix": 30})
    amp_ok = all(k0["single"].get(f"amp.{k}") == v for k, v in {"atk": 0, "hold": 20, "dec": 40}.items())
    ok = (refused and not (Path(tmp) / "REFUSED").exists() and amp_ok and k0["fx1"] == want0
          and k1["fx1"][0] == "dirtshaper" and k1["fx1"][1].get("drive") == 30 and k1["fx1"][1].get("mix") == 64
          and k1["single"].get("amp.dec") == 40)
    refs = [x for g in DEVICE_GLOBS for x in sorted(glob.glob(str(ROOT / g)))]
    c = subprocess.run([PY, str(ROOT / "tools/tvproj_check.py"), str(d), *refs], capture_output=True, text=True)
    last = (c.stdout.strip().splitlines() or ["(no output)"])[-1]
    result("spec", ok and c.returncode == 0 and "PASS" in last,
           f"refused without unchecked {refused}; kit 0 AMP {amp_ok}, FX1 {k0['fx1']}; kit 1 FX1 {k1['fx1']}; {last}")

# 9. decode the device save of DECODE TEST
GEO = ROOT / "backups/card/GEOLOGIC SOUFFLE-device-20261102-1949"
with tempfile.TemporaryDirectory() as tmp:
    d = clone_project(GEO, Path(tmp) / "GEO")
    with Project(d) as p:
        r = {t: p.read_named(0, t) for t in (1, 3, 4, 5)}
        choke = p.read_choke(0, 2)
        t7 = int(p.node_params(0, 704).get(0, -1))
    sp = r[1]["single"]
    got = [sp.get("amp.atk"), sp.get("amp.hold"), sp.get("amp.dec"), sp.get("amp.mode"), sp.get("lfo1.wave"),
           sp.get("lfo1.mode"), sp.get("lfo1.dest")]
    fx = [(t, r[t][f"fx{s_}"][0] if r[t][f"fx{s_}"] else None) for t in (1, 3, 4, 5) for s_ in (1, 2)]
    want_fx = [(1, "chrono pitch"), (1, "daisy delay"), (3, "filter folder"), (3, "frequency warper"),
               (4, "low-pass filter"), (4, "phase 98"), (5, "saturator delay"), (5, None)]
    time = r[5]["fx1"][1].get("time")
    result("decode", got == [10, 20, 64, "ahd", "square", "trig", 9] and fx == want_fx and time == 24
           and choke == {"a": [2, 3], "b": [6]} and t7 == tvparams.SRC_MACHINES["midi"],
           f"T1 {got}; FX {fx}; T5 TIME {time}; T2 choke {choke}; T7 machine {t7}")

# 10. choke through the builder
DRUMS = ["Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/6-Claps/1-Universal/CP Classic Bullet.wav",
         "Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/3-Hihats/1-Natural/HH Vinyl.wav",
         "Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/3-Hihats/1-Natural/HH Hybrid Bullet open.wav",
         "Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/7-Rimshots/RS Hybrid Bullet.wav"] * 2
CHOKE_SPEC = f"""
name = "CHOKE TEST"
bpm = 125
[tracks.1]
machine = "single"
sample = "{KICK}"
[tracks.2]
machine = "subtracks"
drumset = {{ name = "CHOKE TEST", slots = {DRUMS!r} }}
choke = {{ a = [2, 3], b = [6] }}
[[patterns]]
id = "A01"
[patterns.tracks.2]
trigs = "3:64 7:65"
[[patterns]]
id = "A02"
[patterns.tracks.2]
trigs = "3:64 7:65"
""".replace("'", '"')
with tempfile.TemporaryDirectory() as tmp:
    refused = 0
    for bad in (CHOKE_SPEC.replace("choke = { a = [2, 3], b = [6] }", "choke = { a = [2, 3], b = [3] }"),
                CHOKE_SPEC.replace('sample = "' + KICK + '"', 'sample = "' + KICK + '"\nchoke = { a = [1] }')):
        try:
            tvproj_build.build(tomllib.loads(bad), TEMPLATE, Path(tmp) / f"BAD{refused}")
        except SystemExit as e:
            refused += "choke" in str(e)
    d = tvproj_build.build(tomllib.loads(CHOKE_SPEC), TEMPLATE, Path(tmp) / "CHOKE TEST")
    with Project(d) as p:
        c0, c1, c_t1 = p.read_choke(0, 2), p.read_choke(1, 2), p.read_choke(1, 1)
        mrefs = p.mapping_refs()
        # Our builds keep index 7 equal to 168 after compaction, so no index points at a mapping that is gone.
        stale = {k: (p.node_params(*k).get(7), p.node_params(*k).get(168)) for k in mrefs
                 if p.node_params(*k).get(7) != p.node_params(*k).get(168)}
        names = {k: p.db[k] for k in p.keys(b"/project/data/sample_mappings/") if k.endswith(b"/data/name")}
    refs = [x for g in DEVICE_GLOBS for x in sorted(glob.glob(str(ROOT / g)))]
    c = subprocess.run([PY, str(ROOT / "tools/tvproj_check.py"), str(d), *refs], capture_output=True, text=True)
    last = (c.stdout.strip().splitlines() or ["(no output)"])[-1]
    want = {"a": [2, 3], "b": [6]}
    maps_ok = (list(names.values()) == [b"CHOKE TEST"] and b"/0000000000/" in next(iter(names))
               and {m for m, _ in mrefs.values()} == {0} and {k for k, _ in mrefs} >= {0, 1}
               and {idx for _, idx in mrefs.values()} == {168} and not stale)
    # Device layout (2026-12-11): the drum set link of a Subtracks track is index 168; index 7 holds a stale 0.
    # Drum set at mapping 1, an unused set at mapping 0: compaction must keep the set index 168 names.
    dev = Path(tmp) / "DEVICE LAYOUT"
    shutil.copytree(d, dev)
    with Project(dev) as p:
        pre = b"/project/data/sample_mappings/"
        tree = [(k[len(pre) + 10:], p.db[k]) for k in list(p.keys(pre + b"0000000000/"))]
        for rest, v in tree:
            p.put(pre + b"0000000001" + rest, v)
            p.put(pre + b"0000000000" + rest, b"UNUSED" if rest.endswith(b"/data/name") else v)
        for kit, node in mrefs:
            p.set_param(kit, node, 168, 1)
            p.set_param(kit, node, 7, 0)
        moved = p.compact_mappings()
        dnames = [p.db[k] for k in p.keys(pre) if k.endswith(b"/data/name")]
        d168 = {p.node_params(kit, node).get(168) for kit, node in mrefs}
    maps_ok = maps_ok and moved == {1: 0} and dnames == [b"CHOKE TEST"] and d168 == {0.0}
    if not maps_ok:
        print("device layout:", moved, dnames, d168, "index 7 != 168 after compaction:", stale)
    result("choke", refused == 2 and c0 == want and c1 == want and c_t1 == {"a": [], "b": []} and maps_ok
           and c.returncode == 0 and "PASS" in last,
           f"{refused} of 2 bad specs refused; kit 0 {c0}; kit 1 {c1}; T1 {c_t1}; mappings {list(names.values())}, "
           f"refs {sorted(set(mrefs.values()))} in kits {sorted({k for k, _ in mrefs})}; {last}")

# 11. trim = "auto": the builder writes the measured STRT and END (src) into kit 0 and every pattern's kit,
# refuses the key without measured values or on Subtracks, and an explicit [tracks.N.src] end wins.
TRIM_SPEC = f"""
name = "TRIM TEST"
bpm = 125
[tracks.1]
machine = "single"
sample = "{KICK}"
trim = "auto"
[[patterns]]
id = "A01"
[patterns.tracks.1]
trigs = "1 5 9 13"
[[patterns]]
id = "A02"
[patterns.tracks.1]
trigs = "1 9"
"""
TRIMS = {"1": {"strt": 6 / 12000, "end": 3000 / 12000, "end_ms": 235.0, "reason": "test", "level_at_end": -30.0,
               "needs_fade": False, "sample": "BD Hybrid Bullet", "pattern": "A01", "step": 1, "note": 60}}
with tempfile.TemporaryDirectory() as tmp:
    refused = 0
    sub = TRIM_SPEC.replace('machine = "single"\nsample = "' + KICK + '"',
                            'machine = "subtracks"\ndrumset = { name = "T", slots = [' + ", ".join([f'"{KICK}"'] * 8) + '] }')
    assert sub != TRIM_SPEC
    for i, (bad, trims, why) in enumerate(((TRIM_SPEC, None, "no measured values"), (sub, TRIMS, "Single Player"))):
        try:
            tvproj_build.build(tomllib.loads(bad), TEMPLATE, Path(tmp) / f"BAD{i}", trims=trims)
        except SystemExit as e:
            refused += why in str(e)
    d = tvproj_build.build(tomllib.loads(TRIM_SPEC), TEMPLATE, Path(tmp) / "TRIM TEST", trims=TRIMS)
    with Project(d) as p:
        got = [(p.read_named(k, 1)["single"].get("src.strt"), p.read_named(k, 1)["single"].get("src.end")) for k in (0, 1)]
    plan = json.loads(Path(str(d) + ".plan.json").read_text())
    d2 = tvproj_build.build(tomllib.loads(TRIM_SPEC.replace('trim = "auto"', 'trim = "auto"\nsrc = { end = 0.5 }')),
                            TEMPLATE, Path(tmp) / "TRIM EXPLICIT", trims=TRIMS)
    with Project(d2) as p:
        explicit = p.read_named(0, 1)["single"].get("src.end")
    want = (round(6 / 12000, 5), round(3000 / 12000, 5))
    refs = [x for g in DEVICE_GLOBS for x in sorted(glob.glob(str(ROOT / g)))]
    c = subprocess.run([PY, str(ROOT / "tools/tvproj_check.py"), str(d), *refs], capture_output=True, text=True)
    last = (c.stdout.strip().splitlines() or ["(no output)"])[-1]
    result("trim", refused == 2 and got == [want, want] and explicit == 0.5 and "1" in plan.get("trims", {})
           and c.returncode == 0 and "PASS" in last,
           f"{refused} of 2 refused; kits 0 and 1 STRT/END {got} (want {want}); explicit END {explicit}; "
           f"plan trims {'1' in plan.get('trims', {})}; {last}")

print("RESULT", "PASS" if not failed else "FAIL", f"(failed: {', '.join(failed) or 'none'})")
sys.exit(1 if failed else 0)
