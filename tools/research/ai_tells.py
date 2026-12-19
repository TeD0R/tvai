"""Measure the "AI tells" and the level arc of a song, one row per file. Written 2026-11-05.

Why: the user hears the ACE-Step songs as AI rather than organic, and hears them start very gently and then
the vocal and bass hit much harder than they should (2026-11-05). Report: docs/ai-sound-and-mix-research.md.

Per file (stereo, 48 kHz, decoded with tvai.load):
- arc: short-term loudness (ffmpeg ebur128, 3 s window) in 8-bar blocks. intro = median of the first 16 bars,
  body = median of all blocks, jump = largest rise between neighbouring blocks, lra = ffmpeg's loudness range.
- low arc: the 30-120 Hz share of each block (dB relative to the block total), as for the loudness arc.
- shimmer: 8-16 kHz level per beat, its standard deviation over the song in dB after removing the 8-bar
  trend (the "dull one bar, fizzy the next" tell), and the 8-16 kHz side/mid ratio (smeared stereo sheen).
- top: the frequency where the long-term spectrum falls 40 dB under its 1-4 kHz level (a hard top cut).
- comb: peak-to-median ratio of the detrended long-term spectrum 5-16 kHz at 1.5 Hz resolution, top 5 peaks
  (the deconvolution fingerprint of Afchar et al., ISMIR 2025; an inaudible detector cue, printed for completeness).
- With --vocal <vocal stem> --inst <instrumental stem> (audio-separator output, each normalised on its own):
  both stems are fitted back to the mix by least squares first, then vocal minus instrumental short-term level
  per 8-bar block where the vocal is present (within 20 dB of its loudest block).

Usage: python3 tools/research/ai_tells.py <file> --bpm 122 [--vocal V --inst I] [--blocks]
"""
import argparse, re, subprocess, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import tvai  # noqa: E402

SR = tvai.SR


def short_term(src):
    """ffmpeg ebur128 short-term loudness every 0.1 s, plus integrated loudness and LRA."""
    r = subprocess.run(["ffmpeg", "-nostats", "-hide_banner", "-loglevel", "verbose", "-i", str(src), "-af", "ebur128=framelog=verbose",
                        "-f", "null", "-"], capture_output=True, text=True)
    t, s = [], []
    for m in re.finditer(r"t:\s*([\d.]+).*?S:\s*(-?[\d.]+|-inf)", r.stderr):
        t.append(float(m.group(1)))
        s.append(-70.0 if m.group(2) == "-inf" else float(m.group(2)))
    i = re.search(r"Integrated loudness:\s*I:\s*(-?[\d.]+)", r.stderr)
    l = re.search(r"Loudness range:\s*LRA:\s*([\d.]+)", r.stderr)
    return np.array(t), np.array(s), float(i.group(1)), float(l.group(1))


def block_median(t, s, block_s):
    n = int(np.ceil(t[-1] / block_s))
    out = []
    for b in range(n):
        m = (t >= b * block_s + 3.0) & (t < (b + 1) * block_s)   # skip the first 3 s of each block (window fill)
        out.append(np.median(s[m]) if m.any() else np.nan)
    return np.array(out)


def band_power(m, lo, hi, n=4096, hop=2048):
    """Power in [lo, hi) Hz per STFT frame of a mono signal."""
    w = np.hanning(n)
    frames = np.lib.stride_tricks.sliding_window_view(m, n)[::hop] * w
    X = np.abs(np.fft.rfft(frames, axis=1)) ** 2
    f = np.fft.rfftfreq(n, 1 / SR)
    k = (f >= lo) & (f < hi)
    return X[:, k].sum(1), X.sum(1), hop / SR


def db(x):
    return 10 * np.log10(np.maximum(x, 1e-20))


def low_arc(x, block_s):
    m = x.mean(1)
    low, tot, dt = band_power(m, 30, 120)
    t = np.arange(len(low)) * dt
    n = int(np.ceil(t[-1] / block_s))
    out = []
    for b in range(n):
        k = (t >= b * block_s) & (t < (b + 1) * block_s)
        out.append(db(low[k].sum() / tot[k].sum()) if k.any() and tot[k].sum() > 0 else np.nan)
    return np.array(out)


def shimmer(x, bpm):
    mid, side = x.mean(1), (x[:, 0] - x[:, 1]) / 2
    hp, _, dt = band_power(mid, 8000, 16000, n=2048, hop=512)
    hs, _, _ = band_power(side, 8000, 16000, n=2048, hop=512)
    beat = 60 / bpm
    per = int(round(beat / dt))
    nb = len(hp) // per
    lv = db(hp[:nb * per].reshape(nb, per).mean(1))
    loud = lv > lv.max() - 30                       # skip near-silent beats
    trend = np.convolve(lv, np.ones(32) / 32, mode="same")
    dev = (lv - trend)[loud][16:-16]
    sm = db(hs.sum() / hp.sum())
    return float(np.std(dev)), float(sm)


