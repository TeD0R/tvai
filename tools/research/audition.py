"""Audition file for ARABIAN DREAMS candidates (plan section 11, wave 2). Written 2026-11-05.

Joins WAV files into one mono 48 kHz 24-bit file with 1 s of silence between them, in the order given, and
writes a cue sheet next to it (<out>.txt: start time, length and source of each part). Files are summed to
mono (the kits are mono) and keep their level relative to each other; if the sum peaks above -1 dBFS the
whole file is lowered by one gain, noted in the cue sheet.
Arguments of the form "#label" add a heading line to the cue sheet and no audio.

Usage: python3 tools/research/audition.py <out.wav> [#label] <wav> [<wav> ...]
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import tvai  # noqa: E402

GAP = 1.0


def main():
    out, items = Path(sys.argv[1]), sys.argv[2:]
    parts, lines, t = [], [f"audition {out.name}: parts in order, {GAP:g} s of silence between them"], 0.0
    gap = np.zeros(int(GAP * tvai.SR))
    for it in items:
        if it.startswith("#"):
            lines.append(it[1:].strip())
            continue
        x = tvai.load(it, mono=True)[:, 0].astype(np.float64)
        if parts:
            parts.append(gap)
            t += GAP
        lines.append(f"  {t:7.2f} s  {len(x) / tvai.SR:6.2f} s  {it}")
        parts.append(x)
        t += len(x) / tvai.SR
    if not parts:
        raise SystemExit("no audio given")
    y = np.concatenate(parts)
    # the mono sum and the resampler can overshoot full scale: lower the whole file (never one part) to -1 dBFS
    peak = np.abs(y).max()
    if peak > 10 ** (-1 / 20):
        g = 10 ** (-1 / 20) / peak
        y = y * g
        lines.insert(1, f"whole file lowered by {-20 * np.log10(g):.2f} dB to keep the peak at -1 dBFS")
    out.parent.mkdir(parents=True, exist_ok=True)
    tvai.save(out, y[:, None])
    out.with_suffix(".txt").write_text("\n".join(lines) + "\n")
    print(f"{out}: {len(y) / tvai.SR:.1f} s, peak {20 * np.log10(np.abs(y).max() + 1e-12):.1f} dBFS")


if __name__ == "__main__":
    main()
