#!/usr/bin/env python3
"""tvai_ref: measure reference songs and write one JSON profile per song.

  python3 tvai_ref.py                      every audio file in references/house/
  python3 tvai_ref.py FILE [FILE ...]      only the files given

Writes references/profiles/<file stem>.json. Reads the songs only (never writes to them,
never copies them). Measures: integrated LUFS, true peak, LRA, crest factor, band balance
(relative to total), stereo width per band (side/mid RMS), kick-to-bass ratio, BPM and
downbeats (Beat This!, in vendor/analysis), and a rough Camelot key (UNCONFIRMED, see key_estimate).
Stem separation is not part of this script.

Helpers come from tvai.py (load, load_array, SR, ANALYSIS). tvai.py is not modified.
"""
import argparse, json, re, subprocess, sys, tempfile
from numpy.lib.stride_tricks import sliding_window_view
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tvai  # noqa: E402  (after sys.path insert: the tool folder is not on sys.path by default)

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "references" / "house"
DST = ROOT / "references" / "profiles"
AUDIO = {".flac", ".mp3", ".wav", ".aiff", ".aif", ".m4a"}
SR = tvai.SR

BAND_EDGES = [0, 60, 250, 2000, 6000, np.inf]          # Hz: sub, bass, low-mid, mid, high
BAND_NAMES = ["sub", "bass", "low_mid", "mid", "high"]
KICK_BAND = (30, 150)        # percussive low band, Hz
BASS_BAND = (30, 250)        # harmonic bass band, Hz
KEY_BAND = (65, 2000)        # Hz used for the key estimate

# Krumhansl-Kessler key profiles (tonic first)
KK_MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
KK_MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
PC_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
CAMELOT_MAJOR = {0: "8B", 1: "3B", 2: "10B", 3: "5B", 4: "12B", 5: "7B",
                 6: "2B", 7: "9B", 8: "4B", 9: "11B", 10: "6B", 11: "1B"}
CAMELOT_MINOR = {9: "8A", 10: "3A", 11: "10A", 0: "5A", 1: "12A", 2: "7A",
                 3: "2A", 4: "9A", 5: "4A", 6: "11A", 7: "6A", 8: "1A"}


def r(v, nd=3):
    return round(float(v), nd)


def band_index(f):
    return np.digitize(f, BAND_EDGES[1:-1])          # 0..4 for the five bands


def mean_power(x, n=8192, hop=4096, chunk=256):
    """Mean power spectrum of a mono signal (Hann, n-point frames). Returns (freqs, power per bin)."""
    w = np.hanning(n)
    frames = sliding_window_view(x, n)[::hop]
    acc = np.zeros(n // 2 + 1)
    for i in range(0, len(frames), chunk):
        F = np.fft.rfft(frames[i:i + chunk] * w, axis=1)
        acc += (F.real ** 2 + F.imag ** 2).sum(axis=0)
    return np.fft.rfftfreq(n, 1 / SR), acc / max(len(frames), 1)


def loudness(path):
    """Integrated LUFS, true peak (dBTP) and LRA from ffmpeg's EBU R128 filter on the file itself."""
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0",
         "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
        capture_output=True, check=True).stderr.decode(errors="replace")
    i = re.search(r"Summary:.*?I:\s+(-?[\d.]+) LUFS", out, re.S)
    lra = re.search(r"LRA:\s+(-?[\d.]+) LU", out)
    tp = re.search(r"True peak:\s*\n\s*Peak:\s+(-?[\d.]+) dBFS", out)
    if not (i and lra and tp):
        raise RuntimeError(f"ebur128 output not understood for {path.name}:\n{out[-800:]}")
    return float(i.group(1)), float(tp.group(1)), float(lra.group(1))


def level_and_crest(x):
    """Sample peak, RMS (both channels) and crest factor in dB, from the 48 kHz decode."""
    peak = float(np.abs(x).max())
    rms = float(np.sqrt((x.astype(np.float64) ** 2).mean()))
    return tvai.db(peak), tvai.db(rms), tvai.db(peak) - tvai.db(rms)


