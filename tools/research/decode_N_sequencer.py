"""Decode N: sequencer, pattern and track fields of device-made Tonverk projects (read only).

Usage (repo root, fish or bash):
    vendor/rocksdb/.venv/bin/python -I tools/research/decode_N_sequencer.py [section ...]
Sections: events defaults ptrack ptn mute chance (default: all). Output is counts; the report is
docs/data/agent-N-sequencer.md.

Every evidence folder is COPIED to a temporary directory and opened read-only there, so neither the
backups nor the card are written. Our own writes (AI TECHNO 01, AI_TECHNO_DEMO, AI WRITE TEST,
DUB TECHNO 01, out-projects) are never read.
"""
import collections
import glob
import os
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path

from rocksdict import AccessType, Options, Rdict

ROOT = Path(__file__).resolve().parents[2]
BACKUP = ROOT / "backups/card/User-Projects-20261102-1642"
EVIDENCE = ["CHARGING GREATCOAT", "DELICATE PLAIN", "DEXTEROUS IMPROVISER", "Edewuuy", "Factory",
            "FITTING SILICA", "IMMINENT ECHELON", "INDIFFERENT VERGE", "INTEGRAL AREOSOL",
            "PRESUMABLE EQUIPMENT", "PRESUMABLE EQUIPMENTB", "RESTORED MALNUTRITIOS",
            "THEORETICAL TRANQUILLITY", "USABLE ADDITION"]
DEVICE_SAVES = [ROOT / "backups/card/FITTING SILICA-device-20261101-2255"]
SUBTRACK_NOTES = {60, 62, 64, 65, 67, 69, 71, 72}
D = b"/project/data/"
TICKS = 120


def sources():
    out = [BACKUP / p for p in EVIDENCE] + DEVICE_SAVES
    for p in out:
        assert p.is_dir(), p
    return out


def open_copy(src):
    tmp = tempfile.mkdtemp(prefix="decodeN-")
    shutil.copytree(src, tmp + "/p")
    db = Rdict(tmp + "/p", options=Options(raw_mode=True), access_type=AccessType.read_only())
    return db, tmp


def close_copy(db, tmp):
    db.close()
    shutil.rmtree(tmp, ignore_errors=True)


def u(v, fmt):
    return struct.unpack(fmt, v)[0]


def top(c, n=8):
    return ", ".join(f"{k!r}: {v}" for k, v in c.most_common(n))


def events(report):
    """Trig (event) fields per sequence: schedule, group, pitch, velocity, duration, tag, tick index."""
    off = collections.Counter(); outliers = []; grp = collections.Counter()
    vel = collections.Counter(); dur = collections.Counter(); pit = collections.Counter()
    tags = collections.Counter(); idx = collections.Counter(); n = 0
    sizes = collections.Counter()  # note events per (sequence, tick), per copy; 2 or more = a chord or stacked trigs
    for src in sources():
        db, tmp = open_copy(src)
        per_tick = collections.Counter()
        for k in db.keys(from_key=D + b"sequences/"):
            if not k.startswith(D + b"sequences/"):
                break
            if not (k.endswith(b"/data/schedule") and b"/events/" in k):
                continue
            n += 1
            parts = k.split(b"/")  # ['', project, data, sequences, SID, data, events, EID, data, schedule]
            sid, eid = parts[4], parts[7]
            base = k[: -len(b"/schedule")]  # .../events/EID/data
            sched = u(db[k], "<I")
            g = u(db[base + b"/group/some"], "<H") if base + b"/group/some" in db else None
            grp["group present" if g is not None else "group none"] += 1
            if g is not None:
                o = sched - g * TICKS
                off[o] += 1
                st = round(sched / TICKS)
                grp["group = nearest step" if g == st else
                    "group = nearest step mod 16" if st >= 16 and g == st % 16 else "group other"] += 1
                if not -60 <= o <= 60:
                    outliers.append((src.name[:10], sid.decode(), sched, g, o))
            nb = base + b"/data/data/data/data/"  # events/EID/data/data/data/data/data/<field>
            tags[db[base + b"/data/data/tag"]] += 1
            if db[base + b"/data/data/tag"] == b"Note":
                per_tick[(sid, sched)] += 1
            if nb + b"velocity/some" in db:
                vel[db[nb + b"velocity/some"][0]] += 1
            elif nb + b"velocity/none" in db:
                vel["none"] += 1
            if nb + b"duration/some" in db:
                dur[u(db[nb + b"duration/some"], "<I")] += 1
            elif nb + b"duration/none" in db:
                dur["none"] += 1
            pit[(db[nb + b"pitch/some"][0] if nb + b"pitch/some" in db else "no pitch")] += 1
            tk = D + b"sequences/" + sid + b"/data/ticks/%010d/data/events/%s" % (sched, eid)
            idx["index ok" if tk in db else "index missing"] += 1
        sizes.update(per_tick.values())
        close_copy(db, tmp)
    report.append("note events per (sequence, tick): " + ", ".join(f"{k} events: {v} ticks" for k, v in sorted(sizes.items())))
    report.append(f"events: {n} event records in {len(sources())} copies; group vs schedule: {dict(grp)}")
    report.append("event data tag (Note / NoOp): " + top(tags))
    report.append("schedule minus group x 120 (ticks): in [-60, 60] = "
                  f"{sum(c for o, c in off.items() if -60 <= o <= 60)}; outside = "
                  f"{sum(c for o, c in off.items() if not -60 <= o <= 60)}; top: "
                  + ", ".join(f"{o}: {c}" for o, c in off.most_common(12)))
    report.append(f"outside examples (copy, sequence, schedule, group, offset): {outliers[:6]}")
    vb = [v for v in vel if isinstance(v, int)]
    report.append("velocity/some byte (top): " + top(vel, 10) + f"; distinct {len(vb)}; range {min(vb)} to {max(vb)}")
    report.append("duration (ticks, top): " + top(dur, 10) + f"; distinct {len(dur)}")
    report.append("pitch/some (top): " + top(pit, 8))
    report.append("ticks index: " + top(idx))


