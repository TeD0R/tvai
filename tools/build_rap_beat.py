#!/usr/bin/env python3
"""Rap / vocal-first boom-bap beat (HANDOVER item 62) written into a device-made OS 1.5.0 project.

    vendor/rocksdb/.venv/bin/python tools/build_rap_beat.py <backup of the device save> <new folder>

The user makes the project on the device (T1 and T2 Single Player, T3 and T4 Subtracks with their empty "New" drum
sets, TEMPO 90, swing) and saves it; this script copies that backup to a new local folder and adds only what is
decoded for the packed layout: the samples (from `User/Wav Files/`, referenced in place, never the macOS `._`
files), the Single Player sample links (SRC index 7), the drum-set zones, and the A01 trigs over 32 steps. Machines,
levels and swing stay the device's. Choke (T4 subtracks 1 and 2 in group A) is written since the user's save
showed its OS 1.5.0 position (2026-12-15); the build on the card predates that, and the user set it by hand. Never run it on the card; copy the result to the card as a NEW folder after tools/tvproj_check.py PASS.

Key E: the 808 sample is rooted on E1 (measured 41.2 Hz) and Single Player note 60 plays it at its own pitch, so
note 60 = E, 67 = B, 58 = D, 72 = E an octave up. The kick stays at D (73 Hz, user 2026-12-15).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tvproj import Project, clone_project, seq_id_for  # noqa: E402

WAV = "User/Wav Files/"
KICK = WAV + "Kan Yeah Kit/K_Kick_202.wav"          # centroid 929 Hz, 0.31 s, D2
BASS = WAV + "Bonus Bass Samples/Bass_1_E1.wav"     # E1 exact, 7.9 s sustain
T3_ZONES = {60: WAV + "Kan Yeah Kit/K_Snare_202.wav",   # 2.5 kHz, 0.21 s: the backbeat
            62: WAV + "Kan Yeah Kit/K_Clap_201.wav",    # 4.8 kHz: layer on the last backbeat
            64: WAV + "Kan Yeah Kit/KW_Snare_202.wav"}  # 3.5 kHz, 0.10 s: ghost notes
T4_ZONES = {60: WAV + "Kan Yeah Kit/K_Hat_204.wav",     # closed, 9.4 kHz, 0.07 s
            62: WAV + "Kan Yeah Kit/K_Hat_201.wav"}     # open, 6.9 kHz, 0.24 s
# Levels (max 50 ms RMS, measured 2026-12-15): kick -0.9 and 808 -1.8 dBFS, both hot and on the same steps, so
# the 808 sits lower in velocity; hats -27 dBFS, 26 dB under the kick, so they take the top velocities and still
# need LEV or AMP level up on the device.
STEPS = 32
LATE = 10  # ticks (120 a step): about 14 ms at 90 BPM, a lazy backbeat


def vel(screen):
    return round(screen * 255 / 127)


# (step, note, screen VEL, micro ticks) per track; two bars of 16ths.
TRIGS = {
    1: [(1, 60, 118, 0), (8, 60, 88, 0), (11, 60, 110, 0),
        (17, 60, 118, 0), (27, 60, 110, 0), (31, 60, 78, 0)],
    2: [(1, 60, 96, 0), (11, 67, 88, 0), (17, 60, 96, 0), (27, 58, 88, 0), (31, 60, 72, 0)],
    3: [(5, 60, 110, LATE), (13, 60, 112, LATE), (21, 60, 110, LATE), (29, 60, 114, LATE), (29, 62, 80, LATE),
        (15, 64, 40, 0), (24, 64, 34, 0), (32, 64, 46, 0)],
    4: [(s, 60, 124 if s % 4 == 1 else 100, 0) for s in range(1, 32, 2) if s != 31]
       + [(16, 60, 72, 0), (26, 60, 68, 0), (31, 62, 116, 0)],
}
DURATION = {2: 3}
CHOKE = {4: {"a": [1, 2]}}  # closed hat cuts the open hat; index 160 + subtrack - 1, decoded from the user's save  # default note length in steps: the 808 notes never overlap (closest pair 4 steps apart)


def build(src, dst):
    clone_project(src, dst)
    with Project(dst) as p:
        if not p.packed:
            raise SystemExit("not an OS 1.5.0 save; make the project on the device first")
        for track, path in ((1, KICK), (2, BASS)):
            mach = p.node_params(0, track * 100 + 4).get(0)
            if mach != 0.0:
                raise SystemExit(f"T{track} is not Single Player on the device (machine {mach})")
            p.packed_set_param(0, track * 100 + 4, 7, p.packed_add_sample(path))
        for track, zones in ((3, T3_ZONES), (4, T4_ZONES)):
            params = p.node_params(0, track * 100 + 4)
            if params.get(0) != 2.0:
                raise SystemExit(f"T{track} is not Subtracks on the device")
            mid = int(params.get(168, 0))
            p.packed_set_zones(mid, {n: p.packed_add_sample(path, high=True) for n, path in zones.items()})
        for track, groups in CHOKE.items():
            p.set_choke(0, track, groups)
        p.ensure_pattern(0, steps=STEPS)
        for track, trigs in TRIGS.items():
            p.packed_ensure_sequence(seq_id_for(0, track), STEPS, DURATION.get(track))
            for step, note, v, micro in sorted(trigs):
                p.packed_add_note(0, track, step, note, vel(v), micro)
    return dst


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(build(sys.argv[1], sys.argv[2]))
