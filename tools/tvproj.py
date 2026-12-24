"""Write Tonverk projects (RocksDB, OS 1.4.1) on a LOCAL COPY. Never point this at the card.

Two layouts (docs/tonverk-project-format.md, "OS 1.5.0 layout"): OS 1.4.x saves (`signal_flow_version` 40, 33 in
the factory style) keep every field in its own key; OS 1.5.0 saves (59) pack each event, tick list, sample path,
sample mapping and kit parameter into one value. `Project.packed` tells them apart. The readers here read both;
the writers that build objects from scratch (samples, parameters, notes, drum sets) know only the old layout and
refuse a packed project. Copying, deleting and clearing whole objects works on both. The `packed_*` methods write
into a device-made OS 1.5.0 project: samples, kit parameters, drum-set zones, sequences and notes (2026-12-15).

Run with vendor/rocksdb/.venv/bin/python. The format notes are in docs/tonverk-project-format.md;
every rule used here is cited there with the project it was read from.

    from tvproj import Project
    with Project("out-projects/MY SONG") as p:
        sid = p.add_sample("Elektron/Tonverk Factory Library/3-Single Samples/...wav")
        p.set_machine(kit=0, track=1, machine=SINGLE_PLAYER, sound=sid)
        p.ensure_pattern(0, bpm=128)
        p.add_note(pattern=0, track=1, step=1, note=60)

Tracks are numbered 1 to 16 as on the device; patterns 0 to 127 (A01 = 0, B01 = 16);
steps 1 to the pattern length.
"""
import re
import shutil
import struct
from pathlib import Path

from rocksdict import BlockBasedOptions, ChecksumType, DBCompressionType, Options, Rdict

import tvparams

TICKS_PER_STEP = 120
SINGLE_PLAYER, MULTI_PLAYER, SUBTRACKS = 0, 1, 2  # MIDI 3, Grainer 4, Wavefinder 5: tvparams.SRC_MACHINES
SUBTRACK_NOTES = [60, 62, 64, 65, 67, 69, 71, 72]
# Where a source node (X04) keeps the id of its sample mapping. Multi Player: index 7. Subtracks: index 168; the
# device leaves index 7 at whatever it held (0 or 1 in device saves) and ignores it. Proof (2026-12-11, device
# saves): with index 168, 282 of 311 Subtracks trigs in CHARGING GREATCOAT and 67 of 67 in RESTORED MALNUTRITIOS
# land on a filled key zone, against 128 and 31 with index 7; DUB TECHNO 01 (index 7 = 1, 168 = 0) played and kept
# mapping 0 and dropped mapping 1 on a SAVE. docs/tonverk-project-format.md, "Subtracks drum set link".
MAPPING_INDEX = {MULTI_PLAYER: 7, SUBTRACKS: 168}
D = b"/project/data/"
PACKED_FROM = 59  # signal_flow_version of OS 1.5.0 saves (0x3b); 40 on OS 1.4.x


def varint(b, i=0):
    """(value, next index) of an unsigned LEB128 varint at b[i] (packed layout)."""
    v = shift = 0
    while True:
        x = b[i]
        v |= (x & 0x7F) << shift
        i += 1
        if x < 0x80:
            return v, i
        shift += 7


def enc_varint(v):
    out = bytearray()
    while True:
        x, v = v & 0x7F, v >> 7
        out.append(x | (0x80 if v else 0))
        if not v:
            return bytes(out)


def unpack_event(b):
    """(step 1.., pitch, velocity byte or None, tick) of one packed event (OS 1.5.0 layout). Read from CONFIDENT
    TRANSITION and GRAINY GLORIFICATION: `02 02 00 01 | pitch | 00, or 01 + velocity | 01 | step - 1 | tick
    (varint)`. The fixed bytes are not decoded, so any other shape raises ValueError rather than guess."""
    if len(b) < 8 or b[:4] != b"\x02\x02\x00\x01":
        raise ValueError(f"packed event of an undecoded shape: {b.hex()}")
    pitch, i = b[4], 5
    vel = None
    if b[i] == 1:
        vel, i = b[i + 1], i + 2
    elif b[i] != 0:
        raise ValueError(f"packed event of an undecoded shape: {b.hex()}")
    else:
        i += 1
    if b[i] != 1:
        raise ValueError(f"packed event of an undecoded shape: {b.hex()}")
    step, i = varint(b, i + 1)
    tick, i = varint(b, i)
    if i != len(b):
        raise ValueError(f"packed event of an undecoded shape: {b.hex()}")
    return step + 1, pitch, vel, tick


def pack_event(step, pitch, vel, tick):
    """Inverse of unpack_event: one packed note event (OS 1.5.0). `vel` None = the track default velocity. `tick`
    is the absolute tick, (step - 1) x 120 plus micro timing (device saves show offsets of -5, +5 and +10)."""
    return (b"\x02\x02\x00\x01" + bytes([pitch]) + (b"\x01" + bytes([vel]) if vel is not None else b"\x00")
            + b"\x01" + enc_varint(step - 1) + enc_varint(tick))


# The fields of a packed modifiers value (event_modifiers, group_modifiers, pitch_modifiers; OS 1.5.0) in stored order:
# the OS 1.4.x `ModifiersV1` fields, alphabetical. `chance` was never seen set.
MODIFIER_LOCKS = ["bpm", "chance", "duration", "note", "quantization_depth", "quantization_grid", "repeat_enabled",
                  "repeat_euclid_density", "repeat_euclid_length", "repeat_time", "repeat_velocity", "velocity"]
FILL_MODE = b"\x13bitvec::order::Lsb0\x20\x00\x20\x01"  # ModesEnabled: 32 bits, bit 0 set


