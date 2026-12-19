"""Per-section remix of a finished song, CPU only.

out = full + (gv - 1) * vocals + (gb - 1) * bass_band, then a high shelf cut, per bar.
The stems only add small deltas, so the mix is not rebuilt from separated parts.
The settings are a plan (JSON), decided per song; --plan writes a default one to edit.

  python3 tvai_remix.py <song>_full.wav --stems <stems dir> --bpm 123.04 --out <dir> [--plan plan.json]
"""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tvai
from tvai import SR, db


def af(x, chain):
    out = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[1]), "-i", "-",
                          "-af", chain, "-f", "f32le", "-"],
                         input=np.ascontiguousarray(x, np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, x.shape[1]).copy()


def bar_env(values, bar_len, n, ramp_bars=1.0):
    """Per-bar values -> per-sample envelope, smoothed over ~ramp_bars so changes are not abrupt."""
    env = np.repeat(np.asarray(values, np.float64), bar_len)[:n]
    env = np.pad(env, (0, n - len(env)), mode="edge")
    k = int(bar_len * ramp_bars)
    c = np.cumsum(np.concatenate([[0.0], np.pad(env, (k // 2, k - k // 2), mode="edge")]))
    return ((c[k:] - c[:-k]) / k)[:n]


def default_plan(x, bar_len, loud_db=2.0):
    """Global settings, with extra for bars that are loud compared with the song's median."""
    nb = len(x) // bar_len
    lv = np.array([db(np.sqrt((x[i * bar_len:(i + 1) * bar_len].astype(np.float64) ** 2).mean())) for i in range(nb)])
    loud = (lv > np.median(lv[lv > -60]) + loud_db).astype(float)
    return {"vocal_db": [-2.0 - 1.0 * w for w in loud], "treble_db": [-1.5 - 1.0 * w for w in loud],
            "bass_db": [2.0] * nb, "other_db": [1.5 * w for w in loud], "denoise_other": True, "note": "vocal and treble down, extra on loud bars; 70-300 Hz bass up"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("full"); ap.add_argument("--stems", required=True); ap.add_argument("--bpm", type=float, required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--plan"); ap.add_argument("--tag", default="remix")
    a = ap.parse_args()
    full = Path(a.full); stem = full.stem.removesuffix("_full")
    x = tvai.load(full); n = len(x); bar_len = int(round(4 * 60 / a.bpm * SR))
    ld = lambda k: tvai.load(Path(a.stems) / f"{stem}_{k}_full.wav")[:n]
    voc, bas = ld("vocals"), af(ld("bass"), "highpass=f=70,lowpass=f=300")
    oth = ld("other") if ("other_db" in (json.loads(Path(a.plan).read_text()) if a.plan else {}) or True) else None
    plan = json.loads(Path(a.plan).read_text()) if a.plan else default_plan(x, bar_len)
    out_dir = Path(a.out); out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{stem}_plan.json").write_text(json.dumps(plan, indent=1))
    g = lambda key: 10 ** (bar_env(plan[key], bar_len, n) / 20)[:, None]
    y = x + (g("vocal_db") - 1) * voc + (g("bass_db") - 1) * bas
    if "other_db" in plan:        # lead / trumpet: optional FFT denoise (delta only), plus a level lift per bar
        oth_dn = af(oth, "afftdn=nr=10:nf=-45") if plan.get("denoise_other") else oth
        if plan.get("denoise_other"):    # afftdn delays the signal (1200 samples measured): line it up again
            seg = slice(len(oth) // 2, len(oth) // 2 + 10 * SR)
            a_, b_ = oth[seg, 0].astype(np.float64), oth_dn[seg, 0].astype(np.float64)
            c = np.fft.irfft(np.fft.rfft(b_, 2 * len(a_)) * np.conj(np.fft.rfft(a_, 2 * len(a_))))
            lag = int(np.argmax(c[:20000]))
            oth_dn = np.concatenate([oth_dn[lag:], np.zeros((lag, oth_dn.shape[1]), np.float32)])
            print(f"denoise delay {lag} samples removed")
        y = y + (g("other_db") * oth_dn - oth)
    # treble: crossfade between the mix and a high-shelf-cut copy by the per-bar dB amount (cut at 5 kHz)
    cut = af(y, "highshelf=f=5000:g=-6")
    t = np.clip(bar_env(plan["treble_db"], bar_len, n) / -6.0, 0, 1.5)[:, None]
    y = y + t * (cut - y)
    y = tvai.limit(y * 10 ** (min(0.0, tvai.CEILING_DB - db(np.abs(y).max())) / 20), tvai.CEILING_DB) if np.abs(y).max() > 10 ** (tvai.CEILING_DB / 20) else y
    dst = out_dir / f"{stem}_{a.tag}_full.wav"
    tvai.save(dst, y); tvai.tag_wav(dst, a.bpm, "A minor", dst.stem)
    tvai.gates(dst.stem, y)
    print(dst)


if __name__ == "__main__":
    main()
