"""Oud and ney gate for ARABIAN DREAMS wave 2 (docs/data/agent-V-arabic-instruments.md, sections "Oud riff" and
"Ney phrase"). Written 2026-11-05.

Pitch tracking is tools/research/vocal_gate.py track() (40 ms frames, 10 ms hop, frames within 30 dB of the
loudest, autocorrelation f0 120-900 Hz). The oud's open D3 (147 Hz) is above the 120 Hz floor.
Checks, all from agent V (most numbers are inference there):
  both: D in the two most common pitch classes; at least 85 % of voiced frames in D Eb F# G A Bb C
  oud:  median f0 130-400 Hz; voiced share at least 60 % of the active frames
  ney:  median f0 220-600 Hz; at least one held note (1.5 s within 60 cents) per 2 bars at 122 BPM;
        breath 10-40 % (frames above -40 dB that carry no pitch)
The Eb (flat 2nd) share is printed for information, not gated (agent V did not gate it).
Tempo and length are checked on the cut phrases, not here.

Usage: python3 tools/research/inst_gate.py <oud|ney> <wav> [<wav> ...]
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vocal_gate import HIJAZ, NAMES, SR, held, load, track  # noqa: E402

TWO_BARS = 2 * 4 * 60 / 122


def gate(kind, path, tonic="D"):
    t = NAMES.index(tonic)
    x = load(path)
    f0, n, hop = track(x)
    v = ~np.isnan(f0)
    if not v.any():
        return None, "no voiced frames"
    win = int(0.04 * SR)
    fr = np.lib.stride_tricks.sliding_window_view(x, win)[::hop][:n]
    db = 20 * np.log10(np.sqrt((fr.astype(np.float64) ** 2).mean(1) + 1e-12))
    db -= db.max()
    act30, act40 = db > -30, db > -40
    pc = np.round(69 + 12 * np.log2(f0[v] / 440)).astype(int) % 12
    h = np.bincount(pc, minlength=12) / len(pc)
    rel = lambda k: h[(t + k) % 12]
    top2 = list(np.argsort(-h)[:2])
    inside = sum(rel(k) for k in HIJAZ)
    med = float(np.median(f0[v]))
    checks = [
        (f"{tonic} in top two ({NAMES[top2[0]]} {100 * h[top2[0]]:.0f}, {NAMES[top2[1]]} {100 * h[top2[1]]:.0f} %)", t in top2),
        (f"inside Hijaz {100 * inside:.0f} % >= 85", inside >= 0.85),
    ]
    if kind == "oud":
        share = v.sum() / max(act30.sum(), 1)
        checks += [(f"median f0 {med:.0f} Hz in 130-400", 130 <= med <= 400),
                   (f"voiced {100 * share:.0f} % of active frames >= 60", share >= 0.60)]
    else:
        d = held(f0, n, hop)
        per2 = (d >= 1.5).sum() / (len(x) / SR / TWO_BARS)
        breath = (act40 & ~v).sum() / max(act40.sum(), 1)
        checks += [(f"median f0 {med:.0f} Hz in 220-600", 220 <= med <= 600),
                   (f"held >= 1.5 s: {(d >= 1.5).sum()} ({per2:.2f} per 2 bars) >= 1", per2 >= 1),
                   (f"breath {100 * breath:.0f} % in 10-40", 0.10 <= breath <= 0.40)]
    info = f"Eb (b2) {100 * rel(1):.1f} %, pitch classes " + ", ".join(f"{NAMES[i]} {100 * h[i]:.0f}" for i in np.argsort(-h)[:7])
    return checks, info


def main():
    kind, files = sys.argv[1], sys.argv[2:]
    if kind not in ("oud", "ney"):
        raise SystemExit("first argument: oud or ney")
    for p in files:
        checks, info = gate(kind, p)
        if checks is None:
            print(f"== {Path(p).name}: {info}")
            continue
        print(f"== {Path(p).name}: {sum(ok for _, ok in checks)} of {len(checks)} pass")
        for text, ok in checks:
            print(f"   {'PASS' if ok else 'FAIL'}  {text}")
        print(f"   {info}")


if __name__ == "__main__":
    main()
