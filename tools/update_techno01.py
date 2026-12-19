"""Second pass on AI TECHNO 01 (user approved all proposals, 2026-11-01).

Usage: vendor/rocksdb/.venv/bin/python tools/update_techno01.py <device-saved local copy> <new local dir> <subtracks template copy>

Starts from the copy the Tonverk saved (so the user's own edits stay) and:
1. CHANGE per pattern = section length (A05 128 steps, the rest 256), RESET INF, page mode Track on every pattern,
   so the chain A01 A02 A03 A03 A04 A05 A06 A06 A07 A08 plays the whole track.
2. Percussion on Subtracks: T2 becomes a Subtracks drum set (8 zones on 60 62 64 65 67 69 71 72);
   the clap, closed hat and open hat trigs move to T2 as notes 60, 62, 64; T3 and T4 are emptied. The kick stays alone on T1.
3. A04 break: the pad on its own 64-step track length (one trig), the texture on 128 steps, a 32-step dub chord rhythm,
   a quiet shaker (Subtracks note 67, velocity byte 161 = VEL 80; bytes run 0-255 and the default 201 shows as VEL 100.
   v2 on the card used 0x50, which is VEL 40; corrected 2026-11-01 for V3).
4. The mix compressor (node 1604 parameter 0 = 3) in every kit.
Not written (encoding unknown): bus routing, send levels, the SND2 delay throw, bus compressors.
The Subtracks node is copied from DELICATE PLAIN node 104 (a device-loaded Subtracks track); the mapping
copies the shape of a device-made drum set (8 zones, nominal_velocity 0xff, loaded_from none).
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tvproj import SUBTRACK_NOTES, TICKS_PER_STEP, Project, clone_project, f32, u32  # noqa: E402

F = "Elektron/Tonverk Factory Library/"
S1 = F + "3-Single Samples/1-Drum hits/"
DS = F + "2-Drum Sets/1-Synthetic Drums/"
PERC = [  # (subtrack, role, path); key = SUBTRACK_NOTES[subtrack - 1]
    (1, "clap", S1 + "6-Claps/1-Universal/CP Classic Bullet.wav"),
    (2, "closedhat", S1 + "3-Hihats/1-Natural/HH Hybrid Bullet closed.wav"),
    (3, "openhat", S1 + "3-Hihats/1-Natural/HH Hybrid Bullet open.wav"),
    (4, "rim", S1 + "7-Rimshots/RS Hybrid Bullet.wav"),
    (5, "shaker", DS + "Royalty/7_Shaker_Royalty.wav"),
    (6, "ride", DS + "Hybrid Bullet/8_Ride_HybridBullet.wav"),
    (7, "tom", DS + "Hybrid Bullet/3_Tom_HybridBullet.wav"),
    (8, "crash", S1 + "4-Cymbals/1-Universal/CY Hybrid Crash.wav"),
]
MAPPING_ID = 0
SLOT_OPTIONS = [b"keep_looping_on_release", b"loop_crossfade", b"loop_end", b"loop_mode", b"loop_start",
                b"trim_end", b"trim_start"]
SHAKER_VEL = 161  # velocity byte, 0-255; VEL on screen = byte x 127 / 255, so 161 = 80 (default 201 = 100)
CHANGE = {0: 256, 1: 256, 2: 256, 3: 256, 4: 128, 5: 256, 6: 256, 7: 256}
NOTE = {2: 60, 3: 62, 4: 64}  # old Single Player track -> Subtracks note on T2
P = b"/project/data/"


def add_mapping(p):
    have = p.samples()
    sid = min(i for i in have if i >= 8000) - 1 if any(i >= 8000 for i in have) else 8191
    m = P + b"sample_mappings/%010d/" % MAPPING_ID
    for k in list(p.keys(m)):
        del p.db[k]
    p.put(P + b"sample_mappings")
    p.put(m + b"data/key_zones")
    used = {}
    for n, (sub, role, path) in enumerate(PERC):
        if path in have.values():  # mapping samples get their own high ids, like the device does
            pass
        base = P + b"samples/%010d/" % sid
        p.put(base + b"data/data", path.encode())
        p.put(base + b"data/tag", b"Sample")
        p.put(base + b"tag", b"SampleV1")
        key = SUBTRACK_NOTES[sub - 1]
        z = m + b"data/key_zones/%010d/" % n
        v = z + b"data/velocity_layers/0000000000/"
        s = v + b"data/sample_slots/0000000000/"
        for k, val in [(z + b"data/nominal_pitch", bytes([key])), (z + b"data/pitch_keycenter", f32(key)),
                       (z + b"data/velocity_layers", b""), (v + b"data/nominal_velocity", b"\xff"),
                       (v + b"data/sample_slots", b""), (s + b"data/sample_slot", u32(sid)),
                       # Every device-made sample slot (7243 of 7243 zones) holds these seven options; drum sets
                       # leave them all `none`. v2 and V3 lacked them and the Tonverk refused V3 as corrupt.
                       *[(s + b"data/%s/none" % f, b"") for f in SLOT_OPTIONS],
                       (s + b"tag", b"MappedSampleSelectionV2"), (v + b"data/strategy/data/tag", b"Forward"),
                       (v + b"data/strategy/tag", b"SampleSelectionAlgorithmV2"), (v + b"tag", b"VelocityLayerV1"),
                       (z + b"tag", b"KeyZoneV1")]:
            p.put(k, val)
        used[role] = (key, sid)
        sid -= 1
    p.put(m + b"data/kind/some/data/tag", b"DrumSet")
    p.put(m + b"data/kind/some/tag", b"SampleMappingKindV1")
    p.put(m + b"data/loaded_from/none")
    p.put(m + b"data/name", b"AI T01 Perc")
    p.put(m + b"tag", b"SampleMappingV3")
    return used


def events(p, sid):
    """(step, pitch, velocity byte or None) for every note in a sequence."""
    out = []
    base = b"/project/data/sequences/%05d/data/events/" % sid
    ids = sorted({k[len(base):len(base) + 10] for k in p.keys(base) if len(k) > len(base) + 10})
    for e in ids:
        n = base + e + b"/data/data/data/data/data/"
        tick = struct.unpack("<I", p.get(base + e + b"/data/schedule"))[0]
        pitch = p.get(n + b"pitch/some")
        vel = p.get(n + b"velocity/some")
        out.append((tick // TICKS_PER_STEP + 1, pitch[0] if pitch else 60, vel))
    return out


def set_velocity(p, sid, eid, vel):
    n = b"/project/data/sequences/%05d/data/events/%010d/data/data/data/data/data/" % (sid, eid)
    if n + b"velocity/none" in p.db:
        del p.db[n + b"velocity/none"]
    p.put(n + b"velocity/some", bytes([vel]))


def set_seq_length(p, pattern, track, steps):
    p.put("/project/data/sequences/%05d/data/length" % (pattern * 16 + track - 1), u32(steps * TICKS_PER_STEP))


def subtracks_node(tmpl):
    """The Subtracks SRC node of a device-loaded Subtracks track (template copy, kit 0 node 104)."""
    with Project(tmpl) as t:
        b = b"/project/data/kits/00000/data/presets/00104/"
        return [(k[len(b):], t.db[k]) for k in t.keys(b)]


def main():
    src, dest, tmpl = sys.argv[1:4]
    sub_node = subtracks_node(tmpl)
    d = clone_project(src, dest)
    with Project(d) as p:
        used = apply(p, sub_node, compressor_kit=0)
    print("written", d, "mapping samples", used)


def apply(p, sub_node, compressor_kit=0):
    """The v2 changes (docstring above) on an open Project. The mix compressor of `compressor_kit` goes to every kit."""
    if True:
        used = add_mapping(p)
        cb = b"/project/data/kits/%05d/data/presets/01604/" % compressor_kit
        compressor = [(k[len(cb):], p.db[k]) for k in p.keys(cb)]
        assert compressor, f"kit {compressor_kit} has no mix compressor"
        for kit in range(8):
            kp = b"/project/data/kits/%05d/data/presets/" % kit
            for node in range(200, 500):  # T2 to T4 nodes
                for k in list(p.keys(kp + b"%05d/" % node)):
                    del p.db[k]
            for rest, v in sub_node:
                p.put(kp + b"00204/" + rest, v)
            p.set_param(kit, 204, 7, MAPPING_ID)
            for rest, v in compressor:
                p.put(kp + b"01604/" + rest, v)
        for pat in range(8):
            md = "/project/data/patterns/%05d/data/metadata/data/" % pat
            p.put(md + "change_quantization", u32(CHANGE[pat] * TICKS_PER_STEP))
            p.put(md + "page_mode/data/tag", b"Track")
            p.put(md + "reset_length/data/tag", b"Infinite")
            if (md + "reset_length/data/data").encode() in p.db:
                del p.db[(md + "reset_length/data/data").encode()]
            # Move T2-T4 trigs onto T2 as Subtracks notes.
            moved = []
            for t in (2, 3, 4):
                sid = pat * 16 + t - 1
                moved += [(step, NOTE[t]) for step, _, _ in events(p, sid)]
                p.clear_events(sid)
            for step, note in sorted(moved):
                p.add_note(pat, 2, step, note)
        # A04 break (pattern 3): pad 64 steps, texture 128, chord 32-step dub rhythm, quiet shaker.
        pat = 3
        for t in (6, 7, 8):
            p.clear_events(pat * 16 + t - 1)
        set_seq_length(p, pat, 7, 64)
        p.add_note(pat, 7, 1, 60)
        set_seq_length(p, pat, 8, 128)
        p.add_note(pat, 8, 1, 60)
        set_seq_length(p, pat, 6, 32)
        for step in (1, 4, 7, 19, 23, 27):  # bar 1: 1, 1a, 2e (dotted); bar 2: the offbeats 2+, 3+, 4+ minus one
            p.add_note(pat, 6, step, 60)
        shaker = used["shaker"][0]
        for step in (3, 7, 11, 15):
            eid = p.add_note(pat, 2, step, shaker)
            set_velocity(p, pat * 16 + 1, eid, SHAKER_VEL)
    return used


if __name__ == "__main__":
    main()
