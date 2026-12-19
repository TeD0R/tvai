"""Arrange one pattern made on the device into a song: one new pattern per section, each a copy of it.

    vendor/rocksdb/.venv/bin/python tools/tvproj_arrange_pattern.py <device save copy> <plan.toml> <new folder>

For a pattern the user built and perfected on the Tonverk, with no spec behind it (`tvai arrange` needs the spec
the sound sheet was built from; this does not). Plan format: docs/project-spec.md, "Arrangement plan from one
pattern". Each section names the tracks that play; everything else about the pattern stays the user's:

- the source pattern is copied whole to each section's pattern: settings (BPM, length, swing, page mode, mutes),
  kit (all 16 tracks, buses, sends, mix), and every track's sequence (trigs, velocities, p-locks, conditions,
  track length);
- a track not in `play` loses its trigs in that section (its sequence settings stay, so its length does too);
- `drop = { 2 = [64, 67] }` removes the trigs of those notes (Subtracks voices) on a track that plays;
- CHANGE is set to the section length so a chain moves on after it. Sections longer than 16 bars are played as
  repeats of one pattern (CHANGE 256 steps is the largest seen on the device; docs/findings.md 2026-11-01).

The source pattern is never changed, and patterns that hold trigs are refused unless `replace = true`. The kit of
every section is read back and must equal the source kit byte for byte. Song rows are not decoded yet (HANDOVER
item 25), so the sections play from a chain listed in `<new folder>.plan.json`; when song rows are decoded the
same plan will write rows over the one source pattern instead. The card is refused.
"""
import argparse
import json
import shutil
import struct
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tvproj import D, Project, clone_project, seq_id_for  # noqa: E402
from tvproj_arrange import delete_event, drop_orphan_modifiers, has_trigs, track_events  # noqa: E402
from tvproj_pattern import pattern_index, pattern_name  # noqa: E402

MAX_CHANGE = 256  # steps: the largest CHANGE seen in a device save (30720 ticks)
TICKS = 120
CHAIN_MAX = 64  # manual 10.1.3: a chain holds up to 64 patterns


def validate(plan):
    """Problems with a plan, as a list of strings ([] when it is fine)."""
    out = []
    if not plan.get("name"):
        out.append("name is required")
    secs = plan.get("sections", [])
    if not secs:
        out.append("no [[sections]]")
    try:
        pattern_index(plan.get("source", "A01"))
    except ValueError as e:
        out.append(str(e))
    for k, s in enumerate(secs, 1):
        where = f"section {k} ({s.get('label', '?')})"
        bars = s.get("bars")
        if not isinstance(bars, int) or bars < 1:
            out.append(f"{where}: bars must be a whole number of bars, 1 or more")
        play = s.get("play", [])
        if not isinstance(play, list) or any(not isinstance(n, int) or not 1 <= n <= 16 for n in play):
            out.append(f"{where}: play must list track numbers 1 to 16")
        for t, notes in s.get("drop", {}).items():
            if not t.isdigit() or int(t) not in play:
                out.append(f"{where}: drop names track {t}, which does not play in this section")
            if not isinstance(notes, list) or any(not isinstance(n, int) or not 0 <= n <= 127 for n in notes):
                out.append(f"{where}: drop.{t} must list MIDI notes")
        unknown = set(s) - {"label", "bars", "play", "drop", "pattern", "note"}
        if unknown:
            out.append(f"{where}: unknown keys {sorted(unknown)}")
    return out


def targets(plan):
    """Pattern index per section: its own `pattern`, else the next one after the source (and after the last
    section given), skipping the source."""
    src = pattern_index(plan.get("source", "A01"))
    out, nxt = [], src + 1
    for s in plan["sections"]:
        if "pattern" in s:
            i = pattern_index(s["pattern"])
        else:
            while nxt == src or nxt in out:
                nxt += 1
            i = nxt
        if i == src:
            raise SystemExit(f"tvproj_arrange_pattern: section {s.get('label')} targets the source pattern")
        if i in out:
            raise SystemExit(f"tvproj_arrange_pattern: two sections target {pattern_name(i)}")
        if i > 127:
            raise SystemExit("tvproj_arrange_pattern: more sections than patterns after the source")
        out.append(i)
        nxt = i + 1
    return out


def seq_tree(p, sid):
    pre = b"/project/data/sequences/%05d" % sid
    return pre, [(k[len(pre):], p.db[k]) for k in p.keys(pre + b"/")] + ([(b"", p.db[pre])] if pre in p.db else [])


