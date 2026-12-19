#!/usr/bin/env python3
"""`tvai song` length from bars (2026-11-06).

    python3 tests/check_song_length.py

ACE-Step and prep_song are stubbed, so no model runs. Checks:
  1. no --bars and no --min: duration is (SONG_BARS + SONG_SPARE_BARS) bars at the BPM;
  2. --bars 64 at 130 BPM: (64 + spare) bars;
  3. --min 4 still asks for exactly 240 s;
  4. --bars with --min, and --bars 0, are refused;
  5. the argument parser accepts --bars on `song` and leaves --min unset by default.
"""
import argparse, json, sys, tempfile, types
from pathlib import Path

import needs

needs.paths("vendor/ACE-Step-1.5/.venv", "vendor/ACE-Step-1.5/cli.py")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tvai  # noqa: E402

results = []


def check(name, good, detail=""):
    results.append(good)
    print(("PASS" if good else "FAIL") + f" {name}" + (f": {detail}" if detail else ""))


with tempfile.TemporaryDirectory() as d:
    tvai.OUT = Path(d)
    durations = []

    def fake_run(cmd, **kw):                      # stands in for ACE-Step's cli.py
        conf = Path(cmd[-1]).read_text().splitlines()
        durations.append(float(next(l.split("=", 1)[1] for l in conf if l.startswith("duration"))))
        save_dir = Path(json.loads(next(l.split("=", 1)[1] for l in conf if l.startswith("save_dir"))))
        (save_dir / "take.wav").write_bytes(b"RIFF")
        return types.SimpleNamespace(returncode=0)

    def fake_prep_song(src, folder, stem, bpm, bars, key=None):
        return folder / f"{stem}_full.wav", [], {"measured_bpm": bpm, "stretch": 1.0, "sections": 0}

    tvai.subprocess = types.SimpleNamespace(run=fake_run)
    tvai.prep_song = fake_prep_song

    def run(**kw):
        a = types.SimpleNamespace(seed=7, key="D minor", name="lentest", caption="test", instrumental=True,
                                  lyrics=None, lang="ar", bpm=122.0, n=1, lm="acestep-5Hz-lm-0.6B", model="turbo",
                                  cut=8, eval=False, own_caption=False, min=None, bars=None)
        for k, v in kw.items():
            setattr(a, k, v)
        before = len(durations)
        try:
            tvai.cmd_song(a)
        except SystemExit as e:
            return str(e)
        return durations[-1] if len(durations) > before else None

    spare = tvai.SONG_SPARE_BARS
    want = (tvai.SONG_BARS + spare) * 4 * 60 / 122.0
    got = run()
    check("default length is SONG_BARS + spare at 122 BPM", got is not None and abs(got - want) < 0.05,
          f"{got} s, want {want:.2f}")
    want = (64 + spare) * 4 * 60 / 130.0
    got = run(bars=64, bpm=130.0)
    check("--bars 64 at 130 BPM", got is not None and abs(got - want) < 0.05, f"{got} s, want {want:.2f}")
    got = run(min=4)
    check("--min 4 asks for exactly 240 s", got == 240.0, f"{got}")
    got = run(min=4, bars=64)
    check("--bars with --min is refused", isinstance(got, str), f"{got}")
    got = run(bars=0)
    check("--bars 0 is refused", isinstance(got, str), f"{got}")

captured = {}
real = argparse.ArgumentParser.parse_args


def fake_parse(self, *x, **k):
    return captured.setdefault("a", real(self, ["song", "c", "--bpm", "122", "--key", "D minor", "--bars", "96"]))


argparse.ArgumentParser.parse_args = fake_parse
tvai.cmd_song = lambda a: None
try:
    tvai.main()
except SystemExit:
    pass
a = captured.get("a")
check("parser: song --bars 96 parses, --min defaults to None",
      a is not None and a.bars == 96 and a.min is None, f"bars={getattr(a, 'bars', None)} min={getattr(a, 'min', None)}")

print(f"total: {sum(results)} PASS, {len(results) - sum(results)} FAIL")
sys.exit(0 if all(results) else 1)
