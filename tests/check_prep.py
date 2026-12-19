#!/usr/bin/env python3
"""Regression test for tvai's prep steps, on synthetic audio. No models needed.

    python3 tests/check_prep.py

Builds drum loops at 131, 126 (with 0.7 s of leading silence and 16th hats) and 138 BPM,
locks them to 133 or 126 BPM, and checks that every kick lands within 5 ms of the beat and
that each loop has the exact bar length. Also checks that a one-shot is trimmed and made mono.
"""
import subprocess, sys, tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tvai  # noqa: E402

SR_IN = 44100


def write(path, x):
    x = np.atleast_2d(x.T).T if x.ndim == 1 else x
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR_IN), "-ac", str(x.shape[1]),
                    "-i", "-", str(path)], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)


def drum_loop(bpm, offset, beats, sixteenths):
    beat = 60 / bpm
    x = np.zeros(int((offset + beat * beats + 1) * SR_IN))
    rng = np.random.default_rng(1)
    for k in range(beats + 1):
        s = offset + k * beat
        i, n = int(s * SR_IN), int(0.25 * SR_IN)
        t = np.arange(n) / SR_IN
        x[i:i + n] += np.sin(2 * np.pi * (50 + 120 * np.exp(-t * 30)) * t) * np.exp(-t * 12)
        for h in ((0.25, 0.5, 0.75) if sixteenths else (0.5,)):
            j, m = int((s + beat * h) * SR_IN), int(0.03 * SR_IN)
            x[j:j + m] += (0.5 if h == 0.5 else 0.2) * rng.standard_normal(m) * np.exp(-np.arange(m) / SR_IN * 90)
    return x * 0.4


def kick_times(path):
    x = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-af", "lowpass=150",
                        "-f", "f32le", "-"], capture_output=True, check=True).stdout
    env = np.abs(np.frombuffer(x, np.float32))
    thr, hits, i = env.max() * 0.3, [], 0
    while i < len(env):
        if env[i] > thr:
            hits.append(i)
            i += int(0.3 * tvai.SR)
        else:
            i += 1
    return np.array(hits) / tvai.SR


def main():
    ok = True
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for src_bpm, offset, sixteenths, target, bars in [(131, 0.3, False, 133, 2),
                                                          (126, 0.71, True, 126, 4),
                                                          (138, 0.05, True, 133, 4)]:
            src, dst = d / f"src{src_bpm}.wav", d / f"out{src_bpm}.wav"
            write(src, drum_loop(src_bpm, offset, bars * 4 + 4, sixteenths))
            info = tvai.prep_loop(src, dst, target, bars)
            n = round(bars * 4 * 60 / target * tvai.SR)
            hits = kick_times(dst)
            grid = np.arange(len(hits)) * 60 / target
            # the low-pass in kick_times adds about 2 ms, the 1 ms pre-roll another 1 ms
            err = np.abs(hits - grid - 0.003).max() * 1000
            good = info["samples"] == n and len(hits) == bars * 4 and err < 5
            ok &= good
            print(f"{'ok  ' if good else 'FAIL'} {src_bpm} -> {target} BPM, {bars} bars: measured "
                  f"{info['measured_bpm']}, {len(hits)} kicks, worst {err:.1f} ms off the grid")

        t = np.arange(int(0.6 * SR_IN)) / SR_IN
        y = np.concatenate([np.zeros(int(0.4 * SR_IN)), np.sin(2 * np.pi * 180 * t) * np.exp(-t * 8),
                            np.zeros(int(0.5 * SR_IN))]) * 0.2
        write(d / "shot.wav", np.stack([y, y], 1))
        info = tvai.prep_oneshot(d / "shot.wav", d / "shot_out.wav")
        good = info["channels"] == 1 and 0.3 < info["seconds"] < 0.6
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} one-shot: {info}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
