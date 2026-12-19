"""Compare decodes of the same LM codes against take A (2026-11-06, docs/song-generation-reference.md section 6).

For each B take: envelope correlation with A (50 ms RMS in dB, 20 s on), sample correlation, residual B minus A in dB
under A (after a best gain), integrated loudness, and the five song_balance bands (0/60/250/2000/6000 Hz, dB relative
to the total) as B minus A. An envelope correlation of 0.99 or more means the same song (the VAE twins of
2026-11-06 measured 0.995 to 0.998; different seeds 0.196).

Usage: python3 tools/research/pair_compare.py <A.wav> <B.wav> [...] [--json out.json]
"""
import argparse, json, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import tvai  # noqa: E402

SR = 48000
EDGES = (0, 60, 250, 2000, 6000, 24000)
NAMES = ("sub", "bass", "lowmid", "mid", "high")


def env_db(x, win=0.05):
    m = x.mean(axis=1) if x.ndim == 2 else x
    n = int(win * SR)
    k = len(m) // n
    r = np.sqrt(np.mean(m[: k * n].reshape(k, n) ** 2, axis=1))
    return 20 * np.log10(r + 1e-9)


def bands(x):
    m = x.mean(axis=1) if x.ndim == 2 else x
    f = np.fft.rfftfreq(len(m), 1 / SR)
    p = np.abs(np.fft.rfft(m)) ** 2
    tot = p.sum() + 1e-30
    return {nm: float(10 * np.log10(p[(f >= lo) & (f < hi)].sum() / tot + 1e-30))
            for nm, lo, hi in zip(NAMES, EDGES, EDGES[1:])}


def compare(a, b):
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    s = int(20 * SR)                                   # skip the first 20 s, like the twins check
    ea, eb = env_db(a[s:]), env_db(b[s:])
    am, bm = a[s:].ravel(), b[s:].ravel()
    g = float(np.dot(am, bm) / (np.dot(bm, bm) + 1e-30))
    res = am - g * bm
    ba, bb = bands(a), bands(b)
    return {"env_corr": round(float(np.corrcoef(ea, eb)[0, 1]), 4),
            "sample_corr": round(float(np.corrcoef(am, bm)[0, 1]), 4),
            "residual_db": round(float(10 * np.log10(np.mean(res ** 2) / (np.mean(am ** 2) + 1e-30) + 1e-30)), 1),
            "lufs_a": round(float(tvai.lufs(a)), 1), "lufs_b": round(float(tvai.lufs(b)), 1),
            "bands_b_minus_a": {k: round(bb[k] - ba[k], 2) for k in NAMES}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b", nargs="+")
    ap.add_argument("--json")
    o = ap.parse_args()
    A = tvai.load(Path(o.a))
    out = {}
    print(f"A = {Path(o.a).name}")
    print(f"{'B':48s} env   samp  resid  LUFS A/B     " + " ".join(f"{k:>6s}" for k in NAMES))
    for p in o.b:
        r = compare(A, tvai.load(Path(p)))
        out[Path(p).name] = r
        print(f"{Path(p).name[:48]:48s} {r['env_corr']:.3f} {r['sample_corr']:.3f} {r['residual_db']:6.1f} "
              f"{r['lufs_a']:6.1f}/{r['lufs_b']:<6.1f} " + " ".join(f"{r['bands_b_minus_a'][k]:+6.2f}" for k in NAMES))
    if o.json:
        Path(o.json).write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