def unpack_modifiers(b):
    """{name: value} of one packed modifiers value: "condition": "FILL" or an A:B ratio such as "1:2", with "not " in
    front when negated; a lock of MODIFIER_LOCKS as (f32 bytes, pitch or None), the pitch when the lock holds until
    the next event of that pitch; "params": [(node, index, f32 bytes, pitch or None)]. {} for an empty value.
    Layout: `02 | chance | condition | 12 locks | count, per node: node, count, per lock: index, lock`. A condition:
    `01 | kind (0 A:B, 2 modes) | a, b or the mode bits | negate`. Other conditions raise ValueError."""
    if not b or b[0] != 2 or b[1] != 0:
        raise ValueError(f"packed modifiers of an undecoded shape: {b[:8].hex()}")
    i, out = 2, {}

    def lock(i):
        pitch = None
        if b[i] == 1:
            pitch, i = b[i + 1], i + 1
        elif b[i] != 0:
            raise ValueError(f"packed modifiers: undecoded unlock condition {b[i]}")
        if b[i + 1] != 0 or len(b) < i + 6:
            raise ValueError("packed modifiers: undecoded lock value")
        return (b[i + 2:i + 6], pitch), i + 6

    if b[i] == 1:
        if b[i + 1] == 0:
            cond, i = f"{b[i + 2]}:{b[i + 3]}", i + 4
        elif b[i + 1] == 2 and b.startswith(FILL_MODE, i + 2):
            cond, i = "FILL", i + 2 + len(FILL_MODE)
        else:
            raise ValueError(f"packed modifiers: undecoded trig condition {b[i + 1]}")
        if b[i] not in (0, 1):
            raise ValueError("packed modifiers: undecoded trig condition")
        out["condition"] = ("not " if b[i] else "") + cond
    elif b[i] != 0:
        raise ValueError("packed modifiers: undecoded condition")
    i += 1
    for name in MODIFIER_LOCKS:
        if b[i] == 1:
            out[name], i = lock(i + 1)
        elif b[i] == 0:
            i += 1
        else:
            raise ValueError(f"packed modifiers: undecoded option {name}")
    nodes, i = varint(b, i)
    for _ in range(nodes):
        node, i = varint(b, i)
        n, i = varint(b, i)
        for _ in range(n):
            index, i = varint(b, i)
            (value, pitch), i = lock(i)
            out.setdefault("params", []).append((node, index, value, pitch))
    if i != len(b):
        raise ValueError("packed modifiers: undecoded bytes at the end")
    return out


def pack_modifiers(m):
    """Inverse of unpack_modifiers."""
    def lock(value, pitch):
        return (b"\x00" if pitch is None else bytes([1, pitch])) + b"\x00" + value

    out = b"\x02\x00"
    if "condition" in m:
        cond = m["condition"].removeprefix("not ")
        out += b"\x01" + (b"\x02" + FILL_MODE if cond == "FILL" else bytes([0, *map(int, cond.split(":"))]))
        out += bytes([m["condition"].startswith("not ")])
    else:
        out += b"\x00"
    for name in MODIFIER_LOCKS:
        out += b"\x01" + lock(*m[name]) if name in m else b"\x00"
    nodes = {}
    for node, index, value, pitch in m.get("params", []):
        nodes.setdefault(node, []).append(enc_varint(index) + lock(value, pitch))
    out += enc_varint(len(nodes))
    for node, locks in nodes.items():
        out += enc_varint(node) + enc_varint(len(locks)) + b"".join(locks)
    return out


LOOP_MODES = {1: "Off"}  # 0 is most likely Forward (the order of the file format), not seen in an OS 1.5.0 save
MAPPING_KINDS = {0: "DrumSet", 1: "MultiSample"}


def mapping_zones(b):
    """The key zones of a packed sample mapping, [(pitch, sample id, loop mode or None, id start, id end)], and the
    index after them. One zone: `pitch | f32 pitch | layers | velocity byte | slots | keep_looping_on_release |
    loop_crossfade | loop_end | loop_mode | loop_start | sample id (varint, 0 = empty) | trim_end | trim_start |
    strategy`. The seven options are the OS 1.4.x slot options in their alphabetical order, with `sample_slot` in its
    place; each is 00 (none), or 01 and a value. Only `loop_mode` was seen set (AQUATIC SUBSPACE, Limbo: 01 = Off, as
    `Limbo.elmulti` says), so another set option, a second layer or slot, or a strategy other than 0 (Forward) raises
    ValueError."""
    if not b or b[0] != 2:
        raise ValueError("packed mapping of an undecoded shape")
    n, i = varint(b, 1)
    out = []
    for _ in range(n):
        pitch = b[i]
        if b[i + 5] != 1 or b[i + 7] != 1:
            raise ValueError(f"packed mapping zone {pitch}: more than one velocity layer or sample slot")
        i += 8
        loop = None
        for option in ("keep_looping_on_release", "loop_crossfade", "loop_end", "loop_mode", "loop_start"):
            if b[i] == 1 and option == "loop_mode":
                if b[i + 1] not in LOOP_MODES:
                    raise ValueError(f"packed mapping zone {pitch}: loop mode {b[i + 1]} is not decoded")
                loop, i = LOOP_MODES[b[i + 1]], i + 1
            elif b[i] != 0:
                raise ValueError(f"packed mapping zone {pitch}: option {option} is set, which is not decoded")
            i += 1
        start = i
        sid, i = varint(b, i)
        if len(b) < i + 3 or any(b[i:i + 3]):
            raise ValueError(f"packed mapping zone {pitch}: trim or strategy is set, which is not decoded")
        out.append((pitch, sid, loop, start, i))
        i += 3
    return out, i


def repack_mapping_samples(b, sids):
    """A packed sample mapping with the sample id of the zones in `sids` ({nominal pitch: sample id}) replaced and
    every other byte kept. Same shape checks as unpack_mapping; `repack_mapping_samples(b, {})` returns b."""
    unpack_mapping(b)  # refuses undecoded shapes before anything is rebuilt
    out, done = bytearray(), 0
    for pitch, sid, _, start, end in mapping_zones(b)[0]:
        out += b[done:start] + enc_varint(sids.get(pitch, sid))
        done = end
    return bytes(out + b[done:])


