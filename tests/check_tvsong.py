#!/usr/bin/env python3
"""Regression test for tools/tvsong.py. No card, no models.

    vendor/rocksdb/.venv/bin/python tests/check_tvsong.py

Needs the local device backup (git-ignored) backups/card/User-Projects-20261212-1305/CONFIDENT TRANSITION ARR,
which holds the user's own two-row song.
"""
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

import needs

needs.paths("backups/card/User-Projects-20261212-1305/CONFIDENT TRANSITION ARR")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from tvproj_check import load  # noqa: E402
from tvsong import song_keys  # noqa: E402

SRC = ROOT / "backups/card/User-Projects-20261212-1305/CONFIDENT TRANSITION ARR"
PLAN = ROOT / "specs/arrange/confident-transition-song.toml"
SONGS = b"/project/data/songs/"
results = []


def ok(name, cond):
    results.append(cond)
    print(("PASS " if cond else "FAIL ") + name)


device = load(str(SRC))
row = dict(pattern=0, bpm=30240, muted=set(), notes={})
two = [dict(row, label=None, repeat=0, length=360), dict(row, label="INTRO", repeat=1, length=1920)]
ok("the writer reproduces the device's two-row song byte for byte",
   song_keys(two) == {k: v for k, v in device.items() if k.startswith(SONGS)})

tmp = Path(tempfile.mkdtemp())
try:
    dest = tmp / "SONG"
    r = subprocess.run([sys.executable, str(ROOT / "tools/tvsong.py"), str(SRC), str(PLAN), str(dest)],
                       capture_output=True, text=True)
    ok("build exits 0 without a mute warning", r.returncode == 0 and "WARNING" not in r.stdout)
    built = load(str(dest))
    other = lambda kv: {k: v for k, v in kv.items() if not k.startswith(SONGS) and b"/song_slot/" not in k}
    ok("everything but the song is unchanged", other(built) == other(device))
    pre = SONGS + b"00000/data/rows/"
    n = len(tomllib.loads(PLAN.read_text())["sections"])
    ok("one row per section", sum(k.startswith(pre) and k.endswith(b"/tag") and k.count(b"/") == 8
                                  for k in built) == n)
    f = lambda r_, k: built[pre + b"%05d/data/" % r_ + k]
    ok("row 1: 16 plays, T4 only, clap and open hat muted",
       f(0, b"repeat_count") == b"\x0f\x00" and f(0, b"mute/00003/data/direct") == b"\x00"
       and f(0, b"mute/00000/data/direct") == b"\x01"
       and int.from_bytes(f(0, b"mute/00003/data/notes"), "little") == (1 << 65) | (1 << 71))
    src = load(str(SRC))
    bad = tmp / "bad.toml"
    bad.write_text(PLAN.read_text().replace('label = "INTRO"', 'label = "INTRO"\npattern = "A02"'))
    r = subprocess.run([sys.executable, str(ROOT / "tools/tvsong.py"), str(SRC), str(bad), str(tmp / "NO")],
                       capture_output=True, text=True)
    ok("a `pattern` key is refused and no folder is left", r.returncode != 0 and not (tmp / "NO").exists())
    ok("the source backup is unchanged", src == device)
finally:
    shutil.rmtree(tmp)
print(f"{sum(results)} of {len(results)} passed")
sys.exit(0 if all(results) else 1)