def defaults(report):
    """Sequence defaults (per track and sequence) and track-level defaults from the 16 project track records."""
    seq = collections.defaultdict(collections.Counter)
    prj = collections.defaultdict(collections.Counter)
    for src in sources():
        db, tmp = open_copy(src)
        for k in db.keys(from_key=D + b"sequences/"):
            if not k.startswith(D + b"sequences/"):
                break
            p = k.split(b"/")
            if len(p) == 7 and p[5] == b"data" and p[6] in (
                    b"bpm", b"length", b"default_note", b"default_note_duration", b"default_velocity",
                    b"default_note_repeat_enabled", b"default_note_repeat_time", b"default_note_repeat_velocity",
                    b"default_note_repeat_euclidean_density", b"default_note_repeat_euclidean_length"):
                seq[p[6].decode()][u(db[k], "<I") if p[6] in (b"bpm", b"length", b"default_note_duration",
                                                              b"default_note_repeat_time") else db[k][0]] += 1
            if len(p) == 9 and p[6] == b"default_chance" and p[7] == b"data" and p[8] == b"value":
                seq["default_chance"][db[k][0]] += 1
        for k in db.keys(from_key=D + b"tracks/"):
            if not k.startswith(D + b"tracks/"):
                break
            p = k.split(b"/")
            if len(p) != 7 or p[5] != b"data":
                continue
            name = p[6].decode()
            v = db[k]
            if name in ("default_note_duration", "default_note_repeat_time", "own_bpm"):
                prj[name][u(v, "<I")] += 1
            elif name == "default_chance":
                pass
            elif name in ("sequence_id", "loop_point_behavior"):
                pass
            elif len(v) == 1:
                prj[name][v[0]] += 1
            else:
                prj[name][v[:8]] += 1
        for k in db.keys(from_key=D + b"tracks/"):
            if not k.startswith(D + b"tracks/"):
                break
            if k.endswith(b"/data/chance/data/value"):
                prj["track chance"][db[k][0]] += 1
            if k.endswith(b"/loop_point_behavior/data/data"):
                t = int(k.split(b"/")[4])
                prj["loop_point_behavior == track index"][u(db[k], "<H") == t] += 1
        close_copy(db, tmp)
    report.append("sequence defaults (value: count):")
    for name, c in sorted(seq.items()):
        report.append(f"  {name}: {top(c, 8)}")
    report.append("project track records (16 per copy):")
    for name, c in sorted(prj.items()):
        report.append(f"  {name}: {top(c, 8)}")


def pattern_fields(report):
    """Pattern metadata: scale_config, swing, quantisation, page mode, reset, change, length, tempo scale."""
    enum = collections.defaultdict(collections.Counter)
    num = collections.defaultdict(collections.Counter)
    for src in sources():
        db, tmp = open_copy(src)
        for k in db.keys(from_key=D + b"patterns/"):
            if not k.startswith(D + b"patterns/"):
                break
            if b"/metadata/data/" not in k:
                continue
            short = re.sub(rb"^/project/data/patterns/\d+/data/metadata/data/", b"", k).decode()
            v = db[k]
            if short.endswith("/data/tag"):
                enum[short[:-len("/data/tag")]][v.decode()] += 1
            elif short in ("swing", "global_quantization_depth"):
                num[short][v[0]] += 1
            elif short == "root/data/note" or short == "scale_config/data/root/data/note":
                num["root note (0 to 11, C = 0 assumed)"][v[0]] += 1
            elif short.endswith("/data/note"):
                num["root note"][v[0]] += 1
            elif short in ("change_quantization", "pattern_length", "bpm", "reset_length/data/data",
                           "tempo_scale/data/numer", "tempo_scale/data/denom"):
                num[short][u(v, "<I") if len(v) == 4 else v[0]] += 1
            elif short == "name":
                num["name empty"][len(v) == 0] += 1
        close_copy(db, tmp)
    report.append("pattern metadata enums (value: count):")
    for name, c in sorted(enum.items()):
        report.append(f"  {name}: {top(c, 8)}")
    report.append("pattern metadata numbers (value: count):")
    for name, c in sorted(num.items()):
        report.append(f"  {name}: {top(c, 10)}")


