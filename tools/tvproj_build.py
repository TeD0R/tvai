"""Build a Tonverk project from a spec (docs/project-spec.md) into a NEW local folder. Never the card.

Usage: vendor/rocksdb/.venv/bin/python tools/tvproj_build.py <spec.toml> <template copy> <new local dir>
           [--subtracks-from <device project copy>]

The template is a LOCAL copy of a device-made project. Kit 0 is the base kit: the spec's tracks, buses and mix
compressor are written there, then copied to the kit of every pattern in the spec (kit n belongs to pattern n),
and each pattern's own overrides (sample, LEV, sends, mix compressor, named pages and insert FX) are written on top. Tracks 1 to 8 lose their
trigs in every pattern of the spec. A `<dir>.plan.json` beside the project records the chain and section labels.

--stage sound writes a sound sheet instead (docs/arrangement-plan.md, "Sound first, then arrange"): one pattern,
A01, in which every track of the spec plays, so the user shapes each sound once, by hand, before the song is
arranged. Each track takes its trigs, length, LEV and sends from the spec's fullest pattern (the one where the most
tracks play, or `sound_from = "A07"` in the spec); a track that does not play there takes the pattern where it has
the most trigs. No chain. The plan file records which pattern each track came from.
"""
import argparse
import csv
import json
import re
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tvparams  # noqa: E402
from tvproj import (ROUT, RATIOS, SINGLE_PLAYER, Project, clone_project, read_node, seq_id_for)  # noqa: E402

NAMED_PAGES = ("src", "fltr", "amp", "lfo1", "lfo2")  # Single Player pages by name (tools/tvparams.py)


def check_named(where, entry, machine, unchecked):
    """Spec format v2: [*.src], [*.fltr], [*.amp], [*.lfo1], [*.lfo2] (Single Player only) and [*.fx1], [*.fx2]
    (insert FX by machine name). Every key must be known, in range, and device-checked unless `unchecked`."""
    for page in NAMED_PAGES:
        if page in entry:
            if machine != "single":
                raise SystemExit(f"spec: {where}: [{page}] only on Single Player tracks (Subtracks voices not decoded)")
            for k, v in entry[page].items():
                try:
                    tvparams.encode(tvparams.single_key(page, k)[1], v)
                except ValueError as e:
                    raise SystemExit(f"spec: {where} {page}: {e}")
                if tvparams.status(page, k) != tvparams.DEVICE and not unchecked:
                    raise SystemExit(f"spec: {where} {page}.{k} is not checked on the device screen yet; "
                                     "add `unchecked = true` at the top of the spec to write it anyway")
    for slot in ("fx1", "fx2"):
        if slot in entry:
            fx = dict(entry[slot])
            m = fx.pop("machine", None)
            if m not in tvparams.FX_IDS:
                raise SystemExit(f"spec: {where} {slot}: machine {m!r}, one of {sorted(tvparams.FX_IDS)}")
            for k, v in fx.items():
                try:
                    tvparams.encode(tvparams.fx_key(m, k)[1], v)
                except ValueError as e:
                    raise SystemExit(f"spec: {where} {slot}: {e}")
            if not unchecked and (tvparams.status("fx", m) != tvparams.DEVICE or
                                  any(tvparams.status(f"fx:{m}", k) != tvparams.DEVICE for k in fx)):
                raise SystemExit(f"spec: {where} {slot} {m} is not checked on the device screen yet; "
                                 "add `unchecked = true` at the top of the spec to write it anyway")


def write_named(p, kit, track, entry, unchecked):
    for page in NAMED_PAGES:
        if page in entry:
            p.set_single(kit, track, page, entry[page], unchecked=unchecked)
    for slot in (1, 2):
        if f"fx{slot}" in entry:
            fx = dict(entry[f"fx{slot}"])
            p.set_insert_fx(kit, track, slot, fx.pop("machine"), fx, unchecked=unchecked)

