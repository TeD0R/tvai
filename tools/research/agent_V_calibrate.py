#!/usr/bin/env python3
"""Calibrate the ARABIAN DREAMS instrument gates on real files (agent V, 2026-11-05).

Usage: python3 tools/research/agent_V_calibrate.py <wav> [<wav> ...] [--pitched]

Per file, the same definitions as the gates in docs/data/agent-V-arabic-instruments.md:
  onsets      tvai.onsets(): hits found (gate: exactly 1 for a one-shot)
  centroid    magnitude-weighted spectral centroid, attack start to +300 ms (Hz)
  lead        silence before the attack (ms): first sample within 50 dB of the peak
  t20..t60    last time the 10 ms RMS is within 20, 30, 40, 60 dB of its loudest, ms after the attack
              start (same definition as tools/hit_envelope.py)
  f0          with --pitched: median autocorrelation f0 (120 to 900 Hz) over frames within 30 dB of the
              loudest, first 300 ms after the attack; reported with the share of frames that are voiced
Reads with the same ffmpeg loader as tvai.py (48 kHz). Read-only.
"""
import sys
import numpy as np

sys.path.insert(0, "/mnt/Storage/tonverk-ai")
import tvai  # noqa: E402  (tvai.load, tvai.onsets; the module has no side effects on import)

SR = 48000


def rms_env(x, win_ms=10, hop_ms=1):
    win, hop = int(win_ms * SR / 1000), int(hop_ms * SR / 1000)
    n = max(1, (len(x) - win) // hop)
    fr = np.lib.stride_tricks.sliding_window_view(x, win)[::hop][:n]
    return np.sqrt((fr ** 2).mean(1) + 1e-12), hop


def measure(path, pitched=False):
    x = tvai.load(path, mono=True)[:, 0].astype(np.float64)
    peak = np.abs(x).max()
    # attack start: first sample within 50 dB of the peak (hit_envelope definition)
    a0 = int(np.argmax(np.abs(x) >= peak * 10 ** (-50 / 20)))
    lead_ms = a0 * 1000 / SR
    # loudest 1 ms RMS as the attack peak
    env, hop = rms_env(x[a0:], 10, 1)
    rms_db = 20 * np.log10(env / env.max())
    out = {"file": path, "seconds": len(x) / SR, "lead_ms": lead_ms}
    out["onsets"] = len(tvai.onsets(path))
    seg = x[a0:a0 + int(0.3 * SR)]
    S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 16))
    f = np.fft.rfftfreq(1 << 16, 1 / SR)
    out["centroid_hz"] = float((f * S).sum() / S.sum())
    for db in (20, 30, 40, 60):
        idx = np.where(rms_db >= -db)[0]
        out[f"t{db}_ms"] = float(idx[-1] * hop * 1000 / SR) if len(idx) else 0.0
    if pitched:
        win = int(0.04 * SR)
        lo, hi = int(SR / 900), int(SR / 120)
        seg = x[a0:a0 + int(0.3 * SR)]
        fr_env, fhop = rms_env(seg, 40, 10)
        act = np.where(20 * np.log10(fr_env / fr_env.max()) > -30)[0]
        f0s = []
        for i in act:
            s = i * int(0.01 * SR)
            fr = seg[s:s + win]
            if len(fr) < win:
                continue
            fr = fr * np.hanning(win)
            ac = np.fft.irfft(np.abs(np.fft.rfft(fr, 2 * win)) ** 2)[:win]
            ac /= ac[0] + 1e-12
            k = lo + np.argmax(ac[lo:hi])
            if ac[k] > 0.5:
                f0s.append(SR / k)
        out["f0_median_hz"] = float(np.median(f0s)) if f0s else float("nan")
        out["f0_voiced_share"] = len(f0s) / max(1, len(act))
    return out


def main():
    args = [a for a in sys.argv[1:] if a != "--pitched"]
    pitched = "--pitched" in sys.argv[1:]
    for p in args:
        m = measure(p, pitched)
        print(p)
        for k, v in m.items():
            if k == "file":
                continue
            print(f"  {k:16s} {v:.3f}" if isinstance(v, float) else f"  {k:16s} {v}")


if __name__ == "__main__":
    main()
