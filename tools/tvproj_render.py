"""Offline render of a COPY of a Tonverk project from its own trigs and samples, plus mix measurements.

Usage: python3 tools/tvproj_render.py <copy> <out dir> [--chain 0,1,2,2,3,4,5,5,6,7] [--choke 62,64]

Model (what the device does that this cannot know is left out, and said so):
- Each chain entry plays its pattern for CHANGE steps at the pattern BPM; every track loops its own sequence length
  (page mode Track) and starts from step 1 when the pattern starts.
- Single Player: the sample from its start, pitched by 2^((note - 60) / 12), one voice per track (a new trig cuts
  the old one with a 5 ms fade). Subtracks: the note picks the key zone's sample, one voice per subtrack.
- Gain: velocity byte / 201 (the default byte, VEL 100) times LEV / 100. Linear: the device curves are unknown.
- Not modelled: AMP envelopes, filters, insert FX, sends, bus and mix compressors (so no sidechain), micro timing.
  --choke a,b cuts note a's voice when note b plays on the same Subtracks track (and the reverse), 3 ms fade.
Samples are read from the mounted card (/run/media/USER/Tonverk). Writes mix.wav and prints the measurements.
"""
import os
import argparse
import pickle
import re
import struct
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 48000
CARD = Path(os.path.expandvars("/run/media/$USER/Tonverk"))
D = b"/project/data/"


VENV = Path(__file__).resolve().parent.parent / "vendor/rocksdb/.venv/bin/python"
DUMP = """import pickle, shutil, sys, tempfile
from rocksdict import AccessType, Options, Rdict
tmp = tempfile.mkdtemp()
shutil.copytree(sys.argv[1], tmp + "/p")
db = Rdict(tmp + "/p", options=Options(raw_mode=True), access_type=AccessType.read_only())
kv = dict(db.items())
db.close()
shutil.rmtree(tmp)
sys.stdout.buffer.write(pickle.dumps(kv, 4))
"""


def load_project(path):
    """All keys of a project copy. rocksdict lives in the rocksdb venv (Python 3.12, no numpy), numpy in the
    system python3, so the venv dumps the keys (from a temporary copy, read only) and this side unpickles them."""
    out = subprocess.run([str(VENV), "-I", "-c", DUMP, str(path)], capture_output=True, check=True).stdout
    return pickle.loads(out)


def f32(kv, k, default=None):
    v = kv.get(k)
    return struct.unpack("<f", v)[0] if v else default


def u(kv, k, fmt="<I"):
    v = kv.get(k)
    return struct.unpack(fmt, v)[0] if v else None


_cache = {}


def sample(path):
    if path not in _cache:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(CARD / path), "-f", "f32le", "-ac", "1",
                              "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        _cache[path] = np.frombuffer(raw, np.float32).copy()
    return _cache[path]


def pitched(x, semis):
    if semis == 0:
        return x
    r = 2 ** (semis / 12)
    n = int(len(x) / r)
    return np.interp(np.arange(n) * r, np.arange(len(x)), x).astype(np.float32)


