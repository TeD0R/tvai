"""One row per song: loudness, peaks, clipping, band balance and kick-to-bass. Written 2026-11-05.

Uses tvai_ref.py (the reference-profile functions: band edges 0/60/250/2000/6000 Hz, balance in dB relative to the
mid signal's total power, kick-to-bass = HPSS percussive 30-150 Hz over harmonic 30-250 Hz), so the numbers compare
directly with references/profiles/*.json and docs/club-mono-mix.md section 9.
Clipping: samples at or above 0.999 of full scale in the decoded file, and runs of 3 or more of them (flat tops).
The user's vocal rule (memory, 2026-11-05) asks for no clipping, distortion or extra loudness, so both are printed.

Usage: python3 tools/research/song_balance.py <wav> [<wav> ...]   (prints the reference rows first)
"""
import json, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import tvai  # noqa: E402
import tvai_ref  # noqa: E402

HEAD = f"{'file':40s} {'LUFS':>6s} {'TP':>5s} {'crest':>5s} {'clip':>5s} {'flat':>4s} | {'sub':>6s} {'bass':>6s} {'lowmid':>6s} {'mid':>6s} {'high':>6s} | {'k/b':>6s}"


def row(name, lufs, tp, crest, clip, flat, bal, kb):
    b = [bal[k] for k in tvai_ref.BAND_NAMES]
    c = f"{clip:5d}" if clip is not None else "    -"
    f = f"{flat:4d}" if flat is not None else "   -"
    return (f"{name[:40]:40s} {lufs:6.1f} {tp:5.1f} {crest:5.1f} {c} {f} | " + " ".join(f"{v:6.1f}" for v in b)
            + f" | {kb:6.2f}")


def main():
    print(HEAD)
    for p in sorted((ROOT / "references" / "profiles").glob("*.json")):
        d = json.loads(p.read_text())
        L = d["loudness"]
        print(row("ref: " + p.stem, L["integrated_lufs"], L["true_peak_dbtp"], L["crest_db"], None, None,
                  d["bands"]["balance_db_rel_total"], d["kick_to_bass"]["ratio_db"]))
    for a in sys.argv[1:]:
        p = Path(a)
        x = tvai.load(p)
        lufs, tp, _ = tvai_ref.loudness(p)
        _, _, crest = tvai_ref.level_and_crest(x)
        hot = np.abs(x) >= 0.999
        clip = int(hot.sum())
        flat = 0
        for ch in range(x.shape[1]):
            h = np.concatenate([[0], hot[:, ch].astype(np.int8), [0]])
            starts, ends = np.flatnonzero(np.diff(h) == 1), np.flatnonzero(np.diff(h) == -1)
            flat += int(((ends - starts) >= 3).sum())
        bal, _, _ = tvai_ref.band_stats(x)
        print(row(p.name, lufs, tp, crest, clip, flat, bal, tvai_ref.kick_to_bass(x)))


if __name__ == "__main__":
    main()
