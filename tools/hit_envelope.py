#!/usr/bin/env python3
"""Where each percussion hit should begin, decay and end, from the sample and its place in the groove.

Usage:
    python3 tools/hit_envelope.py <wav> [<wav> ...] [--role auto|kick|...] [--bpm 125] [--gap-steps 4]
    python3 tools/hit_envelope.py --spec specs/dub_techno_01.toml [--pattern A03] [--choke 62,64]

For every sample (or every voice a spec plays) it measures:
    lead     silence before the attack (ms), attack start = first sample within 50 dB of the peak
    attack   attack start to the loudest 1 ms (ms)
    t20..t60 last time the 10 ms RMS is within 20, 30, 40, 60 dB of its loudest (ms after the attack start)
and then picks an end:
    end = min(role cut level time, role cap, groove gap minus GUARD_MS)
The groove gap is the time to the next hit that should replace this one: the next trig of the same voice,
the choke partner (open hat cut by closed hat), and for a kick the next bass note. Single Player notes
change pitch and speed together (no time-stretch on the device), so times scale by 2^-(note-60)/12.

Device values (stored float32, docs/tonverk-project-format.md):
    STRT and END are a fraction of the sample length on a 1/12000 grid (all 67 distinct values in the
    factory presets fit it; measured 2026-11-02). Single Player X04 index 11 (start) and 14 (end).
    Subtracks has no END: each voice stores sample start and LENGTH (end = start + length, manual p. 88 to 89),
    on the same grid (18 distinct preset lengths fit it). The voice block depends on signal_flow_version:
    version 40 (every project saved on OS 1.4.x, ours included): voice k at 171 + 62 k, start +2, length +3,
    AMP attack, hold, decay +20, +21, +22 (offsets 0 to 4 match on 452 of 452 values; 20 to 22 UNCONFIRMED).
    Version 33 (Factory, Edewuuy): 139 + 54 k, same offsets (docs/data/agent-Q-subtracks-voice.md, CONFIRMED).
    Screen scale of the AMP values is not decoded.
    AMP DEC has no ms scale in the manual (p. 58). Until a calibration recording exists the tool prints the
    target fade time only. A cut whose level is above -30 dB is flagged: END alone would click there.

Role rules come from docs/dub-techno-musicology.md (kick decay to -30 dB 150 to 250 ms, closed hat shorter
than one 16th, open hat until the next closed hat) and tvai.py KIT_SLOTS tail levels.
Samples are read from the mounted card (/run/media/USER/Tonverk) unless the path exists as given.
"""
import os
import argparse
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import numpy as np

SR = 48000
CARD = Path(os.path.expandvars("/run/media/$USER/Tonverk"))
GRID = 12000          # STRT/END step: 1/12000 of the sample length
GUARD_MS = 5.0        # end this long before the next hit that replaces it
PREROLL_MS = 1.0      # keep this much before the attack start
FADE_DB = -30.0       # a cut more than 1 dB louder than this (relative to the loudest 10 ms) needs an AMP fade

# role: (cut level dB, cap in 16th steps or None, cap in ms or None, what the cap is for)
ROLES = {
    "kick":      (-40, None, 250, "dub kick: decay to -30 dB within 150 to 250 ms (musicology M5)"),
    "clap":      (-35, None, None, "clap or snare: natural tail"),
    "closedhat": (-30, 1, None, "closed hat: shorter than one 16th (musicology M3)"),
    "openhat":   (-40, None, None, "open hat: rings until the next closed hat (choke)"),
    "rim":       (-30, 2, None, "rim: short"),
    "shaker":    (-30, 1, None, "shaker: shorter than one 16th so ghost notes stay apart"),
    "cymbal":    (-45, None, None, "ride or crash: rings out"),
    "tom":       (-40, None, None, "tom: natural tail"),
    "bass":      (-40, None, None, "bass: one note at a time, ends before the next"),
    "tonal":     (-45, None, None, "chord, pad or stab: rings (the echo carries it)"),
    "texture":   (None, None, None, "texture or crackle: whole sample"),
}