def clear_all_events(p, sid):
    """Remove every trig of a sequence with its modifiers (p-locks); the sequence settings stay."""
    base = b"/project/data/sequences/%05d/data/" % sid
    for sub in (b"events/", b"ticks/", b"event_modifiers/", b"group_modifiers/"):
        for k in list(p.keys(base + sub)):
            del p.db[k]


def kit(p, i):
    pre = D + b"kits/%05d" % i
    return {k[len(pre):]: p.db[k] for k in p.keys(pre + b"/data/presets/")}


def arrange_pattern(src, plan, dest):
    bad = validate(plan)
    if bad:
        raise SystemExit("plan: " + "; ".join(bad))
    s_i = pattern_index(plan.get("source", "A01"))
    tg = targets(plan)
    d = clone_project(src, dest)
    report = {"sections": [], "chain": []}
    with Project(d) as p:
        md0 = b"/project/data/patterns/%05d/data/metadata/data/" % s_i
        if p.get(md0 + b"bpm") is None:
            raise SystemExit(f"tvproj_arrange_pattern: pattern {pattern_name(s_i)} has no stored settings in this "
                             "save; change its length or BPM once on the device, SAVE, and back up again")
        steps = struct.unpack("<I", p.get(md0 + b"pattern_length"))[0] // TICKS
        busy = [pattern_name(i) for i in tg if has_trigs(p, i)]
        if busy and not plan.get("replace", False):
            raise SystemExit(f"tvproj_arrange_pattern: these patterns already hold trigs: {', '.join(busy)}. Pick "
                             "other patterns (`pattern` per section) or set replace = true (on the arrangement "
                             "page: Rebuild patterns that already hold trigs)")
        # RESET: a finite RESET shorter than CHANGE ends the pattern early in a chain (manual 10.9, p. 44). When
        # every track length divides it, all tracks are back on step 1 at each multiple of it anyway, so RESET INF
        # sounds the same and lets CHANGE set the section length; otherwise RESET stays and the section repeats.
        reset_steps, reset_to_inf = None, False
        if p.get(md0 + b"reset_length/data/tag") == b"Finite":
            r = p.get(md0 + b"reset_length/data/data")
            reset_steps = struct.unpack("<I", r)[0] // TICKS if r else None
            lengths = {struct.unpack("<I", v)[0] // TICKS for n in range(1, 17)
                       if (v := p.get(b"/project/data/sequences/%05d/data/length" % seq_id_for(s_i, n)))}
            if reset_steps and all(reset_steps % L == 0 for L in lengths if L):
                reset_to_inf, report["reset"] = True, (f"RESET {reset_steps} set to INF in the section patterns: every "
                                                       f"track length ({sorted(lengths)}) divides it, so it sounds the same")
                reset_steps = None
            elif reset_steps:
                report["reset"] = (f"RESET {reset_steps} kept (track lengths {sorted(lengths)} do not all divide it), "
                                   f"so each section repeats its pattern every {reset_steps} steps in the chain")
        src_kit = kit(p, s_i)
        src_events = {n: track_events(p, seq_id_for(s_i, n)) for n in range(1, 17)}
        src_seqs = {n: seq_tree(p, seq_id_for(s_i, n))[1] for n in range(1, 17)}

        for sec, i in zip(plan["sections"], tg):
            bars = sec["bars"]
            # Pattern settings and kit: a straight copy of the source pattern.
            base = b"/project/data/patterns/%05d" % i
            for k in list(p.keys(base + b"/")) + ([base] if base in p.db else []):
                del p.db[k]
            p.copy_tree("/project/data/patterns/%05d" % s_i, "/project/data/patterns/%05d" % i)
            for t in range(1, 17):
                tk = base + b"/data/tracks/%05d/data/sequence_id" % (t - 1)
                if tk in p.db:
                    p.db[tk] = struct.pack("<H", seq_id_for(i, t))
            change = min(bars * 16, MAX_CHANGE, reset_steps or MAX_CHANGE)
            if (bars * 16) % change:
                raise SystemExit(f"tvproj_arrange_pattern: {sec.get('label')}: {bars} bars do not split into "
                                 f"repeats of {change // 16} bars; use a multiple of {change // 16} bars")
            p.set_pattern_meta(i, change=change, reset="Infinite" if reset_to_inf else None, page_mode=None)
            p.copy_kit(s_i, i)
            # Sequences: the source's, then silence what does not play.
            dropped = {}
            for n in range(1, 17):
                sid = seq_id_for(i, n)
                pre = b"/project/data/sequences/%05d" % sid
                for k in list(p.keys(pre + b"/")) + ([pre] if pre in p.db else []):
                    del p.db[k]
                for rest, v in src_seqs[n]:
                    p.db[pre + rest] = v
                if not src_seqs[n]:
                    continue
                if n not in sec.get("play", []):
                    clear_all_events(p, sid)
                    continue
                notes = set(sec.get("drop", {}).get(str(n), []))
                gone = [(eid, tick) for eid, (_, note, _, tick) in track_events(p, sid).items() if note in notes]
                for eid, tick in gone:
                    delete_event(p, sid, eid, tick)
                if gone:
                    drop_orphan_modifiers(p, sid)
                if gone:
                    dropped[n] = len(gone)

            # Read back.
            if kit(p, i) != src_kit:
                raise SystemExit(f"tvproj_arrange_pattern: read-back: kit of {pattern_name(i)} differs from the source")
            for n in range(1, 17):
                ev = track_events(p, seq_id_for(i, n))
                want = {(s, note, vel) for s, note, vel, _ in src_events[n].values()
                        if n in sec.get("play", []) and note not in set(sec.get("drop", {}).get(str(n), []))}
                got = {(s, note, vel) for s, note, vel, _ in ev.values()}
                if got != want or len(ev) != len([1 for s, note, vel, _ in src_events[n].values()
                                                  if (s, note, vel) in want]):
                    raise SystemExit(f"tvproj_arrange_pattern: read-back: {pattern_name(i)} T{n} trigs differ")
            playing = [n for n in sec.get("play", []) if src_events[n]]
            report["sections"].append({"label": sec.get("label", ""), "pattern": pattern_name(i), "bars": bars,
                                       "change_steps": change, "repeats": bars * 16 // change,
                                       "plays": playing, "silent_in_source": sorted(set(sec.get("play", [])) - set(playing)),
                                       "dropped_trigs": dropped})
            report["chain"] += [pattern_name(i)] * (bars * 16 // change)

    if len(report["chain"]) > CHAIN_MAX:
        print(f"note: the chain has {len(report['chain'])} entries; a chain holds 64 (manual 10.1.3), so play it "
              "in two halves or by hand")
    plan_out = {"name": plan["name"], "stage": "arranged from one pattern", "source": str(src),
                "source_pattern": pattern_name(s_i), "pattern_steps": steps,
                "total_bars": sum(s["bars"] for s in plan["sections"]), **report}
    Path(str(d) + ".plan.json").write_text(json.dumps(plan_out, indent=1, ensure_ascii=False) + "\n")
    return d, plan_out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="LOCAL backup of the project that holds the pattern (never the card)")
    ap.add_argument("plan", help="arrangement plan TOML (docs/project-spec.md)")
    ap.add_argument("dest", help="new local folder (must not exist)")
    a = ap.parse_args()
    for path in (a.src, a.dest):
        if str(Path(path).resolve()).startswith("/run/media"):
            raise SystemExit("tvproj_arrange_pattern: refusing a path on the card; work on local copies")
    plan = tomllib.loads(Path(a.plan).read_text())
    if Path(a.dest).exists():
        raise SystemExit(f"tvproj_arrange_pattern: {a.dest} exists; refusing to overwrite")
    try:
        d, out = arrange_pattern(a.src, plan, a.dest)
    except BaseException:
        if Path(a.dest).exists():
            shutil.rmtree(a.dest)  # never leave a half-written copy behind
        raise
    print(f"written {d}: {len(out['sections'])} sections from {out['source_pattern']}, {out['total_bars']} bars")
    for s in out["sections"]:
        extra = f", dropped {s['dropped_trigs']}" if s["dropped_trigs"] else ""
        silent = f" (no trigs in the source: {s['silent_in_source']})" if s["silent_in_source"] else ""
        print(f"  {s['pattern']} {s['label']:<10} {s['bars']:>3} bars x{s['repeats']}  plays "
              f"{' '.join(f'T{n}' for n in s['plays']) or 'nothing'}{silent}{extra}")
    if out.get("reset"):
        print("note: " + out["reset"])
    print("chain: " + " ".join(out["chain"]))


if __name__ == "__main__":
    main()
