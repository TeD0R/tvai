"""Bass-stem level and distortion signs, one row per song. Written 2026-11-05 (docs/ai-sound-and-mix-research.md).

The user heard echo-b-sft_01 and adlove-b-turbo_01 (2026-11-05): "bassline is around 2-3 dB louder than necessary and
sounds like it is clipping". No sample in either file reaches full scale, so this looks for distortion inside the
bass itself.

Inputs: the mix and the htdemucs_ft bass and drums stems (audio-separator output). Stems are refitted to the mix by
least squares first (the separator may normalise them).
- bass-rest: bass stem minus everything else (mix - bass), median short-term loudness per 8-bar block where the
  bass plays, dB.
- bass-drums: the same against the drum stem (how the bass sits against the kick and hats).
- crest: peak over RMS of the bass stem per 8-bar block, median, dB (a sine is 3.0 dB; hard clipping pulls a bass
  towards 0 to 2 dB).
- fizz: bass-stem power above 1 kHz over power below 250 Hz, dB (clipping and saturation products spread upwards;
  a clean sub or a filtered synth bass is far under -30 dB).
- odd: 3rd-harmonic over fundamental for steady notes (40-110 Hz f0, 0.25 s frames), median dB. Symmetric clipping
  adds odd harmonics. A sawtooth bass is about -9.5 dB and a square about -9.5 dB too, a sine -inf; read it against
  the references.

Gate (2026-11-05, from the user's ear and the references, research doc section 8): bass-rest at or below -9 dB and
odd3 at or below -20 dB; the last column prints PASS or what failed. Report it in every eval table.

Usage: python3 tools/research/bass_tells.py <mix> <bass stem> <drums stem> --bpm 122
"""
import argparse, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tvai  # noqa: E402
from ai_tells import block_median, short_term_arr, db  # noqa: E402

SR = tvai.SR


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mix")
    ap.add_argument("bass")
    ap.add_argument("drums")
    ap.add_argument("--bpm", type=float, required=True)
    a = ap.parse_args()
    block_s = 8 * 4 * 60 / a.bpm
    mix, b, d = tvai.load(a.mix), tvai.load(a.bass), tvai.load(a.drums)
    n = min(len(mix), len(b), len(d))
    mix, b, d = mix[:n], b[:n], d[:n]
    g, *_ = np.linalg.lstsq(np.stack([b.ravel(), d.ravel(), (mix - b - d).ravel()], 1), mix.ravel(), rcond=None)
    b, d = b * g[0], d * g[1]
    rest = mix - b
    tb, sb = short_term_arr(b)
    tr, sr_ = short_term_arr(rest)
    td, sd = short_term_arr(d)
    bb, br, bd = block_median(tb, sb, block_s), block_median(tr, sr_, block_s), block_median(td, sd, block_s)
    k = min(len(bb), len(br), len(bd))
    bb, br, bd = bb[:k], br[:k], bd[:k]
    on = bb > np.nanmax(bb) - 12
    m = b.mean(1)
    L = int(block_s * SR)
    crests = []
    for i in range(0, len(m) - L, L):
        seg = m[i:i + L]
        r = np.sqrt(np.mean(seg ** 2))
        if r > 10 ** ((db(np.mean(m ** 2)) / 2 - 12) / 20):
            crests.append(20 * np.log10(np.abs(seg).max() / r))
    N = 1 << 14
    w = np.hanning(N)
    F = np.fft.rfftfreq(N, 1 / SR)
    hi = lo = 0.0
    odd = []
    for i in range(0, len(m) - N, N // 2):
        X = np.abs(np.fft.rfft(m[i:i + N] * w)) ** 2
        hi += X[F >= 1000].sum()
        lo += X[F < 250].sum()
        band = (F >= 40) & (F <= 110)
        j = np.flatnonzero(band)[np.argmax(X[band])]
        f0 = F[j]
        if X[j] < X[F < 250].sum() * 0.2:
            continue                                   # no clear steady note in this frame
        j3 = int(round(3 * f0 / (F[1] - F[0])))
        p3 = X[j3 - 2:j3 + 3].sum()
        p1 = X[j - 2:j + 3].sum()
        odd.append(10 * np.log10(p3 / p1 + 1e-20))
    name = Path(a.mix).stem[:34]
    br_med, o3 = float(np.median(bb[on] - br[on])), float(np.median(odd)) if odd else float("nan")
    fails = [w for w, bad in (("bass hot", br_med > -9.0), ("bass saturated", o3 > -20.0)) if bad]
    print(f"{name:34s} bass-rest {np.median(bb[on] - br[on]):5.1f} dB  bass-drums {np.median(bb[on] - bd[on]):5.1f} dB  "
          f"crest {np.median(crests):4.1f} dB  fizz {10 * np.log10(hi / lo):6.1f} dB  "
          f"odd3 {o3:6.1f} dB ({len(odd)} frames)  gains {g[0]:.2f} {g[1]:.2f}  gate {', '.join(fails) or 'PASS'}")


if __name__ == "__main__":
    main()
