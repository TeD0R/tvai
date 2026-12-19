"""Write an arrangement as SONG ROWS over one device-made pattern. The pattern is never copied or changed.

    vendor/rocksdb/.venv/bin/python tools/tvsong.py <device save copy> <plan.toml> <new folder>

Same plan format as tools/tvproj_arrange_pattern.py (docs/project-spec.md): each section becomes one row of song 1,
playing `source` with PLAY COUNT = bars, a track not in `play` muted, and the notes in `drop` muted on their
subtrack. END is LOOP. Song 1 of the copy is replaced. Layout: docs/tonverk-project-format.md, "Song rows"
(decoded from one two-row device save, OS 1.5.0 only). Not yet seen in a device save, so check on the screen:
PLAY COUNT = stored value + 1, and a mute set in a row.
"""
import argparse
import shutil
import struct
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tvproj import D, Project, clone_project  # noqa: E402
from tvproj_arrange_pattern import validate  # noqa: E402
from tvproj_pattern import pattern_index  # noqa: E402

ROWS_MAX = 99  # manual 10.11
TICKS = 120


def u16(v):
    return struct.pack("<H", v)


def u32(v):
    return struct.pack("<I", v)


def note_mask(notes):
    """32 bytes, bit n = MIDI note n, least significant bit first."""
    return sum(1 << n for n in notes).to_bytes(32, "little")


def song_keys(rows, song_bpm=28800, song=0):
    """Keys of one song. rows: [{label: str or None, pattern, repeat, length (ticks), bpm (BPM x 240),
    muted: set of tracks 1-16, notes: {track: set of MIDI notes}}]"""
    base = D + b"songs/%05d" % song
    out = {base + b"/tag": b"SongV1",
           base + b"/data/metadata/tag": b"SongMetadataV1",
           base + b"/data/metadata/data/bpm": u32(song_bpm),
           base + b"/data/metadata/data/name": b"",
           base + b"/data/metadata/data/end_behavior/tag": b"SongEndBehaviorV1",
           base + b"/data/metadata/data/end_behavior/data/tag": b"Repeat",
           base + b"/data/rows": b""}
    for r, row in enumerate(rows):
        k = base + b"/data/rows/%05d" % r
        d = k + b"/data/"
        out[k + b"/tag"] = b"SongRowV2"
        out[d + b"pattern_slot"] = u16(row["pattern"])
        out[d + b"repeat_count"] = u16(row["repeat"])
        for name, tag, value in ((b"bpm", b"SongRowBpmV1", row["bpm"]), (b"length", b"SongRowLengthV1", row["length"])):
            out[d + name + b"/tag"] = tag
            out[d + name + b"/data/tag"] = b"Own"
            out[d + name + b"/data/data"] = u32(value)
        out[d + b"label/tag"] = b"SongRowLabelV1"
        if row["label"] is None:
            out[d + b"label/data/tag"] = b"PatternName"
        else:
            out[d + b"label/data/tag"] = b"Text"
            out[d + b"label/data/data"] = row["label"].encode()
        out[d + b"mute"] = b""
        for t in range(1, 17):
            m = d + b"mute/%05d" % (t - 1)
            out[m + b"/tag"] = b"MuteSoloComponentsV1"
            out[m + b"/data/direct"] = b"\x01" if t in row["muted"] else b"\x00"
            out[m + b"/data/notes"] = note_mask(row["notes"].get(t, ()))
    return out


def plan_rows(plan, steps, bpm):
    out = []
    for s in plan["sections"]:
        if (s["bars"] * 16) % steps:
            raise SystemExit(f"tvsong: {s.get('label')}: {s['bars']} bars do not divide into plays of {steps} steps")
        out.append({"label": s.get("label") or None, "pattern": pattern_index(plan.get("source", "A01")),
                    "repeat": s["bars"] * 16 // steps - 1, "length": steps * TICKS, "bpm": bpm,
                    "muted": set(range(1, 9)) - set(s.get("play", [])),
                    "notes": {int(t): set(n) for t, n in s.get("drop", {}).items()}})
    return out


def write_song(src, plan, dest):
    bad = validate(plan)
    if any("pattern" in s for s in plan.get("sections", [])):
        bad.append("a song row plays the source pattern; remove `pattern` from the sections")
    if len(plan.get("sections", [])) > ROWS_MAX:
        bad.append(f"a song holds {ROWS_MAX} rows")
    if bad:
        raise SystemExit("plan: " + "; ".join(bad))
    d = clone_project(src, dest)
    with Project(d) as p:
        if not p.packed:
            raise SystemExit("tvsong: song rows are decoded for the OS 1.5.0 layout only")
        i = pattern_index(plan.get("source", "A01"))
        md = D + b"patterns/%05d/data/metadata/data/" % i
        if p.get(md + b"pattern_length") is None:
            raise SystemExit("tvsong: the source pattern has no stored settings in this save")
        steps = struct.unpack("<I", p.get(md + b"pattern_length"))[0] // TICKS
        rows = plan_rows(plan, steps, struct.unpack("<I", p.get(md + b"bpm"))[0])
        old = D + b"songs/00000"
        stored = p.get(old + b"/data/metadata/data/bpm")
        for k in list(p.keys(old + b"/")):
            del p.db[k]
        new = song_keys(rows, struct.unpack("<I", stored)[0] if stored else 28800)
        for k, v in new.items():
            p.db[k] = v
        slot = D + b"master_track/data/song_slot/"
        if slot + b"none" in p.db:
            del p.db[slot + b"none"]
        p.db[slot + b"some"] = u16(0)
        if {k: p.db[k] for k in p.keys(old + b"/")} != new:
            raise SystemExit("tvsong: read-back: song keys differ")
        # A GLOBAL mute silences a track in every row, whatever the row says.
        silenced = [t for t in range(1, 17) if p.get(D + b"tracks/%05d/data/muted/data/direct" % (t - 1)) == b"\x01"
                    and any(t in s.get("play", []) for s in plan["sections"])]
    return d, rows, silenced


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="LOCAL backup of the project that holds the pattern (never the card)")
    ap.add_argument("plan", help="arrangement plan TOML")
    ap.add_argument("dest", help="new local folder (must not exist)")
    a = ap.parse_args()
    for path in (a.src, a.dest):
        if str(Path(path).resolve()).startswith("/run/media"):
            raise SystemExit("tvsong: refusing a path on the card; work on local copies")
    plan = tomllib.loads(Path(a.plan).read_text())
    if Path(a.dest).exists():
        raise SystemExit(f"tvsong: {a.dest} exists; refusing to overwrite")
    try:
        d, rows, silenced = write_song(a.src, plan, a.dest)
    except BaseException:
        if Path(a.dest).exists():
            shutil.rmtree(a.dest)  # never leave a half-written copy behind
        raise
    print(f"written {d}: song 1, {len(rows)} rows, END LOOP")
    for n, (s, r) in enumerate(zip(plan["sections"], rows), 1):
        drop = f"  muted notes {s['drop']}" if s.get("drop") else ""
        print(f"  row {n:>2} {s.get('label', ''):<8} play count {r['repeat'] + 1:>2}  "
              f"tracks {' '.join(f'T{t}' for t in s.get('play', []))}{drop}")
    if silenced:
        print(f"WARNING: global mute silences {' '.join(f'T{t}' for t in silenced)}, which the plan plays")


if __name__ == "__main__":
    main()
