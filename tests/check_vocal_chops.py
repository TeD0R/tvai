#!/usr/bin/env python3
"""Regression test for `tvai vocal-chops` on a synthetic vocal. No models needed.

    python3 tests/check_vocal_chops.py

A harmonic tone (D4, five partials, 30 ms attack, 50 ms release) over a noise floor 60 dB down
is built at 122 BPM (no stretch) and at 123 BPM (stretched to 122). Three phrases:
  (a) starts 1/4 beat after bar 3, 1.5 bars long      -> 1 file, 2 bars, no pickup
  (b) starts 1/2 beat before bar 7, 0.8 bar long      -> 1 file, 1 bar, pickup pk 3
  (c) starts on bar 11, 5.8 bars long                 -> 2 files, 4 bars then 2 bars, no pickup
(c) is 5.8 bars, not 6: a 6-bar phrase ends on bar 17, so the 2-bar piece cannot end 0.1 s
before bar 17 and would be 4 bars (docs/data/agent-W-vocal-chops.md, choices).
Everything runs in a temporary TVAI_OUT. Nothing is written to out/.
"""
import os, struct, subprocess, sys, tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import tvai  # noqa: E402

SR = tvai.SR
TVAI = ROOT / "tvai.py"
F0 = 293.66                       # D4
TARGET = 122.0
PARTIALS = [(1, 1.0), (2, 0.5), (3, 0.33), (4, 0.25), (5, 0.2)]
OK = True
COUNT = {"PASS": 0, "FAIL": 0}


def check(ok, text):
    global OK
    OK &= bool(ok)
    COUNT["PASS" if ok else "FAIL"] += 1
    print(("PASS " if ok else "FAIL ") + text)


def make_vocal(src_bpm, phrases_beats, seconds):
    """Mono vocal at src_bpm. phrases_beats: (start, length) in beats at src_bpm (bar 1 = 0)."""
    beat = 60.0 / src_bpm
    x = np.zeros(int(seconds * SR))
    for start_b, len_b in phrases_beats:
        t0, T = start_b * beat, len_b * beat
        m = int(T * SR)
        t = np.arange(m) / SR
        tone = sum(a * np.sin(2 * np.pi * h * F0 * t) for h, a in PARTIALS)
        env = np.minimum(1, t / 0.030) * np.minimum(1, np.maximum(T - t, 0) / 0.050)
        i = int(round(t0 * SR))
        x[i:i + m] += tone * env
    rms = np.sqrt((x ** 2).mean())
    rng = np.random.default_rng(3)
    x += rng.standard_normal(len(x)) * rms * 10 ** (-60 / 20)
    return x * (0.5 / np.abs(x).max())