def read_tracks(kv, pat):
    """Per audio track: machine, sound, LEV, sequence length (steps) and trigs (step 0-based, note, velocity byte)."""
    samples = {int(m[1]): kv[k].decode() for k in kv if (m := re.match(rb".*/samples/(\d+)/data/data$", k))}
    out = {}
    for t in range(8):
        node = b"kits/%05d/data/presets/%05d/data/parameters/%05d/data/data"
        mach = f32(kv, D + node % (pat, (t + 1) * 100 + 4, 0), 0)
        # Subtracks names its drum set at index 168, the other machines their sound at 7 (tvproj.MAPPING_INDEX).
        snd = int(f32(kv, D + node % (pat, (t + 1) * 100 + 4, 168 if int(mach) == 2 else 7), 0))
        lev = f32(kv, D + node % (pat, (t + 1) * 100 + 7, 0), 100 / 127) * 127
        sid = u(kv, D + b"patterns/%05d/data/tracks/%05d/data/sequence_id" % (pat, t), "<H")
        P = D + b"sequences/%05d/data/" % sid
        length = (u(kv, P + b"length") or 1920) // 120
        trigs = []
        for k in kv:
            if k.startswith(P + b"events/") and k.endswith(b"/data/schedule"):
                n = k[: -len(b"/data/schedule")] + b"/data/data/data/data/data/"
                pitch = kv.get(n + b"pitch/some")
                vel = kv.get(n + b"velocity/some")
                trigs.append((struct.unpack("<I", kv[k])[0] / 120, pitch[0] if pitch else 60, vel[0] if vel else 201))
        zones = {}
        if mach == 2:
            mp = D + b"sample_mappings/%010d/data/key_zones/" % snd
            for k in kv:
                if k.startswith(mp) and k.endswith(b"/data/nominal_pitch"):
                    z = k[: -len(b"/data/nominal_pitch")]
                    slot = [kv[x] for x in kv if x.startswith(z + b"/data/velocity_layers/") and x.endswith(b"/data/sample_slot")]
                    pid = struct.unpack("<I", slot[0])[0] if slot else None
                    if pid in samples:  # an empty subtrack points at pool id 0, which has no sample
                        zones[kv[k][0]] = samples[pid]
        out[t + 1] = dict(machine=int(mach), sample=samples.get(snd), zones=zones, lev=lev, length=length, trigs=trigs)
    return out


def render(kv, chain, choke=()):
    """Returns (mix, stems {(track, note or None): array}, events [(time s, track, note)], section starts)."""
    total = 0
    plan = []
    for pat in chain:
        md = D + b"patterns/%05d/data/metadata/data/" % pat
        bpm = u(kv, md + b"bpm") / 240
        steps = u(kv, md + b"change_quantization") // 120
        plan.append((pat, bpm, steps, total))
        total += steps * 60 / bpm / 4
    n = int((total + 20) * SR)
    stems, events = {}, []
    for pat, bpm, steps, t0 in plan:
        step_s = 60 / bpm / 4
        for track, tr in read_tracks(kv, pat).items():
            for s0, note, vel in tr["trigs"]:
                for rep in range(int(np.ceil(steps / tr["length"]))):
                    s = s0 + rep * tr["length"]
                    if s >= steps:
                        break
                    key = (track, note if tr["machine"] == 2 else None)
                    path = tr["zones"].get(note) if tr["machine"] == 2 else tr["sample"]
                    if not path:
                        continue
                    x = sample(path) if tr["machine"] == 2 else pitched(sample(path), note - 60)
                    events.append((t0 + s * step_s, track, note, key, x * (vel / 201) * (tr["lev"] / 100)))
    events.sort(key=lambda e: e[0])
    end = {}  # voice key -> sample index where the current voice must stop
    for i, (t, track, note, key, x) in enumerate(events):
        a = int(t * SR)
        stop = len(x)
        for later in events[i + 1:]:
            same = later[3] == key
            choked = key[1] in choke and later[1] == track and later[2] in choke and later[2] != note
            if same or choked:
                stop = min(stop, int(later[0] * SR) - a)
                fade = int((0.005 if same else 0.003) * SR)
                break
        y = x[:stop].copy()
        if stop < len(x):
            f = min(fade, len(y))
            y[len(y) - f:] *= np.linspace(1, 0, f)
        buf = stems.setdefault(key, np.zeros(n, np.float32))
        buf[a:a + len(y)] += y[: n - a]
    mix = sum(stems.values())
    return mix, stems, [(t, tr, no) for t, tr, no, _, _ in events], plan


