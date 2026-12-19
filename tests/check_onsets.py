#!/usr/bin/env python3
"""Regression test for tvai.onsets() on very short one-shots. No models needed.

    python3 tests/check_onsets.py

When the spectral flux of a short clip peaks on its last frame, there is no interior peak and
onsets() raised "min() iterable argument is empty" (found 2026-11-05 on 75 ms Stable Audio
darbuka ka hits, flux [0, 0, 1]). It must return one onset instead. A 75 ms clip with a hit
at 60 ms reproduces that flux; hits at 0 and 20 ms are the ordinary case.
"""
import sys, tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tvai  # noqa: E402

SR = tvai.SR
OK = True


def check(ok, text):
    global OK
    OK &= bool(ok)
    print(("PASS " if ok else "FAIL ") + text)


def clip(at_ms, n_ms=75):
    x = np.zeros(int(n_ms / 1000 * SR))
    i = int(at_ms / 1000 * SR)
    t = np.arange(len(x) - i) / SR
    x[i:] = np.random.default_rng(1).standard_normal(len(t)) * np.exp(-t / 0.02) * 0.25
    return x


with tempfile.TemporaryDirectory() as d:
    for at in (0, 20, 60):
        p = Path(d) / f"hit_at_{at}.wav"
        tvai.save(p, clip(at)[:, None])
        o, _, _ = tvai.onset_env(p)
        try:
            on = tvai.onsets(p)
            check(len(on) == 1, f"75 ms clip, hit at {at} ms (flux {np.round(o / max(o.max(), 1e-12), 2).tolist()}): {len(on)} onset")
        except Exception as e:  # noqa: BLE001
            check(False, f"75 ms clip, hit at {at} ms: raised {type(e).__name__}: {e}")
sys.exit(0 if OK else 1)
