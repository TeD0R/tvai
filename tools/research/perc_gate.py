"""Gate table for ARABIAN DREAMS hand-percussion candidates (wave 2). Written 2026-11-05.

Measures each prepped one-shot with tools/research/agent_V_calibrate.py measure() and applies the gates of
docs/data/agent-V-arabic-instruments.md (most numbers there are inference; calibrated on the factory conga and
tambourine). Frame drum: also the low-body share (60-200 Hz in the first 100 ms) and the buzz (1-4 kHz energy
20-200 ms after the attack). Candidates were cut by prep_oneshot at their tail level, so t30 is close to the
file length.

Usage: python3 tools/research/perc_gate.py <sound> <wav> [<wav> ...]
       sound: doum tek ka frame riq zills
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from agent_V_calibrate import measure  # noqa: E402
import tvai  # noqa: E402

SR = 48000
# sound: (centroid range Hz, t30 range ms); lead under 5 ms and exactly one onset for all
GATES = {"doum": ((150, 900), (150, 400)), "tek": ((2000, 5000), (0, 150)), "ka": ((2000, 5000), (0, 150)),
         "frame": ((200, 1200), (300, 900)), "riq": ((5000, 10000), (300, 800)),
         "zills": ((3000, 8000), (1000, 2500))}


def frame_extra(path):
    x = tvai.load(path, mono=True)[:, 0].astype(np.float64)
    a0 = int(np.argmax(np.abs(x) >= np.abs(x).max() * 10 ** (-50 / 20)))

    def band(seg, lo, hi):
        S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 16)) ** 2
        f = np.fft.rfftfreq(1 << 16, 1 / SR)
        return S[(f >= lo) & (f < hi)].sum() / S.sum()
    low = band(x[a0:a0 + int(0.1 * SR)], 60, 200)
    buzz = band(x[a0 + int(0.02 * SR):a0 + int(0.2 * SR)], 1000, 4000)
    return low, buzz


def main():
    sound, files = sys.argv[1], sys.argv[2:]
    (c_lo, c_hi), (t_lo, t_hi) = GATES[sound]
    print(f"{'file':44s} on  lead  centroid   t30   extra             verdict")
    npass = 0
    for p in files:
        m = measure(p)
        fails = []
        if m["onsets"] != 1:
            fails.append("onsets")
        if m["lead_ms"] >= 5:
            fails.append("lead")
        if not c_lo <= m["centroid_hz"] <= c_hi:
            fails.append("centroid")
        if not t_lo <= m["t30_ms"] <= t_hi:
            fails.append("t30")
        extra = ""
        if sound == "frame":
            low, buzz = frame_extra(p)
            extra = f"low {100 * low:.0f}% buzz {100 * buzz:.1f}%"
            if low < 0.40:
                fails.append("low")
            if buzz <= 0.001:
                fails.append("buzz")
        npass += not fails
        print(f"{Path(p).name[:44]:44s} {m['onsets']:2d} {m['lead_ms']:5.1f} {m['centroid_hz']:8.0f} {m['t30_ms']:6.0f}   "
              f"{extra:17s} {'PASS' if not fails else 'FAIL ' + ','.join(fails)}")
    print(f"{sound}: {npass} of {len(files)} pass")


if __name__ == "__main__":
    main()
