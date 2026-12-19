"""Vocal-stem "AI tells", one row per vocal stem. Written 2026-11-05 (docs/ai-sound-and-mix-research.md).

- flutter: on voiced runs of 0.5 s or longer (pitch method of vocal_gate.py), the median absolute deviation in cents
  of the pitch from its 300 ms moving median, counting frames within 100 cents of it (note changes and octave
  errors excluded): fast, shallow wobble. Also the share of held-note
  time where that residual changes sign faster than 12 times a second (a vibrato is 5 to 7 Hz; faster is warble).
- sib: 5-9 kHz share of the vocal's power, dB (metallic sibilance sits here).
- breath: share of time between phrases (gaps of 0.15 to 1.5 s) where the stem is 25 to 50 dB under its loudest,
  i.e. audible breath or room rather than digital silence.

Usage: python3 tools/research/vocal_tells.py <vocals.wav> [...]
"""
import subprocess, sys

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from vocal_gate import load, track, SR  # noqa: E402


def runs(mask):
    m = np.concatenate([[0], mask.astype(np.int8), [0]])
    return list(zip(np.flatnonzero(np.diff(m) == 1), np.flatnonzero(np.diff(m) == -1)))


def main():
    for p in sys.argv[1:]:
        x = load(p)
        out = track(x)
        f0 = out[0] if isinstance(out, tuple) else out
        hop = 0.01
        voiced = ~np.isnan(f0)
        res_all, fast = [], []
        for a, b in runs(voiced):
            if (b - a) * hop < 0.5:
                continue
            c = 1200 * np.log2(f0[a:b] / 440)
            k = 15
            med = np.array([np.median(c[max(0, i - k):i + k + 1]) for i in range(len(c))])
            r = c - med
            res_all.append(r)
            sgn = np.signbit(r[1:]) != np.signbit(r[:-1])
            rate = sgn.sum() / 2 / ((b - a) * hop)
            fast.append((b - a, rate > 12))
        r = np.concatenate(res_all) if res_all else np.array([np.nan])
        held = sum(n for n, _ in fast) * hop
        fastshare = sum(n for n, f in fast if f) * hop / held if held else float("nan")
        # sibilance
        n = 4096
        X = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, n)[::n] * np.hanning(n), axis=1)) ** 2
        f = np.fft.rfftfreq(n, 1 / SR)
        sib = 10 * np.log10(X[:, (f >= 5000) & (f < 8000)].sum() / X.sum())   # SR 16 kHz: top is 8 kHz
        # breath / room between phrases
        win = int(0.04 * SR)
        fr = np.lib.stride_tricks.sliding_window_view(x, win)[::160]
        lv = 10 * np.log10((fr.astype(np.float64) ** 2).mean(1) + 1e-14)
        lv -= lv.max()
        gaps = [(a, b) for a, b in runs(lv < -25) if 15 <= b - a <= 150]
        g = np.concatenate([lv[a:b] for a, b in gaps]) if gaps else np.array([-99.0])
        breath = float(np.mean(g > -50))
        print(f"{p.rsplit('/', 1)[-1][:44]:44s} held {held:6.1f}s flutter {np.nanmedian(np.abs(r[np.abs(r) < 100])):4.1f}c fast {fastshare*100:4.0f}% "
              f"| sib5-8k {sib:6.1f} dB | gaps {len(gaps):4d} breath/room {breath*100:4.0f}%")


if __name__ == "__main__":
    main()