# A new, empty sequence as the device writes it on OS 1.5.0 (sequence 3 of 120 DRY HATS, backup
# User-Projects-20261215-1508): key suffix under sequences/<sid>/ and value; `data/length` is set per call.
PACKED_SEQUENCE = [
    (b"data/bpm", bytes.fromhex("80700000")),
    (b"data/default_chance/data/value", b"\x64"),
    (b"data/default_chance/tag", b"ChanceV1"),
    (b"data/default_note", b"\x3c"),
    (b"data/default_note_duration", bytes.fromhex("e0010000")),
    (b"data/default_note_repeat_enabled", b"\x00"),
    (b"data/default_note_repeat_euclidean_density", b"\x08"),
    (b"data/default_note_repeat_euclidean_length", b"\x08"),
    (b"data/default_note_repeat_time", bytes.fromhex("3c000000")),
    (b"data/default_note_repeat_velocity", b"\x00"),
    (b"data/default_velocity", b"\xc9"),
    (b"data/event_modifiers", b""),
    (b"data/events", b""),
    (b"data/group_modifiers", b""),
    (b"data/length", bytes.fromhex("80070000")),
    (b"data/pitch_modifiers", b""),
    (b"data/tick_modifiers", b""),
    (b"data/ticks", b""),
    (b"tag", b"SequenceV3"),
]


def unpack_ids(b):
    """Event ids of one packed tick (`02 | count | ids`, all varints)."""
    if not b or b[0] != 2:
        raise ValueError(f"packed tick of an undecoded shape: {b.hex()}")
    n, i = varint(b, 1)
    out = []
    for _ in range(n):
        v, i = varint(b, i)
        out.append(v)
    if i != len(b):
        raise ValueError(f"packed tick of an undecoded shape: {b.hex()}")
    return out


def pack_ids(ids):
    return b"\x02" + enc_varint(len(ids)) + b"".join(enc_varint(x) for x in ids)


def unpack_mapping(b):
    """{"zones": [(nominal pitch, sample id or 0)], "loop_modes": one per zone, "kind": "DrumSet", "MultiSample" or
    None, "path": .eldrum or .elmulti path or "", "name": str} of one packed sample mapping (OS 1.5.0):
    `02 | zone count | zones (mapping_zones) | kind: 00, or 01 + enum | path: 00, or 01 + varint length + path |
    name (varint length)`. Read from CONFIDENT TRANSITION and AQUATIC SUBSPACE, checked against every mapping of the
    OS 1.5.0 saves; anything not decoded raises ValueError."""
    zones, i = mapping_zones(b)
    kind = None
    if b[i] == 1:
        if b[i + 1] not in MAPPING_KINDS:
            raise ValueError(f"packed mapping: kind {b[i + 1]} is not decoded")
        kind, i = MAPPING_KINDS[b[i + 1]], i + 2
    elif b[i] == 0:
        i += 1
    else:
        raise ValueError("packed mapping: undecoded bytes after the zones")
    path = ""
    if b[i] == 1:
        ln, i = varint(b, i + 1)
        path, i = b[i:i + ln].decode(), i + ln
    elif b[i] == 0:
        i += 1
    else:
        raise ValueError("packed mapping: undecoded path option")
    ln, i = varint(b, i)
    name = b[i:i + ln].decode()
    if i + ln != len(b):
        raise ValueError("packed mapping: undecoded bytes at the end")
    return {"zones": [(z[0], z[1]) for z in zones], "loop_modes": [z[2] for z in zones], "kind": kind, "path": path,
            "name": name}


def u16(n):
    return struct.pack("<H", n)


def u32(n):
    return struct.pack("<I", n)


def f32(x):
    return struct.pack("<f", float(x))


def seq_id_for(pattern, track):
    """Sequence id of (pattern, track 1-16): pattern * 16 + track - 1. Confirmed 2026-11-01 on all 1,664
    pattern-track links in the 12 backed-up user projects (0 mismatches); docs/data/agent-C-sequencer-fields.md."""
    return pattern * 16 + (track - 1)