ROLE_WORDS = [  # first match wins; folder words of the factory library included
    ("open", "openhat"), ("crackle", "texture"), ("textures", "texture"), ("field", "texture"),
    ("bass drum", "kick"), ("kick", "kick"), ("/bd ", "kick"), ("bd ", "kick"),
    ("clap", "clap"), ("cp ", "clap"), ("snare", "clap"), ("sd ", "clap"),
    ("shaker", "shaker"), ("rim", "rim"), ("rs ", "rim"),
    ("ride", "cymbal"), ("crash", "cymbal"), ("cymbal", "cymbal"), ("cy ", "cymbal"),
    ("hihat", "closedhat"), ("hat", "closedhat"), ("hh ", "closedhat"), ("tom", "tom"),
    ("bass", "bass"), ("chord", "tonal"), ("pad", "tonal"), ("stab", "tonal"), ("tonal", "tonal"),
]


def role_of(path):
    t = "/" + str(path).lower().replace("_", " ")
    for w, r in ROLE_WORDS:
        if w in t:
            return r
    return "tonal"


def load(path):
    p = Path(path)
    if not p.exists():
        p = CARD / path
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def rms_env(x, win_ms, hop_ms=1.0):
    """RMS over win_ms, one value every hop_ms, value i centred on i * hop_ms."""
    w, h = max(1, int(win_ms * SR / 1000)), max(1, int(hop_ms * SR / 1000))
    c = np.concatenate([[0.0], np.cumsum(x.astype(np.float64) ** 2)])
    starts = np.arange(0, max(1, len(x) - w + 1), h)
    e = np.sqrt(np.maximum(c[starts + w] - c[starts], 0) / w) if len(x) >= w else np.array([np.sqrt((x ** 2).mean())])
    return e, starts + w // 2


def measure(x):
    """Envelope facts of one hit, times in ms; level of the 10 ms RMS at any time via 'at'."""
    a = np.abs(x)
    peak = float(a.max())
    if peak == 0:
        raise SystemExit("silent sample")
    start = int(np.argmax(a > peak * 10 ** (-50 / 20)))
    e1, c1 = rms_env(x, 1.0)
    e10, c10 = rms_env(x, 10.0)
    top = float(e10.max())
    pk = int(np.argmax(e10))
    out = {"length": len(x) / SR * 1000, "lead": start / SR * 1000, "peak_dbfs": 20 * np.log10(peak),
           "attack": max(0.0, (c1[int(np.argmax(e1))] - start) / SR * 1000)}
    for d in (20, 30, 40, 60):
        above = np.nonzero(e10[pk:] >= top * 10 ** (-d / 20))[0]
        last = c10[pk + above[-1]] if len(above) else c10[pk]     # centre of the last window at that level
        out[f"t{d}"] = max(0.0, (min(last, len(x)) - start) / SR * 1000)
    out["_start"], out["_env"], out["_centres"], out["_top"] = start, e10, c10, top
    return out


def level_at(m, ms_after_start):
    """10 ms RMS level (dB below the loudest) at a time after the attack start."""
    i = m["_start"] + int(ms_after_start * SR / 1000)
    j = min(len(m["_env"]) - 1, int(np.searchsorted(m["_centres"], i)))
    return 20 * np.log10(max(float(m["_env"][j]), 1e-12) / m["_top"])


def decide(m, role, bpm=None, gap_steps=None, gap_ms=None, speed=1.0):
    """Pick the end of one hit. speed > 1 plays faster (higher note), so sample times shrink by speed."""
    cut_db, cap_steps, cap_ms, why = ROLES[role]
    step_ms = 60000 / bpm / 4 if bpm else None
    cands = []                                   # (ms after the attack start, reason)
    natural = m["length"] / speed - m["lead"] / speed
    cands.append((natural, "sample end"))
    if cut_db is not None:
        cands.append((m[f"t{-cut_db}"] / speed if -cut_db in (20, 30, 40, 60) else m["t40"] / speed,
                      f"tail falls to {cut_db} dB"))
    if cap_ms:
        cands.append((cap_ms, why))
    if cap_steps and step_ms:
        cands.append((cap_steps * step_ms - GUARD_MS, why))
    if gap_ms is None and gap_steps and step_ms:
        gap_ms = gap_steps * step_ms
    if gap_ms:
        cands.append((gap_ms - GUARD_MS, "next hit that replaces it"))
    end_ms, reason = min(cands, key=lambda c: c[0])
    lvl = level_at(m, end_ms * speed)
    s0 = max(0, m["_start"] - int(PREROLL_MS * SR / 1000))
    n = m["length"] * SR / 1000
    strt = round(s0 / n * GRID) / GRID
    if cut_db is None:                           # texture: END stays 1; the next trig cuts it where it must
        endf = 1.0
    else:
        endf = min(1.0, round((m["_start"] + end_ms * speed * SR / 1000) / n * GRID) / GRID)
    return {"role": role, "end_ms": end_ms, "reason": reason, "level_at_end": lvl,
            "strt": strt, "end": endf, "needs_fade": lvl > FADE_DB + 1.0 and (endf < 1.0 or reason.startswith("next hit")),
            "t30_played": m["t30"] / speed}


