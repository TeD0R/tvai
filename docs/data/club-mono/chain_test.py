#!/usr/bin/env python3
"""chain_test: proposed mono-safe chain against the current song master, on one RAW song.

  python3 chain_test.py RAW.wav OUTDIR

Variants (all written as 32-bit float WAV in OUTDIR, then measured with mono_measure.measure):
  raw         RAW as it is
  master      current tvai.master(x, "song")                    (baseline, what songs get now)
  mono120     side high-passed at 120 Hz (4th order), no master  (mono below 120 Hz)
  mono120_m   mono120 then tvai.master(x, "song")
  mono200_m   side high-passed at 200 Hz, then tvai.master(x, "song")

The mono step works on M/S, so the mid signal (L+R)/2 is never filtered and the sum L = M + S
is exact when nothing is filtered. Only the side is high-passed:
  pan stereo -> M,S ; highpass x2 on S ; M+S and M-S back to L and R.
ffmpeg filter graph used (fc = 120 or 200):
  pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0-0.5*c1,channelsplit=channel_layout=stereo[m][s];
  [s]highpass=f=fc:p=2,highpass=f=fc:p=2[sh];[m][sh]amerge=inputs=2,pan=stereo|c0=c0+c1|c1=c0-c1
"""
import json, subprocess, sys
from pathlib import Path

import numpy as np

SCRATCH = Path("/tmp/claude-1000/agentD")
sys.path.insert(0, "/mnt/Storage/tonverk-ai")
sys.path.insert(0, str(SCRATCH))
import tvai                      # noqa: E402  (master(), limit(), read only; writes nothing on import)
import mono_measure as mm        # noqa: E402

SR = 48000


def mono_side_hp(src, dst, fc):
    af = (f"pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0-0.5*c1,channelsplit=channel_layout=stereo[m][s];"
          f"[s]highpass=f={fc}:p=2,highpass=f={fc}:p=2[sh];[m][sh]amerge=inputs=2,"
          f"pan=stereo|c0=c0+c1|c1=c0-c1")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-filter_complex",
                    f"[0:a]{af}", "-c:a", "pcm_f32le", str(dst)], check=True)


def read(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "2", "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def write(path, x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_f32le", str(path)], input=np.ascontiguousarray(x, np.float32).tobytes(),
                   check=True)


def main():
    raw_path, outdir = Path(sys.argv[1]), Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    raw = read(raw_path)
    files = {"raw": raw_path}

    write(outdir / "master.wav", tvai.master(raw, "song"))
    files["master"] = outdir / "master.wav"

    mono_side_hp(raw_path, outdir / "mono120.wav", 120)
    files["mono120"] = outdir / "mono120.wav"
    write(outdir / "mono120_m.wav", tvai.master(read(outdir / "mono120.wav"), "song"))
    files["mono120_m"] = outdir / "mono120_m.wav"

    mono_side_hp(raw_path, outdir / "mono200.wav", 200)
    write(outdir / "mono200_m.wav", tvai.master(read(outdir / "mono200.wav"), "song"))
    files["mono200_m"] = outdir / "mono200_m.wav"

    recs = {}
    for k, p in files.items():
        r = mm.measure(p)
        recs[k] = r
        print(k, mm.row(r), flush=True)
    with open(SCRATCH / "chain_test.json", "w") as f:
        json.dump(recs, f, indent=1)


if __name__ == "__main__":
    main()
