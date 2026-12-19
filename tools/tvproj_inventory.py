"""Inventory of every project in a LOCAL backup of User/Projects: which hold real work and which are stale.

Usage (run with vendor/rocksdb/.venv/bin/python):
    tools/tvproj_inventory.py <backup folder> [--md out.md] [--csv out.csv]

Per project, read from a temporary copy (the backup is never written):
- saved:    newest file time in the folder (the Tonverk's clock).
- patterns: patterns that hold trigs, and the trig total over all of them.
- tracks:   audio tracks 1 to 8 with trigs in any pattern, and what each plays on its first pattern with trigs
            (machine, drum set or sample file name).
- edits:    kit parameters of those patterns that differ from the most common value of the same parameter over all
            user projects of the same layout (OS 1.4.x or 1.5.0). A rough measure of sound design: a fresh project
            scores near 0, a project with shaped sounds scores in the hundreds.
- own:      samples outside the Elektron factory folders (the user's own or downloaded ones).
- songs:    song mode rows present.
- mutes:    Subtracks tracks whose subtrack mutes the device ignores (tools/tvproj_fix_mutes.py).
- origin:   "tvai" for projects this repo built (names in BUILT), "device" otherwise.

The verdict column is a suggestion from those numbers (rules in `verdict`); the user decides by listening.
"""
import argparse
import collections
import csv
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tvproj  # noqa: E402
import tvproj_fix_mutes as fm  # noqa: E402
from tvproj_pattern import MACHINE, open_copy, pattern_name  # noqa: E402

D = tvproj.D
# Projects written by this repo's tools (HANDOVER), not made on the device.
BUILT = {"AI TECHNO 01", "AI_TECHNO_DEMO", "AI WRITE TEST", "DUB TECHNO 01", "DUB TECHNO 01 SOUND",
         "DUB TECHNO 01 V2", "CONFIDENT TRANSITION ARR", "CONFIDENT SONG", "FITTING SILICA"}
FACTORY = {"Factory", "Edewuuy"}  # the factory demo project and the user's early copy of it
PARAM = re.compile(rb"/project/data/kits/(\d+)/data/presets/(\d+)/data/parameters/(\d+)(?:/data/data)?$")


def kit_params(p, kits):
    """{(node, index): f32 bytes} of the given kits, first kit wins (patterns share a kit layout)."""
    out = {}
    for kit in kits:
        for k in p.keys(D + b"kits/%05d/data/presets/" % kit):
            m = PARAM.match(k)
            if m and len(p.db[k]) == 4:
                out.setdefault((kit, int(m[2]), int(m[3])), p.db[k])
    return out


def read(path):
    p, tmp = open_copy(path)
    try:
        pats = sorted({int(m[1]) for k in p.keys(D + b"patterns/")
                       if (m := re.match(rb"/project/data/patterns/(\d+)/data/metadata/data/bpm$", k))})
        samples, mappings = p.samples(), p.mappings()
        busy, trigs, tracks, plays = [], 0, set(), {}
        for i in pats:
            n_here = 0
            for n in range(1, 17):
                sid = tvproj.seq_id_for(i, n)
                if (D + b"sequences/%05d/tag" % sid) not in p.db:
                    continue
                # count event ids, not decoded events: some OS 1.5.0 events have shapes unpack_event refuses
                c = len({m[1] for k in p.keys(D + b"sequences/%05d/data/events/" % sid)
                         if (m := re.match(rb".*/events/(\d+)", k))})
                n_here += c
                if c and n <= 8:
                    tracks.add(n)
                    if n not in plays:
                        src = p.node_params(i, n * 100 + 4)
                        mach = int(src.get(0, -1)) if src else -1
                        snd = int(src.get(tvproj.MAPPING_INDEX.get(mach, 7), 0)) if src else 0
                        if mach == tvproj.SINGLE_PLAYER:
                            what = Path(samples.get(snd, "")).stem
                        elif mach in (tvproj.SUBTRACKS, tvproj.MULTI_PLAYER):
                            what = mappings.get(snd, {}).get("name", "") or f"mapping {snd}"
                        else:
                            what = ""
                        plays[n] = f"T{n} {MACHINE.get(mach, 'none')}" + (f": {what}" if what else "")
            if n_here:
                busy.append(i)
                trigs += n_here
        params = kit_params(p, busy or pats[:1])
        own = sorted({s for s in samples.values() if s and not s.startswith("Elektron/")})
        song_rows = sum(1 for k in p.keys(D + b"songs/") if re.search(rb"/rows/\d+/data/pattern", k))
        bad = [f"{pattern_name(pat)} T{t}" for pat, t, _, flag, sub in fm.scan(p) if sub and flag == 0]
        return {"layout": "1.5" if p.packed else "1.4", "patterns": [pattern_name(i) for i in busy], "trigs": trigs,
                "tracks": sorted(tracks), "plays": [plays[n] for n in sorted(plays)], "params": params,
                "own": own, "song_rows": song_rows, "mute_bad": bad}
    finally:
        p.db.close()
        shutil.rmtree(tmp)


