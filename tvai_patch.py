"""Patch dropouts in a finished song, CPU only.

A bar is bad when its 10 ms envelope differs from the median of the bars around it (correlation
below --corr, or a deviation above --dev dB). Each bad bar is replaced by the same-position bar
from 8, 16, ... bars away that is itself good, with a short crossfade at both ends. A copied bar
repeats whatever was sung there, so patch as little as possible (use --from/--to).

  python3 tvai_patch.py <full.wav> --bpm 122 --from 140 --to 175 --out <file> [--dry-run]
"""
import argparse, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tvai
from tvai import SR


def bar_stats(x, bpm):
    bl = int(round(240 / bpm * SR)); m = x.mean(axis=1); w = int(0.01 * SR); nb = len(m) // bl
    env = np.array([20 * np.log10(np.sqrt((m[b * bl:(b + 1) * bl][:bl // w * w].reshape(-1, w).astype(np.float64) ** 2).mean(1)) + 1e-9)
                    for b in range(nb)])
    return bl, env


def bad_bars(env, lo, hi, corr_thr, dev_thr):
    bad = {}
    for b in range(lo, min(hi, len(env))):
        nb = [env[j] for j in range(b - 8, b + 9) if j != b and 0 <= j < len(env)]
        ref = np.median(nb, axis=0)
        c = float(np.corrcoef(env[b], ref)[0, 1]); d = float(np.abs(env[b] - ref).max())
        if c < corr_thr or d > dev_thr:
            bad[b] = (round(c, 2), round(d, 1))
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("full"); ap.add_argument("--bpm", type=float, required=True)
    ap.add_argument("--from", dest="t0", type=float, default=0); ap.add_argument("--to", dest="t1", type=float, default=1e9)
    ap.add_argument("--corr", type=float, default=0.5); ap.add_argument("--dev", type=float, default=20.0)
    ap.add_argument("--out"); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    x = tvai.load(Path(a.full)); bl, env = bar_stats(x, a.bpm)
    lo, hi = int(a.t0 * a.bpm / 240), int(a.t1 * a.bpm / 240) + 1
    bad = bad_bars(env, lo, hi, a.corr, a.dev)
    allbad = bad_bars(env, 0, len(env), a.corr, a.dev)       # sources must be good anywhere
    print("bad bars (bar number, start s, corr, max dB deviation):",
          [(b + 1, round(b * 240 / a.bpm, 1), *v) for b, v in sorted(bad.items())])
    y = x.copy(); fade = int(0.015 * SR); ramp = np.linspace(0, 1, fade, dtype=np.float32)[:, None]
    for b in sorted(bad):
        src = next((b + s * k for k in range(1, 5) for s in (-8, 8) if 0 <= b + s * k < len(env) and b + s * k not in allbad
                    and (b + s * k + 1) * bl <= len(x)), None)
        if src is None:
            print(f"bar {b + 1}: no good source bar, left alone"); continue
        s0, d0 = src * bl, b * bl
        seg = x[s0:s0 + bl].copy()
        y[d0:d0 + bl] = seg
        # crossfade the edges against the original so the joins are inaudible
        y[d0:d0 + fade] = x[d0:d0 + fade] * (1 - ramp) + seg[:fade] * ramp
        y[d0 + bl - fade:d0 + bl] = seg[-fade:] * (1 - ramp) + x[d0 + bl - fade:d0 + bl] * ramp
        print(f"bar {b + 1}: replaced with bar {src + 1}")
    if a.dry_run or not a.out:
        return
    dst = Path(a.out); tvai.save(dst, y); tvai.tag_wav(dst, a.bpm, "A minor", dst.stem)
    tvai.gates(dst.stem, y); print(dst)


if __name__ == "__main__":
    main()