def band_stats(x):
    """Band balance (dB relative to the mid signal's total power) and side/mid RMS ratio per band."""
    mid = (x[:, 0] + x[:, 1]).astype(np.float64) / 2
    side = (x[:, 0] - x[:, 1]).astype(np.float64) / 2
    f, pm = mean_power(mid)
    _, ps = mean_power(side)
    b = band_index(f)
    pm_b = np.array([pm[b == k].sum() for k in range(5)])
    ps_b = np.array([ps[b == k].sum() for k in range(5)])
    total = pm.sum()
    balance = {n: r(10 * np.log10(pm_b[k] / (total + 1e-30) + 1e-20), 2) for k, n in enumerate(BAND_NAMES)}
    width = {n: r(np.sqrt(ps_b[k] / (pm_b[k] + 1e-20)), 4) for k, n in enumerate(BAND_NAMES)}
    width_all = r(np.sqrt(ps.sum() / (pm.sum() + 1e-20)), 4)
    return balance, width, width_all


def kick_to_bass(x):
    """Percussive 30-150 Hz energy over harmonic 30-250 Hz energy, in dB. Median-filter HPSS on the
    spectrogram of the 22.05 kHz mono mix below 400 Hz (same parameters as tvai.kick_phase)."""
    m = tvai.load_array(x, 22050)
    n, hop, L = 2048, 256, 17
    fq = np.fft.rfftfreq(n, 1 / 22050)
    keep = fq < 400
    win = np.hanning(n)
    frames = sliding_window_view(m, n)[::hop]
    S = np.empty((len(frames), keep.sum()), np.float32)
    for i in range(0, len(frames), 4096):
        S[i:i + 4096] = np.abs(np.fft.rfft(frames[i:i + 4096] * win, axis=1))[:, keep]
    fq = fq[keep]
    H = np.median(sliding_window_view(np.pad(S, ((L // 2, L // 2), (0, 0)), mode="edge"), L, axis=0), axis=-1)
    P = np.median(sliding_window_view(np.pad(S, ((0, 0), (L // 2, L // 2)), mode="edge"), L, axis=1), axis=-1)
    pmask = P ** 2 / (P ** 2 + H ** 2 + 1e-12)
    S2 = S.astype(np.float64) ** 2
    kick_bins = (fq >= KICK_BAND[0]) & (fq < KICK_BAND[1])
    bass_bins = (fq >= BASS_BAND[0]) & (fq < BASS_BAND[1])
    kick = (S2 * pmask)[:, kick_bins].sum()
    bass = (S2 * (1 - pmask))[:, bass_bins].sum()
    return r(10 * np.log10(kick / (bass + 1e-20)), 2)


def beat_this(path):
    """Beat times (s) and beat positions (1-4, 1 = downbeat) from Beat This! run on the file itself."""
    exe = tvai.ANALYSIS / "beat_this"
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "beats.txt"
        subprocess.run([str(exe), str(path), "-o", str(out)], check=True, capture_output=True)
        rows = np.loadtxt(out, ndmin=2)
    return rows[:, 0], rows[:, 1].astype(int)


def tempo(t):
    """BPM from the beat times. Beat This! rounds times to 20 ms, so single intervals are coarse.
    Step 1: scan periods near the median interval and keep the one that puts the most beats
    within 30 ms of a grid line (robust to missed beats, doubled beats and a silent outro).
    Step 2: least-squares line through those inlier beats. Returns (bpm, residual std ms, inliers)."""
    t0 = t[0]
    p0 = np.median(np.diff(t))
    best = (0, p0)
    for P in np.arange(p0 * 0.97, p0 * 1.03, 2e-5):
        res = (t - t0) - np.round((t - t0) / P) * P
        score = np.mean(np.abs(res) < 0.03)
        if score > best[0]:
            best = (score, P)
    P = best[1]
    k = np.round((t - t0) / P)
    res = (t - t0) - k * P
    inl = np.abs(res) < 0.03
    slope, icpt = np.linalg.lstsq(np.vstack([k[inl], np.ones(inl.sum())]).T, t[inl], rcond=None)[0]
    resid_ms = (t[inl] - (slope * k[inl] + icpt)) * 1000
    return 60 / slope, float(resid_ms.std()), int(inl.sum())


def key_estimate(x):
    """Rough key: energy-weighted pitch-class profile of the mid signal (65-2000 Hz, A4 = 440 Hz
    assumed) correlated with Krumhansl-Kessler profiles. Not validated. Tuning, modal scales and
    bass-heavy mixes all bias it, so the profile marks it UNCONFIRMED."""
    mid = (x[:, 0] + x[:, 1]).astype(np.float64) / 2
    f, p = mean_power(mid)
    sel = (f >= KEY_BAND[0]) & (f < KEY_BAND[1]) & (p > 0)
    pc = (np.round(12 * np.log2(f[sel] / 440.0)).astype(int) + 9) % 12
    chroma = np.bincount(pc, weights=p[sel], minlength=12)
    chroma = chroma / chroma.sum()
    scores = []
    for tonic in range(12):
        scores.append((np.corrcoef(chroma, np.roll(KK_MAJOR, tonic))[0, 1], tonic, "major"))
        scores.append((np.corrcoef(chroma, np.roll(KK_MINOR, tonic))[0, 1], tonic, "minor"))
    scores.sort(reverse=True)
    best, second = scores[0], scores[1]
    tonic, mode = best[1], best[2]
    camelot = CAMELOT_MAJOR[tonic] if mode == "major" else CAMELOT_MINOR[tonic]
    return {
        "key": f"{PC_NAMES[tonic]} {mode}",
        "camelot": camelot,
        "correlation": r(best[0], 3),
        "runner_up": f"{PC_NAMES[second[1]]} {second[2]}",
        "runner_up_correlation": r(second[0], 3),
        "status": "UNCONFIRMED",
        "method": "pitch-class profile (65-2000 Hz, A4=440) vs Krumhansl-Kessler; rough",
    }


def profile(path):
    x = tvai.load(path)                                  # 48 kHz float32, stereo
    lufs, tp, lra = loudness(path)
    peak_db, rms_db, crest = level_and_crest(x)
    balance, width, width_all = band_stats(x)
    kb = kick_to_bass(x)
    t, pos = beat_this(path)
    bpm, resid_std, inliers = tempo(t)
    down = t[pos == 1]
    # beats between consecutive downbeats: 4 everywhere means the bar grid is consistent
    gaps = np.diff(np.flatnonzero(np.r_[pos == 1]))
    gap_counts = {int(g): int(c) for g, c in zip(*np.unique(gaps, return_counts=True))}
    bar_regular = float(np.mean(gaps == 4)) if len(gaps) else 0.0
    return {
        "name": path.stem,
        "file": path.name,
        "decoded_rate_hz": SR,
        "duration_s": r(len(x) / SR, 2),
        "loudness": {
            "integrated_lufs": r(lufs, 1),
            "true_peak_dbtp": r(tp, 2),
            "lra_lu": r(lra, 1),
            "sample_peak_dbfs": r(peak_db, 2),
            "rms_dbfs": r(rms_db, 2),
            "crest_db": r(crest, 2),
        },
        "bands": {
            "edges_hz": [0, 60, 250, 2000, 6000],
            "balance_db_rel_total": balance,
            "side_mid_rms_ratio": width,
            "side_mid_rms_ratio_all": width_all,
        },
        "kick_to_bass": {
            "ratio_db": kb,
            "kick_band_hz": list(KICK_BAND),
            "bass_band_hz": list(BASS_BAND),
            "method": "median-filter HPSS, percussive 30-150 Hz energy over harmonic 30-250 Hz energy",
        },
        "tempo": {
            "bpm": r(bpm, 2),
            "beats": int(len(t)),
            "beats_on_grid": inliers,
            "fit_residual_std_ms": r(resid_std, 1),
            "method": "Beat This! beat times; period scan, then least-squares line over on-grid beats",
        },
        "downbeats": {
            "count": int(len(down)),
            "first_s": r(down[0], 3) if len(down) else None,
            "times_s": [r(v, 2) for v in down],
            "gap_beats_counts": gap_counts,
            "bar_regular_fraction": r(bar_regular, 3),
            "method": "Beat This! beat position 1; gap = beats between consecutive downbeats",
        },
        "key": key_estimate(x),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", type=Path)
    ap.add_argument("--out", type=Path, default=DST)
    a = ap.parse_args()
    files = a.files or sorted(p for p in SRC.iterdir() if p.suffix.lower() in AUDIO)
    a.out.mkdir(parents=True, exist_ok=True)
    for f in files:
        p = profile(f)
        dst = a.out / f"{f.stem}.json"
        dst.write_text(json.dumps(p, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"wrote {dst}")
    print(f"done: {len(files)} profile(s)")


if __name__ == "__main__":
    main()