def verdict(r):
    if r["name"] in FACTORY:
        return "factory demo"
    if r["origin"] == "tvai":
        return "tvai build"
    if r["trigs"] == 0 and r["edits"] < 20:
        return "empty"
    if r["edits"] >= 150 or (r["edits"] >= 60 and (r["trigs"] >= 60 or r["own"])):
        return "worked on"
    if r["edits"] < 40 and r["trigs"] < 40:
        return "sketch"
    return "check"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("backup")
    ap.add_argument("--md")
    ap.add_argument("--csv")
    a = ap.parse_args()
    rows = []
    for d in sorted(Path(a.backup).iterdir()):
        if not (d / "CURRENT").exists():
            continue
        r = read(d)
        r["name"] = d.name
        r["saved"] = datetime.fromtimestamp(max(f.stat().st_mtime for f in d.iterdir())).strftime("%Y-%m-%d %H:%M")
        r["origin"] = "tvai" if d.name in BUILT or d.name.endswith(" MFIX") else "device"
        rows.append(r)
    # Baseline per layout: the most common value of each (node, index) over the user's device projects.
    for layout in ("1.4", "1.5"):
        base = [r for r in rows if r["layout"] == layout and r["origin"] == "device" and r["name"] not in FACTORY]
        votes = collections.defaultdict(collections.Counter)
        for r in base:
            for (kit, node, idx), v in r["params"].items():
                if kit == min(k for k, _, _ in r["params"]):
                    votes[(node, idx)][v] += 1
        mode = {key: c.most_common(1)[0][0] for key, c in votes.items()}
        for r in rows:
            if r["layout"] == layout:
                # distinct (node, index) that differ in any of the busy patterns' kits
                r["edits"] = len({(node, idx) for (kit, node, idx), v in r["params"].items()
                                  if (node, idx) not in mode or mode[(node, idx)] != v})
    for r in rows:
        r["verdict"] = verdict(r)
    # An original with a mute-fixed twin (same kit values, same trig count, name ends " MFIX"): the twin replaces it.
    for r in rows:
        twins = [t["name"] for t in rows if t["name"].endswith(" MFIX") and t is not r and r["mute_bad"]
                 and t["params"] == r["params"] and t["trigs"] == r["trigs"] and t["plays"] == r["plays"]]
        if twins:
            r["verdict"] = f"replaced by {twins[0]}"
    for r in rows:
        if r["name"].endswith(" MFIX"):
            src = [o for o in rows if o["verdict"] == f"replaced by {r['name']}"]
            if src:
                r["verdict"] = verdict(dict(src[0], name=src[0]["name"], origin=src[0]["origin"]))
                r["origin"] = src[0]["origin"]
                r["saved"] = src[0]["saved"] + " (fixed copy)"
    order = {"worked on": 0, "check": 1, "sketch": 2, "empty": 3, "tvai build": 4, "factory demo": 5}
    rows.sort(key=lambda r: (order.get(r["verdict"], 6), -r["edits"], r["name"]))
    lines = ["| Project | Verdict | Saved | OS | Patterns with trigs | Trigs | Sound edits | Own samples | Song rows "
             "| Mute fault | What plays |", "|" + "---|" * 11]
    for r in rows:
        pats = ", ".join(r["patterns"][:6]) + (f" (+{len(r['patterns']) - 6})" if len(r["patterns"]) > 6 else "")
        lines.append(f"| {r['name']} | {r['verdict']} | {r['saved']} | {r['layout']} | {pats or '-'} | {r['trigs']} "
                     f"| {r['edits']} | {len(r['own'])} | {r['song_rows'] or '-'} | {len(r['mute_bad']) or '-'} "
                     f"| {'; '.join(r['plays']) or '-'} |")
    text = "\n".join(lines)
    print(text)
    if a.md:
        Path(a.md).write_text(text + "\n")
    if a.csv:
        with open(a.csv, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["project", "verdict", "saved", "os", "patterns", "trigs", "edits", "own_samples", "song_rows",
                        "mute_fault_tracks", "plays"])
            for r in rows:
                w.writerow([r["name"], r["verdict"], r["saved"], r["layout"], " ".join(r["patterns"]), r["trigs"],
                            r["edits"], len(r["own"]), r["song_rows"], " ".join(r["mute_bad"]), "; ".join(r["plays"])])


if __name__ == "__main__":
    main()
