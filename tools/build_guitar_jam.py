#!/usr/bin/env python3
"""One-pattern jam projects for a Tonverk and a guitar, from the user's AQUATIC SUBSPACE A01 (OS 1.5.0 save).

    vendor/rocksdb/.venv/bin/python tools/build_guitar_jam.py techno <backup of AQUATIC SUBSPACE> <new folder>

Plan: docs/guitar-jam-plan.md. The kit of A01 (machines, samples, levels, effects, routing) is not touched; only the
trigs of T1, T3 and T6 are thinned out and spread over 4 bars, every other pattern is removed, T6 and T7 are taken
off the GLOBAL mute, and the empty T7 gets the usual default note. Every trig is one of A01's own, with its velocity, length, micro timing, condition and locks.
Never run it on the card; copy the result to the card as a NEW folder after tools/tvproj_check.py PASS.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tvproj import (D, TICKS_PER_STEP, Project, clone_project, f32, pack_event, pack_ids, pack_modifiers,  # noqa: E402
                    seq_id_for, u16, u32, unpack_event, unpack_modifiers)

BARS, BAR = 4, 16
# Per option: tempo, tracks to rewrite and tracks to unmute. "every": A01 trigs (step, note) kept in all bars;
# "last": the extra ones of bar 4; "always": steps that lose their FILL condition in bar 4.
OPTIONS = {
    "techno": {
        "bpm": 124,
        "tracks": {
            # Kick on every beat. A01 plays 15 and 16 only while [FILL] is held; bar 4 plays them by itself.
            1: {"every": [(1, 60), (5, 60), (9, 60), (13, 60), (15, 60), (16, 60)], "always": [15, 16]},
            # Clap and snare on 2 and 4, the FILL snare, the muted cowbell; two rims a bar, A01's five in bar 4.
            3: {"every": [(5, 60), (13, 60), (5, 62), (13, 62), (15, 62), (3, 65), (10, 65), (13, 65),
                          (4, 64), (11, 64)], "last": [(1, 64), (7, 64), (13, 64)]},
            # Bass on A only (33 and 45), never on a beat, so any chord of the guitarist fits; a pickup into bar 1.
            6: {"every": [(4, 45), (7, 33), (11, 33), (12, 45)], "last": [(16, 33)]},
        },
        "unmute": [6, 7],  # T7 has no trigs: it waits for the recorded guitar chord, which a mute would silence
        # A01 leaves T7 at default note 53, seven semitones under a sample's own pitch; a new trig there would play
        # the recorded chord too low. The TRIG page is not part of the preset, so a preset reset keeps it.
        "default_note": {7: 60},
    },
}


def keep_pattern(p, keep=0):
    """Remove every pattern but `keep`: its keys, its 16 sequences and the nodes of its kit. The kit itself stays with
    an empty preset list, as in a device save with one pattern (HEATED WIGGLE BEAT). `keep` becomes the open one."""
    for k in list(p.keys(D)):
        m = re.match(rb"/project/data/(patterns|sequences|kits)/(\d+)/(data/presets/)?", k)
        if not m:
            continue
        n = int(m[2]) // 16 if m[1] == b"sequences" else int(m[2])
        if n != keep and (m[1] != b"kits" or (m[3] and len(k) > m.end())):
            del p.db[k]
    p.put(D + b"master_track/data/pattern_id", u16(keep))


def read_track(p, track, pattern=0):
    """({(step, note): (velocity byte, micro ticks, event modifiers or None)}, {step: group modifiers})."""
    base = D + b"sequences/%05d/data/" % seq_id_for(pattern, track)
    events, groups = {}, {}
    for k in p.keys(base):
        if (m := re.match(rb".*/data/events/(\d+)$", k)):
            step, note, vel, tick = unpack_event(p.db[k])
            events[step, note] = (vel, tick - (step - 1) * TICKS_PER_STEP,
                                  p.get(base + b"event_modifiers/" + m[1]))
        elif (m := re.match(rb".*/data/group_modifiers/(\d+)$", k)):
            groups[int(m[1]) + 1] = p.db[k]
    return events, groups


def write_track(p, track, steps, trigs, groups, pattern=0):
    """Replace the trigs of one track: `trigs` [(step, note, velocity byte, micro, event modifiers)], `groups` {step:
    group modifiers}. Track defaults (note, length, velocity, retrig) and per-note modifiers stay."""
    base = D + b"sequences/%05d/data/" % seq_id_for(pattern, track)
    for k in list(p.keys(base)):
        if re.match(rb".*/data/(events|ticks|event_modifiers|group_modifiers)/\d+$", k):
            del p.db[k]
    p.put(base + b"length", u32(steps * TICKS_PER_STEP))
    ticks = {}
    for eid, (step, note, vel, micro, mods) in enumerate(sorted(trigs, key=lambda t: t[:2])):
        tick = (step - 1) * TICKS_PER_STEP + micro
        p.put(base + b"events/%010d" % eid, pack_event(step, note, vel, tick))
        ticks.setdefault(tick, []).append(eid)
        if mods is not None:
            p.put(base + b"event_modifiers/%010d" % eid, mods)
    for tick, ids in ticks.items():
        p.put(base + b"ticks/%010d" % tick, pack_ids(ids))
    for step, mods in groups.items():
        p.put(base + b"group_modifiers/%05d" % (step - 1), mods)


def always_once(b):
    """The step's modifiers without its FILL condition and with retrig off (RTRG): T1 has retrig on at 1/4 with LEN
    1/4, and a repeat at the very end of LEN would put a stray kick on step 3 or 4 of bar 1 (premortem 2026-12-20)."""
    m = {k: v for k, v in unpack_modifiers(b).items() if k != "condition"}
    return pack_modifiers(m | {"repeat_enabled": (f32(0), None)})


def build(option, src, dst):
    plan = OPTIONS[option]
    clone_project(src, dst)
    with Project(dst) as p:
        if not p.packed:
            raise SystemExit("not an OS 1.5.0 save")
        keep_pattern(p, 0)
        for track, t in plan["tracks"].items():
            events, groups = read_track(p, track)
            trigs, new_groups = [], {}
            for bar in range(BARS):
                last = bar == BARS - 1
                for step, note in t["every"] + (t.get("last", []) if last else []):
                    trigs.append((bar * BAR + step, note, *events[step, note]))
                    if step in groups:
                        g = groups[step]
                        new_groups[bar * BAR + step] = (always_once(g) if last and step in t.get("always", [])
                                                        else g)
            write_track(p, track, BARS * BAR, trigs, new_groups)
        p.ensure_pattern(0, bpm=plan["bpm"], steps=BARS * BAR)
        for track in plan["unmute"]:
            p.put(D + b"tracks/%05d/data/muted/data/direct" % (track - 1), b"\x00")
        for track, note in plan["default_note"].items():
            p.put(D + b"sequences/%05d/data/default_note" % seq_id_for(0, track), bytes([note]))
    return Path(dst)


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in OPTIONS:
        raise SystemExit(__doc__)
    print(build(*sys.argv[1:]))
