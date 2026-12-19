"""Find and repair Subtracks tracks whose subtrack mutes the Tonverk ignores.

Usage (run with vendor/rocksdb/.venv/bin/python):
    tools/tvproj_fix_mutes.py check <project copy> [<project copy> ...]
    tools/tvproj_fix_mutes.py fix <project copy> <new folder>

The fault (decoded 2026-12-15, docs/tonverk-project-format.md, "Subtrack mutes flag"): every pattern track has a
flag `note_mutes_enabled`. In the factory project it is 1 on every Subtracks track. In the user's own projects it
is 1 only on T1 of a new project (the template's Subtracks track); a track turned into Subtracks later, or copied
in, often keeps 0. After a SAVE and a reload the device then ignores GLOBAL and PATTERN mutes of single subtracks
on that track (Elektronauts bug thread, 2026), while muting the whole track still works.

Where the flag is stored:
- OS 1.4.x (signal_flow_version 33 and 40): its own key `patterns/<p>/data/tracks/<t>/data/note_mutes_enabled`, u8.
- OS 1.5.0 (59): the pattern track is one packed value (66 bytes in every save so far); it ends
  `<flag> 01 00 78 <varint>`. The varint is pattern x 16 + track - 1 in device-made patterns (USABLE ADDITION A04
  ends 0x30 to 0x33), probably the sequence id; patterns built by `arrange-pattern` keep A01's value.

`check` reads a scratch copy, so a backup stays byte for byte as it was.
`fix` copies the project to a NEW folder (never in place, never on the card) and sets the flag to 1 on every
pattern track whose kit runs the Subtracks machine. Nothing else changes.
"""
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tvproj  # noqa: E402
from tvproj_pattern import open_copy  # noqa: E402

LEGACY = re.compile(rb"/project/data/patterns/(\d+)/data/tracks/(\d+)/data/note_mutes_enabled$")
PACKED = re.compile(rb"/project/data/patterns/(\d+)/data/tracks/(\d+)$")


def packed_flag_index(v):
    """Index of the flag in a packed pattern-track value, or None if the shape is unknown."""
    if not v or v[-1] & 0x80:
        return None
    end = len(v) - 1
    while end > 0 and v[end - 1] & 0x80:  # the varint's earlier bytes
        end -= 1
    i = end - 4
    if i > 0 and v[i + 1:end] == b"\x01\x00\x78" and v[i] in (0, 1):
        return i
    return None


def scan(p):
    """[(pattern, track 1-16, key, flag, is_subtracks)] of every pattern track; flag None if unreadable."""
    out = []
    for k in p.keys(b"/project/data/patterns/"):
        m = (PACKED if p.packed else LEGACY).match(k)
        if not m:
            continue
        pat, t = int(m[1]), int(m[2])
        v = p.db[k]
        if p.packed:
            i = packed_flag_index(v)
            flag = None if i is None else v[i]
        else:
            flag = v[0] if len(v) == 1 else None
        sub = p.node_params(pat, (t + 1) * 100 + 4).get(0) == tvproj.SUBTRACKS
        out.append((pat, t + 1, k, flag, sub))
    return out


def label(pat):
    return "%s%02d" % ("ABCDEFGH"[pat // 16], pat % 16 + 1)


def global_note_mutes(p):
    """{track 1-16: [MIDI notes]} of the project's GLOBAL subtrack mutes."""
    out = {}
    for k in p.keys(b"/project/data/tracks/"):
        m = re.match(rb"/project/data/tracks/(\d+)/data/muted(_notes|/data/notes)$", k)
        if m and any(p.db[k]):
            v = p.db[k]
            out[int(m[1]) + 1] = [n for n in range(len(v) * 8) if v[n // 8] >> (n % 8) & 1]
    return out


def check(path):
    p, tmp = open_copy(path)  # opening a project rewrites its database files, so never open the original
    try:
        rows = scan(p)
        gm = global_note_mutes(p)
    finally:
        p.close()
        shutil.rmtree(tmp)
    bad = [r for r in rows if r[4] and r[3] == 0]
    odd = [r for r in rows if r[4] and r[3] is None]
    name = Path(path).name
    if not bad and not odd:
        print(f"{name}: OK ({sum(r[4] for r in rows)} Subtracks pattern tracks, all with subtrack mutes enabled)")
    for pat, t, _, _, _ in bad:
        note = ""
        if t in gm:
            subs = [tvproj.SUBTRACK_NOTES.index(n) + 1 for n in gm[t] if n in tvproj.SUBTRACK_NOTES]
            note = f"; global mutes on subtracks {subs} are ignored"
        print(f"{name}: {label(pat)} T{t} Subtracks with subtrack mutes OFF{note}")
    for pat, t, _, _, _ in odd:
        print(f"{name}: {label(pat)} T{t} pattern track of unknown shape; not checked")
    return len(bad)


def fix(src, dst):
    dst = tvproj.clone_project(src, dst)
    p = tvproj.Project(dst)
    n = 0
    try:
        for pat, t, k, flag, sub in scan(p):
            if not sub or flag != 0:
                continue
            v = bytearray(p.db[k])
            v[packed_flag_index(v) if p.packed else 0] = 1
            p.put(k, bytes(v))
            n += 1
            print(f"{label(pat)} T{t}: subtrack mutes enabled")
    finally:
        p.close()
    print(f"{n} pattern tracks fixed in {dst}")
    return n


def main(argv):
    if len(argv) >= 2 and argv[0] == "check":
        sys.exit(1 if sum(check(a) for a in argv[1:]) else 0)
    if len(argv) == 3 and argv[0] == "fix":
        if str(Path(argv[1]).resolve()).startswith("/run/media") or str(Path(argv[2]).resolve()).startswith("/run/media"):
            raise SystemExit("tvproj_fix_mutes: work on local copies only; copy the result to the card as a new folder")
        fix(argv[1], argv[2])
        return
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
