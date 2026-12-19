#!/usr/bin/env python3
"""Arrangements from reference tracks, and a plan for one pattern made from them.

    python3 tools/arrangement.py analyse FILE [FILE ...] [--out docs/data/ref-arrangements]
    python3 tools/arrangement.py suggest <pattern.json> <reference.json> [--out plan.toml] [--name NAME]

analyse: for each reference track, Beat This! gives the bars (downbeat to downbeat). Per bar it measures which
kinds of part play, from the spectrum only (no separation):
- kick:  the 30 to 120 Hz band pulses on the beats: its amplitude in the 50 ms from the kick's attack over the
         60 ms just before it (a held bass, a pad or a rumble gives no step), at least half the track's 75th
         percentile of that ratio and at least 1.5 dB. The attack is found per track by folding the band over
         every beat (`kick_origin`): kicks sit from 15 ms early to 74 ms late against Beat This! beats. Before
         2026-12-11 the reference was 120 to 220 ms after the beat, which sat on long kick tails and flagged 10
         of 36 references (docs/data/agent-AB-kick-detection.md); that rule is kept for a track whose fold has
         no peak near the beat;
- bass:  40 to 200 Hz energy between the beats within 8 dB of the track's loud bars (90th percentile);
- hats:  6 to 12 kHz energy within 8 dB of the loud bars;
- music: 250 Hz to 4 kHz energy within 6 dB of the loud bars (chords, pads, leads, vocals; snares too);
then splits the track into parts with `phrase_starts` (tvai.py) over those per-bar values and labels each part
(intro, groove, break, drop, outro) from where the kick is. One JSON per track.

suggest: maps a reference's parts onto the tracks of one pattern (`tvai pattern --json`): kick-role tracks follow
the kick, bass the bass, hats, percussion and drum-set tracks the hats (their kick and clap voices follow the kick
via `drop`), tonal and texture tracks the music. Writes an arrangement plan for `tvai arrange-pattern`
(docs/project-spec.md, "Arrangement plan from one pattern") with the reference's part lengths, rounded to whole
multiples of 4 bars. It is a first draft for the user to edit, not a finished arrangement.

The reference audio is only read. Beat This! runs from vendor/analysis.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

SR = 22050
HOP = 256
ELEMENTS = ("kick", "bass", "hats", "music")
# Pattern track roles to the reference element they follow.
ROLE_ELEMENT = {"kick": "kick", "bass": "bass", "closedhat": "hats", "openhat": "hats", "cymbal": "hats",
                "perc": "hats", "rim": "hats", "tom": "hats", "shaker": "hats", "snare": "kick", "clap": "kick",
                "chord": "music", "pad": "music", "lead": "music", "vox": "music", "tex": "music", "fx": "music",
                "drone": "music", "phrase": "music", "polyphonic synths": "music", "synth": "music"}
# An element counts as playing in a bar when its band is within this many dB of the track's loud bars (90th
# percentile). 12 and 10 dB marked every part of Labyrinth and Nacre as full; 6 to 8 dB separate the parts.
DROP_DB = {"bass": 8.0, "hats": 8.0, "music": 6.0}
RHYTHM_ELEMENT = {"four on the floor": "kick", "backbeat": "kick", "offbeat": "hats", "sixteenths": "hats",
                  "eighths": "hats", "syncopated": "hats", "sparse": "music"}


def band(S, f, lo, hi):
    return S[(f >= lo) & (f < hi)].sum(axis=0) + 1e-12


def bar_grid(t, pos, bpm, dur):
    """Downbeat times on one fixed grid. Beat This! loses the metre in breakdowns (Labyrinth: 308 'bars' of
    1 to 4 beats in 348 s), so its beats give only the tempo and phase, and its downbeats vote for the bar
    position, as tvai.beat_this_downbeat does for songs."""
    P = 60 / bpm
    ang = 2 * np.pi * (t % P) / P
    phase = (np.angle(np.exp(1j * ang).mean()) % (2 * np.pi)) / (2 * np.pi) * P
    if phase > P - 0.05:
        phase -= P  # a beat a few ms before 0 belongs at the start, not one beat later
    votes = np.bincount(np.round((t[pos == 1] - phase) / P).astype(int) % 4, minlength=4)
    # A tie (Beat This! marks every beat of a bare loop as a downbeat) goes to the slot nearest the start.
    slot = int(np.flatnonzero(votes == votes.max())[0])
    first = phase + slot * P
    while first - 4 * P >= -0.05:
        first -= 4 * P
    return np.arange(max(first, 0.0), dur - 4 * P + 1e-9, 4 * P)


def bar_features(path):
    """(bpm, bar start times, {element: per-bar value}, per-bar energy dB)."""
    import tvai
    import tvai_ref
    t, pos = tvai_ref.beat_this(path)
    bpm = tvai_ref.tempo(t)[0]
    x = tvai.load(path, sr=SR)
    down = bar_grid(t, pos, bpm, len(x) / SR)
    m = x.mean(axis=1) if x.ndim == 2 else x
    n = 2048
    frames = np.lib.stride_tricks.sliding_window_view(m, n)[::HOP] * np.hanning(n)
    S = np.abs(np.fft.rfft(frames, axis=1)).T ** 2
    f = np.fft.rfftfreq(n, 1 / SR)
    fps = SR / HOP
    low, bassb = band(S, f, 30, 120), band(S, f, 40, 200)
    high, mid, full = band(S, f, 6000, 12000), band(S, f, 250, 4000), S.sum(axis=0) + 1e-12
    beat = 60 / bpm

    def frames_at(a, b):
        return int(a * fps), max(int(a * fps) + 1, int(b * fps))

    env, efps = kick_envelope(m)
    beats_all = np.concatenate([b0 + np.arange(4) * (b1 - b0) / 4 for b0, b1 in zip(down, down[1:])]) if len(down) > 1 else np.array([])
    origin = kick_origin(env, efps, beats_all)

    def emean(a, b):
        i = max(int(a * efps), 0)
        return env[i:max(int(b * efps), i + 1)].mean() + 1e-12

    feats = {k: [] for k in ELEMENTS}
    energy = []
    for b0, b1 in zip(down, down[1:]):
        beats = b0 + np.arange(4) * (b1 - b0) / 4
        if origin is not None:
            on = np.mean([emean(q + origin, q + origin + 0.05) for q in beats])
            pre = np.mean([emean(q + origin - 0.07, q + origin - 0.01) for q in beats])
            feats["kick"].append(20 * np.log10(on / pre))
        else:
            on = np.mean([low[slice(*frames_at(q, q + 0.05))].mean() for q in beats])
            off = np.mean([low[slice(*frames_at(q + 0.12, q + 0.22))].mean() for q in beats])
            feats["kick"].append(10 * np.log10(on / off))
        between = np.mean([bassb[slice(*frames_at(q + beat * 0.35, q + beat * 0.85))].mean() for q in beats])
        feats["bass"].append(10 * np.log10(between))
        a, b = frames_at(b0, b1)
        feats["hats"].append(10 * np.log10(high[a:b].mean()))
        feats["music"].append(10 * np.log10(mid[a:b].mean()))
        energy.append(10 * np.log10(full[a:b].mean()))
    return bpm, down, {k: np.array(v) for k, v in feats.items()}, np.array(energy), origin


KICK_SEARCH = 0.13  # s either side of the grid beat; the 36 references' attacks lie within -15 to +74 ms


def kick_envelope(m):
    """Amplitude envelope of the 30 to 120 Hz band (FFT band-pass of the whole track), at SR / 11 (about 2 kHz).
    The STFT frames used for the other bands are 93 ms long, too coarse for a 50 ms window on the attack."""
    F = np.fft.rfft(m)
    fr = np.fft.rfftfreq(len(m), 1 / SR)
    F[(fr < 30) | (fr > 120)] = 0
    env = np.abs(np.fft.irfft(F, len(m)))
    dec = 11
    k = len(env) // dec * dec
    return env[:k].reshape(-1, dec).mean(axis=1), SR / dec


def kick_origin(env, fps, beats, search=KICK_SEARCH, level=0.5, smooth_ms=20):
    """Where the kick's attack sits against the grid beat, in seconds (negative: early), or None when the
    folded low band has no peak inside +-search (a kickless or breaky track).

    The low-band envelope is folded over every beat within +-search, smoothed over 20 ms (a rectified 30 Hz
    tone ripples every 17 ms, and a ripple trough stopped the walk back on Jehol), and the attack is where the
    fold, walking back from its peak, falls below halfway between the trough before the peak and the peak.
    Measured on the 36 Techno roll references (2026-12-11, docs/data/agent-AB-kick-detection.md and the
    main-session note there): attacks lie from -15 to +74 ms; the grid from Beat This! is not half or double time."""
    n = int(round(2 * search * 1000)) + 1
    acc, cnt = np.zeros(n), np.zeros(n)
    for q in beats:
        a, b = int((q - search) * fps), int((q + search) * fps)
        if a < 0 or b >= len(env):
            continue
        seg = env[a:b]
        idx = np.minimum((np.arange(len(seg)) / fps * 1000).astype(int), n - 1)
        np.add.at(acc, idx, seg)
        np.add.at(cnt, idx, 1)
    if not cnt.any():
        return None
    prof = np.convolve(acc / np.maximum(cnt, 1), np.ones(smooth_ms) / smooth_ms, "same")
    pk = int(np.argmax(prof))
    lo = float(prof[:pk + 1].min())
    lvl = lo + level * (prof[pk] - lo)
    att = pk
    while att > 0 and prof[att - 1] > lvl:
        att -= 1
    o = att / 1000.0 - search
    return None if abs(o) >= search - 0.01 else o


def presence(feats):
    """Per bar, 1 where the element plays, from the thresholds in the module docstring."""
    # The kick threshold follows the track: rumble techno (Planetary Assault Systems, Labyrinth) pulses only
    # about 3 dB on the beat because the rumble fills the gaps, while a dry kick (Nacre) pulses 6 to 18 dB.
    out = {"kick": (feats["kick"] >= max(1.5, 0.5 * np.percentile(feats["kick"], 75))).astype(float)}
    for k, drop in DROP_DB.items():
        loud = np.percentile(feats[k], 90)
        out[k] = (feats[k] >= loud - drop).astype(float)
    return out


def merge_short(parts, min_bars=8, min_break=4):
    """Merge parts shorter than min_bars into the more similar neighbour. phrase_starts on presence values cuts at
    every 2- or 4-bar fill; an arrangement wants the sections. A part of at least min_break bars whose kick
    differs from both neighbours (a short break, or a short drop between breaks) is kept."""
    def vec(p):
        return np.array([p["presence"][k] for k in ELEMENTS] + [p["energy_db"] / 6])

    def join(a, b):
        n = a["bars"] + b["bars"]
        return {"start_bar": a["start_bar"], "bars": n, "start_s": a["start_s"],
                "presence": {k: round((a["presence"][k] * a["bars"] + b["presence"][k] * b["bars"]) / n, 2)
                             for k in ELEMENTS},
                "level_db": {k: round((a["level_db"][k] * a["bars"] + b["level_db"][k] * b["bars"]) / n, 1)
                             for k in a["level_db"]},
                "energy_db": round((a["energy_db"] * a["bars"] + b["energy_db"] * b["bars"]) / n, 1)}

    parts = [dict(p) for p in parts]
    while len(parts) > 1:
        def keep(i):
            p = parts[i]
            if p["bars"] >= min_bars:
                return True
            nb = [parts[j] for j in (i - 1, i + 1) if 0 <= j < len(parts)]
            return p["bars"] >= min_break and all(abs(p["presence"]["kick"] - q["presence"]["kick"]) >= 0.5 for q in nb)
        short = [i for i in range(len(parts)) if not keep(i)]
        if not short:
            break
        i = min(short, key=lambda j: parts[j]["bars"])
        cand = [j for j in (i - 1, i + 1) if 0 <= j < len(parts)]
        j = min(cand, key=lambda c: np.abs(vec(parts[c]) - vec(parts[i])).sum())
        a, b = sorted((i, j))
        parts[a:b + 1] = [join(parts[a], parts[b])]
    return parts


def label_parts(parts):
    """intro / groove / break / drop / outro from where the kick plays."""
    n = len(parts)
    for k, p in enumerate(parts):
        kick = p["presence"]["kick"] >= 0.5
        if k == 0 and not (kick and p["presence"]["bass"] >= 0.5):
            p["label"] = "intro"
        elif k == n - 1 and n > 2:
            p["label"] = "outro"
        elif not kick:
            p["label"] = "break"
        elif k > 0 and parts[k - 1]["presence"]["kick"] < 0.5 and parts[k - 1].get("label") == "break":
            p["label"] = "drop"
        else:
            p["label"] = "groove"
    return parts


def analyse(path):
    import tvai
    bpm, down, feats, energy, origin = bar_features(path)
    pres = presence(feats)
    # Parts from the presence pattern plus level, so a part ends where an element enters or leaves.
    z = lambda v: (v - v.mean()) / (v.std() + 1e-9)  # noqa: E731
    bars_feat = np.stack([pres[k] * 2 for k in ELEMENTS] + [z(energy)], axis=1)
    starts = tvai.phrase_starts(bars_feat)
    edges = starts + [len(energy)]
    parts = []
    for a, b in zip(edges, edges[1:]):
        if b <= a:
            continue
        parts.append({"start_bar": int(a), "bars": int(b - a), "start_s": round(float(down[a]), 2),
                      "presence": {k: round(float(pres[k][a:b].mean()), 2) for k in ELEMENTS},
                      "level_db": {k: round(float(feats[k][a:b].mean() - np.percentile(feats[k], 90)), 1)
                                   for k in ELEMENTS if k != "kick"},
                      "energy_db": round(float(energy[a:b].mean() - np.percentile(energy, 90)), 1)})
    parts = merge_short(parts)
    return {"file": str(path), "name": Path(path).stem, "bpm": round(float(bpm), 2), "bars": int(len(energy)),
            "first_downbeat_s": round(float(down[0]), 3),
            "kick_origin_ms": None if origin is None else round(origin * 1000, 1),
            "per_bar": {k: pres[k].astype(int).tolist() for k in ELEMENTS},
            "parts": label_parts(parts),
            "method": "tools/arrangement.py analyse (Beat This! bars, band rules, tvai.phrase_starts; kick at its "
                      "folded attack against the 60 ms before it, 2026-12-11)"}


def reliability(ref):
    """'ok', or why the analysis of a reference should not be trusted. A techno roll track has a kick in most
    bars; when fewer than 40 % of bars show one, the bar grid or the kick rule missed. With the attack-based kick
    rule (2026-12-11) 3 of the 36 Techno roll references stay flagged: Delicate Senses and Anthrax (no kick peak
    near the beat at all) and Braindance (35 %); 10 were flagged before."""
    kick = ref.get("per_bar", {}).get("kick", [])
    share = sum(kick) / len(kick) if kick else 0
    return "ok" if share >= 0.4 else f"kick found in only {share:.0%} of bars: grid or kick rule missed"


def track_element(t):
    """Which reference element a pattern track follows, or None when it plays nothing."""
    if not t.get("trigs"):
        return None
    role = t.get("role", "unknown")
    if role in ROLE_ELEMENT:
        return ROLE_ELEMENT[role]
    if role == "drums":
        return "hats"
    return RHYTHM_ELEMENT.get(t.get("rhythm", ""), "music")


def voice_element(v):
    if v.get("role") in ROLE_ELEMENT:
        return ROLE_ELEMENT[v["role"]]
    return RHYTHM_ELEMENT.get(v.get("rhythm", ""), "hats")


def round_bars(n, label):
    """Whole 8-bar phrases (the user's cues sit on 8-bar lines 87 % of the time); a break may be 4 bars."""
    step = 4 if label == "break" else 8
    return max(step, int(round(n / step)) * step)


def suggest(pattern, ref, name=None):
    """An arrangement plan (dict) for the pattern, shaped like the reference's parts."""
    sections, notes = [], []
    for k, part in enumerate(ref["parts"]):
        on = {e: part["presence"][e] >= 0.5 for e in ELEMENTS}
        play, drop = [], {}
        for t in pattern["tracks"]:
            el = track_element(t)
            if el is None:
                continue
            if t.get("machine") == "Subtracks" and t.get("voices"):
                played = [v for v in t["voices"] if v["trigs"]]
                keep = [v for v in played if on[voice_element(v)]]
                if keep:
                    play.append(t["n"])
                    gone = sorted(v["note"] for v in played if v not in keep)
                    if gone:
                        drop[str(t["n"])] = gone
            elif on[el]:
                play.append(t["n"])
        bars = round_bars(part["bars"], part["label"])
        if bars > 16 and bars % 16:
            bars = max(16, int(round(bars / 16)) * 16)  # arrange-pattern plays long parts as 16-bar repeats
        sec = {"label": part["label"].upper(), "bars": bars, "play": play}
        if drop:
            sec["drop"] = drop
        sec["note"] = (f"ref bars {part['start_bar'] + 1} to {part['start_bar'] + part['bars']}: "
                       + ", ".join(e for e in ELEMENTS if on[e]) + (" " if any(on.values()) else "nothing ")
                       + f"({part['energy_db']:+.1f} dB)")
        if not play:
            notes.append(f"section {k + 1} ({part['label']}) has no track to play; left silent")
        prev = sections[-1] if sections else None
        if prev and prev["play"] == sec["play"] and prev.get("drop") == sec.get("drop") and \
                prev["label"] in (sec["label"], "GROOVE") and sec["label"] == "GROOVE" and prev["bars"] + bars <= 32:
            prev["bars"] += bars  # same parts playing: one longer section, fewer patterns
            prev["note"] = prev["note"].split(":")[0].rsplit(" to ", 1)[0] + " to " + \
                sec["note"].split(":")[0].rsplit(" to ", 1)[1] + ":" + prev["note"].split(":", 1)[1]
            if prev["bars"] > 16 and prev["bars"] % 16:
                prev["bars"] = int(round(prev["bars"] / 16)) * 16
            continue
        sections.append(sec)
    plan = {"name": name or f"{pattern['pattern']} ARR", "source": pattern["pattern"], "reference": ref["name"],
            "sections": sections}
    return plan, notes


def to_toml(plan):
    q = lambda s: json.dumps(s, ensure_ascii=False)  # noqa: E731  (TOML basic strings match JSON escapes)
    out = [f"# Draft from tools/arrangement.py suggest: shaped like {plan['reference']!r}. Edit freely.",
           f"name = {q(plan['name'])}", f"source = {q(plan['source'])}", ""]
    for s in plan["sections"]:
        out += ["[[sections]]", f"label = {q(s['label'])}", f"bars = {s['bars']}",
                f"play = [{', '.join(str(n) for n in s['play'])}]"]
        if s.get("drop"):
            out.append("drop = { " + ", ".join(f"{k} = [{', '.join(map(str, v))}]" for k, v in s["drop"].items()) + " }")
        out += [f"note = {q(s['note'])}", ""]
    return "\n".join(out)


def slug(name):
    return re.sub(r"[^A-Za-z0-9 _.-]+", "", name).strip()[:80] or "reference"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("analyse")
    a1.add_argument("files", nargs="+")
    a1.add_argument("--out", default=str(ROOT / "docs/data/ref-arrangements"))
    a1.add_argument("--skip-existing", action="store_true")
    a2 = sub.add_parser("suggest")
    a2.add_argument("pattern", help="JSON from `tvai pattern --json`")
    a2.add_argument("reference", help="JSON from `analyse`")
    a2.add_argument("--out", help="plan TOML to write (default: print)")
    a2.add_argument("--name", help="project name for the plan")
    a = ap.parse_args()
    if a.cmd == "analyse":
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        for f in a.files:
            dst = out / (slug(Path(f).stem) + ".json")
            if a.skip_existing and dst.exists():
                continue
            try:
                r = analyse(f)
            except Exception as e:  # one bad file must not stop a batch
                print(f"skip {f}: {e}", file=sys.stderr)
                continue
            dst.write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n")
            shape = " ".join(f"{p['label']}{p['bars']}" for p in r["parts"])
            flag = "" if reliability(r) == "ok" else "  UNRELIABLE: " + reliability(r)
            print(f"{r['name'][:50]:<50} {r['bpm']:6.2f} BPM {r['bars']:4d} bars  {shape}{flag}")
    else:
        pattern = json.loads(Path(a.pattern).read_text())
        ref = json.loads(Path(a.reference).read_text())
        plan, notes = suggest(pattern, ref, a.name)
        text = to_toml(plan) + "\n"
        if a.out:
            Path(a.out).write_text(text)
            total = sum(s["bars"] for s in plan["sections"])
            print(f"written {a.out}: {len(plan['sections'])} sections, {total} bars, shaped like {ref['name']}")
        else:
            print(text)
        for n in notes:
            print("note:", n)


if __name__ == "__main__":
    main()
