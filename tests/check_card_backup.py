#!/usr/bin/env python3
"""Regression test for tools/card_backup.py and `tvai backup --src`. No card: a fake User/Projects folder made of
two device-made project backups.

    python3 tests/check_card_backup.py

1. backup: `tvai backup --src <fake> --dest <new>` exits 0, prints "byte-checked", and the copy has every file.
2. order:  the project whose files are newest is listed first.
3. songs:  no project in the fake folder has song rows (every device save we hold has only the empty key), so
           none is flagged; a copy with one key added under /project/data/songs/ is flagged.
4. refuse: an existing destination is refused and left untouched.
5. corrupt: byte_check reports a copy whose file differs by one byte, and one with a file missing.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import needs

needs.paths(needs.VENV, "backups/card/User-Projects-20261102-1911")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import card_backup as cb  # noqa: E402

BK = ROOT / "backups/card/User-Projects-20261102-1911"
fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f": {detail}" if detail and not ok else ""))
    if not ok:
        fails.append(name)


def tvai(*args):
    return subprocess.run([sys.executable, str(ROOT / "tvai.py"), *args], capture_output=True, text=True, cwd=ROOT)


with tempfile.TemporaryDirectory(prefix="check_card_backup_") as tmp:
    tmp = Path(tmp)
    fake = tmp / "card/User/Projects"
    fake.mkdir(parents=True)
    for name in ("CHARGING GREATCOAT", "RESTORED MALNUTRITIOS"):
        shutil.copytree(BK / name, fake / name)
    now = time.time()
    for p in (fake / "RESTORED MALNUTRITIOS").rglob("*"):
        os.utime(p, (now, now))
    for p in (fake / "CHARGING GREATCOAT").rglob("*"):
        os.utime(p, (now - 3600, now - 3600))

    dest = tmp / "backups/User-Projects-test"
    r = tvai("backup", "--src", str(fake), "--dest", str(dest))
    files = sum(len(f) for _, _, f in os.walk(fake))
    copied = sum(len(f) for _, _, f in os.walk(dest)) if dest.exists() else 0
    check("1 backup", r.returncode == 0 and "byte-checked" in r.stdout and copied == files,
          f"exit {r.returncode}, {copied} of {files} files\n{r.stdout[-800:]}{r.stderr[-800:]}")
    listed = [ln.strip() for ln in r.stdout.splitlines() if ln.startswith("  20")]
    check("2 order", len(listed) == 2 and listed[0].endswith("RESTORED MALNUTRITIOS"), f"{listed}")
    check("3a songs none", "SONG ROWS" not in r.stdout and "songs not read" not in r.stdout, r.stdout[-400:])

    song = tmp / "song/User/Projects"
    song.mkdir(parents=True)
    shutil.copytree(BK / "RESTORED MALNUTRITIOS", song / "SONG TEST")
    add = (f"import sys; sys.path.insert(0, {str(ROOT / 'tools')!r}); from tvproj import Project\n"
           f"with Project({str(song / 'SONG TEST')!r}) as p: p.put(b'/project/data/songs/0000000000/tag', b'SongV1')\n")
    w = subprocess.run([str(cb.PROJ_PY), "-c", add], capture_output=True, text=True)
    r = tvai("backup", "--src", str(song), "--dest", str(tmp / "backups/song"))
    check("3b songs found", w.returncode == 0 and "SONG ROWS: 1 keys" in r.stdout, f"{w.stderr[-300:]}{r.stdout[-400:]}")

    stamp = (dest / "CHARGING GREATCOAT").stat().st_mtime
    r = tvai("backup", "--src", str(fake), "--dest", str(dest))
    check("4 refuse", r.returncode != 0 and "exists" in (r.stdout + r.stderr)
          and (dest / "CHARGING GREATCOAT").stat().st_mtime == stamp, f"exit {r.returncode}")

    victim = next(p for p in (dest / "CHARGING GREATCOAT").rglob("*") if p.is_file() and p.stat().st_size > 0)
    data = bytearray(victim.read_bytes())
    data[0] ^= 1
    victim.write_bytes(bytes(data))
    bad1, _, _ = cb.byte_check(fake, dest)
    other = next(p for p in (dest / "RESTORED MALNUTRITIOS").rglob("*") if p.is_file())
    other.unlink()
    bad2, _, _ = cb.byte_check(fake, dest)
    check("5 corrupt", any(b.startswith("differs:") for b in bad1) and len(bad1) == 1
          and any(b.startswith("missing in copy:") for b in bad2) and len(bad2) == 2, f"{bad1} {bad2}")

print("RESULT", "FAIL" if fails else "PASS", f"(failed: {', '.join(fails) if fails else 'none'})")
sys.exit(1 if fails else 0)
