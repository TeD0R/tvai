#!/usr/bin/env python3
"""Regression test for tools/tvproj_arrange_pattern.py and tools/tvproj_pattern.py. No card, no models.

    vendor/rocksdb/.venv/bin/python tests/check_tvproj_arrange_pattern.py

Needs the local device backups (git-ignored): CHARGING GREATCOAT (a user-made pattern: five Subtracks tracks, three
Wavefinder tracks, RESET 64, patterns A02 to A04 hold trigs) and AI_TECHNO_DEMO, from
backups/card/User-Projects-20261102-1911.

1. arrange: a four-section plan (play lists, a drop on T5) exits 0; the source folder is unchanged on disk.
2. kits:    every section kit equals the source A01 kit key for key.
3. trigs:   every section track holds exactly the source trigs it should (play and drop), the rest none;
            the source A01 in the copy is unchanged.
4. timing:  CHANGE is the section length capped at 256 steps, RESET is INF (every track length divides 64),
            the chain repeats 32-bar sections twice.
5. check:   tools/tvproj_check.py PASS against the device-made reference set.
6. refuse:  without replace = true, patterns that hold trigs are refused and no folder is left.
7. plan errors: a drop on a track that does not play, and an unknown key, are refused.
8. RESET kept: with T1's length set to 12 steps (does not divide 64), RESET stays, CHANGE is 64 and a
            16-bar section plays its pattern 4 times in the chain.
9. targets: `pattern = "C01"` places a section there and the next section follows on C02.
11. drop all locked trigs: dropping every note T5 plays (its trigs carry event_modifiers, and the device left
            one orphan entry) leaves no event_modifiers entry without its event, and tvproj_check passes (the
            page's first build failed on this, 2026-12-11).
12. review: tools/pattern_review.py finds AI_TECHNO_DEMO's kick alone on T1 and its BUS 2 compressor keyed by
            TRK1 (both OK), and asks CHARGING GREATCOAT to move its kick-like voice off the shared T1 (a change).
10. summary: AI_TECHNO_DEMO A01 reads as T1 Single kick, four on the floor; T2 Subtracks with note 62 a
            closed hat, offbeat.
"""
import hashlib
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import needs

needs.paths(needs.VENV, "backups/card/User-Projects-20261102-1911")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
from tvproj import Project, seq_id_for  # noqa: E402
from tvproj_arrange import track_events  # noqa: E402
import tvproj_arrange_pattern as tap  # noqa: E402
import tvproj_pattern as tp  # noqa: E402
import pattern_review as pr  # noqa: E402

BK = ROOT / "backups/card/User-Projects-20261102-1911"
SRC = BK / "CHARGING GREATCOAT"
DEMO = BK / "AI_TECHNO_DEMO"
PY = str(ROOT / "vendor/rocksdb/.venv/bin/python")
PLAN = {"name": "CG TEST", "source": "A01", "replace": True, "sections": [
    {"label": "INTRO", "bars": 16, "play": [1, 5], "drop": {"5": [62]}},
    {"label": "GROOVE", "bars": 32, "play": [1, 2, 3, 5, 6]},
    {"label": "BREAK", "bars": 8, "play": [6, 7, 8]},
    {"label": "DROP", "bars": 32, "play": [1, 2, 3, 4, 5, 6, 7, 8]}]}
fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f": {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)


def tree_hash(path):
    h = hashlib.sha256()
    for f in sorted(Path(path).rglob("*")):
        if f.is_file():
            h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()


def events(p, i, n):
    return sorted((s, note, vel) for s, note, vel, _ in track_events(p, seq_id_for(i, n)).values())


def meta(p, i, key):
    v = p.get(b"/project/data/patterns/%05d/data/metadata/data/" % i + key)
    return struct.unpack("<I", v)[0] if v and len(v) == 4 else v


def run_fails(plan, src, dest):
    try:
        tap.arrange_pattern(src, plan, dest)
    except SystemExit as e:
        if Path(dest).exists():
            shutil.rmtree(dest)
        return str(e)
    return None