ROOT = Path(__file__).resolve().parent.parent
SUBTRACKS_FROM = ROOT / "backups/card/User-Projects-2026-11-01-before-techno01/DELICATE PLAIN"  # kit 0 node 104
MIX_DEFAULT = {"scf": -14, "thr": 91, "rat": 1.5, "atk": 28, "rel": 31, "mup": 5, "mix": 127}  # user's A06, 2026-11-01
TRIG = re.compile(r"^(\d+)(?::(\d+))?(?:v(\d+))?$")
BANKS = "ABCDEFGH"


def pattern_index(pid):
    m = re.fullmatch(r"([A-H])(\d\d)", pid)
    if not m or not 1 <= int(m[2]) <= 16:
        raise SystemExit(f"spec: bad pattern id {pid!r} (A01 to H16)")
    return BANKS.index(m[1]) * 16 + int(m[2]) - 1


def vel_byte(t):
    """Default velocity byte of a track from its `vel` key (screen VEL 1 to 127), or None for the device default
    (byte 201, VEL 100). Screen VEL = byte x 127 / 255 (docs/project-spec.md), so VEL 116 is byte 233."""
    v = t.get("vel")
    if v is None:
        return None
    if not 1 <= v <= 127:
        raise SystemExit(f"spec: vel {v} outside 1 to 127")
    return round(v * 255 / 127)


def parse_trigs(s, note, vel_default=None):
    """(step, note, velocity byte or None) per trig. A trig without `vVEL` takes `vel_default` (a byte)."""
    out = []
    for tok in s.split():
        m = TRIG.match(tok)
        if not m:
            raise SystemExit(f"spec: bad trig {tok!r} (step, step:note or step:notevVEL)")
        vel = int(m[3]) if m[3] else vel_default
        if vel is not None and not 0 <= vel <= 255:
            raise SystemExit(f"spec: velocity byte {vel} outside 0 to 255")
        out.append((int(m[1]), int(m[2]) if m[2] else note, vel))
    return out


def check_comp(where, c):
    bad = set(c) - {"scf", "thr", "rat", "atk", "rel", "mup", "mix"}
    if bad:
        raise SystemExit(f"spec: {where}: unknown compressor keys {sorted(bad)}")
    if "rat" in c and float(c["rat"]) not in RATIOS:
        raise SystemExit(f"spec: {where}: RAT {c['rat']} is not one of {RATIOS}")
    if "scf" in c and not -64 <= c["scf"] <= 63:
        raise SystemExit(f"spec: {where}: SCF {c['scf']} outside -64 to 63")
    for k in ("thr", "atk", "rel", "mup", "mix"):
        if k in c and not 0 <= c[k] <= 127:
            raise SystemExit(f"spec: {where}: {k.upper()} {c[k]} outside 0 to 127")


def check_choke(where, t):
    """choke = { a = [2, 3], b = [6] } on a Subtracks track: two groups (manual p. 50), each subtrack once."""
    if t.get("machine") != "subtracks":
        raise SystemExit(f"spec: {where}: choke only on Subtracks tracks")
    c = t["choke"]
    if not isinstance(c, dict) or set(c) - {"a", "b"}:
        raise SystemExit(f"spec: {where}: choke = {{ a = [...], b = [...] }} (groups a and b only)")
    subs = [s for g in c.values() for s in g]
    if any(not isinstance(s, int) or not 1 <= s <= 8 for s in subs) or len(subs) != len(set(subs)):
        raise SystemExit(f"spec: {where}: choke subtracks are 1 to 8, each in one group")