def long_spectrum(m, n=32768):
    hop = n // 2
    w = np.hanning(n)
    acc = np.zeros(n // 2 + 1)
    cnt = 0
    for i in range(0, len(m) - n, hop):
        acc += np.abs(np.fft.rfft(m[i:i + n] * w)) ** 2
        cnt += 1
    return np.fft.rfftfreq(n, 1 / SR), acc / max(cnt, 1)


def top_and_comb(x):
    f, P = long_spectrum(x.mean(1))
    L = db(P)
    ref = np.median(L[(f >= 1000) & (f < 4000)])
    sm = np.convolve(L, np.ones(64) / 64, mode="same")
    above = np.flatnonzero((sm > ref - 40) & (f > 4000))
    top = float(f[above[-1]]) if len(above) else float("nan")
    k = (f >= 5000) & (f < 16000)
    det = L[k] - np.convolve(L, np.ones(201) / 201, mode="same")[k]
    order = np.argsort(det)[::-1]
    peaks = []
    for j in order:
        if all(abs(f[k][j] - p) > 50 for p, _ in peaks):
            peaks.append((float(f[k][j]), float(det[j])))
        if len(peaks) == 5:
            break
    return top, peaks, float(np.median(np.abs(det)))


def fit_stems(mix, v, i):
    """Least-squares gains so that a*v + b*i matches the mix (the separator normalises each stem)."""
    n = min(len(mix), len(v), len(i))
    A = np.stack([v[:n].ravel(), i[:n].ravel()], 1)
    g, *_ = np.linalg.lstsq(A, mix[:n].ravel(), rcond=None)
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--bpm", type=float, required=True)
    ap.add_argument("--vocal")
    ap.add_argument("--inst")
    ap.add_argument("--blocks", action="store_true", help="print the per-block arcs")
    a = ap.parse_args()
    block_s = 8 * 4 * 60 / a.bpm
    x = tvai.load(a.file)
    t, s, I, lra = short_term(a.file)
    arc = block_median(t, s, block_s)
    body = np.nanmedian(arc)
    intro = np.nanmedian(arc[:2])
    jump = np.nanmax(np.diff(arc))
    larc = low_arc(x, block_s)
    sh, side = shimmer(x, a.bpm)
    top, peaks, combmed = top_and_comb(x)
    name = Path(a.file).stem[:34]
    print(f"{name:34s} I {I:6.1f} LRA {lra:4.1f} | intro-body {intro - body:5.1f} maxjump {jump:4.1f} "
          f"| low30-120 range {np.nanmax(larc) - np.nanmin(larc):4.1f} | shimmer {sh:4.2f} side8-16k {side:5.1f} "
          f"| top {top / 1000:5.1f}k | comb {peaks[0][1]:4.1f} dB @ {peaks[0][0]:.0f} (med {combmed:.2f})")
    if a.vocal and a.inst:
        mix = x
        v, i = tvai.load(a.vocal), tvai.load(a.inst)
        gv, gi = fit_stems(mix, v, i)
        n = min(len(v), len(i))
        V, Iv = v[:n] * gv, i[:n] * gi
        tv, sv = short_term_arr(V)
        ti, si = short_term_arr(Iv)
        bv, bi = block_median(tv, sv, block_s), block_median(ti, si, block_s)
        on = bv > np.nanmax(bv) - 20
        d = bv[on] - bi[:len(bv)][on]
        print(f"{'':34s} vocal-inst per block: median {np.median(d):5.1f} dB, min {d.min():5.1f}, max {d.max():5.1f}, "
              f"spread {d.max() - d.min():4.1f}; vocal blocks {on.sum()}/{len(bv)}; gains {gv:.2f} {gi:.2f}")
        if a.blocks:
            print("  vocal-inst:", " ".join(f"{z:5.1f}" if o else "   . " for z, o in zip(bv - bi[:len(bv)], on)))
    if a.blocks:
        print("  loud arc:  ", " ".join(f"{z:5.1f}" for z in arc))
        print("  low share: ", " ".join(f"{z:5.1f}" for z in larc))


def short_term_arr(x):
    tmp = Path("/dev/shm") / f"ai_tells_{abs(hash(x.tobytes()[:4096]))}.wav"
    import wave
    y = np.clip(x, -1, 1)
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(y.shape[1]); w.setsampwidth(3); w.setframerate(SR)
        q = (y * (2 ** 23 - 1)).astype("<i4")
        w.writeframes(np.stack([q & 0xFF, (q >> 8) & 0xFF, (q >> 16) & 0xFF], -1).astype(np.uint8).tobytes())
    try:
        t, s, _, _ = short_term(tmp)
    finally:
        tmp.unlink(missing_ok=True)
    return t, s


if __name__ == "__main__":
    main()