class Project:
    def __init__(self, path):
        self.path = Path(path)
        if str(self.path.resolve()).startswith("/run/media"):
            raise SystemExit("tvproj: refusing to open a project on the card; copy it first")
        o = Options(raw_mode=True)
        t = BlockBasedOptions()
        t.set_format_version(5)
        t.set_checksum_type(ChecksumType.xxh3())
        o.set_block_based_table_factory(t)
        o.set_compression_type(DBCompressionType.snappy())
        self.opts_before = {p.name for p in self.path.glob("OPTIONS-*")}
        self.db = Rdict(str(self.path), options=o)
        v = self.get(D + b"signal_flow_version")
        self.signal_flow_version = struct.unpack("<I", v)[0] if v and len(v) == 4 else 0
        self.packed = self.signal_flow_version >= PACKED_FROM

    def legacy_only(self, what):
        """Refuse a writer that builds OS 1.4.x keys on an OS 1.5.0 (packed) project."""
        if self.packed:
            raise SystemExit(f"tvproj: {what} writes the OS 1.4.x layout; this project was saved on OS 1.5.0 "
                             f"(signal_flow_version {self.signal_flow_version}), where that is not decoded yet")

    # ---- plumbing
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def put(self, key, value=b""):
        self.db[key if isinstance(key, bytes) else key.encode()] = value

    def get(self, key, default=None):
        k = key if isinstance(key, bytes) else key.encode()
        return self.db[k] if k in self.db else default

    def keys(self, prefix):
        p = prefix if isinstance(prefix, bytes) else prefix.encode()
        for k in self.db.keys(from_key=p):
            if not k.startswith(p):
                break
            yield k

    def copy_tree(self, src, dst):
        """Copy every key under src to the same suffix under dst (for example pattern 0 to pattern 5)."""
        s, d = src.encode(), dst.encode()
        items = [(k, self.db[k]) for k in self.keys(s)]
        for k, v in items:
            self.put(d + k[len(s):], v)
        return len(items)

    def close(self):
        self.db.flush()
        self.db.close()
        # Keep only the OPTIONS file(s) the Tonverk wrote; drop the newer one and rocksdict's config.
        for p in self.path.glob("OPTIONS-*"):
            if p.name not in self.opts_before:
                p.unlink()
        cfg = self.path / "rocksdict-config.json"
        if cfg.exists():
            cfg.unlink()

    # ---- samples
    def samples(self):
        out = {}
        for k in self.keys(D + b"samples/"):
            m = re.match(rb".*/samples/(\d+)/data/data$", k)
            if m:
                out[int(m[1])] = self.db[k].decode()
            elif self.packed and (m := re.match(rb".*/samples/(\d+)$", k)):
                v = self.db[k]  # OS 1.5.0: 02, varint length, then the card-relative path
                if v[:1] != b"\x02":
                    raise ValueError(f"packed sample {int(m[1])} of an undecoded shape")
                ln, i = varint(v, 1)
                if i + ln != len(v):
                    raise ValueError(f"packed sample {int(m[1])}: length does not match")
                out[int(m[1])] = v[i:i + ln].decode()
        return out

    def mappings(self):
        """{mapping id: {"zones": [(note, sample id)], "path", "name"}} for both layouts."""
        out = {}
        if self.packed:
            for k in self.keys(D + b"sample_mappings/"):
                if (m := re.match(rb".*/sample_mappings/(\d+)$", k)):
                    out[int(m[1])] = unpack_mapping(self.db[k])
            return out
        pre = D + b"sample_mappings/"
        for k in self.keys(pre):
            m = re.match(rb".*/sample_mappings/(\d+)/data/(name|key_zones/(\d+)/data/(nominal_pitch|velocity_layers/"
                         rb"0+/data/sample_slots/0+/data/sample_slot))$", k)
            if not m:
                continue
            mp = out.setdefault(int(m[1]), {"zones": {}, "path": "", "name": ""})
            if m[2] == b"name":
                mp["name"] = self.db[k].decode()
            else:
                z = mp["zones"].setdefault(int(m[3]), {})
                if m[4] == b"nominal_pitch":
                    z["note"] = self.db[k][0]
                else:
                    z["sid"] = struct.unpack("<I", self.db[k])[0]
        for mp in out.values():
            mp["zones"] = [(z["note"], z.get("sid", 0)) for _, z in sorted(mp["zones"].items()) if "note" in z]
        return out

    def add_sample(self, card_rel):
        """Add a card-relative path to the pool (no /mnt/sdcard prefix) and return its id; reuse it if present."""
        self.legacy_only("add_sample")
        have = self.samples()
        for i, p in have.items():
            if p == card_rel:
                return i
        low = [i for i in have if i < 8000]
        i = max(low, default=0) + 1
        base = D + b"samples/%010d/" % i
        self.put(base + b"data/data", card_rel.encode())
        self.put(base + b"data/tag", b"Sample")
        self.put(base + b"tag", b"SampleV1")
        if D + b"samples" not in self.db:
            self.put(D + b"samples", b"")
        return i

    # ---- machines and presets
    def set_param(self, kit, node, index, value):
        self.legacy_only("set_param")
        base = D + b"kits/%05d/data/presets/%05d/" % (kit, node)
        self.put(base + b"tag", b"NodePresetV1")
        self.put(base + b"data/parameters", b"")
        pb = base + b"data/parameters/%05d/" % index
        self.put(pb + b"data/data", f32(value))
        self.put(pb + b"data/tag", b"Value")
        self.put(pb + b"tag", b"PresetParameterValueV1")

    def set_machine(self, kit, track, machine, sound):
        """Machine on node track*100+4, parameter 0; its sound (sample id or mapping id) in parameter 7, and for
        Subtracks also in 168, the index the device reads (MAPPING_INDEX)."""
        node = track * 100 + 4
        self.set_param(kit, node, 0, machine)
        self.set_param(kit, node, 7, sound)
        if machine == SUBTRACKS:
            self.set_param(kit, node, MAPPING_INDEX[SUBTRACKS], sound)

    def copy_kit(self, src, dst):
        for k in list(self.keys(D + b"kits/%05d/data/presets/" % dst)):
            del self.db[k]
        return self.copy_tree("/project/data/kits/%05d/data/presets" % src, "/project/data/kits/%05d/data/presets" % dst)

    # ---- patterns and sequences
    def ensure_pattern(self, pattern, bpm=None, steps=16, template=0):
        """Create pattern `pattern` from the template pattern if missing; set BPM and length; link its tracks."""
        base = "/project/data/patterns/%05d" % pattern
        if pattern != template and (base + "/tag").encode() not in self.db:
            self.copy_tree("/project/data/patterns/%05d" % template, base)
        md = base + "/data/metadata/data/"
        if bpm is not None:
            self.put(md + "bpm", u32(round(bpm * 240)))
        self.put(md + "pattern_length", u32(steps * TICKS_PER_STEP))
        self.put(md + "change_quantization", u32(steps * TICKS_PER_STEP))
        for t in range(1, 17):
            tk = base + "/data/tracks/%05d/data/sequence_id" % (t - 1)
            if tk.encode() in self.db:
                self.put(tk, u16(seq_id_for(pattern, t)))

    def ensure_sequence(self, sid, bpm, steps=16, template=0):
        self.legacy_only("ensure_sequence")
        base = "/project/data/sequences/%05d" % sid
        if (base + "/tag").encode() not in self.db:
            src = "/project/data/sequences/%05d" % template
            for k in list(self.keys(src)):
                rest = k[len(src):]
                if rest.startswith(b"/data/events/") or rest.startswith(b"/data/ticks/"):
                    continue
                self.put(base.encode() + rest, self.db[k])
        # The sequence keeps the template's own bpm (28800 in every user project); only the pattern BPM counts.
        self.put(base + "/data/length", u32(steps * TICKS_PER_STEP))
        return base

    def clear_events(self, sid):
        base = "/project/data/sequences/%05d/data/" % sid
        for sub in ("events/", "ticks/"):
            for k in list(self.keys(base + sub)):
                del self.db[k]

    def next_event_id(self, sid):
        ids = [int(m[1]) for k in self.keys("/project/data/sequences/%05d/data/events/" % sid)
               if (m := re.match(rb".*/events/(\d+)/tag$", k))]
        return max(ids, default=-1) + 1

    def add_note(self, pattern, track, step, note=60, bpm=None, steps=16):
        """One note trig with the track's default velocity and length."""
        self.legacy_only("add_note")
        sid = seq_id_for(pattern, track)
        if bpm is not None or ("/project/data/sequences/%05d/tag" % sid).encode() not in self.db:
            self.ensure_sequence(sid, bpm or self.pattern_bpm(pattern), steps)
        P = ("/project/data/sequences/%05d/data/" % sid).encode()
        tick = (step - 1) * TICKS_PER_STEP
        for k in list(self.keys(P + b"ticks/%010d/data/events/" % tick)):
            old = k.rsplit(b"/", 1)[1]
            if self.get(P + b"events/" + old + b"/data/data/data/data/data/pitch/some") == bytes([note]):
                return int(old)
        eid = self.next_event_id(sid)
        e = P + b"events/%010d/" % eid
        n = e + b"data/data/data/data/data/"
        self.put(P + b"events", b"")
        self.put(P + b"ticks", b"")
        for k, v in [(n + b"duration/none", b""), (n + b"pitch/some", bytes([note])), (n + b"velocity/none", b""),
                     (e + b"data/data/data/data/tag", b"NoteV2"), (e + b"data/data/data/tag", b"Note"),
                     (e + b"data/data/tag", b"EventDataV1"), (e + b"data/group/some", u16(step - 1)),
                     (e + b"data/schedule", u32(tick)), (e + b"tag", b"EventV1"),
                     (P + b"ticks/%010d/data/events" % tick, b""),
                     (P + b"ticks/%010d/data/events/%010d" % (tick, eid), b""),
                     (P + b"ticks/%010d/tag" % tick, b"TickV1")]:
            self.put(k, v)
        return eid

    def pattern_bpm(self, pattern):
        v = self.get("/project/data/patterns/%05d/data/metadata/data/bpm" % pattern)
        return struct.unpack("<I", v)[0] / 240 if v else 120.0

    def set_velocity(self, pattern, track, eid, vel):
        """Velocity byte 0-255 on one event (screen VEL = byte x 127 / 255; the default 201 shows as VEL 100)."""
        self.legacy_only("set_velocity")
        n = b"/project/data/sequences/%05d/data/events/%010d/data/data/data/data/data/" % (seq_id_for(pattern, track), eid)
        if n + b"velocity/none" in self.db:
            del self.db[n + b"velocity/none"]
        self.put(n + b"velocity/some", bytes([vel]))

    def set_track_length(self, pattern, track, steps):
        """Length of one track in one pattern (its sequence), creating the sequence if it is missing."""
        sid = seq_id_for(pattern, track)
        self.ensure_sequence(sid, self.pattern_bpm(pattern), steps)

    def set_pattern_meta(self, pattern, change=None, reset="Infinite", page_mode="Track"):
        """CHANGE in steps, RESET (only Infinite is decoded) and page mode of one pattern."""
        md = "/project/data/patterns/%05d/data/metadata/data/" % pattern
        if change is not None:
            self.put(md + "change_quantization", u32(change * TICKS_PER_STEP))
        if page_mode:
            self.put(md + "page_mode/data/tag", page_mode.encode())
        if reset == "Infinite":
            self.put(md + "reset_length/data/tag", b"Infinite")
            if (md + "reset_length/data/data").encode() in self.db:
                del self.db[(md + "reset_length/data/data").encode()]
        elif reset is not None:
            raise ValueError(f"RESET {reset!r} is not decoded; only Infinite")

    def set_transition(self, mode="Sequential"):
        self.put("/project/data/ui_settings/data/pattern_transition/data/tag", mode.encode())

    def set_fx_page(self, kit, track, lev=None, rout=None, sends=None):
        """Audio track node X07: 0 LEV, 1 ROUT, 3 always -6, 4/6/8 SND1-3 (docs/tonverk-project-format.md)."""
        node = track * 100 + 7
        if lev is None and rout is None and not sends:
            return
        if lev is not None:
            self.set_param(kit, node, 0, lev / 127)
        if rout is not None:
            self.set_param(kit, node, 1, ROUT.index(rout))
        self.set_param(kit, node, 3, -6)
        for i, v in (sends or {}).items():
            self.set_param(kit, node, 2 + 2 * i, v / 127)

    # ---- named parameters (tools/tvparams.py; spec format v2)

    def _allowed(self, name, st, unchecked):
        if st != tvparams.DEVICE and not unchecked:
            raise ValueError(f"{name}: screen scale not checked on the device (status {st}); "
                             "pass unchecked=True to write it anyway")

    def set_single(self, kit, track, page, values, unchecked=False):
        """Single Player keys by name on node X04, for example page "amp", values {"atk": 10, "dec": 64}.
        Screen values in, stored floats out (tvparams.encode). Raises before writing anything if a key is
        unknown, out of range, or not device-checked without `unchecked`."""
        node = track * 100 + 4
        todo = []
        for key, v in values.items():
            i, scale = tvparams.single_key(page, key)
            self._allowed(f"T{track} {page}.{key}", tvparams.status(page, key), unchecked)
            todo.append((i, tvparams.encode(scale, v)))
        for i, x in todo:
            self.set_param(kit, node, i, x)

    def set_insert_fx(self, kit, track, slot, machine, values=None, unchecked=False):
        """Insert FX `slot` 1 or 2 (node X05 or X06) on tracks 1 to 8: the machine by name (tvparams.FX_IDS),
        then its parameters by name. Same checks as set_single."""
        if not 1 <= track <= 8 or slot not in (1, 2):
            raise ValueError(f"insert FX: track 1 to 8 and slot 1 or 2, not T{track} FX{slot}")
        node = track * 100 + 4 + slot
        if machine not in tvparams.FX_IDS:
            raise ValueError(f"FX machine {machine!r}: one of {sorted(tvparams.FX_IDS)}")
        self._allowed(f"T{track} FX{slot} machine {machine}", tvparams.status("fx", machine), unchecked)
        todo = [(0, tvparams.FX_IDS[machine])]
        for key, v in (values or {}).items():
            i, scale = tvparams.fx_key(machine, key)
            self._allowed(f"T{track} FX{slot} {machine}.{key}", tvparams.status(f"fx:{machine}", key), unchecked)
            todo.append((i, tvparams.encode(scale, v)))
        for i, x in todo:
            self.set_param(kit, node, i, x)

    def node_params(self, kit, node):
        """{index: float} of one kit node."""
        out = {}
        pre = D + b"kits/%05d/data/presets/%05d/data/parameters/" % (kit, node)
        for k in self.keys(pre):
            m = re.match(rb".*/parameters/(\d+)/data/data$", k)
            if not m and self.packed:
                m = re.match(rb".*/parameters/(\d+)$", k)  # OS 1.5.0: the f32 is the key's own value
            if m and len(self.db[k]) == 4:
                out[int(m[1])] = struct.unpack("<f", self.db[k])[0]
        return out

    def read_named(self, kit, track):
        """Readback by name of track 1 to 8: {"single": {...} or None, "fx1": (machine, {...}), "fx2": ...}."""
        src = self.node_params(kit, track * 100 + 4)
        out = {"single": tvparams.decode_single(src) if src and int(src.get(0, -1)) == SINGLE_PLAYER else None}
        for slot in (1, 2):
            fx = self.node_params(kit, track * 100 + 4 + slot)
            out[f"fx{slot}"] = tvparams.decode_fx(fx) if fx else None
        return out

    def set_choke(self, kit, track, groups):
        """Choke groups of a Subtracks track (manual p. 50), groups = {"a": [2, 3], "b": [6]} with subtracks 1 to 8.
        All 8 subtracks are written: listed ones 1 (A) or 2 (B), the rest 0 (none), so the result does not depend
        on what the node held. Device-checked (DECODE TEST B5, tools/tvparams.py CHOKE_INDEX). Per kit."""
        node = track * 100 + 4
        if int(self.node_params(kit, node).get(0, -1)) != SUBTRACKS:
            raise ValueError(f"T{track}: choke groups need a Subtracks machine")
        member = {}
        for g, subs in groups.items():
            if g not in ("a", "b"):
                raise ValueError(f"T{track}: choke group {g!r} (a or b)")
            for s in subs:
                if not 1 <= s <= 8 or s in member:
                    raise ValueError(f"T{track}: choke subtrack {s} (1 to 8, once)")
                member[s] = g
        for s in range(1, 9):
            idx, value = tvparams.CHOKE_INDEX + s - 1, tvparams.CHOKE_GROUP[member.get(s, "none")]
            if not self.packed:
                self.set_param(kit, node, idx, value)
                continue
            # OS 1.5.0: same index and values (HEATED WIGGLE BEAT save, 2026-12-15); the device writes only
            # subtracks in a group, so "none" removes the key rather than storing 0.
            k = D + b"kits/%05d/data/presets/%05d/data/parameters/%05d" % (kit, node, idx)
            if value:
                self.packed_set_param(kit, node, idx, value)
            elif k in self.db:
                del self.db[k]

    def read_choke(self, kit, track):
        """{"a": [subtracks], "b": [subtracks]} of a Subtracks track; values other than 0, 1, 2 under "?"."""
        params = self.node_params(kit, track * 100 + 4)
        out = {"a": [], "b": []}
        for s in range(1, 9):
            v = params.get(tvparams.CHOKE_INDEX + s - 1, 0.0)
            name = next((g for g, x in tvparams.CHOKE_GROUP.items() if x == v), "?")
            if name != "none":
                out.setdefault(name, []).append(s)
        return out

    def set_compressor(self, kit, where, values):
        """Compressor on a bus (where = 1-4, track 8 + where, node X04, block from 14) or the mix (where = "mix",
        node 1604, block from 21). Missing values are left as they are. Encodings: docs/project-spec.md."""
        if where == "mix":
            node, first = 1604, 21
        else:
            node, first = (8 + where) * 100 + 4, 14
        self.set_param(kit, node, 0, 3)
        for i, name in enumerate(COMP_KEYS):
            if name in values:
                self.set_param(kit, node, first + i, comp_value(name, values[name]))

    def set_scs(self, kit, bus, source):
        """Sidechain source of a bus compressor: node X11 index 0 (0 MAIN, 1 TRK1, ...). Only TRK1 seen on the device."""
        self.set_param(kit, (8 + bus) * 100 + 11, 0, 0 if source == "MAIN" else int(source[3:]))

    def mapping_refs(self):
        """{(kit, node): (mapping id, parameter index)} of every Subtracks or Multi Player source node (X04, index 0
        the machine; the mapping at MAPPING_INDEX of the machine, a missing value is 0)."""
        refs = {}
        for k in list(self.keys(D + b"kits/")):
            m = re.match(rb".*/kits/(\d+)/data/presets/00(\d)04/data/parameters/00000/data/data$", k)
            mach = struct.unpack("<f", self.db[k])[0] if m else None
            if m and int(m[2]) >= 1 and mach in (MULTI_PLAYER, SUBTRACKS):
                kit, node, idx = int(m[1]), int(m[2]) * 100 + 4, MAPPING_INDEX[int(mach)]
                refs[(kit, node)] = (int(self.node_params(kit, node).get(idx, 0)), idx)
        return refs

    def compact_mappings(self):
        """Keep only the sample mappings a kit refers to, renumbered 0, 1, ... in their old order, and point each
        reference at its new id. Returns {old id: new id}. Why: DUB TECHNO 01 (2026-11-02) had our drum set at
        mapping 1 beside the template's unused mapping 0, and a device SAVE dropped mapping 1 while T2 still
        pointed at it; projects with the used drum set at mapping 0 kept it through a SAVE (AI TECHNO 01 V4)."""
        self.legacy_only("compact_mappings")
        refs = self.mapping_refs()
        pre = D + b"sample_mappings/"
        have = sorted(int(m[1]) for k in self.keys(pre) if (m := re.match(rb".*/sample_mappings/(\d+)/tag$", k)))
        used = sorted({m for m, _ in refs.values()})
        if set(used) - set(have):
            raise ValueError(f"kits refer to missing sample mappings {sorted(set(used) - set(have))}")
        new = {old: i for i, old in enumerate(used)}
        if all(new.get(i) == i for i in have):
            return new
        trees = {old: [(k[len(pre) + 11:], self.db[k]) for k in list(self.keys(pre + b"%010d/" % old))] for old in have}
        for old in have:
            for k in list(self.keys(pre + b"%010d/" % old)):
                del self.db[k]
        for old, i in new.items():
            for rest, v in trees[old]:
                self.put(pre + b"%010d/" % i + rest, v)
        for (kit, node), (old, idx) in refs.items():
            if new[old] != old:
                self.set_param(kit, node, idx, new[old])
                if idx != 7:  # Subtracks: keep index 7 equal to 168, as set_subtracks writes it (premortem 2026-12-11)
                    self.set_param(kit, node, 7, new[old])
        return new

    def add_drumset(self, name, slots, mapping_id=None):
        """A Subtracks drum set: 8 key zones (60 62 64 65 67 69 71 72), one velocity layer each, every sample slot
        with the seven `none` options the device writes (without them the Tonverk refuses the project, V3).
        Samples get ids counting down below the lowest id >= 8000, as the device does. Returns the mapping id."""
        self.legacy_only("add_drumset")
        if len(slots) != 8:
            raise ValueError("a drum set needs 8 slots")
        have = self.samples()
        high = [i for i in have if i >= 8000]
        sid = (min(high) - 1) if high else 8191
        if mapping_id is None:
            ids = [int(m[1]) for k in self.keys(D + b"sample_mappings/")
                   if (m := re.match(rb".*/sample_mappings/(\d+)/tag$", k))]
            mapping_id = max(ids, default=-1) + 1
        m = D + b"sample_mappings/%010d/" % mapping_id
        for k in list(self.keys(m)):
            del self.db[k]
        self.put(D + b"sample_mappings")
        self.put(m + b"data/key_zones")
        for n, path in enumerate(slots):
            base = D + b"samples/%010d/" % sid
            self.put(base + b"data/data", path.encode())
            self.put(base + b"data/tag", b"Sample")
            self.put(base + b"tag", b"SampleV1")
            key = SUBTRACK_NOTES[n]
            z = m + b"data/key_zones/%010d/" % n
            v = z + b"data/velocity_layers/0000000000/"
            s = v + b"data/sample_slots/0000000000/"
            for k, val in [(z + b"data/nominal_pitch", bytes([key])), (z + b"data/pitch_keycenter", f32(key)),
                           (z + b"data/velocity_layers", b""), (v + b"data/nominal_velocity", b"\xff"),
                           (v + b"data/sample_slots", b""), (s + b"data/sample_slot", u32(sid)),
                           *[(s + b"data/%s/none" % f, b"") for f in SLOT_OPTIONS],
                           (s + b"tag", b"MappedSampleSelectionV2"), (v + b"data/strategy/data/tag", b"Forward"),
                           (v + b"data/strategy/tag", b"SampleSelectionAlgorithmV2"), (v + b"tag", b"VelocityLayerV1"),
                           (z + b"tag", b"KeyZoneV1")]:
                self.put(k, val)
            sid -= 1
        self.put(m + b"data/kind/some/data/tag", b"DrumSet")
        self.put(m + b"data/kind/some/tag", b"SampleMappingKindV1")
        self.put(m + b"data/loaded_from/none")
        self.put(m + b"data/name", name.encode())
        self.put(m + b"tag", b"SampleMappingV3")
        return mapping_id

    def set_subtracks(self, kit, track, mapping_id, src_node):
        """Subtracks machine on a track: the SRC node copied from a device-loaded Subtracks track (src_node is a
        list of (key suffix, value) from read_node), then pointed at the mapping: index 168, which the device reads,
        and index 7 as well, as our builds did before 2026-12-11 (the device ignores it on Subtracks)."""
        self.legacy_only("set_subtracks")
        kp = D + b"kits/%05d/data/presets/%05d/" % (kit, track * 100 + 4)
        for k in list(self.keys(kp)):
            del self.db[k]
        for rest, v in src_node:
            self.put(kp + rest, v)
        self.set_param(kit, track * 100 + 4, MAPPING_INDEX[SUBTRACKS], mapping_id)
        self.set_param(kit, track * 100 + 4, 7, mapping_id)
        # Subtrack mutes work only with this flag on (factory: 1 on every Subtracks track); our builds left it 0,
        # so GLOBAL and PATTERN mutes of single subtracks did nothing (2026-12-15, tools/tvproj_fix_mutes.py).
        # Pattern `kit` uses kit `kit`; ensure_pattern copies the flag to the patterns made from it.
        flag = D + b"patterns/%05d/data/tracks/%05d/data/note_mutes_enabled" % (kit, track - 1)
        if flag in self.db:
            self.put(flag, b"\x01")

    # ---- OS 1.5.0 (packed) writers. Each builds only values decoded from device saves; machines, choke, levels
    # and anything else stay the device's. Rationale and sources: docs/tonverk-project-format.md, "OS 1.5.0 layout".
    def packed_only(self, what):
        if not self.packed:
            raise SystemExit(f"tvproj: {what} writes the OS 1.5.0 layout; this project is OS 1.4.x")

    def packed_add_sample(self, card_rel, high=False):
        """Add a card-relative path (`User/Wav Files/...`, as the device writes it) to the pool; reuse it if there.
        Single Player samples take low ids from 1 up; drum-set samples (`high`) count down from 8191, as the device
        numbers them. Value: 02, varint length, path."""
        self.packed_only("packed_add_sample")
        have = self.samples()
        for i, p in have.items():
            if p == card_rel:
                return i
        if high:
            i = min((i for i in have if i >= 8000), default=8192) - 1
        else:
            i = max((i for i in have if i < 8000), default=0) + 1
        raw = card_rel.encode()
        if D + b"samples" not in self.db:
            self.put(D + b"samples", b"")
        self.put(D + b"samples/%010d" % i, b"\x02" + enc_varint(len(raw)) + raw)
        return i

    def packed_set_param(self, kit, node, index, value):
        """One kit parameter (f32 as the key's own value, node tag NodePresetV3)."""
        self.packed_only("packed_set_param")
        base = D + b"kits/%05d/data/presets/%05d/" % (kit, node)
        if base + b"tag" not in self.db:
            self.put(base + b"tag", b"NodePresetV3")
        if base + b"data/parameters" not in self.db:
            self.put(base + b"data/parameters", b"")
        self.put(base + b"data/parameters/%05d" % index, f32(value))

    def packed_set_zones(self, mapping_id, sids):
        """Point zones of an existing packed sample mapping (a drum set the device made) at samples, {note: id}."""
        self.packed_only("packed_set_zones")
        k = D + b"sample_mappings/%010d" % mapping_id
        if k not in self.db:
            raise ValueError(f"sample mapping {mapping_id} does not exist; make the drum set on the device")
        notes = {p for p, _ in unpack_mapping(self.db[k])["zones"]}
        if set(sids) - notes:
            raise ValueError(f"mapping {mapping_id} has no zones {sorted(set(sids) - notes)}")
        self.put(k, repack_mapping_samples(self.db[k], sids))

    def packed_ensure_sequence(self, sid, steps=16, default_duration=None):
        """A sequence (one pattern track) as the device writes a new one, with its length in steps and, if given,
        the default note length in steps."""
        self.packed_only("packed_ensure_sequence")
        base = D + b"sequences/%05d/" % sid
        if D + b"sequences" not in self.db:
            self.put(D + b"sequences", b"")
        if base + b"tag" not in self.db:
            for rest, v in PACKED_SEQUENCE:
                self.put(base + rest, v)
        self.put(base + b"data/length", u32(steps * TICKS_PER_STEP))
        if default_duration is not None:
            self.put(base + b"data/default_note_duration", u32(round(default_duration * TICKS_PER_STEP)))
        return base

    def packed_add_note(self, pattern, track, step, note=60, vel=None, micro=0):
        """One note trig: packed event plus its id in the tick list of its tick ((step - 1) x 120 + micro, micro in
        ticks). `vel` is the stored byte (screen VEL x 255 / 127), None for the track default. The sequence must
        exist (packed_ensure_sequence). Returns the event id."""
        self.packed_only("packed_add_note")
        sid = seq_id_for(pattern, track)
        base = D + b"sequences/%05d/data/" % sid
        if D + b"sequences/%05d/tag" % sid not in self.db:
            raise ValueError(f"sequence {sid} missing; call packed_ensure_sequence first")
        tick = (step - 1) * TICKS_PER_STEP + micro
        if tick < 0:
            raise ValueError(f"T{track} step {step} micro {micro}: before the pattern start")
        ids = [int(m[1]) for k in self.keys(base + b"events/") if (m := re.match(rb".*/events/(\d+)$", k))]
        eid = max(ids, default=-1) + 1
        self.put(base + b"events/%010d" % eid, pack_event(step, note, vel, tick))
        tk = base + b"ticks/%010d" % tick
        self.put(tk, pack_ids((unpack_ids(self.db[tk]) if tk in self.db else []) + [eid]))
        return eid

    def clear_track_nodes(self, kit, track):
        """Delete every preset node of one audio track (nodes track*100 to track*100+99) in one kit."""
        for n in range(track * 100, track * 100 + 100):
            for k in list(self.keys(D + b"kits/%05d/data/presets/%05d/" % (kit, n))):
                del self.db[k]