def validate(spec):
    """Every error the spec can hold, before anything is written."""
    cat = {r["path"] for r in csv.DictReader(open(ROOT / "docs/data/factory-catalogue.csv"))}
    paths = []
    for n, t in spec.get("tracks", {}).items():
        if not 1 <= int(n) <= 8:
            raise SystemExit(f"spec: track {n}: only tracks 1 to 8")
        if t.get("machine") not in ("single", "subtracks"):
            raise SystemExit(f"spec: track {n}: machine must be single or subtracks")
        if t["machine"] == "single":
            paths.append(t["sample"])
        else:
            if len(t["drumset"]["slots"]) != 8:
                raise SystemExit(f"spec: track {n}: a drum set needs 8 slots")
            paths += t["drumset"]["slots"]
        vel_byte(t)
        check_named(f"track {n}", t, t.get("machine"), spec.get("unchecked", False))
        if "choke" in t:
            check_choke(f"track {n}", t)
        if "trim" in t:
            if t["trim"] != "auto" or t["machine"] != "single":
                raise SystemExit(f"spec: track {n}: trim = \"auto\" only, on Single Player tracks "
                                 "(Subtracks LEN is not device-checked yet)")
            swaps = [p["id"] for p in spec.get("patterns", []) if "sample" in p.get("tracks", {}).get(str(n), {})]
            if swaps:
                raise SystemExit(f"spec: track {n}: trim = \"auto\" measures one sample, but {', '.join(swaps)} "
                                 "swap it; drop the swap or set [tracks.N.src] strt and end yourself")
        if t.get("rout", "MIX AB") not in ROUT:
            raise SystemExit(f"spec: track {n}: ROUT {t['rout']!r} not in {ROUT}")
    for n, b in spec.get("buses", {}).items():
        if not 1 <= int(n) <= 4:
            raise SystemExit(f"spec: bus {n}: only buses 1 to 4")
        check_comp(f"bus {n}", b.get("compressor", {}))
        scs = b.get("scs")
        if scs is not None and not re.fullmatch(r"MAIN|TRK[1-8]", scs):
            raise SystemExit(f"spec: bus {n}: SCS {scs!r} (MAIN or TRK1 to TRK8)")
    if isinstance(spec.get("mix_compressor"), dict):
        check_comp("mix_compressor", spec["mix_compressor"])
    if spec.get("reset", "Infinite") != "Infinite":
        raise SystemExit("spec: only reset = \"Infinite\" is decoded")
    seen = set()
    for p in spec.get("patterns", []):
        i = pattern_index(p["id"])
        if i in seen:
            raise SystemExit(f"spec: pattern {p['id']} twice")
        seen.add(i)
        if isinstance(p.get("mix_compressor"), dict):
            check_comp(f"{p['id']} mix_compressor", p["mix_compressor"])
        steps = p.get("steps", 16)
        for n, pt in p.get("tracks", {}).items():
            if str(n) not in {str(k) for k in spec.get("tracks", {})}:
                raise SystemExit(f"spec: {p['id']} track {n} is not in [tracks]")
            length = pt.get("length", steps)
            for step, note, _ in parse_trigs(pt.get("trigs", ""), 60):
                if not 1 <= step <= length:
                    raise SystemExit(f"spec: {p['id']} T{n}: step {step} outside 1 to {length}")
                if not 0 <= note <= 127:
                    raise SystemExit(f"spec: {p['id']} T{n}: note {note}")
            if "sample" in pt:
                if spec["tracks"][str(n)]["machine"] != "single":
                    raise SystemExit(f"spec: {p['id']} T{n}: sample swap only on Single Player tracks")
                paths.append(pt["sample"])
            check_named(f"{p['id']} T{n}", pt, spec["tracks"][str(n)]["machine"], spec.get("unchecked", False))
            for k in ("lev", "snd1", "snd2", "snd3"):
                if k in pt and not 0 <= pt[k] <= 127:
                    raise SystemExit(f"spec: {p['id']} T{n}: {k} {pt[k]} outside 0 to 127")
    missing = sorted(set(paths) - cat)
    if missing:
        raise SystemExit("spec: not in docs/data/factory-catalogue.csv:\n  " + "\n  ".join(missing))


def trig_count(pt):
    return len(pt.get("trigs", "").split())


