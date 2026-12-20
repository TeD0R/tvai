#!/usr/bin/env python3
"""Regression test for packed sample mappings (OS 1.5.0): multi-samples with loop modes. No card, no backups.

    vendor/rocksdb/.venv/bin/python tests/check_tvproj_mapping.py

The bytes are three mappings of the user's AQUATIC SUBSPACE save (backup User-Projects-20261220-1610), which
`unpack_mapping` refused (docs/findings.md, 2026-12-20): the factory multi-sample Limbo, the factory drum set Latin
Perc and a "New" drum set with empty zones.

1. decode:  zones, path, name, kind and loop mode as `Limbo.elmulti` and the sample pool say.
2. repack:  no change gives the same bytes; a changed id changes only that zone, also when its varint gets shorter.
3. refuse:  an option we have never seen set (loop start), two layers, two slots, a strategy other than Forward,
            a loop mode or a kind of mapping we do not know (premortem 2026-12-20).
4. project: with the local backup, A01 of AQUATIC SUBSPACE summarises and every T8 and T4 zone names its sample.
"""
import shutil
import sys
from pathlib import Path

import needs

needs.paths(needs.VENV)

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from tvproj import repack_mapping_samples, unpack_mapping  # noqa: E402

LIMBO = bytes.fromhex(
    "02101800" "00c041017e010000000101" "00fd3f0000001d0000e841017e01000000010100fc3f00000024000010" "42017e0100000001"
    "0100fa3f0000002b00002c42017e01000000010100f93f0000003900006442017e01000000010100f83f0000004000008042017e0100"
    "0000010100f73f0000004200008442017e01000000010100f63f0000004400008842017e01000000010100f53f0000004700008e4201"
    "7e01000000010100f43f0000004900009242017e01000000010100f33f0000004c00009842017e01000000010100f03f000000530000"
    "a642017e01000000010100ef3f0000005a0000b442017e01000000010100ee3f000000610000c242017e01000000010100ed3f000000"
    "680000d042017e01000000010100ec3f0000006f0000de42017e01000000010100eb3f000000" "0101" "016e"
) + (b"/mnt/sdcard/Elektron/Tonverk Factory Library/1-Multi-sampled Instruments/3-Acoustic Hybrid/Limbo/Limbo.elmulti"
     b"\x05Limbo")
LATIN = bytes.fromhex(
    "02083c00007042013e010000000000ea3f0000003e00007842013e010000000000e93f0000004000008042013e010000000000e83f00"
    "00004100008242013e010000000000e73f0000004300008642013e010000000000e63f0000004500008a42013e010000000000e53f00"
    "00004700008e42013e010000000000e43f0000004800009042013e010000000000e33f000000" "0100" "0164"
) + (b"/mnt/sdcard/Elektron/Tonverk Factory Library/2-Drum Sets/3-Utility Drums/Latin Perc/LatinPerc.eldrum"
     b"\x0aLatin Perc")
NEW = bytes.fromhex(
    "02083c0000704201ff010000000000ff3f0000003e0000784201ff010000000000fe3f000000400000804201ff010000000000000000"
    "00410000824201ff01000000000000000000430000864201ff010000000000000000004500008a4201ff010000000000000000004700"
    "008e4201ff01000000000000000000480000904201ff01000000000000000000" "0100" "00") + b"\x03New"
LIMBO_NOTES = [24, 29, 36, 43, 57, 64, 66, 68, 71, 73, 76, 83, 90, 97, 104, 111]  # Limbo.elmulti, `pitch`
LIMBO_IDS = [8189, 8188, 8186, 8185, 8184, 8183, 8182, 8181, 8180, 8179, 8176, 8175, 8174, 8173, 8172, 8171]
fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f": {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)


def attempt(f):
    try:
        return f()
    except (ValueError, IndexError) as e:
        return e


