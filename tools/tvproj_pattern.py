"""Summary of one pattern of a LOCAL project copy, as JSON: what each track plays and with which sound.

    vendor/rocksdb/.venv/bin/python tools/tvproj_pattern.py <copy> [--pattern A01] [--json out.json]

Made for patterns built on the device (no spec), so `tvai arrange-pattern`, `tools/arrangement_suggest.py` and the
arrangement page can work from them. Per audio track (1 to 8): machine, sample or drum set (with every key zone's
sample), a role guessed from the factory catalogue or the file name, LEV, ROUT, sends, track length, choke groups
and every trig (step, note, velocity as it plays). Tracks 9 to 16 are listed only when their sequence holds trigs
(MIDI tracks). The copy is opened from a temporary duplicate, so the folder given is never written.
"""
import argparse
import csv
import json
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tvproj import D, MAPPING_INDEX, MULTI_PLAYER, SINGLE_PLAYER, SUBTRACKS, Project, seq_id_for  # noqa: E402
from tvproj_arrange import track_events  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CATALOGUE = ROOT / "docs/data/factory-catalogue.csv"
MACHINE = {SINGLE_PLAYER: "Single", MULTI_PLAYER: "Multi", SUBTRACKS: "Subtracks", 3: "MIDI", 4: "Grainer",
           5: "Wavefinder"}  # tvparams.SRC_MACHINES
ROUT = ["MIX AB", "OUT CD", "OUT EF", "BUS 1", "BUS 2", "BUS 3", "BUS 4"]
TICKS = 120  # per 16th step

# File-name words to role, checked in order (first match wins). Short drum-machine codes need word edges.
ROLE_WORDS = [
    ("kick", r"kick|\bbd\b|\bkck\b|\bkik\b"), ("snare", r"snare|\bsd\b|\bsn\b"), ("clap", r"clap|\bcp\b"),
    ("rim", r"\brim|\brs\b"), ("openhat", r"open ?hat|\boh\b|\bophat"), ("closedhat", r"closed ?hat|\bch\b|\bhh\b|hihat|hi-hat|\bhat"),
    ("cymbal", r"cymbal|crash|\bride|\bcy\b|\bcr\b"), ("tom", r"\btom|\blt\b|\bmt\b|\bht\b"),
    ("perc", r"perc|shaker|conga|bongo|cowbell|clave|\bpc\b|tamb"), ("bass", r"bass|\bsub\b|\b808\b"),
    ("chord", r"chord|stab|\bkey"), ("pad", r"\bpad|drone|string"), ("lead", r"lead|synth|arp|pluck|bell"),
    ("vox", r"vox|vocal|voice|chop"), ("tex", r"tex|atmo|ambien|noise|field|rain|room|tape"), ("fx", r"\bfx|riser|sweep|impact|hit"),
]


def load_catalogue():
    if not CATALOGUE.exists():
        return {}
    with CATALOGUE.open() as f:
        return {r["path"]: r["role"] for r in csv.DictReader(f) if r["role"] not in ("zone", "drumset", "")}


def guess_role(path, catalogue):
    """Role of a card-relative sample path: the catalogue's role when it has one, else a file-name word."""
    if path in catalogue:
        return catalogue[path]
    name = Path(path).stem.lower().replace("_", " ").replace("-", " ")
    for role, pat in ROLE_WORDS:
        if re.search(pat, name):
            return role
    return "unknown"


def rhythm_role(steps, length):
    """What a list of trig steps looks like, folded onto one bar of 16 steps: 'four on the floor', 'offbeat',
    'backbeat', 'sixteenths', 'eighths', 'sparse' or 'none'. A hint for tracks whose sample names say nothing."""
    if not steps:
        return "none"
    bars = max(1, length / 16)
    pos = [(s - 1) % 16 for s in steps]
    per_bar = len(steps) / bars
    share = lambda want: sum(1 for x in pos if x in want) / len(pos)  # noqa: E731
    if per_bar >= 10:
        return "sixteenths"
    if share({0, 4, 8, 12}) >= 0.9 and per_bar >= 3.5:
        return "four on the floor"
    if share({2, 6, 10, 14}) >= 0.9 and per_bar >= 1.5:
        return "offbeat"
    if share({4, 12}) >= 0.9:
        return "backbeat"
    if share({0, 2, 4, 6, 8, 10, 12, 14}) >= 0.9 and per_bar >= 6:
        return "eighths"
    return "sparse" if per_bar <= 2 else "syncopated"


def mapping_zones(p, mid, samples, mappings=None):
    """[(nominal pitch, card-relative sample path)] of one sample mapping, first sample slot of each zone (both
    project layouts, tvproj.Project.mappings)."""
    mp = (p.mappings() if mappings is None else mappings).get(mid, {"zones": []})
    return [(note, samples.get(sid, "")) for note, sid in mp["zones"]]


def pattern_index(pid):
    """'A01' -> 0, 'B03' -> 18."""
    m = re.fullmatch(r"([A-H])(\d\d)", pid.upper())
    if not m or not 1 <= int(m[2]) <= 16:
        raise ValueError(f"pattern {pid!r}: use A01 to H16")
    return (ord(m[1]) - 65) * 16 + int(m[2]) - 1


def pattern_name(i):
    return f"{chr(65 + i // 16)}{i % 16 + 1:02d}"


def existing_patterns(p):
    """Indexes of the patterns stored in the copy."""
    return sorted({int(m[1]) for k in p.keys(D + b"patterns/")
                   if (m := re.match(rb".*/patterns/(\d{5})/data/metadata/data/bpm$", k))})


