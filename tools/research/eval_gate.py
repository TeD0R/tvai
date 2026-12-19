"""Eval table for `tvai song --eval` takes: stems, bass gate and the AI-tell measures in one run. Written 2026-11-06.

HANDOVER item 39 asked for the bass gate (bass-rest <= -9 dB, odd3 <= -20 dB, tools/research/bass_tells.py) in every
eval table. `tvai stems` refuses eval takes (they are not tempo-locked or cut), so this script separates them itself
with `tvai.separate` (BS-RoFormer vocal and instrumental, then htdemucs_ft drums, bass and other from the
instrumental, all at 48 kHz: the same route as `tvai stems`) into <work>/<take>/, and reuses stems already there.

Then it runs, in this order, and prints their output unchanged:
- song_balance.py on every take (loudness, true peak, clipping, bands, kick-to-bass; reference rows first);
- ai_tells.py per take with --vocal and --inst (vocal minus instrumental, intro, shimmer, side, decoder line);
- vocal_tells.py on the vocal stems (held notes, flutter, sibilance);
- bass_tells.py per take (bass-rest, odd3 and the gate);
and ends with one summary line per take: the bass gate verdict as bass_tells printed it.

Usage: python3 tools/research/eval_gate.py <take.wav> [...] --bpm 122 --work <stem folder> [--skip-separation]
Run it from the repo root with the system python3. Separation uses the GPU: do not run it while ACE-Step runs.
"""
import argparse, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import tvai  # noqa: E402

STEMS = {"vocals": "*(Vocals)*.wav", "instrumental": "*(Instrumental)*.wav",
         "drums": "*(Drums)*.wav", "bass": "*(Bass)*.wav"}


def find_stems(take, work):
    """Stem paths for one take in its work folder, or None when one is missing."""
    # htdemucs_ft names its outputs after the instrumental file, e.g. "<take>_(Instrumental)_<model>_(Bass)_htdemucs_ft",
    # and writes a (Vocals) stem of its own, so BS-RoFormer's two files are the ones without "htdemucs" in the name
    # and the drums and bass are the ones with it.
    out = {}
    for name, pat in STEMS.items():
        hits = sorted(work.glob(f"{take.stem}{pat}"))
        hits = [h for h in hits if ("htdemucs" in h.name) == (name in ("drums", "bass"))]
        if not hits:
            return None
        out[name] = hits[0]
    return out


def stems_for(take, work, skip):
    work.mkdir(parents=True, exist_ok=True)
    st = find_stems(take, work)
    if st is None:
        if skip:
            raise SystemExit(f"no stems for {take.name} in {work} and --skip-separation is set")
        print(f"separating {take.name} into {work} ...", flush=True)
        tvai.separate(take, work)
        st = find_stems(take, work)
        if st is None:
            raise SystemExit(f"separation of {take.name} left no complete stem set in {work}")
    return st


def run(args):
    r = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True)
    text = "\n".join(l for l in (r.stdout + r.stderr).splitlines() if "Warning" not in l and "warn(" not in l)
    if r.returncode:
        raise SystemExit(f"{' '.join(map(str, args))} failed ({r.returncode}):\n{text}")
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("takes", nargs="+")
    ap.add_argument("--bpm", type=float, required=True)
    ap.add_argument("--work", required=True, help="folder for the stems, one subfolder per take")
    ap.add_argument("--skip-separation", action="store_true", help="only use stems that already exist")
    a = ap.parse_args()
    takes = [Path(t).resolve() for t in a.takes]
    work = Path(a.work).resolve()
    stems = {t: stems_for(t, work / t.stem, a.skip_separation) for t in takes}

    print("== song_balance\n" + run([HERE / "song_balance.py", *takes]))
    print("== ai_tells (with stems)")
    for t, s in stems.items():
        print(run([HERE / "ai_tells.py", t, "--bpm", a.bpm, "--vocal", s["vocals"], "--inst", s["instrumental"]]))
    print("== vocal_tells\n" + run([HERE / "vocal_tells.py", *(s["vocals"] for s in stems.values())]))
    print("== bass_tells")
    gates = {}
    for t, s in stems.items():
        line = run([HERE / "bass_tells.py", t, s["bass"], s["drums"], "--bpm", a.bpm]).strip().splitlines()[-1]
        print(line)
        m = re.search(r"bass-rest\s+(-?[\d.]+) dB.*odd3\s+(-?[\d.]+|nan) dB.*gate (.*)$", line)
        gates[t] = (m.group(1), m.group(2), m.group(3)) if m else ("?", "?", "unparsed: " + line)
    print("== bass gate (bass-rest <= -9 dB, odd3 <= -20 dB)")
    for t, (br, o3, g) in gates.items():
        print(f"{t.stem:40s} bass-rest {br:>6s}  odd3 {o3:>6s}  {g}")


if __name__ == "__main__":
    main()
