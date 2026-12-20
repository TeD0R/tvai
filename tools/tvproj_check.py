"""Structure check of a written project COPY against device-made projects. Run it before any copy to the card.

Usage: vendor/rocksdb/.venv/bin/python tools/tvproj_check.py <copy> <device-made copy> [<device-made copy> ...]
Exit 1 if any object in the copy (pattern, pattern track, sequence, event, tick, sample mapping, key zone, kit, kit
node, sample, track) has a set of key shapes (digits replaced by #) that no device-made object of the same kind has,
or a key shape or value length the device never wrote. Why: a missing `none` option is invisible to a key-by-key
diff, and the Tonverk then refuses the whole project as corrupt (AI TECHNO 01 V3, 2026-11-01: key zones without
trim, loop and keep_looping options).

Layouts: a copy saved in the OS 1.5.0 packed layout (signal_flow_version 59 and up) is compared only with
device-made copies in that layout, and an OS 1.4.x copy only with OS 1.4.x and factory-style ones (33, 40), so
neither layout can whitelist the other's keys. With no device-made copy of the target's layout the check fails.
"""
import collections
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path

from rocksdict import AccessType, Options, Rdict

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tvproj  # noqa: E402

OBJ = [
    ("pattern", rb"(/project/data/patterns/\d+/)(?!data/tracks/)"),
    ("pattern track", rb"(/project/data/patterns/\d+/data/tracks/\d+/)"),
    ("sequence", rb"(/project/data/sequences/\d+/)(?!data/events/|data/ticks/)"),
    ("event", rb"(/project/data/sequences/\d+/data/events/\d+/)"),
    ("tick", rb"(/project/data/sequences/\d+/data/ticks/\d+/)"),
    ("sample mapping", rb"(/project/data/sample_mappings/\d+/)(?!data/key_zones/)"),
    ("key zone", rb"(/project/data/sample_mappings/\d+/data/key_zones/\d+/)"),
    ("kit", rb"(/project/data/kits/\d+/)(?!data/presets/)"),
    ("kit node", rb"(/project/data/kits/\d+/data/presets/\d+/)"),
    ("sample", rb"(/project/data/samples/\d+/)"),
    ("track", rb"(/project/data/tracks/\d+/)"),
]


def load(path):
    tmp = tempfile.mkdtemp()
    shutil.copytree(path, tmp + "/p")
    db = Rdict(tmp + "/p", options=Options(raw_mode=True), access_type=AccessType.read_only())
    kv = dict(db.items())
    db.close()
    shutil.rmtree(tmp)
    return kv


PACKED_FROM = 59  # tvproj.PACKED_FROM


def packed_sample(v):
    """02, varint length, path: the whole value (tvproj.Project.samples)."""
    if v[:1] != b"\x02":
        raise ValueError("not 02")
    ln, i = tvproj.varint(v, 1)
    if i + ln != len(v):
        raise ValueError("length does not match")
    v[i:].decode()


PACKED_FREE = {b"/project/data/samples/#": packed_sample,
               b"/project/data/sample_mappings/#": tvproj.unpack_mapping}

# Values whose length says little: a wrong byte keeps it. They must decode too, unless a device-made copy holds the
# very same value (a trig condition the device writes and we have not decoded yet). Events are left out: the device
# also writes a six-byte shape we cannot read (docs/findings.md, 2026-12-15).
PACKED_DECODE = {b"/project/data/sequences/#/data/ticks/#": tvproj.unpack_ids,
                 **{b"/project/data/sequences/#/data/%s_modifiers/#" % m: tvproj.unpack_modifiers
                    for m in (b"event", b"group", b"pitch")}}


def packed(kv):
    v = kv.get(b"/project/data/signal_flow_version")
    return bool(v) and len(v) == 4 and struct.unpack("<I", v)[0] >= PACKED_FROM


def shape(k):
    return re.sub(rb"\d+", b"#", k)


def objects(kv):
    out = collections.defaultdict(lambda: collections.defaultdict(set))
    for k in kv:
        for name, rx in OBJ:
            m = re.match(rx, k)
            if m:
                out[name][m[1]].add(shape(k[m.end(1):]))
    return out


def main():
    target, devices = sys.argv[1], sys.argv[2:]
    if not devices:
        sys.exit(__doc__)
    seen_keys = collections.defaultdict(set)
    seen_obj = collections.defaultdict(list)
    seen_values = set()
    kv = load(target)
    layout = packed(kv)
    used = 0
    for p in devices:
        kv = load(p)
        if packed(kv) != layout:
            continue
        used += 1
        for k, v in kv.items():
            s = shape(k)
            seen_keys[s].add(len(v))
            if s in PACKED_DECODE:
                seen_values.add(v)
        for name, insts in objects(kv).items():
            for inst, shapes in insts.items():
                seen_obj[name].append((frozenset(shapes), p.rstrip("/").rsplit("/", 1)[-1], inst))
    print(f"layout: {'OS 1.5.0 packed' if layout else 'OS 1.4.x'}; {used} of {len(devices)} device-made copies "
          "have it")
    if not used:
        print("RESULT FAIL (no device-made project in this layout to compare with)")
        sys.exit(1)
    kv = load(target)
    bad = 0
    for k, v in kv.items():
        s = shape(k)
        # A song row's label is free text, so its length is not compared.
        free = s == b"/project/data/songs/#/data/rows/#/data/label/data/data"
        # Packed sample paths and sample mappings (paths, names) vary in length: they must decode instead.
        if layout and s in PACKED_FREE:
            try:
                PACKED_FREE[s](v)
                free = True
            except (ValueError, IndexError) as e:
                bad += 1
                print("packed value that does not decode:", k.decode(errors="replace"), e)
                continue
        if layout and s in PACKED_DECODE and v not in seen_values:
            try:
                PACKED_DECODE[s](v)
            except (ValueError, IndexError) as e:
                bad += 1
                print("packed value that does not decode:", k.decode(errors="replace"), e)
                continue
        if s not in seen_keys or (not free and len(v) not in seen_keys[s]):
            bad += 1
            if bad <= 10:
                print("key never written by the device:", k.decode(errors="replace"), len(v))
    for name, insts in objects(kv).items():
        known = {s for s, _, _ in seen_obj[name]}
        wrong = [(i, s) for i, s in insts.items() if frozenset(s) not in known]
        print(f"{name}: {len(insts)} objects, {len(wrong)} with a key set the device never wrote")
        for inst, s in wrong[:3]:
            near = min(seen_obj[name], key=lambda d: len(d[0] ^ s))
            print(f"   {inst.decode()} | nearest {near[1]} {near[2].decode()}"
                  f" | missing {sorted(x.decode() for x in near[0] - s)[:8]} | extra {sorted(x.decode() for x in s - near[0])[:8]}")
        bad += len(wrong)
    print("RESULT", "FAIL" if bad else "PASS", f"({bad} problems, {used} device-made projects)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
