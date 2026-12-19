#!/usr/bin/env python3
"""Back up the card's User/Projects into backups/card/ and byte-check the copy. Reads the card, never writes it.

    python3 tvai.py backup                   # finds the card (disk mode or card reader), as `push` does
    python3 tools/card_backup.py <User/Projects folder> [--dest backups/card/User-Projects-<stamp>]

What it does, in order:
1. copies every project folder to a NEW folder backups/card/User-Projects-<YYYYMMDD-HHMM> (host clock; the
   device clock on card files runs about 38 minutes ahead, docs/findings.md 2026-11-02) and refuses an existing
   destination;
2. byte-checks the copy: same file list, same size and same SHA-256 for every file, else exit 1;
3. lists the projects, last saved first (newest file inside each folder), so the one just SAVEd is on top;
4. reports which projects hold song rows (keys under /project/data/songs beyond the empty one every project
   has), read with tools/tvproj_dump.py from a scratch copy, never from the card or the backup;
5. prints the next commands of the round (docs/device-tests.md, HANDOVER item 49).

The card stays mounted: the user ejects it (CLAUDE.md, `push` never unmounts).
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ_PY = ROOT / "vendor/rocksdb/.venv/bin/python"


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def tree(root):
    """{relative path: (size, sha256)} of every file under root."""
    out = {}
    for d, _, files in os.walk(root):
        for name in files:
            p = Path(d) / name
            out[str(p.relative_to(root))] = (p.stat().st_size, digest(p))
    return out


def byte_check(src, dest):
    """Problems between src and its copy dest, as text lines (empty when they match)."""
    a, b = tree(src), tree(dest)
    bad = [f"missing in copy: {k}" for k in sorted(set(a) - set(b))]
    bad += [f"extra in copy: {k}" for k in sorted(set(b) - set(a))]
    bad += [f"differs: {k}" for k in sorted(set(a) & set(b)) if a[k] != b[k]]
    return bad, len(a), sum(s for s, _ in a.values())


def last_saved(project):
    times = [p.stat().st_mtime for p in Path(project).rglob("*") if p.is_file()]
    return max(times) if times else 0.0


def song_keys(project):
    """Number of keys under /project/data/songs/ (an empty songs key alone gives 0), read from a scratch copy.
    None when the reader is missing or fails."""
    if not PROJ_PY.exists():
        return None
    with tempfile.TemporaryDirectory(prefix="card_backup_") as tmp:
        copy = Path(tmp) / "p"
        shutil.copytree(project, copy)
        r = subprocess.run([str(PROJ_PY), str(ROOT / "tools/tvproj_dump.py"), str(copy), "/project/data/songs/"],
                           capture_output=True, text=True)
        if r.returncode:
            return None
        return sum(1 for line in r.stdout.splitlines() if line.strip())


def backup(src, dest):
    src, dest = Path(src), Path(dest)
    if not src.is_dir():
        raise SystemExit(f"{src} is not a folder")
    if dest.exists():
        raise SystemExit(f"{dest} exists; a backup always goes to a new folder")
    projects = sorted(p for p in src.iterdir() if p.is_dir())
    if not projects:
        raise SystemExit(f"{src} holds no project folders")
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Copy to "<name>.partial" and rename only after the byte check, so a backup that stopped half way is never
    # taken for a real one.
    part = dest.with_name(dest.name + ".partial")
    if part.exists():
        raise SystemExit(f"{part} is left over from a backup that did not finish; remove it or give a new --dest")
    shutil.copytree(src, part)
    bad, files, size = byte_check(src, part)
    if bad:
        return {"dest": str(part), "files": files, "bytes": size, "problems": bad, "projects": []}
    part.rename(dest)
    report = {"dest": str(dest), "files": files, "bytes": size, "problems": bad, "projects": []}
    for p in sorted(projects, key=last_saved, reverse=True):
        report["projects"].append({"name": p.name, "saved": last_saved(p), "song_keys": song_keys(dest / p.name)})
    return report


def print_report(r):
    if r["problems"]:
        print(f"BYTE CHECK FAILED for {r['dest']}:")
        for line in r["problems"][:20]:
            print("  " + line)
        return
    print(f"Backup {r['dest']}: {r['files']} files, {r['bytes'] / 1e6:.1f} MB, byte-checked (size and SHA-256).")
    print("\nProjects, last saved first (card clock):")
    for p in r["projects"]:
        songs = {None: "songs not read", 0: ""}.get(p["song_keys"], f"  SONG ROWS: {p['song_keys']} keys")
        print(f"  {time.strftime('%Y-%m-%d %H:%M', time.localtime(p['saved']))}  {p['name']}{songs}")
    top = r["projects"][0]["name"]
    print("\nNext (HANDOVER item 49):")
    print(f'  python3 tvai.py review "{r["dest"]}/{top}"')
    print(f'  python3 tvai.py ui "{r["dest"]}/{top}"')
    with_songs = [p["name"] for p in r["projects"] if p["song_keys"]]
    if with_songs:
        print(f'  vendor/rocksdb/.venv/bin/python tools/tvproj_dump.py <scratch copy of "{with_songs[0]}"> /project/data/songs/')
    print("The card stays mounted; eject it yourself when done.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="the card's User/Projects folder")
    ap.add_argument("--dest", help="new backup folder (default backups/card/User-Projects-<YYYYMMDD-HHMM>)")
    a = ap.parse_args()
    dest = Path(a.dest) if a.dest else ROOT / "backups/card" / time.strftime("User-Projects-%Y%m%d-%H%M")
    r = backup(a.src, dest)
    print_report(r)
    sys.exit(1 if r["problems"] else 0)


if __name__ == "__main__":
    main()
