"""Build the first arranged project: simple, ordered techno from card samples (docs/arrangement-plan.md).

Usage: vendor/rocksdb/.venv/bin/python tools/make_techno_simple.py <template copy> <new local dir> [--bars N]
The template is a LOCAL copy of a user project (DELICATE PLAIN). The result is a new local folder;
copying it to User/Projects/<NAME>/ on the card is a separate, manual step after a backup.

Eight Single Player tracks (one element each, so every element has its own mute), 128 BPM, A minor,
patterns A01 to A08 in playing order. Factory tonal samples are rooted on C (note 60 = C), so A is 57.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tvproj import SINGLE_PLAYER, Project, clone_project  # noqa: E402

F = "Elektron/Tonverk Factory Library/3-Single Samples/"
SOUNDS = {
    1: ("kick", F + "1-Drum hits/1-Bass drums/2-Synthetic/BD Hybrid Bullet.wav", 60),
    2: ("clap", F + "1-Drum hits/6-Claps/1-Universal/CP Classic Bullet.wav", 60),
    3: ("closedhat", F + "1-Drum hits/3-Hihats/1-Natural/HH Hybrid Bullet closed.wav", 60),
    4: ("openhat", F + "1-Drum hits/3-Hihats/1-Natural/HH Hybrid Bullet open.wav", 60),
    5: ("bass", F + "2-Tonal/Basses/1-Hit/Polaroid Pulse.wav", 57),
    6: ("chord", "User/Elektron Site/Twin Shot Sound Pack/CHORD Ken.wav", 60),  # A minor stab, rooted A
    7: ("pad", F + "2-Tonal/Pads/Tendril Am.wav", 60),
    8: ("tex", F + "3-Textures/Soundscapes/Empty Factory.wav", 60),
}
RISER = F + "4-FX/Long/FX Cinematic.wav"

# Steps within one bar (1-16) for each part.
PARTS = {
    "kick": [1, 5, 9, 13],
    "clap": [5, 13],
    "clap4": [1, 5, 9, 13],
    "closedhat": [3, 7, 11, 15],
    "closedhat16": [2, 4, 6, 8, 10, 12, 14, 16],
    "openhat": [3, 7, 11, 15],
    "bass": [3, 7, 11, 15],
    "chord": [1],
    "pad": [1],
    "tex": [1],
}
# (pattern, label, bars to play, parts). The chord stab plays on bar 1 of every 2 when patterns are 2+ bars long.
SECTIONS = [
    (0, "Intro", 16, ["kick", "closedhat", "tex"]),
    (1, "Groove in", 16, ["kick", "closedhat", "bass", "clap", "tex"]),
    (2, "Groove", 32, ["kick", "closedhat16", "bass", "clap", "chord", "openhat"]),
    (3, "Break", 16, ["pad", "chord", "tex"]),
    (4, "Build", 8, ["kick", "clap4", "closedhat", "tex"]),
    (5, "Peak", 32, ["kick", "closedhat16", "openhat", "bass", "clap", "chord", "pad"]),
    (6, "Groove out", 16, ["kick", "closedhat16", "openhat", "bass", "clap"]),
    (7, "Outro", 16, ["kick", "closedhat", "tex"]),
]
TRACK_OF = {"kick": 1, "clap": 2, "clap4": 2, "closedhat": 3, "closedhat16": 3, "openhat": 4, "bass": 5, "chord": 6, "pad": 7, "tex": 8}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("template")
    ap.add_argument("dest")
    ap.add_argument("--bpm", type=float, default=128.0)
    ap.add_argument("--bars", type=int, default=1, help="bars per pattern (16 steps each)")
    a = ap.parse_args()
    import csv
    cat = {r["path"] for r in csv.DictReader(open(Path(__file__).resolve().parent.parent / "docs/data/factory-catalogue.csv"))}
    missing = [x for x in [v[1] for v in SOUNDS.values()] + [RISER] if x not in cat]
    if missing:
        raise SystemExit(f"not in the catalogue: {missing}")
    steps = 16 * a.bars
    d = clone_project(a.template, a.dest)
    plan = {"bpm": a.bpm, "bars_per_pattern": a.bars, "tracks": {}, "patterns": []}
    with Project(d) as p:
        # Clear the template's own trigs and machines on the tracks we use.
        for t in range(1, 9):
            p.clear_events(t - 1)
        for t in range(1, 9):  # tracks 1-8 only (nodes t*100 + 0..99); tracks 9-16 keep the template's
            for n in range(t * 100, t * 100 + 100):
                for k in list(p.keys("/project/data/kits/00000/data/presets/%05d/" % n)):
                    del p.db[k]
        ids = {t: p.add_sample(path) for t, (_, path, _) in SOUNDS.items()}
        riser = p.add_sample(RISER)
        for t, sid in ids.items():
            p.set_machine(0, t, SINGLE_PLAYER, sid)
            plan["tracks"][t] = {"role": SOUNDS[t][0], "sample": SOUNDS[t][1], "id": sid, "note": SOUNDS[t][2]}
        for pat, label, bars, parts in SECTIONS:
            p.ensure_pattern(pat, bpm=a.bpm, steps=steps)
            if pat:
                p.copy_kit(0, pat)
            if label == "Build":
                p.set_machine(pat, 8, SINGLE_PLAYER, riser)
            for part in parts:
                t = TRACK_OF[part]
                for bar in range(a.bars):
                    if part == "chord" and bar % 2:
                        continue
                    if part in ("pad", "tex") and bar:
                        continue
                    for s in PARTS[part]:
                        p.add_note(pat, t, bar * 16 + s, SOUNDS[t][2], bpm=a.bpm, steps=steps)
            plan["patterns"].append({"pattern": f"A{pat + 1:02d}", "label": label, "play_bars": bars,
                                     "repeats": bars // a.bars, "parts": parts})
    (Path(d).parent / (Path(d).name + ".plan.json")).write_text(json.dumps(plan, indent=1))
    print(json.dumps(plan, indent=1))


if __name__ == "__main__":
    main()
