#!/usr/bin/env python3
"""mono_measure: mono compatibility and stereo measures for WAV files (sections, stems, mixes).

  python3 mono_measure.py FILE [FILE ...] [--jsonl OUT.jsonl]

For each file, one JSON record (also one table row on stdout):
  - stereo integrated LUFS and true peak (ffmpeg ebur128, the file as it is)
  - mono-fold LUFS and true peak: the file folded to M = (L+R)/2 and played on both channels
    (ffmpeg pan filter, then ebur128). mono_loss_lu = stereo LUFS minus mono-fold LUFS.
    0 dB for a mono signal, about 3 dB for two uncorrelated channels of equal level.
  - per band (sub <60, bass 60-150, low_mid 150-500, mid 500-4000, high >4000 Hz), from one
    full-length FFT per channel (brickwall masks):
      corr      L/R correlation inside the band (cross-spectrum / sqrt of power products)
      mono_db   10 log10 of mono-fold band power over stereo band power (per-channel average)
      side_mid  RMS side over RMS mid in the band (same definition as tvai_ref.py)
      share_db  band power relative to the total power of the file
  - sample peak, RMS (both channels), crest (dB), kick_to_bass (tvai_ref.kick_to_bass, same
    definition as the reference profiles)

Reads only. Needs numpy and ffmpeg. Imports tvai_ref (read only) for kick_to_bass.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

import numpy as np

ROOT = Path("/mnt/Storage/tonverk-ai")
sys.path.insert(0, str(ROOT))
import tvai_ref  # noqa: E402  (kick_to_bass and its helpers only; nothing is written)

SR = 48000
BANDS = [("sub", 0.0, 60.0), ("bass", 60.0, 150.0), ("low_mid", 150.0, 500.0),
         ("mid", 500.0, 4000.0), ("high", 4000.0, 1e9)]
FOLD = "pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1"


def decode(path, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "2",
           "-af", (af + "," if af else "") + f"aresample={SR}:resampler=soxr", "-f", "f32le", "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def ebur(path, pre=None):
    af = (pre + "," if pre else "") + "ebur128=peak=true:framelog=quiet"
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0",
                          "-af", af, "-f", "null", "-"], capture_output=True, check=True).stderr.decode(errors="replace")
    i = re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", out, re.M)
    tp = re.search(r"True peak:\s*\n\s*Peak:\s+(-?[\d.]+) dBFS", out)
    if not i or not tp:
        raise RuntimeError(f"ebur128 output not understood:\n{out[-600:]}")
    return float(i[-1]), float(tp.group(1))


def db(v):
    return 10 * np.log10(max(float(v), 1e-30))          # power ratio


def db20(v):
    return 20 * np.log10(max(float(v), 1e-30))          # amplitude ratio


def measure(path, with_kick=True):
    path = Path(path)
    x = decode(path).astype(np.float64)
    n = len(x)
    I_st, TP_st = ebur(path)
    I_mo, TP_mo = ebur(path, FOLD)

    nfft = 1 << int(np.ceil(np.log2(n)))
    f = np.fft.rfftfreq(nfft, 1 / SR)
    L = np.fft.rfft(x[:, 0], nfft)
    R = np.fft.rfft(x[:, 1], nfft)
    M = (L + R) / 2
    S = (L - R) / 2
    PL, PR, PM, PS = np.abs(L) ** 2, np.abs(R) ** 2, np.abs(M) ** 2, np.abs(S) ** 2
    CR = (L * np.conj(R)).real
    total = PL.sum() + PR.sum()

    bands = {}
    for name, lo, hi in BANDS:
        k = (f >= lo) & (f < hi)
        pl, pr, pm, ps, cr = PL[k].sum(), PR[k].sum(), PM[k].sum(), PS[k].sum(), CR[k].sum()
        bands[name] = {
            "corr": round(float(cr / np.sqrt(pl * pr + 1e-30)), 3),
            "mono_db": round(db(pm / ((pl + pr) / 2 + 1e-30)), 2),
            "side_mid": round(float(np.sqrt(ps / (pm + 1e-30))), 3),
            "share_db": round(db((pl + pr) / (total + 1e-30)), 2),
        }

    peak = float(np.abs(x).max())
    rms = float(np.sqrt((x ** 2).mean()))
    rec = {
        "file": str(path.relative_to(ROOT)) if str(path).startswith(str(ROOT)) else str(path),
        "seconds": round(n / SR, 2),
        "lufs": round(I_st, 2),
        "tp_dbtp": round(TP_st, 2),
        "lufs_mono_fold": round(I_mo, 2),
        "tp_mono_fold": round(TP_mo, 2),
        "mono_loss_lu": round(I_st - I_mo, 2),
        "peak_dbfs": round(db20(peak), 2),
        "rms_dbfs": round(db20(rms), 2),
        "crest_db": round(db20(peak) - db20(rms), 2),
        "bands": bands,
        "side_mid_all": round(float(np.sqrt(PS.sum() / (PM.sum() + 1e-30))), 3),
    }
    if with_kick:
        rec["kick_to_bass_db"] = float(tvai_ref.kick_to_bass(x.astype(np.float32)))
    return rec


def row(r):
    b = r["bands"]
    cells = " ".join(f"{k}:{b[k]['corr']:+.2f}/{b[k]['mono_db']:+.1f}" for k in b)
    kb = f"{r['kick_to_bass_db']:+.2f}" if "kick_to_bass_db" in r else "-"
    return (f"{r['file']}\t{r['seconds']}s\tLUFS {r['lufs']}\tTP {r['tp_dbtp']}\t"
            f"monoLUFS {r['lufs_mono_fold']}\tLOSS {r['mono_loss_lu']}\tcrest {r['crest_db']}\t"
            f"kb {kb}\tcorr/monodB {cells}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--jsonl", type=Path)
    ap.add_argument("--no-kick", action="store_true", help="skip kick_to_bass (faster)")
    a = ap.parse_args()
    out = open(a.jsonl, "a") if a.jsonl else None
    for fp in a.files:
        r = measure(fp, with_kick=not a.no_kick)
        print(row(r), flush=True)
        if out:
            out.write(json.dumps(r) + "\n")
            out.flush()
    if out:
        out.close()


if __name__ == "__main__":
    main()
