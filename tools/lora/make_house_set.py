"""Training clips for the House LoRA (B9 in docs/song-generation-reference.md; user, 2026-11-06: "start with house").

Reads /mnt/Storage/Music/Music/House (read only) and writes, under <out> (default out/lora/house/audio):
- one 48 kHz stereo 24-bit WAV per track, a 240 s window (Side-Step truncates at --max-duration, default 240 s, so
  without this every clip would be the DJ intro). The window starts at 20 % of the track and is moved back so it ends
  inside the track; tracks under 240 s are taken whole;
- metadata.csv (`file,bpm`), which ACE-Step's dataset builder reads (acestep/training/dataset_builder_modules/
  csv_metadata.py) so the LM keeps our BPM and only guesses the key. BPM is dee-jay's grid fit
  (~/Music/dee-jay/data/grid/results.csv, fit_bpm_4dp, read only), blank where dee-jay has none;
- manifest.csv: clip name, source path, window start and length, BPM source, and every excluded track with why.

Excluded on purpose (working decisions, 2026-11-06):
- a second copy of a track in a worse format (the mp3 when a flac of the same title exists);
- a title with a banned lyric phrase (memory lyrics-banned-phrases: "habibi" and the like), because a LoRA would learn
  to sing it.

Usage: python3 tools/lora/make_house_set.py [--src DIR] [--out DIR] [--dry-run]
"""
import argparse, csv, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import tvai  # noqa: E402

SRC = Path("/mnt/Storage/Music/Music/House")
DEEJAY_GRID = Path("~/Music/dee-jay/data/grid/results.csv").expanduser()
AUDIO_EXT = {".mp3", ".flac", ".wav", ".aiff", ".aif", ".m4a"}
WINDOW = 240.0
BANNED = ("habibi", "haleleypa", "albi", "rouhi", "omri", "yalla")
FORMAT_RANK = {".flac": 0, ".wav": 0, ".aiff": 0, ".aif": 0, ".m4a": 1, ".mp3": 2}


def title_key(name):
    """Comparable title: accents folded, a leading track number dropped, only letters and digits."""
    s = unicodedata.normalize("NFKD", Path(name).stem).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"^\d+\s*-\s*", "", s)
    return re.sub(r"[^a-z0-9]+", "", s)


def clip_name(name):
    s = unicodedata.normalize("NFKD", Path(name).stem).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")[:80] + ".wav"


def window(length, win=WINDOW):
    """(start, duration) in seconds of the training window for a track of `length` seconds."""
    if length <= win:
        return 0.0, length
    start = 0.2 * length
    start = min(start, length - win)
    return round(start, 3), win


def select(files):
    """Split files into (kept, excluded), excluded as (file, reason)."""
    kept, excluded, best = [], [], {}
    for f in sorted(files):
        if any(re.search(rf"\b{b}\b", f.stem.lower()) for b in BANNED):
            excluded.append((f, "banned lyric phrase in the title"))
            continue
        k = title_key(f.name)
        if k in best:
            other = best[k]
            keep, drop = (f, other) if FORMAT_RANK.get(f.suffix.lower(), 3) < FORMAT_RANK.get(other.suffix.lower(), 3) \
                else (other, f)
            best[k] = keep
            excluded.append((drop, f"duplicate of {keep.name}"))
        else:
            best[k] = f
    kept = sorted(best.values())
    return kept, excluded


def deejay_bpm(path=DEEJAY_GRID):
    out = {}
    if not path.exists():
        return out
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            v = r.get("fit_bpm_4dp") or r.get("serato_bpm") or ""
            try:
                out[Path(r["file"]).name] = float(v)
            except ValueError:
                pass
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(SRC))
    ap.add_argument("--out", default=str(ROOT / "out" / "lora" / "house" / "audio"))
    ap.add_argument("--dry-run", action="store_true")
    o = ap.parse_args()
    src, out = Path(o.src), Path(o.out)
    files = [p for p in src.iterdir() if p.suffix.lower() in AUDIO_EXT]
    kept, excluded = select(files)
    bpms = deejay_bpm()
    print(f"{len(files)} files, {len(kept)} kept, {len(excluded)} excluded")
    for f, why in excluded:
        print(f"  excluded: {f.name} ({why})")
    if o.dry_run:
        return
    out.mkdir(parents=True, exist_ok=True)
    meta, man = [], []
    for f in kept:
        x = tvai.load(f)
        start, dur = window(len(x) / tvai.SR)
        a, b = int(start * tvai.SR), int((start + dur) * tvai.SR)
        name = clip_name(f.name)
        tvai.save(out / name, x[a:b])
        bpm = bpms.get(f.name)
        meta.append({"file": name, "bpm": round(bpm) if bpm else ""})
        man.append({"clip": name, "source": str(f), "start_s": start, "dur_s": round(dur, 3),
                    "bpm": round(bpm, 2) if bpm else "", "bpm_from": "dee-jay grid" if bpm else "LM", "excluded": ""})
        print(f"  {name}: {start:.1f} s + {dur:.0f} s, bpm {meta[-1]['bpm'] or 'LM'}")
    for f, why in excluded:
        man.append({"clip": "", "source": str(f), "start_s": "", "dur_s": "", "bpm": "", "bpm_from": "",
                    "excluded": why})
    with open(out / "metadata.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, ["file", "bpm"]); w.writeheader(); w.writerows(meta)
    with open(out.parent / "manifest.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, list(man[0])); w.writeheader(); w.writerows(man)


if __name__ == "__main__":
    main()