def band(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def db(e):
    return 10 * np.log10(e + 1e-20)


def measure(mix, stems, events, plan, chain_labels):
    print("Sections (no compressor, no FX): RMS and sample peak of the plain sum")
    for (pat, bpm, steps, t0), lab in zip(plan, chain_labels):
        seg = mix[int(t0 * SR): int((t0 + steps * 60 / bpm / 4) * SR)]
        print(f"  {lab}: {steps // 16:>2} bars  RMS {db(np.mean(seg ** 2)):6.1f} dBFS  peak {20 * np.log10(np.abs(seg).max() + 1e-9):5.1f} dBFS")
    step = 60 / plan[0][1] / 4
    # Hat smear: open-hat tail under the next closed hat.
    oh, ch = stems.get((2, 64)), stems.get((2, 62))
    if oh is not None and ch is not None:
        r = []
        for t, tr, no in events:
            if tr == 2 and no == 64:
                a, b = int((t + step) * SR), int((t + step + 0.06) * SR)
                r.append(db(np.mean(oh[a:b] ** 2)) - db(np.mean(ch[a:b] ** 2)))
        print(f"Open hat under the next closed hat (0-60 ms after it): median {np.median(r):+.1f} dB, n={len(r)}")
    # Pad against chord, per chord stab, in thirds of an octave 100 Hz to 8 kHz.
    pad, chord = stems.get((7, None)), stems.get((6, None))
    if pad is not None and chord is not None:
        edges = 100 * 2 ** (np.arange(0, 19) / 3)
        masked, diff = [], []
        for t, tr, no in events:
            if tr != 6:
                continue
            a, b = int(t * SR), int((t + 0.3) * SR)
            if np.mean(pad[a:b] ** 2) < 1e-9:
                continue
            C = np.abs(np.fft.rfft(chord[a:b])) ** 2
            Pd = np.abs(np.fft.rfft(pad[a:b])) ** 2
            f = np.fft.rfftfreq(b - a, 1 / SR)
            ce = np.array([C[(f >= lo) & (f < hi)].sum() for lo, hi in zip(edges[:-1], edges[1:])])
            pe = np.array([Pd[(f >= lo) & (f < hi)].sum() for lo, hi in zip(edges[:-1], edges[1:])])
            masked.append(ce[pe > ce / 4].sum() / ce.sum())  # pad within 6 dB of the chord, or louder
            mid = (edges[:-1] >= 250) & (edges[1:] <= 2000)
            diff.append(db(ce[mid].sum()) - db(pe[mid].sum()))
        if masked:
            print(f"Chord stabs over the pad: n={len(masked)}, chord energy masked (pad within 6 dB) median "
                  f"{100 * np.median(masked):.0f}%, chord minus pad 250 Hz-2 kHz median {np.median(diff):+.1f} dB")
    # Kick against bass in the low band, no sidechain.
    kick, bass = stems.get((1, None)), stems.get((5, None))
    if kick is not None and bass is not None:
        kl, bl = band(kick, 30, 120), band(bass, 30, 120)
        r = []
        for t, tr, no in events:
            if tr == 1:
                a, b = int(t * SR), int((t + 0.1) * SR)
                if np.mean(bl[a:b] ** 2) > 1e-9:
                    r.append(db(np.mean(bl[a:b] ** 2)) - db(np.mean(kl[a:b] ** 2)))
        if r:
            print(f"Bass under the kick, 30-120 Hz, first 100 ms of each kick (no sidechain): median {np.median(r):+.1f} dB, n={len(r)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("out")
    ap.add_argument("--chain", default="0,1,2,2,3,4,5,5,6,7")
    ap.add_argument("--choke", default="")
    a = ap.parse_args()
    if not CARD.joinpath("Elektron").exists():
        sys.exit("card not mounted: samples are read from it")
    kv = load_project(a.project)
    chain = [int(x) for x in a.chain.split(",")]
    choke = tuple(int(x) for x in a.choke.split(",") if x)
    mix, stems, events, plan = render(kv, chain, choke)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    pk = np.abs(mix).max()
    with wave.open(str(out / "mix.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix / max(pk, 1) * 32767 * 0.89).astype("<i2").tobytes())
    print(f"wrote {out / 'mix.wav'} ({len(mix) / SR:.0f} s, scaled by {min(1, 1 / pk):.2f} to avoid clipping)")
    measure(mix, stems, events, plan, [f"A{p + 1:02d}" for p in chain])


if __name__ == "__main__":
    main()
