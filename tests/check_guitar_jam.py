#!/usr/bin/env python3
"""Regression test for tools/build_guitar_jam.py (docs/guitar-jam-plan.md), option `techno`. No card.

    vendor/rocksdb/.venv/bin/python tests/check_guitar_jam.py

Needs the local backup User-Projects-20261220-1610 (AQUATIC SUBSPACE, the user's OS 1.5.0 save) and the OS 1.5.0
saves of User-Projects-20261211-2157 as references.

1. source: the backup folder is unchanged on disk.
2. scope:  only A01 is left (pattern, 16 sequences, kit nodes; 128 kits, A01 open); compared key by key with the
           source, nothing changed but the planned keys: kit 0, samples, drum sets, effects and swing are identical.
3. trigs:  kick on every beat in all 4 bars, steps 15 and 16 on FILL in bars 1 to 3 and always in bar 4; clap and
           snare on 2 and 4; the bass plays only A and never on a beat; every trig equals an A01 trig (velocity,
           micro timing, modifiers); every event sits in its own tick list only.
4. mutes:  T6 and T7 on; T5, T8 and Send 2 stay muted; the subtrack mutes are the source's.
5. check:  tools/tvproj_check.py PASS against the OS 1.5.0 saves; FAIL on a corrupt trig modifier or tick list.
"""
import hashlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import needs

SRC_REL = "backups/card/User-Projects-20261220-1610/AQUATIC SUBSPACE"
needs.paths(needs.VENV, SRC_REL, "backups/card/User-Projects-20261211-2157")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_guitar_jam as gj  # noqa: E402
from tvproj import D, Project, unpack_event, unpack_ids, unpack_modifiers  # noqa: E402
from tvproj_check import load  # noqa: E402

SRC = ROOT / SRC_REL
REFS = [ROOT / "backups/card/User-Projects-20261211-2157" / n
        for n in ("CONFIDENT TRANSITION", "GRAINY GLORIFICATION", "INHOSPITABLE HINT")]
REFS += [SRC, SRC.parent / "HEATED WIGGLE BEAT"]
PY = str(ROOT / "vendor/rocksdb/.venv/bin/python")
fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f": {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)


def digest(folder):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(folder).iterdir())}


def seq(kv, track):
    """({(step, note): (vel, micro, event modifiers)}, {step: group modifiers}, events not in exactly their tick)."""
    base = D + b"sequences/%05d/data/" % (track - 1)
    ev, groups, ids, listed = {}, {}, {}, {}
    for k, v in kv.items():
        if not k.startswith(base):
            continue
        rest = k[len(base):]
        if (m := re.fullmatch(rb"events/(\d{10})", rest)):
            step, note, vel, tick = unpack_event(v)
            ev[step, note] = (vel, tick - (step - 1) * 120, kv.get(base + b"event_modifiers/" + m[1]))
            ids[int(m[1])] = tick
        elif (m := re.fullmatch(rb"ticks/(\d{10})", rest)):
            for i in unpack_ids(v):
                listed.setdefault(i, []).append(int(m[1]))
        elif (m := re.fullmatch(rb"group_modifiers/(\d{5})", rest)):
            groups[int(m[1]) + 1] = v
    return ev, groups, [i for i in set(ids) | set(listed) if listed.get(i) != [ids.get(i)]]