ROUT = ["MIX AB", "OUT CD", "OUT EF", "BUS 1", "BUS 2", "BUS 3", "BUS 4"]
COMP_KEYS = ["scf", "thr", "rat", "atk", "rel", "mup", "mix"]  # preset order of the compressor block
RATIOS = [1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 16.0, 20.0]  # manual p. 103, stored as n / 7
SLOT_OPTIONS = [b"keep_looping_on_release", b"loop_crossfade", b"loop_end", b"loop_mode", b"loop_start",
                b"trim_end", b"trim_start"]


def comp_value(name, v):
    """Screen value to stored 0-1: SCF bipolar (v + 64) / 127, RAT n / 7, the rest v / 127 (MUP raw)."""
    if name == "rat":
        return RATIOS.index(float(v)) / 7
    if name == "scf":
        return (v + 64) / 127
    return v / 127


def read_node(path, kit, node):
    """(key suffix, value) pairs of one kit node in a project COPY, for copying a machine from a device project.
    Read only, from a temporary copy, so the source folder is never written."""
    import tempfile
    from rocksdict import AccessType
    tmp = tempfile.mkdtemp()
    try:
        shutil.copytree(path, tmp + "/p")
        db = Rdict(tmp + "/p", options=Options(raw_mode=True), access_type=AccessType.read_only())
        b = D + b"kits/%05d/data/presets/%05d/" % (kit, node)
        out = [(k[len(b):], db[k]) for k in db.keys(from_key=b) if k.startswith(b)]
        db.close()
    finally:
        shutil.rmtree(tmp)
    return out


def clone_project(src, dst):
    """Copy a project folder (a local copy, never the card) to a new local folder."""
    src, dst = Path(src), Path(dst)
    if dst.exists():
        raise SystemExit(f"tvproj: {dst} exists; refusing to overwrite")
    shutil.copytree(src, dst)
    cfg = dst / "rocksdict-config.json"
    if cfg.exists():
        cfg.unlink()
    return dst
