#!/usr/bin/env python3
"""TVAI_OUT given as a relative path must work like an absolute one. No models, no card.

    python3 tests/check_tvai_out.py

On 2026-12-11 `TVAI_OUT=out/raw/sufi-mawal tvai stems ...` wrote every stem and its log row, then crashed in its last
print: the stems folder is absolute (from the resolved song path) and `folder.relative_to(OUT)` failed against the
relative OUT. Checks: 1. OUT is absolute when TVAI_OUT is relative; 2. a folder under it prints relative to it.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
code = ("import sys; sys.path.insert(0, '.'); import tvai; from pathlib import Path; "
        "f = (Path('out/raw/x/songs/s/stems')).resolve(); "
        "print(tvai.OUT.is_absolute(), f.relative_to(tvai.OUT))")
r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True,
                   env={**os.environ, "TVAI_OUT": "out/raw/x"})
ok = r.returncode == 0 and r.stdout.split() == ["True", "songs/s/stems"]
print(f"{'PASS' if ok else 'FAIL'} relative TVAI_OUT: {r.stdout.strip() or r.stderr.strip()[-200:]}")
print("RESULT", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
