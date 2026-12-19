#!/usr/bin/env python3
"""`tvai song` must log the section files as a list, because `tvai stems` cuts every stem by them.

    python3 tests/check_song_log.py

ACE-Step and prep_song are replaced by stubs, so no model runs; the log goes to a temporary folder.
On 2026-11-05 prep_song's info ("sections": a count) overwrote the list and `tvai stems` failed
with "'int' object is not iterable".
"""
import json, sys, tempfile, types
from pathlib import Path

import needs

needs.paths("vendor/ACE-Step-1.5/.venv", "vendor/ACE-Step-1.5/cli.py")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tvai  # noqa: E402

ok = True
with tempfile.TemporaryDirectory() as d:
    tvai.OUT = Path(d)

    def fake_run(cmd, **kw):                      # stands in for ACE-Step's cli.py
        conf = Path(cmd[-1])
        save_dir = Path(json.loads(next(l.split("=", 1)[1] for l in conf.read_text().splitlines()
                                        if l.startswith("save_dir"))))
        (save_dir / "take.wav").write_bytes(b"RIFF")
        return types.SimpleNamespace(returncode=0)

    def fake_prep_song(src, folder, stem, bpm, bars, key=None):
        secs = [folder / f"{stem}_s01_bar001_8b.wav", folder / f"{stem}_s02_bar009_8b.wav"]
        return folder / f"{stem}_full.wav", secs, {"measured_bpm": bpm, "stretch": 1.0, "sections": len(secs)}

    tvai.subprocess = types.SimpleNamespace(run=fake_run)
    tvai.prep_song = fake_prep_song
    a = types.SimpleNamespace(seed=7, key="D minor", name="logtest", caption="test", instrumental=True, lyrics=None,
                              lang="ar", bpm=122.0, min=1, n=1, lm="acestep-5Hz-lm-0.6B", model="turbo", cut=8,
                              eval=False, own_caption=False)
    tvai.cmd_song(a)
    rows = [json.loads(l) for l in (Path(d) / "log.jsonl").read_text().splitlines()]
    secs = rows[-1].get("sections")
    good = isinstance(secs, list) and len(secs) == 2 and all(s.endswith(".wav") for s in secs)
    print(("PASS" if good else "FAIL") + f" song log row keeps the section list: {secs!r}")
    ok &= good
print("total: " + ("1 PASS, 0 FAIL" if ok else "0 PASS, 1 FAIL"))
sys.exit(0 if ok else 1)