def show(name, m, d):
    print(f"{name}")
    print(f"  role {d['role']}: lead {m['lead']:.1f} ms, attack {m['attack']:.1f} ms, peak {m['peak_dbfs']:.1f} dBFS, "
          f"t20 {m['t20']:.0f}, t30 {m['t30']:.0f}, t40 {m['t40']:.0f}, t60 {m['t60']:.0f}, length {m['length']:.0f} ms")
    fade = "  needs an AMP fade (END alone clicks)" if d["needs_fade"] else ""
    print(f"  end {d['end_ms']:.0f} ms after the attack ({d['reason']}), level there {d['level_at_end']:.0f} dB{fade}")
    print(f"  STRT {d['strt']:.6f}  END {d['end']:.6f}  (fraction of the sample, 1/12000 grid)")


# ---------- spec mode ----------

TRIG = re.compile(r"^(\d+)(?::(\d+))?(?:v(\d+))?$")


def spec_hits(spec, pattern=None):
    """(pattern id, steps, track, note, step) for every trig, plus each track's machine, sample(s), note."""
    tracks = {int(k): v for k, v in spec.get("tracks", {}).items()}
    out = []
    for p in spec.get("patterns", []):
        if pattern and p["id"] != pattern:
            continue
        for tk, tv in p.get("tracks", {}).items():
            t = int(tk)
            base = tracks.get(t, {}).get("note", 60)
            length = tv.get("length", p.get("steps", 16))
            for tok in tv.get("trigs", "").split():
                mm = TRIG.match(tok)
                out.append((p["id"], length, t, int(mm[2]) if mm[2] else base, int(mm[1])))
    return tracks, out


def voice_sample(track, note):
    if track.get("machine") == "subtracks":
        keys = [60, 62, 64, 65, 67, 69, 71, 72]
        slots = track["drumset"]["slots"]
        return slots[keys.index(note)] if note in keys and keys.index(note) < len(slots) else None, 1.0
    return track.get("sample"), 2 ** ((note - 60) / 12)


def endcol(d):
    """Single Player stores END; Subtracks stores LEN = END - STRT."""
    if d.get("subtracks"):
        return f"L {round((d['end'] - d['strt']) * GRID) / GRID:.6f}"
    return f"E {d['end']:.6f}"


def spec_rows(spec, pattern=None, choke=()):
    """(pattern id, track, note, step, sample stem, decision, gap ms) for every trig of the spec."""
    bpm = spec.get("bpm", 120)
    step_ms = 60000 / bpm / 4
    tracks, hits = spec_hits(spec, pattern)
    bass_tracks = {t for t, v in tracks.items() if v.get("sample") and role_of(v["sample"]) == "bass"}
    by_pat = {}
    for h in hits:
        by_pat.setdefault(h[0], []).append(h)
    cache, rows = {}, []
    for pid, hs in by_pat.items():
        for (_, length, t, note, step) in sorted(set(hs), key=lambda h: (h[2], h[3], h[4])):
            tr = tracks.get(t)
            if not tr:
                continue
            smp, speed = voice_sample(tr, note)
            if not smp:
                continue
            role = role_of(smp)
            # who replaces this hit: same voice (Single Player: any note on the track), choke partner, bass for a kick
            def replaces(h2):
                if h2[2] != t:
                    return role == "kick" and h2[2] in bass_tracks
                if tr.get("machine") != "subtracks":
                    return True
                return h2[3] == note or (note in choke and h2[3] in choke)
            later = []
            for h2 in hs:
                if not replaces(h2):
                    continue
                d = (h2[4] - step) % h2[1]
                if d == 0 and (h2[2], h2[3]) == (t, note):
                    d = h2[1]                     # itself, one loop later
                if d:
                    later.append(d)
            gap = min(later) * step_ms if later else None
            if smp not in cache:
                cache[smp] = measure(load(smp))
            m = cache[smp]
            d = decide(m, role, bpm=bpm, gap_ms=gap, speed=speed)
            d["subtracks"] = tr.get("machine") == "subtracks"
            rows.append((pid, t, note, step, Path(smp).stem, d, gap))
    return rows