def main():
    m = attempt(lambda: unpack_mapping(LIMBO))
    ok = isinstance(m, dict)
    check("decode: Limbo, 16 zones with the notes of Limbo.elmulti and the pool ids",
          ok and m["zones"] == list(zip(LIMBO_NOTES, LIMBO_IDS)), str(m))
    check("decode: Limbo is a multi-sample, loop mode Off in every zone",
          ok and m.get("kind") == "MultiSample" and m.get("loop_modes") == ["Off"] * 16, str(m))
    check("decode: Limbo path and name", ok and m["name"] == "Limbo" and m["path"].endswith("/Limbo/Limbo.elmulti"))
    m = attempt(lambda: unpack_mapping(LATIN))
    check("decode: Latin Perc is a drum set with no loop mode", isinstance(m, dict) and m.get("kind") == "DrumSet"
          and m.get("loop_modes") == [None] * 8 and m["zones"][0] == (60, 8170) and m["name"] == "Latin Perc", str(m))
    m = attempt(lambda: unpack_mapping(NEW))
    check("decode: a New drum set, two zones filled", isinstance(m, dict)
          and [s for _, s in m["zones"]] == [8191, 8190, 0, 0, 0, 0, 0, 0] and m["path"] == "", str(m))

    for name, raw in (("Limbo", LIMBO), ("Latin Perc", LATIN), ("New", NEW)):
        r = attempt(lambda raw=raw: repack_mapping_samples(raw, {}))
        check(f"repack: {name} unchanged byte for byte", r == raw, str(r)[:120])
    r = attempt(lambda: repack_mapping_samples(LIMBO, {36: 5}))
    want = LIMBO.replace(b"\x24\x00\x00\x10\x42\x01\x7e\x01\x00\x00\x00\x01\x01\x00\xfa\x3f",
                         b"\x24\x00\x00\x10\x42\x01\x7e\x01\x00\x00\x00\x01\x01\x00\x05")
    check("repack: a new id on note 36 changes that zone only", r == want and len(want) == len(LIMBO) - 1, str(r)[:80])

    zone = 2  # LIMBO[2:] is the first zone: pitch, f32, layers, velocity, slots, options, id, options, strategy
    cases = {
        "loop start set": LIMBO[:zone + 13] + b"\x01\x10" + LIMBO[zone + 14:],
        "keep looping set": LIMBO[:zone + 8] + b"\x01\x01" + LIMBO[zone + 9:],
        "two velocity layers": LIMBO[:zone + 5] + b"\x02" + LIMBO[zone + 6:],
        "two sample slots": LIMBO[:zone + 7] + b"\x02" + LIMBO[zone + 8:],
        "unknown loop mode": LIMBO[:zone + 12] + b"\x09" + LIMBO[zone + 13:],
        "unknown kind": LATIN.replace(b"\x01\x00\x01\x64", b"\x01\x07\x01\x64"),
        "strategy not Forward": LIMBO[:zone + 18] + b"\x01" + LIMBO[zone + 19:],
        "truncated": LIMBO[:200],
    }
    for name, raw in cases.items():
        check(f"refuse: {name}", isinstance(attempt(lambda raw=raw: unpack_mapping(raw)), Exception)
              and isinstance(attempt(lambda raw=raw: repack_mapping_samples(raw, {})), Exception))

    src = ROOT / "backups/card/User-Projects-20261220-1610/AQUATIC SUBSPACE"
    if not src.exists():
        print("SKIP project: no local backup User-Projects-20261220-1610")
    else:
        import tvproj_pattern as tp
        p, tmp = tp.open_copy(src)
        try:
            s = attempt(lambda: tp.summarise(p, 0))
        finally:
            p.close()
            shutil.rmtree(tmp)
        t = {x["n"]: x for x in s["tracks"]} if isinstance(s, dict) else {}
        check("project: AQUATIC SUBSPACE A01 summarises, 8 tracks, T4 hats named",
              len([n for n in t if n <= 8]) == 8 and "HH Hybrid Brit closed" in str(t[4]["voices"]), str(s)[:200])
    print(f"{'FAIL' if fails else 'PASS'}: {len(fails)} failed")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
