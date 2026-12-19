#!/usr/bin/env python3
"""Regression test for tools/arrangement.py. No card; Beat This! from vendor/analysis for `analyse`.

    python3 tests/check_arrangement.py

1. analyse: a synthetic 128 BPM track (16 bars kick + offbeat bass + hats + pad, 8 bars pad only, 16 bars all)
   gives 128 +/- 0.5 BPM, about 40 bars, a part labelled break whose start lies within 1 bar of bar 16 and
   whose end lies within 1 bar of bar 24, no kick in it, and kick in the parts around it.
2. suggest: a pattern with a kick track, a bass track, a pad track and a Subtracks track (kick voice on 60,
   hats on 62) against that reference: the break section plays the pad and drops the drum set's kick voice,
   and never plays the kick track; every section's bars are a multiple of 4; the TOML parses back.
3. analyse, kick found late: 128 BPM, 24 bars of a 40 Hz sub kick with an 0.8 s decay, each kick 40 ms after
   the beat grid. The old 0 to 50 ms window missed the kick (0 % of bars); the kick must show in at least 80 %.
"""
import sys
import tempfile
import tomllib
from pathlib import Path

import needs

needs.paths("vendor/analysis/.venv/bin/beat_this")

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
import arrangement as A  # noqa: E402
import tvai  # noqa: E402

fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f": {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)


def synth(path, bpm=128.0, sr=48000):
    beat = 60 / bpm
    plan = [("full", 16), ("break", 8), ("full", 16)]
    total = sum(b for _, b in plan) * 4 * beat + 1.0
    n = int(total * sr)
    x = np.zeros(n)
    rng = np.random.default_rng(7)
    t = np.arange(int(0.25 * sr)) / sr
    kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-t * 30)) * t) * np.exp(-t * 18)
    hat = np.diff(rng.standard_normal(int(0.04 * sr) + 1)) * np.exp(-np.arange(int(0.04 * sr)) / sr * 90) * 0.15
    tb = np.arange(int(beat * 0.45 * sr)) / sr
    bass = np.sin(2 * np.pi * 55 * tb) * np.minimum(1, tb * 200) * np.exp(-tb * 3) * 0.5
    pad_t = np.arange(n) / sr
    pad = sum(np.sin(2 * np.pi * f * pad_t) for f in (220, 261.6, 329.6)) * 0.05
    x += pad
    bar0 = 0
    for kind, bars in plan:
        for b in range(bars):
            for q in range(4):
                s = int(((bar0 + b) * 4 + q) * beat * sr)
                if kind == "full":
                    x[s:s + len(kick)] += kick
                    o = int(s + beat / 2 * sr)
                    x[o:o + len(bass)] += bass
                    x[o:o + len(hat)] += hat
        bar0 += bars
    tvai.save(path, np.stack([x, x], axis=1) * 0.7)


def synth_late_kick(path, bpm=128.0, sr=48000, bars=24, late=0.04, tau=0.8, sub_hz=40.0):
    beat = 60 / bpm
    n = int((bars * 4 * beat + 1.0) * sr)
    x = np.zeros(n)
    t = np.arange(int(1.0 * sr)) / sr
    kick = np.sin(2 * np.pi * sub_hz * t) * np.exp(-t / tau) * np.minimum(1, t / 0.004)
    click = np.exp(-t / 0.004) * np.sin(2 * np.pi * 1800 * t) * 0.3
    k = kick + click
    for q in range(bars * 4):
        s = int((q * beat + late) * sr)
        x[s:s + len(k)] += k
    tt = np.arange(n) / sr
    x += sum(np.sin(2 * np.pi * f * tt) for f in (220, 261.6, 329.6)) * 0.02
    tvai.save(path, np.stack([x, x], axis=1) * 0.5)


def main():
    with tempfile.TemporaryDirectory() as d:
        wav = Path(d) / "synthetic arrangement.wav"
        synth(wav)
        r = A.analyse(wav)
    brk = [p for p in r["parts"] if p["label"] == "break"]
    ok = (abs(r["bpm"] - 128) <= 0.5 and 38 <= r["bars"] <= 41 and len(brk) == 1
          and abs(brk[0]["start_bar"] - 16) <= 1 and abs(brk[0]["start_bar"] + brk[0]["bars"] - 24) <= 1
          and brk[0]["presence"]["kick"] < 0.2)
    others = [p for p in r["parts"] if p["label"] != "break"]
    ok = ok and all(p["presence"]["kick"] >= 0.8 for p in others)
    check("1 analyse", ok, f"{r['bpm']} {r['bars']} " + str([(p['start_bar'], p['bars'], p['label'], p['presence']) for p in r['parts']]))

    with tempfile.TemporaryDirectory() as d:
        late = Path(d) / "synthetic late kick.wav"
        synth_late_kick(late)
        rl = A.analyse(late)
    share = sum(rl["per_bar"]["kick"]) / len(rl["per_bar"]["kick"])
    check("3 analyse late kick", share >= 0.8 and abs(rl["bpm"] - 128) <= 0.5, f"kick in {share:.0%} of bars, bpm {rl['bpm']}")

    pattern = {"pattern": "A01", "tracks": [
        {"n": 1, "machine": "Single", "role": "kick", "rhythm": "four on the floor", "trigs": [[1, 60, 201]]},
        {"n": 2, "machine": "Subtracks", "role": "drums", "rhythm": "sixteenths", "trigs": [[1, 60, 201], [3, 62, 201]],
         "voices": [{"note": 60, "role": "kick", "rhythm": "four on the floor", "trigs": 4},
                    {"note": 62, "role": "closedhat", "rhythm": "offbeat", "trigs": 4}]},
        {"n": 5, "machine": "Single", "role": "bass", "rhythm": "offbeat", "trigs": [[3, 48, 201]]},
        {"n": 7, "machine": "Single", "role": "pad", "rhythm": "sparse", "trigs": [[1, 60, 201]]},
        {"n": 8, "machine": "Single", "role": "tex", "rhythm": "none", "trigs": []}]}
    plan, _ = A.suggest(pattern, r, "SYN TEST")
    text = A.to_toml(plan)
    back = tomllib.loads(text)
    b = [s for s in back["sections"] if s["label"] == "BREAK"]
    ok = (len(b) == 1 and 7 in b[0]["play"] and 1 not in b[0]["play"]
          and (2 not in b[0]["play"] or 60 in b[0].get("drop", {}).get("2", []))
          and all(s["bars"] % 4 == 0 for s in back["sections"]) and back["source"] == "A01"
          and 8 not in sum((s["play"] for s in back["sections"]), []))
    check("2 suggest", ok, text)
    print(f"{3 - len(fails)} of 3 PASS" + (f"; failed: {', '.join(fails)}" if fails else ""))
    raise SystemExit(1 if fails else 0)


if __name__ == "__main__":
    main()