def sound_spec(spec):
    """The spec reduced to one pattern A01 where every track plays (see --stage sound). Returns (spec, sources)."""
    pats = spec.get("patterns", [])
    if not pats:
        raise SystemExit("spec: --stage sound needs at least one pattern to take the trigs from")
    by_id = {p["id"]: p for p in pats}
    if "sound_from" in spec:
        if spec["sound_from"] not in by_id:
            raise SystemExit(f"spec: sound_from {spec['sound_from']!r} is not a pattern of the spec")
        base = by_id[spec["sound_from"]]
    else:  # most tracks playing, then most trigs; the first such pattern wins a tie
        base = max(pats, key=lambda p: (len(p.get("tracks", {})),
                                        sum(trig_count(t) for t in p.get("tracks", {}).values())))
    tracks, sources = {}, {}
    for n in sorted(spec.get("tracks", {}), key=int):
        if str(n) in {str(k) for k in base.get("tracks", {})}:
            src = base
        else:
            have = [p for p in pats if str(n) in {str(k) for k in p.get("tracks", {})}]
            if not have:
                sources[str(n)] = None  # in [tracks] but never played: it sits in the sheet without trigs
                continue
            src = max(have, key=lambda p: trig_count({str(k): v for k, v in p["tracks"].items()}[str(n)]))
        entry = {str(k): v for k, v in src["tracks"].items()}[str(n)]
        tracks[str(n)] = {k: v for k, v in entry.items() if k != "sample"}  # the sheet shows the track's own sample
        sources[str(n)] = src["id"]
    out = {k: v for k, v in spec.items() if k not in ("patterns", "chain")}
    out["patterns"] = [{"id": "A01", "label": "Sound sheet", "steps": base.get("steps", 16), "tracks": tracks}]
    return out, sources


def mix_values(v):
    return MIX_DEFAULT if v in (None, "default") else v