def read_wav(path):
    """(fmt info, chunk ids, RIFF size ok, mono float samples) for a plain PCM WAV."""
    b = path.read_bytes()
    riff_ok = b[:4] == b"RIFF" and b[8:12] == b"WAVE" and struct.unpack("<I", b[4:8])[0] + 8 == len(b)
    pos, chunks, info, data = 12, [], {}, b""
    while pos + 8 <= len(b):
        cid = b[pos:pos + 4].decode("ascii", "replace")
        size = struct.unpack("<I", b[pos + 4:pos + 8])[0]
        body = b[pos + 8:pos + 8 + size]
        chunks.append(cid)
        if cid == "fmt ":
            tag, ch, sr, _, _, bits = struct.unpack("<HHIIHH", body[:16])
            info = dict(tag=tag, ch=ch, sr=sr, bits=bits)
        if cid == "data":
            data = body
        pos += 8 + size + (size & 1)
    raw = np.frombuffer(data[: len(data) // 3 * 3], np.uint8).reshape(-1, 3).astype(np.int32)
    v = raw[:, 0] | (raw[:, 1] << 8) | (raw[:, 2] << 16)
    v = np.where(v >= 1 << 23, v - (1 << 24), v)
    return info, chunks, riff_ok, v / 8388608.0


def snapshot(d):
    return sorted((str(p), p.stat().st_size, p.stat().st_mtime_ns) for p in d.rglob("*") if p.is_file()) if d.exists() else []


def run_case(label, src_bpm, real_out_before):
    global OK
    beat_src = 60.0 / src_bpm
    ratio = src_bpm / TARGET
    # phrases in beats at the source tempo (bar 3 = 8 beats, bar 7 = 24, bar 11 = 40)
    A = (8 + 0.25, 6.0)           # 1/4 beat after bar 3, 1.5 bars
    B = (24 - 0.5, 3.2)           # 1/2 beat before bar 7, 0.8 bar
    C = (40.0, 23.2)              # bar 11, 5.8 bars
    seconds = 17 * 4 * beat_src + 1.0
    x = make_vocal(src_bpm, [A, B, C], seconds)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        env = dict(os.environ, TVAI_OUT=str(d / "out"))
        src = d / "src" / "chops_vocals_full.wav"
        src.parent.mkdir()
        tvai.save(src, x[:, None])
        cmd = [sys.executable, str(TVAI), "vocal-chops", str(src), "--bpm", f"{TARGET:g}",
               "--src-bpm", f"{src_bpm:g}", "--key", "D minor", "--name", "chops"]
        r = subprocess.run(cmd, capture_output=True, text=True, env=env)
        check(r.returncode == 0, f"{label}: command exits 0" + ("" if r.returncode == 0 else f"\n{r.stderr}"))
        if r.returncode != 0:
            return
        folder = d / "out" / "vox" / "chops"
        files = sorted(folder.glob("*.wav"))
        cues = folder / "chops_vox_cues.txt"
        exp = []                                  # (anchor bar, pk, L, expected onset offset in file, seconds)
        step_out = 60.0 / TARGET / 4
        beat_out = 60.0 / TARGET
        pk_b = int(np.ceil((0.5 * beat_out + 0.010) / step_out))      # spec item 5, from the rule
        onsets_src = [(8 + 0.25) * beat_src, (24 - 0.5) * beat_src, 40 * beat_src, 40 * beat_src]
        # (c) starts on bar 11: the 5 ms start refinement in vox_phrases keeps it at pk 0 (the 40 ms
        # frame alone read it as a pickup of one 16th, 2026-11-05).
        specs = [(3, 0, 2), (7, pk_b, 1), (11, 0, 4), (15, 0, 2)]
        for (bar_no, pk, L), on_src in zip(specs, onsets_src):
            anchor_out = (bar_no - 1) * 4 * beat_out
            file_start = anchor_out - pk * step_out
            on_out = on_src * ratio                       # stretch maps source time by the ratio
            exp.append((bar_no, pk, L, max(on_out - file_start, 0.0)))
        check(len(files) == 4, f"{label}: 4 files written (found {len(files)})")
        cue_lines = cues.read_text().splitlines()[1:] if cues.exists() else []
        check(len(cue_lines) == 4, f"{label}: cue sheet has 4 rows (found {len(cue_lines)})")
        for k, (f, (bar_no, pk, L, exp_on)) in enumerate(zip(files, exp), 1):
            tag = f"{label} p{k:02d}"
            want_name = f"122_Dm_vox_chops_p{k:02d}_{L}b" + (f"_pk{pk}" if pk else "") + ".wav"
            check(f.name == want_name, f"{tag}: name {f.name} (want {want_name})")
            info, chunks, riff_ok, y = read_wav(f)
            n_want = round(pk * 60 / TARGET / 4 * SR) + round(L * 4 * 60 / TARGET * SR)
            check(len(y) == n_want, f"{tag}: length {len(y)} samples, formula {n_want}")
            fmt_ok = info == dict(tag=1, ch=1, sr=48000, bits=24) and chunks == ["fmt ", "data"] and riff_ok
            check(fmt_ok, f"{tag}: mono 48000 Hz 24-bit PCM, format 1, chunks {chunks}")
            thr = np.abs(y).max() * 10 ** (-40 / 20)
            first = int(np.argmax(np.abs(y) > thr)) / SR
            edge = max(abs(y[0]), abs(y[-1])) / np.abs(y).max()
            check(edge < 1e-3, f"{tag}: file edges faded (first and last sample {edge:.1e} of the peak)")
            check(abs(first - exp_on) <= 0.025,
                  f"{tag}: first sound {first * 1000:.1f} ms into the file, expected {exp_on * 1000:.1f} ms")
            # note from the cue sheet row (column 8 is the note)
            if k - 1 < len(cue_lines):
                note = cue_lines[k - 1].split()[7]
                check(note == "D4", f"{tag}: nearest note {note} (want D4)")
            else:
                check(False, f"{tag}: no cue row")
        after = snapshot(ROOT / "out")
        check(after == real_out_before, f"{label}: nothing written to the real out/")


def main():
    real_before = snapshot(ROOT / "out")
    run_case("case 1 (122 BPM, no stretch)", 122.0, real_before)
    run_case("case 2 (123 BPM, stretched)", 123.0, real_before)
    # no tempo and no song row: must stop, not guess
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        src = d / "lone_vocals_full.wav"
        tvai.save(src, make_vocal(122.0, [(8, 4)], 10.0)[:, None])
        env = dict(os.environ, TVAI_OUT=str(d / "out"))
        r = subprocess.run([sys.executable, str(TVAI), "vocal-chops", str(src), "--bpm", "122"],
                           capture_output=True, text=True, env=env)
        check(r.returncode != 0 and "not guessing" in r.stderr, "no tempo and no song row: stops with an error")
    print(f"total: {COUNT['PASS']} PASS, {COUNT['FAIL']} FAIL")
    sys.exit(0 if OK else 1)


if __name__ == "__main__":
    main()
