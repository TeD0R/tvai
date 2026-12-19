#!/usr/bin/env python3
"""tools/research/pair_compare.py on synthetic audio: a copy, a quieter copy with a bass boost, another song.

    python3 tests/check_pair_compare.py
"""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "research"))
import pair_compare as pc  # noqa: E402

SR = 48000
rng = np.random.default_rng(3)
t = np.arange(40 * SR) / SR
env = 0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * t) ** 2
a = (env * (0.3 * np.sin(2 * np.pi * 100 * t) + 0.1 * rng.standard_normal(len(t))))[:, None].repeat(2, 1)
res = []
def check(name, ok, d=""):
    res.append(ok); print(("PASS " if ok else "FAIL ") + name + (f": {d}" if d else ""))
r = pc.compare(a, a.copy())
check("copy: env corr 1, residual far under", r["env_corr"] > 0.999 and r["residual_db"] < -60, str(r))
b = 0.5 * a + 0.5 * 0.3 * env[:, None] * np.sin(2 * np.pi * 100 * t)[:, None]
r = pc.compare(a, b)
check("bass boost: same song, bass band up", r["env_corr"] > 0.99 and r["bands_b_minus_a"]["bass"] > 0.1, str(r))
c = (0.2 * rng.standard_normal(len(t)) * (0.5 + 0.5 * np.cos(2 * np.pi * 0.17 * t)))[:, None].repeat(2, 1)
r = pc.compare(a, c)
check("other song: env corr low", r["env_corr"] < 0.5, str(r))
print(f"{sum(res)} of {len(res)} PASS"); sys.exit(0 if all(res) else 1)