def bits_lsb(b):
    return [8 * i + j for i, by in enumerate(b) for j in range(8) if by >> j & 1]


def mutes(report):
    """Per pattern and track: mute notes (128-bit map, bit n = MIDI note n, LSB first), direct flag, note mute
    enable, BPM mode (track SPEED), playback direction and quantisation, sequence link P x 16 + T."""
    stats = collections.defaultdict(collections.Counter)
    n_rows = 0; notes_sets = collections.Counter(); link_bad = 0; link_ok = 0
    for src in sources():
        db, tmp = open_copy(src)
        for k in db.keys(from_key=D + b"patterns/"):
            if not k.startswith(D + b"patterns/"):
                break
            if not k.endswith(b"/mute/data/notes"):
                continue
            p = k.split(b"/")  # ..., patterns, P, data, tracks, T, data, mute, data, notes
            P, T = int(p[4]), int(p[7])
            n_rows += 1
            base = k[: -len(b"notes")]
            b = bits_lsb(db[k])
            stats["mute notes non-empty"][bool(b)] += 1
            if b:
                notes_sets[tuple(b)] += 1
                stats["mute notes subset of subtrack notes"][set(b) <= SUBTRACK_NOTES] += 1
            stats["mute direct"][db[base + b"direct"][0]] += 1
            trk = k[: k.index(b"/data/tracks/") + len(b"/data/tracks/")] + b"%05d/data/" % T
            stats["note_mutes_enabled"][db[trk + b"note_mutes_enabled"][0]] += 1
            stats["bpm_mode numer/denom"][(db[trk + b"bpm_mode/data/data/data/numer"][0],
                                           db[trk + b"bpm_mode/data/data/data/denom"][0])] += 1
            stats["playback_direction"][db[trk + b"playback_direction/data/tag"].decode()] += 1
            stats["playback quantisation grid"][u(db[trk + b"playback_quantization_grid"], "<I")] += 1
            stats["playback quantisation depth"][db[trk + b"playback_quantization_depth"][0]] += 1
            sid = u(db[trk + b"sequence_id"], "<H")
            if sid == P * 16 + T:  # T is zero-based in the key
                link_ok += 1
            else:
                link_bad += 1
        for k in db.keys(from_key=D + b"tracks/"):
            if not k.startswith(D + b"tracks/"):
                break
            if k.endswith(b"/muted_notes"):
                b = bits_lsb(db[k])
                stats["project muted_notes non-empty"][bool(b)] += 1
                if b:
                    stats["project muted_notes subset of subtrack notes"][set(b) <= SUBTRACK_NOTES] += 1
            if k.endswith(b"/muted"):
                stats["project muted"][db[k][0]] += 1
            if k.endswith(b"/soloed"):
                stats["project soloed"][db[k][0]] += 1
            if k.endswith(b"/soloed_notes"):
                stats["project soloed_notes non-empty"][any(db[k])] += 1
            if k.endswith(b"/transport_sync_mode/data/tag") or k.endswith(b"/transport_source/data/tag"):
                stats[k.split(b"/")[-3].decode() + " " + db[k].decode()][1] += 1
        if D + b"ui_settings/data/mute_mode/data/tag" in db:
            stats["ui mute_mode"][db[D + b"ui_settings/data/mute_mode/data/tag"].decode()] += 1
        close_copy(db, tmp)
    report.append(f"pattern-track rows: {n_rows}; sequence link P x 16 + T: ok {link_ok}, bad {link_bad}")
    report.append("distinct subtrack note sets in pattern mutes (count): " + top(notes_sets, 6))
    for name, c in sorted(stats.items()):
        report.append(f"  {name}: {top(c, 8)}")


def chance(report):
    """Trig probability per step (group_modifiers chance) and its default."""
    c = collections.Counter(); vals = collections.Counter()
    for src in sources():
        db, tmp = open_copy(src)
        for k in db.keys(from_key=D + b"sequences/"):
            if not k.startswith(D + b"sequences/"):
                break
            if b"/group_modifiers/" in k and k.endswith(b"/chance/none"):
                c["group chance none"] += 1
            if b"/group_modifiers/" in k and b"/chance/some" in k:
                c["group chance some key"] += 1
                if k.endswith(b"/chance/some") or k.endswith(b"/value"):
                    pass
                vals[db[k][:6]] += 1
        close_copy(db, tmp)
    report.append(f"group chance: {dict(c)}; some-values (first bytes): {top(vals, 6)}")


SECTIONS = {"events": events, "defaults": defaults, "pattern": pattern_fields, "mutes": mutes, "chance": chance}

if __name__ == "__main__":
    want = sys.argv[1:] or list(SECTIONS)
    for name in want:
        rep = []
        SECTIONS[name](rep)
        print(f"== {name} ==")
        print("\n".join(rep))