def run(tmp):
    before = digest(SRC)
    out = gj.build("techno", SRC, Path(tmp) / "BUILD")
    check("source: backup unchanged", digest(SRC) == before)
    a, b = load(SRC), load(out)

    # 2. scope
    num = lambda kv, what: sorted({int(m[1]) for k in kv if (m := re.match(D + what + rb"/(\d+)/", k))})  # noqa: E731
    check("scope: one pattern, 16 sequences, 128 kits", num(b, b"patterns") == [0]
          and num(b, b"sequences") == list(range(16)) and len(num(b, b"kits")) == 128, str(num(b, b"patterns")))
    check("scope: kit nodes only in kit 0", {int(m[1]) for k in b if (m := re.match(D + rb"kits/(\d+)/data/presets/\d",
                                                                                    k))} == {0})
    check("scope: A01 is open", b[D + b"master_track/data/pattern_id"] == b"\0\0")
    gone = re.compile(D + rb"(patterns/(?!00000/)|sequences/(?!000(0\d|1[0-5])/)|kits/(?!00000/)\d+/data/presets/)\d")
    planned = re.compile(D + rb"(sequences/0000[025]/data/(length$|(events|ticks|event_modifiers|group_modifiers)/)|"
                             rb"sequences/00006/data/default_note$|patterns/00000/data/metadata/data/(bpm|pattern_length|change_quantization)$|"
                             rb"tracks/0000[56]/data/muted/data/direct$|master_track/data/pattern_id$)")
    diff = [k for k in set(a) | set(b) if a.get(k) != b.get(k) and not gone.match(k)]
    check("scope: nothing else differs from the source", diff and all(planned.match(k) for k in diff),
          str([k for k in diff if not planned.match(k)][:5]))
    check("scope: kit 0 is byte-identical", {k: v for k, v in a.items() if k.startswith(D + b"kits/00000/")}
          == {k: v for k, v in b.items() if k.startswith(D + b"kits/00000/")})
    md = D + b"patterns/00000/data/metadata/data/"
    u32 = lambda k: struct.unpack("<I", b[k])[0]  # noqa: E731
    check("scope: 124 BPM, 64 steps, CHANGE 64, swing 60", (u32(md + b"bpm") / 240, u32(md + b"pattern_length") / 120,
          u32(md + b"change_quantization") / 120, b[md + b"swing"][0]) == (124, 64, 64, 60))

    # 3. trigs
    beats = {s for s in range(1, 65) if s % 4 == 1}
    got = {t: seq(b, t) for t in range(1, 17)}
    src = {t: seq(a, t) for t in range(1, 17)}
    ev, groups, _ = got[1]
    cond = {s: unpack_modifiers(g).get("condition") for s, g in groups.items()}
    check("trigs: kick on every beat, 15 and 16 on FILL, always in bar 4",
          {s for s, _ in ev} == beats | {s for s in range(1, 65) if s % 16 in (15, 0)}
          and cond == {15: "FILL", 16: "FILL", 31: "FILL", 32: "FILL", 47: "FILL", 48: "FILL", 63: None, 64: None},
          str(cond))
    ev = got[3][0]
    backbeat = {s for s in range(1, 65) if s % 16 in (5, 13)}
    check("trigs: clap and snare on 2 and 4", {s for s, n in ev if n == 60} == backbeat
          and {s for s, n in ev if n == 62} - backbeat == {15, 31, 47, 63})
    check("trigs: the snare on 15 stays on FILL", all(unpack_modifiers(ev[s, 62][2])["condition"] == "FILL"
                                                      for s in (15, 31, 47, 63)))
    check("trigs: two rims a bar, five in bar 4", [sum(1 for s, n in ev if n == 64 and (s - 1) // 16 == i)
                                                  for i in range(4)] == [2, 2, 2, 5])
    ev = got[6][0]
    check("trigs: bass only on A, never on a beat", {n for _, n in ev} == {33, 45} and not {s for s, _ in ev} & beats
          and len(ev) == 17, str(sorted(ev)))
    for t in (1, 3, 6):
        ev, groups, bad = got[t]
        home = lambda s: (s - 1) % 16 + 1  # noqa: E731
        same = all(src[t][0].get((home(s), n)) == v for (s, n), v in ev.items())
        same_groups = all(g == src[t][1][home(s)] or (t == 1 and s in (63, 64)) for s, g in groups.items())
        check(f"trigs: T{t} {len(ev)} trigs, each one of A01's", same and same_groups)
        check(f"trigs: T{t} each event in its own tick only", not bad, str(bad[:5]))
        if t == 1:
            # A01's velocity, no condition, and RTRG off: T1 has retrig on at 1/4 with LEN 1/4, so if the device
            # repeats at the very end of LEN, these two would put stray kicks on steps 3 and 4 of bar 1.
            want = {s: {k: v for k, v in unpack_modifiers(src[1][1][home(s)]).items() if k != "condition"}
                    | {"repeat_enabled": (struct.pack("<f", 0), None)} for s in (63, 64)}
            check("trigs: T1 steps 63 and 64 keep their velocity and have retrig off",
                  {s: unpack_modifiers(groups[s]) for s in (63, 64)} == want, str(groups[63].hex()))
    check("trigs: T7 is empty, 16 steps, default note 60", not got[7][0]
          and b[D + b"sequences/00006/data/default_note"] == b"\x3c" and a[D + b"sequences/00006/data/default_note"] == b"\x35")

    # 4. mutes
    direct = {t: b[D + b"tracks/%05d/data/muted/data/direct" % (t - 1)][0] for t in range(1, 17)}
    check("mutes: only T5, T8 and Send 2 stay muted", {t for t, v in direct.items() if v} == {5, 8, 14}, str(direct))

    # 5. check
    r = subprocess.run([PY, str(ROOT / "tools/tvproj_check.py"), str(out), *map(str, REFS)], capture_output=True, text=True)
    check("check: tvproj_check PASS", r.returncode == 0 and "RESULT PASS" in r.stdout, r.stdout[-400:])
    for what, key, i in (("a trig modifier", D + b"sequences/00000/data/group_modifiers/00062", 10),
                         ("a tick list", D + b"sequences/00005/data/ticks/0000000360", 0)):
        broken = Path(tmp) / ("BROKEN" + str(i))
        shutil.copytree(out, broken)
        with Project(broken) as p:
            v = p.db[key]
            p.put(key, v[:i] + b"\x07" + v[i + 1:])
        r = subprocess.run([PY, str(ROOT / "tools/tvproj_check.py"), str(broken), *map(str, REFS)], capture_output=True,
                           text=True)
        check(f"check: tvproj_check FAIL on {what} of the right length that does not decode",
              r.returncode == 1 and "does not decode" in r.stdout, r.stdout[-200:])


def main():
    tmp = tempfile.mkdtemp()
    try:
        run(tmp)
    finally:
        shutil.rmtree(tmp)
    print(f"{'FAIL' if fails else 'PASS'}: {len(fails)} failed")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
