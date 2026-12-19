#!/usr/bin/env python3
"""Regression test for tools/hit_envelope.py on synthetic hits. No card, no models.

    python3 tests/check_hit_envelope.py

1. A 1 kHz sine with 12 ms of silence in front and an exponential decay (tau 40 ms): the lead must be 12 ms
   (within 0.5), t30 must be 3.454 tau + 5 ms (the loudest 10 ms window is centred
   5 ms after the attack; within 3 ms), STRT must sit 1 ms before the attack on the 1/12000 grid.
2. The same hit as a closed hat at 125 BPM: the end is capped at one 16th minus 5 ms.
3. Spec mode on a two-voice Subtracks track: an open hat on step 3 with a closed hat on step 5 is cut
   2 steps later (choke 62,64), and the closed hat keeps its own tail.
4. trim_values: a kick (tau 80 ms, tail far past 250 ms) with trim = "auto" and a bass two steps later in A01
   only: the kick's END is the shortest end of both patterns (235 ms, the bass note), the bass track without
   trim gets no value, and the END fraction matches decide() for that gap.
5. trim_values refuses a trim track that plays no trig, and a sample that cannot be read names the card.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import hit_envelope as he  # noqa: E402

SR = he.SR
fails = 0


def check(name, ok, detail):
    global fails
    print(f"{'ok  ' if ok else 'FAIL'} {name}: {detail}")
    fails += 0 if ok else 1


def write_wav(path, x):
    q = np.clip(np.round(x * 32767), -32768, 32767).astype("<i2").tobytes()
    import struct
    hdr = b"RIFF" + struct.pack("<I", 36 + len(q)) + b"WAVE" + b"fmt " + struct.pack("<IHHIIHH", 16, 1, 1, SR, SR * 2, 2, 16)
    path.write_bytes(hdr + b"data" + struct.pack("<I", len(q)) + q)


def hit(lead_ms, tau_ms, total_ms, freq=1000.0):
    n = int(total_ms * SR / 1000)
    t = np.arange(n) / SR
    y = 0.9 * np.sin(2 * np.pi * freq * t) * np.exp(-t / (tau_ms / 1000))
    return np.concatenate([np.zeros(int(lead_ms * SR / 1000)), y]).astype(np.float32)


with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    x = hit(12, 40, 600)
    write_wav(d / "test_hit.wav", x)
    m = he.measure(he.load(d / "test_hit.wav"))
    check("lead", abs(m["lead"] - 12) < 0.5, f"{m['lead']:.2f} ms (want 12)")
    want = 30 / (20 * np.log10(np.e)) * 40 + 5    # reference = loudest 10 ms window, centred 5 ms after the attack
    check("t30", abs(m["t30"] - want) < 3, f"{m['t30']:.1f} ms (want {want:.1f})")
    dd = he.decide(m, "kick")
    s_want = (12 - 1) / (len(x) / SR * 1000)
    check("STRT", abs(dd["strt"] - s_want) <= 1 / he.GRID and abs(dd["strt"] * he.GRID - round(dd["strt"] * he.GRID)) < 1e-9,
          f"{dd['strt']:.6f} (want {s_want:.6f} on the 1/12000 grid)")

    dh = he.decide(m, "closedhat", bpm=125)
    check("closed hat cap", abs(dh["end_ms"] - (120 - 5)) < 0.01 and dh["reason"].startswith("closed hat"),
          f"{dh['end_ms']:.1f} ms, {dh['reason']}")

    write_wav(d / "HH closed.wav", hit(0, 15, 300, 8000))
    write_wav(d / "HH open.wav", hit(0, 200, 2000, 8000))
    spec = d / "spec.toml"
    spec.write_text(f"""name = "T"
bpm = 125
[tracks.2]
machine = "subtracks"
drumset = {{ name = "T", slots = ["{d}/HH closed.wav", "{d}/HH closed.wav", "{d}/HH open.wav"] }}
[[patterns]]
id = "A01"
steps = 16
[patterns.tracks.2]
trigs = "3:64 5:62 13:62"
""")
    out = subprocess.run([sys.executable, str(ROOT / "tools/hit_envelope.py"), "--spec", str(spec)],
                         capture_output=True, text=True, check=True).stdout
    rows = {int(l.split()[2]): l for l in out.splitlines() if l.startswith("A01")}
    o = rows.get(64, "")
    check("open hat choke", " 235 " in o and "next hit" in o, o.strip() or "no row")
    c = rows.get(62, "")
    check("closed hat own tail", "tail falls" in c, c.strip() or "no row")

    write_wav(d / "BD long kick.wav", hit(2, 80, 1500, 60))
    write_wav(d / "Bass note.wav", hit(0, 200, 1000, 55))
    tspec = he.tomllib.loads(f"""name = "T"
bpm = 125
[tracks.1]
machine = "single"
sample = "{d}/BD long kick.wav"
trim = "auto"
[tracks.5]
machine = "single"
sample = "{d}/Bass note.wav"
[[patterns]]
id = "A01"
[patterns.tracks.1]
trigs = "1 5 9 13"
[patterns.tracks.5]
trigs = "3 7 11 15"
[[patterns]]
id = "A02"
[patterns.tracks.1]
trigs = "1 5 9 13"
""")
    tv = he.trim_values(tspec)
    km = he.measure(he.load(d / "BD long kick.wav"))
    kd = he.decide(km, "kick", bpm=125, gap_ms=2 * 120)
    t1 = tv.get(1, {})
    check("trim kick", set(tv) == {1} and abs(t1.get("end_ms", 0) - 235) < 0.01 and t1.get("pattern") == "A01"
          and t1.get("end") == kd["end"] and t1.get("strt") == kd["strt"] and t1["end"] < 1.0,
          f"tracks {sorted(tv)}, end {t1.get('end_ms', 0):.1f} ms in {t1.get('pattern')}, END {t1.get('end')} "
          f"(decide {kd['end']}), STRT {t1.get('strt')}")

    tspec["tracks"]["5"]["trim"] = "auto"
    tspec["patterns"][0]["tracks"].pop("5")
    try:
        he.trim_values(tspec)
        silent = "no refusal"
    except SystemExit as e:
        silent = str(e)
    tspec["tracks"]["5"].pop("trim")
    tspec["tracks"]["1"]["sample"] = "Elektron/does not exist.wav"
    try:
        he.trim_values(tspec)
        missing = "no refusal"
    except SystemExit as e:
        missing = str(e)
    check("trim refuse", "play no trig" in silent and "card" in missing, f"{silent[:60]} | {missing[:90]}")

print("PASS" if not fails else f"FAIL ({fails})")
sys.exit(1 if fails else 0)