def build(spec, template, dest, subtracks_from=SUBTRACKS_FROM, stage="song", trims=None):
    """trims: {track: {"strt", "end", ...}} from hit_envelope.trim_values, required when a track has trim = "auto"
    (tvai project measures the samples with the system Python; this venv has no numpy)."""
    validate(spec)
    trims = {int(k): v for k, v in (trims or {}).items()}
    need = {int(n) for n, t in spec.get("tracks", {}).items() if t.get("trim") == "auto"}
    if need - set(trims):
        raise SystemExit(f"spec: tracks {sorted(need - set(trims))} have trim = \"auto\" but no measured values; "
                         "build through `tvai project`, which measures the samples")
    sources = None
    if stage == "sound":
        spec, sources = sound_spec(spec)
    bpm = spec.get("bpm", 128)
    change = spec.get("change", 64)
    tracks = {int(n): t for n, t in spec.get("tracks", {}).items()}
    sub_node = read_node(subtracks_from, 0, 104) if any(t["machine"] == "subtracks" for t in tracks.values()) else None
    if sub_node is not None and not sub_node:
        raise SystemExit(f"no Subtracks node at kit 0 node 104 in {subtracks_from}")
    d = clone_project(template, dest)
    with Project(d) as p:
        # Base kit 0: machines, routing, buses, mix compressor.
        sound = {}
        for n, t in sorted(tracks.items()):
            p.clear_track_nodes(0, n)
            if t["machine"] == "single":
                sound[n] = p.add_sample(t["sample"])
                p.set_machine(0, n, SINGLE_PLAYER, sound[n])
            else:
                mid = p.add_drumset(t["drumset"]["name"], t["drumset"]["slots"])
                p.set_subtracks(0, n, mid, sub_node)
                if "choke" in t:  # kit 0 is copied to every pattern's kit below, so every pattern chokes
                    p.set_choke(0, n, t["choke"])
            p.set_fx_page(0, n, lev=t.get("lev"), rout=t.get("rout"))
            if n in need:  # before the named pages, so an explicit [tracks.N.src] strt or end wins
                p.set_single(0, n, "src", {"strt": trims[n]["strt"], "end": trims[n]["end"]})
            write_named(p, 0, n, t, spec.get("unchecked", False))
        for n, b in spec.get("buses", {}).items():
            if "compressor" in b:
                p.set_compressor(0, int(n), b["compressor"])
            if "scs" in b:
                p.set_scs(0, int(n), b["scs"])
        p.set_compressor(0, "mix", mix_values(spec.get("mix_compressor")))
        p.set_transition(spec.get("transition", "Sequential"))
        plan = {"name": spec["name"], "bpm": bpm, "chain": spec.get("chain", []), "patterns": []}
        if sources is not None:
            plan.update(stage="sound", sources=sources)
        if need:
            plan["trims"] = {str(n): trims[n] for n in sorted(need)}
        for pat in spec.get("patterns", []):
            i = pattern_index(pat["id"])
            steps = pat.get("steps", 16)
            p.ensure_pattern(i, bpm=bpm, steps=steps)
            p.set_pattern_meta(i, change=pat.get("change", change), reset=spec.get("reset", "Infinite"),
                               page_mode=spec.get("page_mode", "Track"))
            if i:
                p.copy_kit(0, i)
            if isinstance(pat.get("mix_compressor"), dict):
                p.set_compressor(i, "mix", pat["mix_compressor"])
            for n in range(1, 9):  # every track 1-8 starts this pattern empty, at the pattern length
                sid = seq_id_for(i, n)
                p.clear_events(sid)
                if ("/project/data/sequences/%05d/tag" % sid).encode() in p.db:
                    p.ensure_sequence(sid, bpm, steps)
            for n, pt in sorted(((int(k), v) for k, v in pat.get("tracks", {}).items())):
                t = tracks[n]
                length = pt.get("length", steps)
                if "sample" in pt:
                    p.set_machine(i, n, SINGLE_PLAYER, p.add_sample(pt["sample"]))
                sends = {k: pt[f"snd{k}"] for k in (1, 2, 3) if f"snd{k}" in pt}
                p.set_fx_page(i, n, lev=pt.get("lev"), sends=sends)
                write_named(p, i, n, pt, spec.get("unchecked", False))
                p.set_track_length(i, n, length)
                for step, note, vel in parse_trigs(pt.get("trigs", ""), t.get("note", 60), vel_byte(t)):
                    eid = p.add_note(i, n, step, note, steps=length)
                    if vel is not None:
                        p.set_velocity(i, n, eid, vel)
            plan["patterns"].append({k: pat[k] for k in ("id", "label", "bars") if k in pat})
        plan["mappings"] = {str(k): v for k, v in p.compact_mappings().items()}  # old id -> new id
    Path(str(d) + ".plan.json").write_text(json.dumps(plan, indent=1) + "\n")
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("spec")
    ap.add_argument("template")
    ap.add_argument("dest")
    ap.add_argument("--subtracks-from", default=str(SUBTRACKS_FROM))
    ap.add_argument("--stage", choices=("song", "sound"), default="song",
                    help="song: every pattern of the spec (default); sound: one sound-sheet pattern A01")
    ap.add_argument("--trim", help="JSON from hit_envelope.trim_values, for tracks with trim = \"auto\"")
    a = ap.parse_args()
    spec = tomllib.loads(Path(a.spec).read_text())
    if "name" not in spec:
        raise SystemExit("spec: name is required")
    if Path(a.dest).name != spec["name"] and a.stage == "song":
        print(f"note: folder name {Path(a.dest).name!r} differs from spec name {spec['name']!r};"
              " the folder name is the project name on the device")
    trims = json.loads(Path(a.trim).read_text()) if a.trim else None
    d = build(spec, a.template, a.dest, a.subtracks_from, a.stage, trims)
    print("written", d)


if __name__ == "__main__":
    main()