def trim_values(spec):
    """STRT and END for every Single Player track with `trim = "auto"` (spec format, docs/project-spec.md): the
    shortest end any trig of that track needs in any pattern, so no hit overlaps the one that replaces it in any
    section (arrange gives every section the same kit). Returns {track: {strt, end, end_ms, reason, level_at_end,
    needs_fade, sample}}. Samples are measured from the card unless the path exists as given."""
    want = {int(n) for n, t in spec.get("tracks", {}).items() if t.get("trim") == "auto"}
    if not want:
        return {}
    try:
        rows = spec_rows(spec)
    except subprocess.CalledProcessError as e:
        raise SystemExit(f"trim = \"auto\" measures the samples: {e.stderr.decode(errors='replace').strip()[:200]} "
                         f"(is the card mounted at {CARD}?)")
    out = {}
    for pid, t, note, step, stem, d, gap in rows:
        if t in want and (t not in out or d["end"] < out[t]["end"]):
            out[t] = {k: float(d[k]) for k in ("strt", "end", "end_ms", "level_at_end")}
            out[t].update(reason=d["reason"], needs_fade=bool(d["needs_fade"]))
            out[t].update(sample=stem, pattern=pid, step=step, note=note)
    missing = sorted(want - set(out))
    if missing:
        raise SystemExit(f"trim = \"auto\" on tracks {missing}, which play no trig in any pattern")
    return out


def spec_mode(path, pattern, choke):
    spec = tomllib.load(open(path, "rb"))
    bpm = spec.get("bpm", 120)
    step_ms = 60000 / bpm / 4
    rows = spec_rows(spec, pattern, choke)
    # one line per voice and pattern: the shortest end any of its trigs needs, and whether trigs differ
    print(f"{path}: {bpm} BPM, 16th = {step_ms:.0f} ms, choke {choke or 'none'}")
    print("pattern track note  sample                       role       end ms  why                         lvl dB  STRT      END/LEN     trigs")
    groups = {}
    for r in rows:
        groups.setdefault((r[0], r[1], r[2]), []).append(r)
    for (pid, t, note), rs in groups.items():
        ends = sorted({round(r[5]["end_ms"]) for r in rs})
        d = min((r[5] for r in rs), key=lambda d: d["end_ms"])
        var = "" if len(ends) == 1 else f"  per-trig: {', '.join(str(e) for e in ends)} ms"
        fade = " FADE" if d["needs_fade"] else ""
        print(f"{pid:<7} {t:>5} {note:>4}  {rs[0][4][:28]:<28} {d['role']:<10} {d['end_ms']:>6.0f}  {d['reason'][:27]:<27} "
              f"{d['level_at_end']:>5.0f}{fade:<5} {d['strt']:.6f}  {endcol(d)}  {len(rs)}{var}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("wav", nargs="*")
    ap.add_argument("--role", default="auto", choices=["auto"] + list(ROLES))
    ap.add_argument("--bpm", type=float)
    ap.add_argument("--gap-steps", type=float, help="16th steps until the hit that replaces this one")
    ap.add_argument("--note", type=int, default=60, help="Single Player note (pitch and speed)")
    ap.add_argument("--spec")
    ap.add_argument("--pattern")
    ap.add_argument("--choke", default="62,64", help="Subtracks notes that cut each other (default closed/open hat)")
    a = ap.parse_args()
    if a.spec:
        spec_mode(a.spec, a.pattern, tuple(int(c) for c in a.choke.split(",") if c))
        return
    if not a.wav:
        ap.error("give WAV files or --spec")
    for w in a.wav:
        m = measure(load(w))
        role = role_of(w) if a.role == "auto" else a.role
        show(w, m, decide(m, role, bpm=a.bpm, gap_steps=a.gap_steps, speed=2 ** ((a.note - 60) / 12)))


if __name__ == "__main__":
    main()
