"""One-off migration of out/ into the library layout (docs/library-system.md section 7), 2026-11-01.
Moves only (os.rename on the same disk); deletes nothing. Writes out/moves.csv (old,new) and
updates the file and raw columns of out/library.csv. Run with --go to move; default is a dry run."""
import csv, os, re, sys
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "out"
lib = {r["file"]: r for r in csv.DictReader(open(OUT / "library.csv"))}
moves = []

def song_of(name):
    m = re.match(r"(\d+_[A-G][#b]?m?_[^_]+(?:-[^_]+)*_\d\d)", name)
    return m.group(1) if m else "misc"

for f in sorted(p for p in OUT.rglob("*") if p.is_file()):
    rel = f.relative_to(OUT).as_posix()
    parts = rel.split("/")
    top = parts[0]
    new = None
    if rel in ("log.jsonl", "library.csv", "moves.csv") or top in ("songs", "kit", "loops", "textures", "raw", "archive"):
        continue
    if top == "2026-11-01":
        if parts[1] == "raw":
            new = "raw/2026-11-01/" + "/".join(parts[2:])
        elif parts[1] == "stems" and parts[2] == "work":
            new = "raw/2026-11-01/stems-work/" + "/".join(parts[3:])
        else:
            new = "archive/2026-11-01/" + "/".join(parts[1:])
    elif top == "2026-11-01-v2":
        if parts[1] == "oneshots":
            new = f"kit/oneshots/{lib.get(rel, {}).get('role') or 'misc'}/{parts[2]}"
        elif parts[1] == "loops":
            new = f"loops/{lib.get(rel, {}).get('role') or 'misc'}/{parts[2]}"
        elif parts[1] == "kits":
            new = "kit/drumsets/" + "/".join(parts[2:])
    elif top == "2026-11-01-v3":
        if parts[1] == "songs":
            new = f"songs/{song_of(parts[2])}/{parts[2]}"
        elif parts[1] == "stems":
            new = f"songs/{song_of(parts[2])}/stems/{parts[2]}"
        else:
            new = "songs/" + parts[1].replace("log-scratch", "log-v3-scratch")
    elif top == "2026-11-01-v4-remix":
        new = "archive/2026-11-01-v4-remix/" + "/".join(parts[1:])
    elif top == "sft-test":
        if len(parts) > 2 and parts[2] == "raw":
            new = "raw/sft-test/" + "/".join(parts[3:])
        elif len(parts) > 2 and parts[2] == "songs":
            new = "archive/sft-test/songs/" + "/".join(parts[3:])
        else:
            new = "raw/sft-test/" + "/".join(parts[1:])
    if new is None:
        raise SystemExit(f"no rule for {rel}")
    moves.append((rel, new))

news = [n for _, n in moves]
assert len(set(news)) == len(news), "two files map to one path"
clash = [n for n in news if (OUT / n).exists()]
assert not clash, clash[:5]
c = Counter()
for o, n in moves:
    c[n.split("/")[0] + "/" + n.split("/")[1]] += 1
for k, v in sorted(c.items()):
    print(f"{v:5d}  {k}")
print(f"{len(moves)} files to move")
if "--go" in sys.argv:
    with open(OUT / "moves.csv", "a", newline="") as fh:
        w = csv.writer(fh)
        if fh.tell() == 0:
            w.writerow(["old", "new"])
        for o, n in moves:
            (OUT / n).parent.mkdir(parents=True, exist_ok=True)
            os.rename(OUT / o, OUT / n)
            w.writerow([o, n])
    m = dict(moves)
    absm = {str(OUT / o): str(OUT / n) for o, n in moves}
    rows = list(csv.DictReader(open(OUT / "library.csv")))
    for r in rows:
        r["file"] = m.get(r["file"], r["file"])
        r["raw"] = absm.get(r["raw"], r["raw"])
    with open(OUT / "library.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, rows[0].keys()); w.writeheader(); w.writerows(rows)
    for d in sorted((p for p in OUT.rglob("*") if p.is_dir()), key=lambda p: -len(p.parts)):
        if not any(d.iterdir()):
            d.rmdir()
    print("moved")
