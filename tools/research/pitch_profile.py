"""Pitch-class profile of an audio file (pitch classes named from C, midi % 12). Written 2026-11-05 for ARABIAN DREAMS (docs/arabian-dreams-plan.md).
mode 'mono': autocorrelation f0 (120-900 Hz) on frames within 30 dB of the loudest (the vocal-stem method in CLAUDE.md);
             also cents deviation from 12-TET and held notes (voiced runs within 60 cents, >= 1.0 s).
mode 'poly': spectral chroma, 80-2000 Hz, magnitude-weighted.
Usage: python3 tools/research/pitch_profile.py <wav> mono|poly [start_s end_s]"""
import sys, subprocess, numpy as np

NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"]  # midi % 12
SR = 16000


def load(p, t0=None, t1=None):
    cmd = ["ffmpeg", "-v", "error"]
    if t0 is not None:
        cmd += ["-ss", str(t0), "-to", str(t1)]
    cmd += ["-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)


def mono(x):
    win, hop = int(0.04 * SR), int(0.01 * SR)
    n = (len(x) - win) // hop
    fr = np.lib.stride_tricks.sliding_window_view(x, win)[::hop][:n]
    rms = np.sqrt((fr ** 2).mean(1) + 1e-12)
    act = 20 * np.log10(rms / rms.max()) > -30
    lo, hi = int(SR / 900), int(SR / 120)
    f0 = np.full(n, np.nan)
    w = np.hanning(win)
    for i in np.where(act)[0]:
        f = fr[i] * w
        F = np.fft.rfft(f, 2 * win)
        ac = np.fft.irfft(np.abs(F) ** 2)[:win]
        ac /= ac[0] + 1e-12
        k = lo + np.argmax(ac[lo:hi])
        if ac[k] > 0.5:
            # parabolic interpolation
            a, b, c = ac[k - 1], ac[k], ac[k + 1]
            d = 0.5 * (a - c) / (a - 2 * b + c + 1e-12)
            f0[i] = SR / (k + d)
    v = ~np.isnan(f0)
    midi = 69 + 12 * np.log2(f0[v] / 440)
    pc = np.round(midi).astype(int) % 12
    dev = (midi - np.round(midi)) * 100
    hist = np.bincount(pc, minlength=12) / len(pc)
    print(f"voiced frames {v.sum()} of {n} ({100 * v.mean():.0f} %), median f0 {np.median(f0[v]):.0f} Hz, "
          f"range {np.percentile(f0[v], 5):.0f}-{np.percentile(f0[v], 95):.0f} Hz")
    print("pitch classes (share of voiced frames):")
    for i in np.argsort(-hist):
        print(f"  {NAMES[i]:3s} {100 * hist[i]:5.1f} %   mean dev {np.mean(dev[pc == i]) if (pc == i).any() else 0:+5.1f} c")
    print(f"frames more than 30 cents off 12-TET: {100 * np.mean(np.abs(dev) > 30):.0f} %")
    # held notes
    m = np.full(n, np.nan); m[v] = midi
    runs, start = [], None
    for i in range(n):
        ok = not np.isnan(m[i]) and start is not None and abs(m[i] - np.nanmedian(m[start:i])) * 100 < 60
        if start is None and not np.isnan(m[i]):
            start = i
        elif start is not None and not ok:
            runs.append((start, i)); start = i if not np.isnan(m[i]) else None
    dur = np.array([(b - a) * hop / SR for a, b in runs])
    long = [(a * hop / SR, (b - a) * hop / SR, NAMES[int(round(np.nanmedian(m[a:b]))) % 12]) for a, b in runs if (b - a) * hop / SR >= 1.0]
    print(f"held notes >= 1.0 s: {len(long)}; >= 1.5 s: {int((dur >= 1.5).sum())}; longest {dur.max():.2f} s")
    for t, d, nm in long[:40]:
        print(f"  {t:7.2f} s  {d:4.2f} s  {nm}")


def poly(x):
    N, hop = 8192, 2048
    fr = np.lib.stride_tricks.sliding_window_view(x, N)[::hop]
    S = np.abs(np.fft.rfft(fr * np.hanning(N), axis=1))
    f = np.fft.rfftfreq(N, 1 / SR)
    sel = (f > 80) & (f < 2000)
    midi = 69 + 12 * np.log2(f[sel] / 440)
    pc = np.round(midi).astype(int) % 12
    E = S[:, sel] ** 2
    hist = np.array([E[:, pc == i].sum() for i in range(12)])
    hist /= hist.sum()
    for i in np.argsort(-hist):
        print(f"  {NAMES[i]:3s} {100 * hist[i]:5.1f} %")


p, mode = sys.argv[1], sys.argv[2]
t0, t1 = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (None, None)
x = load(p, t0, t1)
(mono if mode == "mono" else poly)(x)
