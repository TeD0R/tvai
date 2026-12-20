#!/usr/bin/env python3
"""Regression test for packed trig modifiers (OS 1.5.0): velocity, length, chance, retrig, trig condition and
parameter locks. No card; without the local backups only the fixtures run.

    vendor/rocksdb/.venv/bin/python tests/check_tvproj_modifiers.py

1. decode: five values of the user's AQUATIC SUBSPACE A01 read as found by hand (docs/findings.md, 2026-12-20).
2. repack: each gives its own bytes back; a velocity-only value has the shape the device writes.
3. refuse: an undecoded condition, a set `chance` option and a truncated value.
4. saves:  every modifiers value in the local OS 1.5.0 backups decodes and re-packs to its own bytes.
"""
import re
import struct
import sys
from pathlib import Path

import needs

needs.paths(needs.VENV)

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from tvproj import D, PACKED_FROM, pack_modifiers, unpack_modifiers  # noqa: E402

FILL = "13" + b"bitvec::order::Lsb0".hex() + "20002001"
EMPTY = bytes.fromhex("02" + "00" * 15)
KICK_15 = bytes.fromhex("02000102" + FILL + "00" * 12 + "010000bfbd3d3f" + "00")       # T1 step 15: FILL, VEL 94
CLAP_5 = bytes.fromhex("02" + "00" * 14 + "01b00201c601013c0087c3e13e")                # T3: a lock on node 304
HAT_16 = bytes.fromhex("02000000" + "010000" + "00004442" + "00" * 11)                 # T4 open hat: PROB 49 %
BASS_4 = bytes.fromhex("0200000000" + "010000" + "0000c03e" + "00" * 8 + "010000eae8683f" + "00")  # T6: LEN, VEL
RATIO = bytes.fromhex("0200010002020000000000000000000000000000")                      # B01 T5: 2:2
fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f": {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)


def f(x):
    return struct.pack("<f", x)


def main():
    vel = lambda m: round(struct.unpack("<f", m["velocity"][0])[0] * 127)  # noqa: E731
    k = unpack_modifiers(KICK_15)
    check("decode: kick 15 plays on FILL at VEL 94", k["condition"] == "FILL" and vel(k) == 94 and len(k) == 2, str(k))
    check("decode: clap lock on node 304 index 198, until the next clap",
          unpack_modifiers(CLAP_5)["params"] == [(304, 198, bytes.fromhex("87c3e13e"), 60)])
    check("decode: open hat PROB 49", unpack_modifiers(HAT_16) == {"chance": (f(49), None)})
    b = unpack_modifiers(BASS_4)
    check("decode: bass 4 is 0.375 beat long at VEL 116", b["duration"] == (f(0.375), None) and vel(b) == 116, str(b))
    check("decode: A:B condition", unpack_modifiers(RATIO) == {"condition": "2:2"})
    check("decode: empty", unpack_modifiers(EMPTY) == {})
    for name, raw in (("kick", KICK_15), ("clap", CLAP_5), ("hat", HAT_16), ("bass", BASS_4), ("ratio", RATIO),
                      ("empty", EMPTY)):
        check(f"repack: {name}", pack_modifiers(unpack_modifiers(raw)) == raw)
    check("repack: negated conditions", all(unpack_modifiers(pack_modifiers({"condition": c})) == {"condition": c}
                                            for c in ("not FILL", "not 1:2")))
    check("repack: velocity only", pack_modifiers({"velocity": k["velocity"]})
          == bytes.fromhex("02" + "00" * 13 + "010000bfbd3d3f00"))
    for name, raw in (("condition kind 1", EMPTY[:2] + b"\x01\x01\x00" + EMPTY[3:]),
                      ("chance option set", b"\x02\x01" + EMPTY[2:]), ("truncated", BASS_4[:-9])):
        try:
            r = unpack_modifiers(raw)
        except (ValueError, IndexError):
            r = None
        check(f"refuse: {name}", r is None, str(r))

    # An interrupted backup keeps the name `<name>.partial` (tvai backup); its projects may be incomplete.
    folders = [p for b in sorted((ROOT / "backups/card").glob("User-Projects-202612*")) if b.suffix != ".partial"
               for p in sorted(b.iterdir()) if p.is_dir()]
    if not folders:
        print("SKIP saves: no local backups")
    else:
        from tvproj_check import load
        n = bad = 0
        for p in folders:
            kv = load(p)
            if kv.get(D + b"signal_flow_version", b"\0")[0] < PACKED_FROM:
                continue
            for key, v in kv.items():
                if re.search(rb"/(event|group|pitch|tick)_modifiers/\d+$", key):
                    n += 1
                    try:
                        bad += pack_modifiers(unpack_modifiers(v)) != v
                    except (ValueError, IndexError):
                        bad += 1
        check(f"saves: {n} modifiers decode and re-pack", n > 1000 and not bad, f"{bad} do not")
    print(f"{'FAIL' if fails else 'PASS'}: {len(fails)} failed")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