def summarise(p, i, catalogue=None):
    catalogue = load_catalogue() if catalogue is None else catalogue
    md = D + b"patterns/%05d/data/metadata/data/" % i
    if p.get(md + b"bpm") is None:
        have = ", ".join(pattern_name(x) for x in existing_patterns(p)) or "none"
        raise SystemExit(f"tvproj_pattern: pattern {pattern_name(i)} does not exist in this copy (it has: {have})")
    u32 = lambda k: struct.unpack("<I", p.get(k))[0] if p.get(k) else None  # noqa: E731
    samples = p.samples()
    mappings = p.mappings()
    names = {i: mp["name"] for i, mp in mappings.items()}
    out = {"pattern": pattern_name(i), "index": i, "signal_flow_version": p.signal_flow_version,
           "bpm": u32(md + b"bpm") / 240,
           "steps": (u32(md + b"pattern_length") or 0) // TICKS,
           "change": (u32(md + b"change_quantization") or 0) // TICKS, "tracks": []}
    for n in range(1, 17):
        sid = seq_id_for(i, n)
        has_seq = (D + b"sequences/%05d/tag" % sid) in p.db
        ev = track_events(p, sid) if has_seq else {}
        trigs = sorted([s, note, vel] for s, note, vel, _ in ev.values())
        length = u32(D + b"sequences/%05d/data/length" % sid)
        t = {"n": n, "length": length // TICKS if length else None, "trigs": trigs}
        if n <= 8:
            src = p.node_params(i, n * 100 + 4)
            mach = int(src.get(0, -1)) if src else -1
            t["machine"] = MACHINE.get(mach, f"machine {mach}" if mach >= 0 else "none")
            snd = int(src.get(MAPPING_INDEX.get(mach, 7), 0)) if src else 0
            if mach == SINGLE_PLAYER:
                t["sound"] = samples.get(snd, "")
                t["role"] = guess_role(t["sound"], catalogue)
            elif mach in (SUBTRACKS, MULTI_PLAYER):
                used = {}
                for s, note, vel in trigs:
                    used[note] = used.get(note, 0) + 1
                t["sound"] = names.get(snd, f"mapping {snd}")
                zones = mapping_zones(p, snd, samples, mappings)
                t["mapping"] = {"id": snd, "how": "stored" if MAPPING_INDEX[mach] in src else "missing, read as 0"}
                filled = {note for note, path in zones if path}
                empty = sorted(set(used) - filled)
                if mach == SUBTRACKS and empty:
                    # A voice's sample is the zone at its note in the track's mapping (SRC index 168 on Subtracks,
                    # tvproj.MAPPING_INDEX). Read that way, 282 of 311 trigs of CHARGING GREATCOAT land on a sample;
                    # the rest play notes with no zone. What the device does there is docs/device-tests.md part E.
                    t["mapping"]["how"] += "; notes played on empty zones: " + " ".join(map(str, empty))
                    zones = sorted(set(zones) | {(note, "") for note in empty})
                t["voices"] = [{"note": note, "sample": path, "empty_zone": not path,
                                "role": guess_role(path, catalogue) if path else "unknown",
                                "rhythm": rhythm_role([x[0] for x in trigs if x[1] == note], t["length"] or 16),
                                "trigs": used.get(note, 0)} for note, path in zones] if mach == SUBTRACKS else []
                t["role"] = "drums" if mach == SUBTRACKS else guess_role(t["sound"], catalogue)
                if mach == SUBTRACKS:
                    t["choke"] = p.read_choke(i, n)
            elif mach in (4, 5):
                t["sound"], t["role"] = "", "synth"  # Grainer and Wavefinder play notes: tonal parts
            else:
                t["sound"], t["role"] = "", "none"
            r = p.node_params(i, n * 100 + 7)
            t["lev"] = round(r[0] * 127) if 0 in r else None
            t["rout"] = ROUT[int(r.get(1, 0))] if r else "MIX AB"
            t["sends"] = {str(s): round(r[2 + 2 * s] * 127) for s in (1, 2, 3) if 2 + 2 * s in r}
            t["rhythm"] = rhythm_role([x[0] for x in trigs], t["length"] or 16)
        elif not trigs:
            continue
        else:
            t["machine"], t["role"] = "midi", "midi"
        out["tracks"].append(t)
    return out


def open_copy(src):
    """A Project on a temporary duplicate of src (opening a folder rewrites its log; HANDOVER item 30)."""
    if str(Path(src).resolve()).startswith("/run/media"):
        raise SystemExit("tvproj_pattern: refusing a path on the card; work on a local backup")
    tmp = Path(tempfile.mkdtemp(prefix="tvpat-"))
    shutil.copytree(src, tmp / "p")
    return Project(tmp / "p"), tmp


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="LOCAL copy of a project folder")
    ap.add_argument("--pattern", default="A01")
    ap.add_argument("--json", help="write the summary here (default: print it)")
    a = ap.parse_args()
    p, tmp = open_copy(a.src)
    try:
        s = summarise(p, pattern_index(a.pattern))
        s["source"] = str(Path(a.src).resolve())
    finally:
        p.close()
        shutil.rmtree(tmp)
    text = json.dumps(s, indent=1, ensure_ascii=False)
    if a.json:
        Path(a.json).write_text(text + "\n")
        print(f"written {a.json}: {s['pattern']} {s['bpm']:g} BPM, {s['steps']} steps, "
              f"{sum(1 for t in s['tracks'] if t['trigs'])} tracks with trigs")
    else:
        print(text)


if __name__ == "__main__":
    main()