def main():
    for need in (SRC, DEMO):
        if not need.exists():
            raise SystemExit(f"missing local backup {need}; this test needs the git-ignored device backups")
    tmp = Path(tempfile.mkdtemp(prefix="check-tap-"))
    try:
        before = tree_hash(SRC)
        dest = tmp / "arr"
        d, out = tap.arrange_pattern(SRC, PLAN, dest)
        check("1 arrange", d.exists() and tree_hash(SRC) == before)
        src_copy = tmp / "src"
        shutil.copytree(SRC, src_copy)
        with Project(src_copy) as s:
            src_ev = {n: events(s, 0, n) for n in range(1, 17)}
            src_kit = tap.kit(s, 0)
        with Project(d) as p:
            check("2 kits", all(tap.kit(p, i) == src_kit for i in (1, 2, 3, 4)))
            bad = []
            for i, sec in zip((1, 2, 3, 4), PLAN["sections"]):
                for n in range(1, 17):
                    drop = set(sec.get("drop", {}).get(str(n), []))
                    want = [e for e in src_ev[n] if n in sec["play"] and e[1] not in drop]
                    if events(p, i, n) != want:
                        bad.append(f"A{i + 1:02d} T{n}")
            same_src = all(events(p, 0, n) == src_ev[n] for n in range(1, 17))
            check("3 trigs", not bad and same_src and len(src_ev[5]) > len(events(p, 1, 5)) > 0, ", ".join(bad))
            ch = [meta(p, i, b"change_quantization") // 120 for i in (1, 2, 3, 4)]
            resets = [p.get(b"/project/data/patterns/%05d/data/metadata/data/reset_length/data/tag" % i) for i in (1, 2, 3, 4)]
            check("4 timing", ch == [256, 256, 128, 256] and all(r == b"Infinite" for r in resets)
                  and out["chain"] == ["A02", "A03", "A03", "A04", "A05", "A05"], f"{ch} {resets} {out['chain']}")
        r = subprocess.run(["python3", "-c", "import sys, pathlib; sys.path.insert(0, '.'); import tvai; "
                            f"tvai.proj_check(pathlib.Path({str(d)!r}))"], cwd=ROOT, capture_output=True, text=True)
        check("5 check", r.returncode == 0 and "PASS" in r.stdout, r.stdout[-300:] + r.stderr[-300:])

        plan = dict(PLAN, replace=False)
        err = run_fails(plan, SRC, tmp / "busy")
        check("6 refuse", err is not None and "already hold trigs" in err and not (tmp / "busy").exists(), str(err))

        bad1 = tap.validate({"name": "x", "sections": [{"bars": 8, "play": [1], "drop": {"2": [60]}}]})
        bad2 = tap.validate({"name": "x", "sections": [{"bars": 8, "play": [1], "mute": [2]}]})
        check("7 plan errors", any("does not play" in b for b in bad1) and any("unknown keys" in b for b in bad2),
              f"{bad1} {bad2}")

        odd = tmp / "odd-src"
        shutil.copytree(SRC, odd)
        with Project(odd) as p:
            p.db[b"/project/data/sequences/%05d/data/length" % seq_id_for(0, 1)] = struct.pack("<I", 12 * 120)
        d2, out2 = tap.arrange_pattern(odd, {"name": "x", "replace": True,
                                             "sections": [{"label": "A", "bars": 16, "play": [1, 2]}]}, tmp / "odd")
        with Project(d2) as p:
            ch = meta(p, 1, b"change_quantization") // 120
            rs = p.get(b"/project/data/patterns/00001/data/metadata/data/reset_length/data/tag")
        check("8 RESET kept", ch == 64 and rs == b"Finite" and out2["chain"] == ["A02"] * 4, f"{ch} {rs} {out2['chain']}")

        tg = tap.targets({"source": "A01", "sections": [{"bars": 8, "pattern": "C01"}, {"bars": 8}]})
        check("9 targets", tg == [32, 33], str(tg))

        p, t = tp.open_copy(DEMO)
        try:
            s = tp.summarise(p, 0)
        finally:
            p.close()
            shutil.rmtree(t)
        t1, t2 = s["tracks"][0], s["tracks"][1]
        v62 = next((v for v in t2.get("voices", []) if v["note"] == 62), {})
        check("10 summary", t1["machine"] == "Single" and t1["role"] == "kick" and t1["rhythm"] == "four on the floor"
              and t2["machine"] == "Subtracks" and v62.get("role") == "closedhat" and v62.get("rhythm") == "offbeat",
              f"{t1} {v62}")
        with Project(src_copy) as s:
            t5 = sorted({note for _, note, _ in events(s, 0, 5)})
            has_mods = any(True for _ in s.keys(b"/project/data/sequences/%05d/data/event_modifiers/" % seq_id_for(0, 5)))
        d3, _ = tap.arrange_pattern(SRC, {"name": "x", "replace": True, "sections": [
            {"label": "A", "bars": 8, "play": [1, 5], "drop": {"5": t5}}]}, tmp / "dropall")
        with Project(d3) as p:
            pre = b"/project/data/sequences/%05d/data/" % seq_id_for(1, 5)
            ev_ids = {k.split(b"/")[7] for k in p.keys(pre + b"events/")}
            empty = sorted({k.split(b"/")[7] for k in p.keys(pre + b"event_modifiers/")} - ev_ids)
            left = events(p, 1, 5)
        r = subprocess.run(["python3", "-c", "import sys, pathlib; sys.path.insert(0, '.'); import tvai; "
                            f"tvai.proj_check(pathlib.Path({str(d3)!r}))"], cwd=ROOT, capture_output=True, text=True)
        check("11 drop all locked trigs", has_mods and not left and not empty and r.returncode == 0,
              f"mods {has_mods} left {left} empty {empty} {r.stdout[-200:]}")
        found = {}
        for name, src in (("demo", DEMO), ("cg", SRC)):
            p, t = tp.open_copy(src)
            try:
                found[name] = pr.review(p, 0)[1]
            finally:
                p.close()
                shutil.rmtree(t)
        demo_ok = [x for k, x, _ in found["demo"] if k == "ok"]
        cg_change = [x for k, x, _ in found["cg"] if k == "change"]
        check("12 review", any("alone on T1" in x for x in demo_ok) and any("SCS TRK1" in x for x in demo_ok)
              and any("shares T1" in x for x in cg_change), f"{demo_ok} {cg_change}")
    finally:
        shutil.rmtree(tmp)
    print(f"{12 - len(fails)} of 12 PASS" + (f"; failed: {', '.join(fails)}" if fails else ""))
    raise SystemExit(1 if fails else 0)


if __name__ == "__main__":
    main()
