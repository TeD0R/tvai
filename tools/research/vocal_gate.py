"""Hijaz vocal gate for ARABIAN DREAMS (docs/arabian-dreams-plan.md section 7, step 2). Written 2026-11-05.

Pitch method copied from tools/research/pitch_profile.py mono(): 40 ms frames, 10 ms hop at 16 kHz, frames within
30 dB of the loudest, autocorrelation f0 120-900 Hz kept when ac > 0.5; held notes are voiced runs within 60 cents
of their running median. Thresholds come from the AI reference (plan section 2).

Usage: python3 tools/research/vocal_gate.py [--tonic D] <vocals.wav> [<vocals.wav> ...]
Prints one row per file and PASS or FAIL per check; exit 0 always (it is a report, not a test).
"""
import subprocess, sys
import numpy as np

NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"]  # midi % 12
SR = 16000
HIJAZ = [0, 1, 4, 5, 7, 8, 10]          # Hijaz on the tonic: 1 b2 3 4 5 b6 b7 (D Eb F# G A Bb C on D)


def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True, check=True).stdout, np.float32)


def track(x):
    win, hop = int(0.04 * SR), int(0.01 * SR)
    n = (len(x) - win) // hop
    fr = np.lib.stride_tricks.sliding_window_view(x, win)[::hop][:n]
    rms = np.sqrt((fr.astype(np.float64) ** 2).mean(1) + 1e-12)
    act = 20 * np.log10(rms / rms.max()) > -30
    lo, hi = int(SR / 900), int(SR / 120)
    f0 = np.full(n, np.nan)
    w = np.hanning(win)
    for i in np.where(act)[0]:
        F = np.fft.rfft(fr[i] * w, 2 * win)
        ac = np.fft.irfft(np.abs(F) ** 2)[:win]
        ac /= ac[0] + 1e-12
        k = lo + np.argmax(ac[lo:hi])
        if ac[k] > 0.5:
            a, b, c = ac[k - 1], ac[k], ac[k + 1]
            f = SR / (k + 0.5 * (a - c) / (a - 2 * b + c + 1e-12))
            if 100 <= f <= 1000:      # a flat peak can throw the interpolation off (negative f0, 2026-11-05)
                f0[i] = f
    return f0, n, hop


def held(f0, n, hop):
    m = 69 + 12 * np.log2(f0 / 440)
    runs, start = [], None
    for i in range(n):
        ok = not np.isnan(m[i]) and start is not None and abs(m[i] - np.nanmedian(m[start:i])) * 100 < 60
        if start is None and not np.isnan(m[i]):
            start = i
        elif start is not None and not ok:
            runs.append((start, i))
            start = i if not np.isnan(m[i]) else None
    return np.array([(b - a) * hop / SR for a, b in runs])


def gate(path, tonic):
    t = NAMES.index(tonic)
    x = load(path)
    f0, n, hop = track(x)
    v = ~np.isnan(f0)
    if not v.any():
        return None
    pc = np.round(69 + 12 * np.log2(f0[v] / 440)).astype(int) % 12
    h = np.bincount(pc, minlength=12) / len(pc)
    rel = lambda k: h[(t + k) % 12]
    top2 = list(np.argsort(-h)[:2])
    minutes = len(x) / SR / 60
    d = held(f0, n, hop)
    per_min = (d >= 1.5).sum() / minutes
    inside = sum(rel(k) for k in HIJAZ)
    med = float(np.median(f0[v]))
    checks = [
        (f"{tonic} in top two ({NAMES[top2[0]]} {100 * h[top2[0]]:.0f}, {NAMES[top2[1]]} {100 * h[top2[1]]:.0f} %)", t in top2),
        (f"b2 {NAMES[(t + 1) % 12]} {100 * rel(1):.1f} % >= 5", rel(1) >= 0.05),
        (f"3 {NAMES[(t + 4) % 12]} {100 * rel(4):.1f} % >= 5", rel(4) >= 0.05),
        (f"2 {NAMES[(t + 2) % 12]} {100 * rel(2):.1f} % <= 3", rel(2) <= 0.03),
        (f"b3 {NAMES[(t + 3) % 12]} {100 * rel(3):.1f} % <= 3", rel(3) <= 0.03),
        (f"inside Hijaz {100 * inside:.0f} % >= 85", inside >= 0.85),
        (f"median f0 {med:.0f} Hz in 260-340", 260 <= med <= 340),
        (f"held >= 1.5 s: {(d >= 1.5).sum()} ({per_min:.1f}/min) >= 3/min", per_min >= 3),
        (f"voiced {100 * v.mean():.0f} % >= 50", v.mean() >= 0.5),
    ]
    return checks, h


def main():
    args = sys.argv[1:]
    tonic = "D"
    if args[:1] == ["--tonic"]:
        tonic, args = args[1], args[2:]
    for p in args:
        r = gate(p, tonic)
        if r is None:
            print(f"{p}: no voiced frames")
            continue
        checks, h = r
        npass = sum(ok for _, ok in checks)
        print(f"== {p.split('/')[-1]}: {npass} of {len(checks)} pass")
        for text, ok in checks:
            print(f"   {'PASS' if ok else 'FAIL'}  {text}")
        print("   pitch classes: " + ", ".join(f"{NAMES[i]} {100 * h[i]:.0f}" for i in np.argsort(-h)[:7]))


if __name__ == "__main__":
    main()
