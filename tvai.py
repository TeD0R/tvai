#!/usr/bin/env python3
"""tvai: make AI samples ready for the Elektron Tonverk.

  tvai sfx  "dry dub rim shot" -n 6                one-shots (Stable Audio 3 small-sfx)
  tvai loop "acid 303 line" --bpm 136 --bars 2 -n 4 tempo-locked loops (small-music)
  tvai prep oneshot FILE...                         clean up any audio file as a one-shot
  tvai prep loop --bpm 133 --bars 4 FILE...         tempo-lock any audio file as a loop
  tvai prep song --bpm 122 --key "A minor" FILE     lock a downloaded song, cut 8-bar sections
  tvai kit "Dub Kit 1" --style "dub techno"        8-voice drum set for the Subtracks machine
  tvai stems out/songs/<song>/<name>_full.wav       vocals, drums, bass, other, cut like the song
  tvai song "arabic deep house ..." --bpm 122 --key "A minor" --lyrics lyrics/x.txt
                                                    full song (ACE-Step), locked and cut in 8-bar sections
  tvai vocal-chops STEM --bpm 122 [--src-bpm F]     vocal phrases as bar-aligned one-shots (Subtracks phrase kit)
  tvai push [--dry-run]                             copy today's files to the SD card

Output is 48 kHz / 24-bit WAV (manual p. 19-20, 74). Tonverk has no time-stretch,
so loops are stretched here to the exact bar length at the project tempo.
Needs: ffmpeg (with soxr), rubberband, numpy, udisksctl, and uv for generation.
"""
import argparse, datetime, json, os, random, re, shutil, struct, subprocess, sys, tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
SA3 = ROOT / "vendor" / "stable-audio-3"
ACE = ROOT / "vendor" / "ACE-Step-1.5"
ANALYSIS = ROOT / "vendor" / "analysis" / ".venv" / "bin"     # beat_this, audio-separator
OUT = Path(os.environ.get("TVAI_OUT", ROOT / "out")).resolve()  # a relative TVAI_OUT broke relative_to (2026-12-11)
SR = 48000


# ---------- audio io (ffmpeg pipes, float32 interleaved) ----------

def load(path, sr=SR, mono=False):
    ch = 1 if mono else 2
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", str(ch),
         "-af", f"aresample={sr}:resampler=soxr", "-f", "f32le", "-"],
        check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()


def save(path, x, sr=SR):
    path.parent.mkdir(parents=True, exist_ok=True)
    p = float(np.abs(x).max()) if len(x) else 0.0
    if p > 1.0:                                  # 24-bit PCM would clip: warn loudly
        print(f"warning: {path.name} peaks at {db(p):+.2f} dBFS and will clip when written", file=sys.stderr)
    # Plain PCM WAV (format tag 1, fmt + data only), exactly like the factory samples. ffmpeg wrote
    # WAVE_FORMAT_EXTENSIBLE plus a LIST chunk; a drum set made that way failed to load on Subtracks.
    q = np.clip(np.round(np.asarray(x, np.float64) * 8388608.0), -8388608, 8388607).astype("<i4")
    b = q.reshape(-1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    ch = x.shape[1]
    hdr = b"RIFF" + struct.pack("<I", 36 + len(b) + (len(b) & 1)) + b"WAVE"
    hdr += b"fmt " + struct.pack("<IHHIIHH", 16, 1, ch, sr, sr * ch * 3, ch * 3, 24)
    hdr += b"data" + struct.pack("<I", len(b))
    path.write_bytes(hdr + b + (b"\0" if len(b) & 1 else b""))


def db(x):
    return 20 * np.log10(max(float(x), 1e-12))


def normalise(x, peak_db=-1.0):
    p = np.abs(x).max()
    return x if p == 0 else x * (10 ** (peak_db / 20) / p)


# Loudness targets. Peak normalising alone left loops at -15 to -17 LUFS, far below house
# masters (-8 to -10), so samples sat too low on the Tonverk (user report 2026-11-01).
LOUD_TARGET = {"oneshot": -8.0,    # loudest 50 ms RMS, dBFS (short hits have no LUFS)
               "texture": -12.0,   # integrated LUFS
               "loop": -12.0}      # integrated LUFS; -10 until 2026-11-01, then -12 (user choice, club target in docs/club-mono-mix.md)
MAX_LIMIT_DB = {"oneshot": 3.0, "texture": 4.0, "loop": 4.0, "song": 3.0}   # most gain applied before the limiter
CEILING_DB = -2.0      # was -0.8; 2026-11-01 diagnosis: limiter distortion and +0.2 dBTP
LOUD_TARGET["song"] = -12.0   # -10 until 2026-11-01; user chose the club target of -12


def lufs(x, sr=SR):
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(sr), "-ac", str(x.shape[1]),
         "-i", "-", "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
        input=np.ascontiguousarray(x, np.float32).tobytes(), capture_output=True, check=True).stderr.decode()
    m = re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", out, re.M)
    return float(m[-1]) if m else -70.0


def max_rms(x, win=0.05):
    m = x.mean(axis=1)
    w = int(win * SR)
    if len(m) < w:
        return db(np.sqrt((m ** 2).mean()))
    c = np.cumsum(np.concatenate([[0], m.astype(np.float64) ** 2]))
    return db(np.sqrt((c[w:] - c[:-w]).max() / w))


def limit(x, ceiling_db=CEILING_DB):
    """ffmpeg lookahead limiter, delay compensated, no auto make-up."""
    out = subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[1]), "-i", "-",
         "-af", f"alimiter=limit={10 ** (ceiling_db / 20):.5f}:attack=1.5:release=200:level=false:latency=true",
         "-f", "f32le", "-"],
        input=np.ascontiguousarray(x, np.float32).tobytes(), capture_output=True, check=True).stdout
    y = np.frombuffer(out, np.float32).reshape(-1, x.shape[1]).copy()
    y = y[: len(x)] if len(y) >= len(x) else np.pad(y, ((0, len(x) - len(y)), (0, 0)))
    p = np.abs(y).max()
    return y * min(1.0, 10 ** (ceiling_db / 20) / p) if p else y


def master(x, kind):
    """Bring to the loudness target with gain, then limit. The limiter never takes off more
    than MAX_LIMIT_DB, so transients keep their snap; quieter than target is accepted then."""
    x = normalise(x, CEILING_DB)
    loud = max_rms(x) if kind == "oneshot" else lufs(x)
    gain = min(LOUD_TARGET[kind] - loud, MAX_LIMIT_DB[kind])
    if gain <= 0:
        return x
    y = limit(x * 10 ** (gain / 20))
    LAST["reduction_db"] = max_reduction(x * 10 ** (gain / 20), y)
    return y


LAST = {}      # side results of master(): largest limiter reduction in dB


def max_reduction(pre, post, win=0.05):
    """Largest drop in 50 ms RMS between the signal before and after the limiter, in dB."""
    w = int(win * SR)
    n = min(len(pre), len(post)) // w * w
    if n == 0:
        return 0.0
    a = np.sqrt((pre[:n].mean(axis=1).reshape(-1, w).astype(np.float64) ** 2).mean(axis=1))
    b = np.sqrt((post[:n].mean(axis=1).reshape(-1, w).astype(np.float64) ** 2).mean(axis=1))
    ok = a > 1e-4
    return float((20 * np.log10(a[ok] / np.maximum(b[ok], 1e-9))).max()) if ok.any() else 0.0


def true_peak(x):
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[1]),
         "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"],
        input=np.ascontiguousarray(x, np.float32).tobytes(), capture_output=True, check=True).stderr.decode()
    m = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", out)
    return float(m[-1]) if m else 0.0


def gates(label, x, reduction=None, stem_sum=None, crest_range=(9.0, 15.0)):
    """Print a warning for each check that fails (limits from HANDOVER fix plan item 6).
    Crest range comes from the three reference songs (10.6 to 14.0 dB), with some margin."""
    bad = []
    tp = true_peak(x)
    if tp > -1.0:
        bad.append(f"true peak {tp:+.2f} dBTP (limit -1)")
    if np.abs(x).max() >= 1.0:
        bad.append("samples at or above 0 dBFS")
    if reduction is not None and reduction > 3.0:
        bad.append(f"limiter took off {reduction:.1f} dB (limit 3)")
    if stem_sum is not None and stem_sum > -0.995:     # stems are scaled to exactly -1.00
        bad.append(f"stem sum peaks at {stem_sum:+.2f} dBFS (limit -1)")
    if crest_range:
        rms = 20 * np.log10(max(float(np.sqrt((x.astype(np.float64) ** 2).mean())), 1e-9))
        crest = db(np.abs(x).max()) - rms
        if not crest_range[0] <= crest <= crest_range[1]:
            bad.append(f"crest {crest:.1f} dB outside {crest_range[0]:g} to {crest_range[1]:g}")
    for b in bad:
        print(f"GATE FAIL {label}: {b}", file=sys.stderr)
    if not bad:
        print(f"gates ok {label}: true peak {tp:+.2f} dBTP", file=sys.stderr)
    return bad


def maybe_mono(x):
    """Collapse to mono when L and R are the same to within -60 dB (saves pool RAM)."""
    if x.shape[1] == 2:
        side = np.abs(x[:, 0] - x[:, 1]).max()
        if db(side) - db(np.abs(x).max()) < -60:
            return x.mean(axis=1, keepdims=True)
    return x


# ---------- one-shots ----------

def onsets(path):
    """Hit times in seconds: peaks of full-band spectral flux, at least 80 ms apart."""
    o, _, fps = onset_env(path)
    if o.max() == 0:
        return [0.0]
    gap, thr = int(0.08 * fps), 0.15 * o.max()
    peaks = [i for i in range(1, len(o) - 1) if o[i] > thr and o[i] >= o[i - 1] and o[i] >= o[i + 1]]
    keep = []
    for i in sorted(peaks, key=lambda i: -o[i]):         # strongest first, enforce spacing
        if all(abs(i - j) >= gap for j in keep):
            keep.append(i)
    # keep only real hits: the level must jump at least 6 dB (sustained low sounds ripple
    # at a steady rate in the flux without any new attack)
    x = load(path).mean(axis=1)
    w = int(0.02 * SR)

    def rise(t):
        i = int(t * SR)
        before = x[max(0, i - w - int(0.005 * SR)): max(0, i - int(0.005 * SR))]
        after = x[i: i + 2 * w]
        rb = np.sqrt((before ** 2).mean()) if len(before) else 0.0
        ra = np.sqrt((after ** 2).mean()) if len(after) else 0.0
        return db(ra) - db(rb)

    hits = [i / fps for i in sorted(keep) if rise(i / fps) >= 6]
    # a clip of a few frames can have no interior flux peak at all (found 2026-11-05 on 75 ms hits)
    return hits or ([min(keep) / fps] if keep else [0.0])


def prep_oneshot(src, dst, hit=True, start_db=-50, tail_db=-30, fade_ms=15, force_mono=False, gain_db=0.0):
    """hit=True: split the clip at each hit and keep the loudest one (Stable Audio often plays
    a hit several times). Then trim before the attack, cut the tail where the 10 ms RMS falls
    tail_db below the loudest 10 ms, fade out, normalise to -1 dBFS."""
    x = load(src)
    if np.abs(x).max() == 0:
        raise SystemExit(f"{src}: silent")
    if hit:
        ts = onsets(src)
        bounds = [max(0, int((t - 0.02) * SR)) for t in ts]
        if bounds[0] < int(0.1 * SR):
            bounds[0] = 0                        # first hit sits at the start: include its front
        else:
            bounds.insert(0, 0)                  # a hit right at the start has no rise to detect
        bounds.append(len(x))
        ts = bounds[:-1]
        segs = [(bounds[i], bounds[i + 1]) for i in range(len(ts)) if bounds[i + 1] > bounds[i]]
        loud = [np.abs(x[a:b]).max() for a, b in segs]
        top = max(loud)
        a, b = next(sg for sg, l in zip(segs, loud) if l >= top * 10 ** (-1 / 20))  # earliest within 1 dB
        x = x[a:b]
    env = np.abs(x).max(axis=1)
    a = max(0, int(np.argmax(env > env.max() * 10 ** (start_db / 20))) - int(0.002 * SR))
    x = x[a:]
    w = int(0.01 * SR)
    m = x.mean(axis=1)[: len(x) // w * w].reshape(-1, w)
    rms = np.sqrt((m ** 2).mean(axis=1))
    if len(rms):
        peak = int(rms.argmax())
        below = np.nonzero(rms[peak:] < rms.max() * 10 ** (tail_db / 20))[0]
        end = (peak + below[0]) * w if len(below) else len(x)
        x = x[: end + int(fade_ms / 1000 * SR)]
    n = min(len(x), int(fade_ms / 1000 * SR))
    x[-n:] *= np.linspace(1, 0, n, dtype=np.float32)[:, None] ** 2
    x = maybe_mono(master(x, "oneshot" if hit else "texture"))
    if force_mono and x.shape[1] == 2:      # drum sets: factory kits are mono; a stereo kit failed to load (2026-11-01)
        x = x.mean(axis=1, keepdims=True)
    if gain_db:
        x = x * 10 ** (gain_db / 20)
    save(dst, x)
    return {"seconds": round(len(x) / SR, 3), "channels": x.shape[1], "rms50_dbfs": float(round(max_rms(x), 1))}


# ---------- tempo ----------

def onset_env(path, sr=22050, n=1024, hop=256, low_hz=200):
    """Spectral flux: full band (for tempo) and below low_hz (for the kick, used for phase)."""
    return flux_env(load(path, sr=sr, mono=True)[:, 0], sr, n, hop, low_hz)


def flux_env(x, sr=22050, n=1024, hop=256, low_hz=200):
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    mag = np.log1p(100 * np.abs(np.fft.rfft(frames, axis=1)))
    d = np.maximum(np.diff(mag, axis=0), 0)
    nlow = max(2, int(low_hz * n / sr))
    full, low = d.sum(axis=1), d[:, 1:nlow].sum(axis=1)
    pad = lambda e: np.concatenate([[0], np.maximum(e - e.mean(), 0)])   # index = frame start
    return pad(full), pad(low), sr / hop


def measure_bpm(path, target):
    """Tempo within 12% of `target`, and the rough time of the first beat."""
    o, low, fps = onset_env(path)
    f = np.fft.rfft(o, 2 * len(o))
    ac = np.fft.irfft(f * np.conj(f))[: len(o)]

    def score(bpm):
        lag = 60 * fps / bpm
        ks = np.arange(1, 33) * lag             # up to 32 beats: long lags pin the tempo finely
        ks = ks[ks < len(ac) - 1]
        return np.interp(ks, np.arange(len(ac)), ac).sum()

    # Search only near the target: the prompt asks for it, and a wide search locks onto
    # 3:4 and 2:3 relations when hats play 16ths.
    fine = np.arange(target * 0.88, target * 1.12, 0.01)
    bpm = float(fine[np.argmax([score(b) for b in fine])])
    if not target * 0.885 < bpm < target * 1.115:
        print(f"warning: {path}: tempo is not near {target:g} BPM (best guess {bpm:.1f}); "
              "the loop may not line up", file=sys.stderr)
    # beat phase: comb over the first 8 beats. Prefer the low band (kick) when it pulses
    # clearly on the beat, else use the full band.
    period = 60 * fps / bpm
    idx = lambda p: np.round(p + np.arange(8) * period).astype(int)
    ok = [p for p in np.arange(0, period, 0.25) if idx(p)[-1] < len(o)]
    if not ok:
        return bpm, 0.0

    def best_phase(env):
        sc = np.array([env[idx(p)].sum() for p in ok])
        return ok[int(sc.argmax())], sc.max() / (sc.mean() + 1e-9)

    p_low, contrast = best_phase(low)
    env, phase = (low, p_low) if contrast > 2 else (o, best_phase(o)[0])
    # the comb may start in leading silence: begin at the first beat that has a hit
    beats = idx(phase)
    win = lambda b: env[max(0, b - 2): b + 3].max()
    vals = np.array([win(b) for b in beats])
    first = beats[int(np.argmax(vals >= 0.25 * vals.max()))]
    return bpm, first / fps


def band_db(m, sr, edges=(0, 150, 800, 4000, 24000)):
    """Log energy per band of a mono block."""
    X = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2
    f = np.fft.rfftfreq(len(m), 1 / sr)
    return np.array([10 * np.log10(X[(f >= lo) & (f < hi)].sum() + 1e-12) for lo, hi in zip(edges, edges[1:])])


def song_grid(x, bpm, phrase_bars=8):
    """Beat grid for a whole song already at bpm (48 kHz). Folds the onset envelope over the
    whole track (an intro without drums does not decide it), snaps to the real attacks, then
    picks the downbeat and the phrase start where the sound changes most.
    Returns (first beat sample, downbeat 0-3, phrase offset in bars, per-beat band energies)."""
    m22 = load_array(x, 22050)
    full, low, fps = flux_env(m22, hop=128)
    period = 60 * fps / bpm
    ks = np.arange(int((len(full) - 1) / period))
    phases = np.arange(0, period, 0.25)

    def fold(env):
        sc = np.array([env[np.round(p + ks * period).astype(int)].sum() for p in phases])
        return phases[int(sc.argmax())], sc.max() / (sc.mean() + 1e-9)

    beat = 60 / bpm * SR
    p, contrast = fold(low)
    if contrast > 2:
        # a kick is there: rough position from the percussive low band (not the offbeat bass),
        # then the steepest rise of the folded kick-band envelope just before it
        est = kick_phase(x, bpm) % beat
        b0 = refine_attack(x, bpm, est) - 0.002 * SR     # attack half-way up the rise: 2 ms pre-roll
    else:
        b0 = fold(full)[0] / fps * SR
    while b0 < 0:
        b0 += beat
    nb = int((len(x) - b0) // beat)
    mono = x.mean(axis=1)
    feats = np.array([band_db(mono[int(b0 + k * beat): int(b0 + (k + 1) * beat)], SR) for k in range(nb)])
    nov = np.r_[0, np.linalg.norm(np.diff(feats, axis=0), axis=1)]
    bt = beat_this_downbeat(x, b0, bpm)
    down = bt if bt is not None else int(np.argmax([nov[j::4].sum() for j in range(4)]))
    bars = feats[down: down + (nb - down) // 4 * 4].reshape(-1, 4, feats.shape[1]).mean(axis=1)
    bnov = np.r_[0, np.linalg.norm(np.diff(bars, axis=0), axis=1)]
    phrase = int(np.argmax([bnov[o::phrase_bars].sum() for o in range(phrase_bars)]))
    return int(round(b0)), down, phrase, feats


def beat_this_downbeat(x, b0, bpm):
    """Which beat of my grid (0-3, counted from b0) is the downbeat, by majority vote of Beat This!
    (CPJKU, MIT) downbeats. Its times are on a 20 ms frame grid, so it only decides the bar
    position; b0 itself stays from the kick. My own novelty-based guess put song 1's bars on
    beat 3 (2026-11-01). Returns None if Beat This! is not installed or finds no downbeats."""
    exe = ANALYSIS / "beat_this"
    if not exe.exists():
        return None
    with tempfile.TemporaryDirectory() as d:
        wav, out = Path(d) / "song.wav", Path(d) / "song.beats"
        save(wav, x)
        subprocess.run([str(exe), str(wav), "-o", str(out)], check=True, capture_output=True)
        rows = np.loadtxt(out, ndmin=2)
    down = rows[rows[:, 1] == 1, 0] * SR
    if not len(down):
        return None
    beat = 60 / bpm * SR
    slots = np.round((down - b0) / beat).astype(int) % 4
    return int(np.bincount(slots, minlength=4).argmax())


def phrase_starts(bars_feat, lengths=(2, 4, 8, 16, 24, 32)):
    """Bar indices where a new part starts. Dynamic programming over part lengths of 2, 4, 8,
    16, 24 or 32 bars: each boundary scores its bar-to-bar change minus a penalty, multiples
    of 8 get a bonus and 2-bar parts a malus, so only a strong break becomes a 2-bar part.
    AI songs shift phrases by 2 bars (the first ACE-Step song did after a break), and the
    hats dropping out every few bars in an intro should not cut it into odd lengths."""
    nov = np.r_[0, np.linalg.norm(np.diff(bars_feat, axis=0), axis=1)]
    n = len(nov)
    med = np.median(nov)
    lam = med + np.median(np.abs(nov - med))

    def bonus(L):
        return 0.3 * lam if L % 8 == 0 else (-0.8 * lam if L == 2 else 0.0)

    best = np.full(n + 1, -np.inf)
    back = np.zeros(n + 1, dtype=int)
    best[0] = 0.0
    for j in range(1, n + 1):
        ends = range(1, 33) if j == n else lengths            # the last part may be any length
        for L in ends:
            i = j - L
            if i < 0 or best[i] == -np.inf:
                continue
            sc = best[i] + (nov[j] - lam if j < n else 0.0) + bonus(L)
            if sc > best[j]:
                best[j], back[j] = sc, i
    out, j = [], n
    while j > 0:
        j = back[j]
        out.append(j)
    return sorted(out)


def kick_phase(x, bpm, sr=22050, n=2048, hop=128, L=17):
    """Where in the beat the kick sits, in samples. Deep house often has an offbeat bassline
    that is louder in the low end than the kick, so a plain low-band fold locks onto the bass.
    Split the low spectrum into percussive and harmonic parts (median filtering across
    frequency vs time), fold the percussive 30-150 Hz energy over every beat and take its peak.
    The peak sits about 9 ms after the attack (measured on a synthetic kick, 2026-11-01)."""
    from numpy.lib.stride_tricks import sliding_window_view as sw
    m = load_array(x, sr)
    S = np.abs(np.fft.rfft(sw(m, n)[::hop] * np.hanning(n), axis=1)).astype(np.float32)
    fq = np.fft.rfftfreq(n, 1 / sr)
    S, fq = S[:, fq < 400], fq[fq < 400]
    H = np.median(sw(np.pad(S, ((L // 2, L // 2), (0, 0)), mode="edge"), L, axis=0), axis=-1)
    P = np.median(sw(np.pad(S, ((0, 0), (L // 2, L // 2)), mode="edge"), L, axis=1), axis=-1)
    e = (S * P ** 2 / (P ** 2 + H ** 2 + 1e-12))[:, (fq >= 30) & (fq < 150)].sum(axis=1)
    fps = sr / hop
    beat = 60 / bpm * fps
    nb = 96
    pos = (((np.arange(len(e)) + n / 2 / hop) % beat) / beat * nb).astype(int)
    prof = np.bincount(pos, weights=e, minlength=nb)[:nb] / np.maximum(np.bincount(pos, minlength=nb)[:nb], 1)
    return (prof.argmax() + 0.5) / nb * 60 / bpm * SR - 0.009 * SR


def refine_attack(x, bpm, est, lo=40, hi=200, before=0.04, after=0.01, res_ms=0.5):
    """Exact kick attack near est (samples, within one beat): band-pass the kick range, fold its
    amplitude envelope over every beat at res_ms resolution, take the steepest rise in
    [est - before, est + after]. Works in full mixes where per-hit snapping does not."""
    m = x.mean(axis=1).astype(np.float64)
    F = np.fft.rfft(m)
    f = np.fft.rfftfreq(len(m), 1 / SR)
    F[(f < lo) | (f > hi)] = 0
    env = np.abs(np.fft.irfft(F, len(m)))
    k = int(0.001 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    beat = 60 / bpm * SR
    step = res_ms / 1000 * SR
    nbins = int(beat / step)
    pos = ((np.arange(len(env)) % beat) / step).astype(int) % nbins
    prof = np.bincount(pos, weights=env, minlength=nbins)[:nbins] / np.bincount(pos, minlength=nbins)[:nbins]
    rise = np.roll(prof, -2) - np.roll(prof, 2)                 # slope over 2 ms
    lo_i, hi_i = int((est - before * SR) / step), int((est + after * SR) / step)
    idx = [i % nbins for i in range(lo_i, hi_i + 1)]
    return max(idx, key=lambda i: rise[i]) * step


def load_array(x, sr):
    """Resample a 48 kHz float array to mono at sr through ffmpeg."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[1]), "-i", "-",
         "-ac", "1", "-af", f"aresample={sr}:resampler=soxr", "-f", "f32le", "-"],
        input=np.ascontiguousarray(x, np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def snap_onset(x, t, win=0.05, lp_ms=2.0):
    """Move t (seconds) to the actual attack nearby: first rise past 20% of the local peak."""
    m = x.mean(axis=1)
    k = max(1, int(lp_ms / 1000 * SR))
    lo, hi = max(0, int((t - win) * SR)), min(len(m), int((t + win) * SR))
    e = np.convolve(np.abs(m[lo:hi]), np.ones(k) / k, mode="same")
    if len(e) == 0 or e.max() == 0:
        return int(t * SR)
    i = int(np.argmax(e > 0.2 * e.max()))
    return max(0, lo + i - int(0.001 * SR))      # keep 1 ms before the attack


def lock(src, bpm, scratch, tolerance=0.0002):
    """Stretch src to exactly bpm and find its first beat. Returns (audio at 48 kHz, first-beat
    sample, measured bpm, time ratio)."""
    measured, first_beat = measure_bpm(src, bpm)
    ratio = measured / bpm                      # time ratio: a slow source (<1) gets shorter
    scratch.parent.mkdir(parents=True, exist_ok=True)
    if abs(ratio - 1) > tolerance:
        # Rubber Band R2 (no -3, which dulled 1-4 kHz) fed a float WAV, so it writes float, not 16-bit
        fin = scratch.with_suffix(".in.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-c:a", "pcm_f32le", str(fin)], check=True)
        subprocess.run(["rubberband", "-q", "-t", f"{ratio:.6f}", str(fin), str(scratch)],
                       check=True, capture_output=True)
        fin.unlink()
        first_beat *= ratio
        x = load(scratch)
        scratch.unlink()
        ratio_used = ratio
    else:
        # within 1%: leave the audio alone. Set the project to the measured tempo instead.
        x = load(src)
        ratio_used = 1.0
        if abs(ratio - 1) > 0.0002:
            print(f"note: measured {measured:.2f} BPM, target {bpm:g}; not stretched (within 1%)", file=sys.stderr)
    return x, snap_onset(x, first_beat), measured, ratio_used


def prep_loop(src, dst, bpm, bars, fade_ms=1.0):
    x, a, measured, ratio = lock(src, bpm, dst.with_suffix(".stretch.wav"))
    n = round(bars * 4 * 60 / bpm * SR)
    if a + n > len(x):                          # step back whole beats until it fits
        a -= int(np.ceil((a + n - len(x)) / (60 / bpm * SR))) * round(60 / bpm * SR)
    if a < 0 or len(x) < n:
        raise SystemExit(f"{src}: too short for {bars} bars at {bpm:g} BPM; generate longer")
    x = x[a:a + n]
    k = int(fade_ms / 1000 * SR)
    x[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]
    x = maybe_mono(master(x, "loop"))
    save(dst, x)
    return {"measured_bpm": round(measured, 2), "stretch": round(ratio, 4), "samples": n,
            "lufs": float(round(lufs(x), 1))}


def tag_wav(path, bpm, key=None, title=None):
    """Append an ID3v2.3 chunk ('id3 ') with BPM (TBPM), key (TKEY) and title to a WAV, so DJ
    software (Mixxx, Traktor) reads them. The audio data is not touched."""
    def frame(fid, text):
        body = b"\x00" + text.encode("latin-1", "replace")
        return fid.encode() + len(body).to_bytes(4, "big") + b"\x00\x00" + body
    frames = frame("TBPM", f"{bpm:.2f}")
    if key:
        frames += frame("TKEY", key)
    if title:
        frames += frame("TIT2", title)
    n = len(frames)
    size = bytes([(n >> 21) & 127, (n >> 14) & 127, (n >> 7) & 127, n & 127])    # syncsafe
    tag = b"ID3\x03\x00\x00" + size + frames
    chunk = b"id3 " + len(tag).to_bytes(4, "little") + tag + (b"\x00" if len(tag) % 2 else b"")
    data = Path(path).read_bytes()
    if data[:4] != b"RIFF" or b"id3 " in data[12:]:
        return
    out = data + chunk
    out = out[:4] + (len(out) - 8).to_bytes(4, "little") + out[8:]
    Path(path).write_bytes(out)


def key_camelot(key):
    m = {"A minor": "8A", "E minor": "9A", "B minor": "10A", "F# minor": "11A", "C# minor": "12A",
         "G# minor": "1A", "D# minor": "2A", "A# minor": "3A", "F minor": "4A", "C minor": "5A",
         "G minor": "6A", "D minor": "7A"}
    return m.get(key, "")


def prep_song(src, folder, stem, bpm, bars, fade_ms=1.0, key=None):
    """Lock a whole song to bpm, master it once (so sections keep their relative level), find the
    beat grid over the whole track and write the full song from the first downbeat. Then cut it
    into parts at the song's own phrase starts; parts longer than `bars` are split every `bars`
    bars from the part start, and a remainder of 2 bars or more is kept as its own section."""
    x, _, measured, ratio = lock(src, bpm, folder / f"{stem}.stretch.wav", tolerance=0.01)
    if ratio == 1.0:             # not stretched: the audio keeps its own tempo, so the grid must too
        bpm = measured
    x = master(x, "song")
    gates(stem, x, reduction=LAST.get("reduction_db"))
    b0, down, _, feats = song_grid(x, bpm, bars)
    beat = 60 / bpm * SR
    x = x[int(round(b0 + down * beat)):]
    full = folder / f"{stem}_full.wav"
    save(full, x)
    tag_wav(full, bpm, key, stem)
    f = feats[down:]
    nbar = len(f) // 4
    barf = f[: nbar * 4].reshape(nbar, 4, -1).mean(axis=1)
    starts = phrase_starts(barf) + [nbar]
    k = int(fade_ms / 1000 * SR)
    secs, plan, cues = [], [], []
    for s0, s1 in zip(starts, starts[1:]):
        b = s0
        while b < s1:
            length = min(bars, s1 - b)
            if length >= 2:
                plan.append((b, length))
            elif plan:                              # a single leftover bar joins the previous piece
                pb, pl = plan[-1]
                plan[-1] = (pb, pl + length)
            b += length
    for i, (b, length) in enumerate(plan, 1):
        a = int(round(b * 4 * beat))
        n = int(round(length * 4 * beat))
        y = x[a:a + n].copy()
        if len(y) < n or max_rms(y) < -45:
            continue
        y[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]
        name = f"{stem}_s{i:02d}_bar{b + 1:03d}_{length}b.wav"
        save(folder / name, y)
        tag_wav(folder / name, bpm, key, name[:-4])
        secs.append(folder / name)
        cues.append(f"{b + 1:4d}  {length:2d}  {a / SR:8.3f}  {name}")
    (folder / f"{stem}_cues.txt").write_text(
        f"{stem}: {bpm:.2f} BPM" + (f", {key} ({key_camelot(key)})" if key else "") +
        "\nFirst kick is at 0.000 s in the _full.wav. Sections of the full file:\n"
        " bar  len  start_s  file\n" + "\n".join(cues) + "\n")
    return full, secs, {"measured_bpm": round(measured, 2), "stretch": round(ratio, 4),
                        "lufs": float(round(lufs(x), 1)), "minutes": round(len(x) / SR / 60, 2),
                        "downbeat": down, "part_starts_bar": [int(s) + 1 for s in starts[:-1]],
                        "sections": len(secs)}


# ---------- generation ----------

def slug(text, n=20):
    text = re.sub(r"^\s*TrackType:\s*\w+\.?\s*", "", text)     # drop the Stable Audio tag
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:n].rstrip("-") or "x"


# Output layout (migrated 2026-11-01 by tools/migrate_out_2026_11_01.py, see docs/library-system.md section 1):
#   songs/<song>/            master, sections, cues; song = <bpm>_<key>_<name>_<NN>
#   songs/<song>/stems/      vocals, drums, bass, other
#   kit/drumsets/<kit>/      .eldrum and its 8 WAVs (folder name fixed by the .eldrum paths)
#   kit/oneshots/<role>/     one-shots by role
#   loops/<role>/            tempo-locked loops by role
#   textures/                whole clips
#   raw/<batch>/             generation output and separator work; never pushed; batch = date
def batch():
    return datetime.date.today().isoformat()


def raw_dir():
    return OUT / "raw" / batch()


def song_dir(stem):
    return OUT / "songs" / stem


def drumset_dir(name):
    return OUT / "kit" / "drumsets" / name


def oneshot_dir(role):
    return OUT / "kit" / "oneshots" / (role or "misc")


def loop_dir(role):
    return OUT / "loops" / (role or "misc")


def texture_dir():
    return OUT / "textures"


def role_of(text, kind):
    """Role guess as lib_sync makes it, so the folder and the library row agree; 'misc' when nothing matches."""
    if kind == "loop":      # a groove prompt names its kick; call it a drum loop
        return (guess_words(text, [w for w in ROLE_WORDS if w[1] == "drum"])
                or guess_words(text, ROLE_WORDS) or "misc")
    return guess_words(text, ROLE_WORDS) or "misc"


def log(entry):
    OUT.mkdir(parents=True, exist_ok=True)
    entry["time"] = datetime.datetime.now().isoformat(timespec="seconds")
    with open(OUT / "log.jsonl", "a") as f:
        f.write(json.dumps(entry) + "\n")


def next_free(folder, stem):
    i = 1
    while (folder / f"{stem}_{i:02d}.wav").exists():
        i += 1
    return folder / f"{stem}_{i:02d}.wav"


def generate(model, prompt, seconds, n, seed, steps, neg, name=None):
    """prompt may be a list: one prompt per batch item (then n = len(prompt))."""
    raw = raw_dir()
    raw.mkdir(parents=True, exist_ok=True)
    prompts = prompt if isinstance(prompt, list) else [prompt]
    n = len(prompts) if len(prompts) > 1 else n
    base = raw / f"{name or slug(prompts[0])}_{seed}"
    cmd = ["uv", "run", "--project", str(SA3), "stable-audio", "--model", model,
           "-p", *prompts, "--duration", f"{seconds:.3f}", "--batch-size", str(n),
           "--seed", str(seed), "--steps", str(steps), "-o", f"{base}.wav"]
    if neg:
        cmd += ["--negative-prompt", neg]
    subprocess.run(cmd, check=True)
    return [Path(f"{base}_{i}.wav") if n > 1 else Path(f"{base}.wav") for i in range(n)]


def cmd_sfx(a):
    seed = a.seed if a.seed >= 0 else random.randrange(2**31)
    # Stable Audio 3 small makes noise or misplaced hits below about 3 s (tested 2026-11-01)
    # the prompting guide (vendor/stable-audio-3/docs/guides/prompting.md) recommends this tag
    prompt = f"TrackType: SFX. {a.prompt}" + ("" if a.texture else ". One single hit, then silence.")
    files = generate(a.model, prompt, max(3.0, a.dur), a.n, seed, a.steps, a.neg)
    folder = texture_dir() if a.texture else oneshot_dir(role_of(a.prompt, "oneshot"))
    for i, f in enumerate(files):
        dst = next_free(folder, slug(a.prompt))
        info = prep_oneshot(f, dst, hit=not a.texture, tail_db=-60 if a.texture else a.tail)
        log({"kind": "texture" if a.texture else "oneshot", "model": a.model, "prompt": prompt, "seed": seed,
             "batch_index": i, "raw": str(f), "file": str(dst), **info})
        print(f"{dst.relative_to(OUT)}  {info}")


def cmd_loop(a):
    seed = a.seed if a.seed >= 0 else random.randrange(2**31)
    bar = 4 * 60 / a.bpm
    prompt = f"{a.prompt}, {a.bpm:g} BPM"
    files = generate(a.model, prompt, bar * (a.bars + 1), a.n, seed, a.steps, a.neg)
    folder = loop_dir(role_of(a.prompt, "loop"))
    for i, f in enumerate(files):
        dst = next_free(folder, f"{a.bpm:g}_{a.bars}b_{slug(a.prompt, 16)}")
        info = prep_loop(f, dst, a.bpm, a.bars)
        log({"kind": "loop", "model": a.model, "prompt": prompt, "seed": seed, "batch_index": i,
             "bpm": a.bpm, "bars": a.bars, "raw": str(f), "file": str(dst), **info})
        print(f"{dst.relative_to(OUT)}  {info}")


def cmd_prep(a):
    for src in map(Path, a.files):
        if a.kind == "song":
            kt = key_tag(a.key) if a.key else "x"
            base = src.stem.removeprefix(f"{a.bpm:g}_{kt}_")    # an eval take is already named <bpm>_<key>_<name>
            stem = f"{a.bpm:g}_{kt}_{slug(base, 16)}"
            dst, secs, info = prep_song(src, song_dir(stem), stem, a.bpm, a.cut, key=a.key)
            info["sections"] = [str(p) for p in secs]
        elif a.kind == "oneshot":
            dst = next_free(oneshot_dir(role_of(src.stem, "oneshot")), slug(src.stem))
            info = prep_oneshot(src, dst, hit=not a.whole)
        else:
            dst = next_free(loop_dir(role_of(src.stem, "loop")), f"{a.bpm:g}_{a.bars}b_{slug(src.stem, 16)}")
            info = prep_loop(src, dst, a.bpm, a.bars)
        log({"kind": a.kind, "source": str(src.resolve()), "file": str(dst),
             "bpm": a.bpm, "bars": a.bars, **info})
        print(f"{dst.relative_to(OUT)}  {info}")


def toml_str(v):
    return json.dumps(v, ensure_ascii=False)        # a JSON string is a valid TOML basic string


def key_tag(key):
    m = re.fullmatch(r"([A-G])([#b]?) (major|minor)", key.strip())
    if not m:
        raise SystemExit('--key must look like "A minor", "F# minor" or "Bb major"')
    return m.group(1) + m.group(2).replace("#", "s") + ("m" if m.group(3) == "minor" else "")


SONG_PRESET_TVAI = {"model", "vae", "lm"}
SONG_OWNED_KEYS = {"task_type", "caption", "lyrics", "instrumental", "vocal_language", "bpm", "keyscale",
                   "timesignature", "duration", "batch_size", "use_random_seed", "seeds", "save_dir",
                   "audio_codes", "config_path", "lm_model_path"}


def load_song_preset(path):
    """A song preset (specs/song/*.toml, docs/song-generation-reference.md): [tvai] model, vae, lm and [ace]
    ACE-Step config keys. Returns {"tvai": {...}, "ace": {...}}; no path gives empty tables."""
    if not path:
        return {"tvai": {}, "ace": {}}
    import tomllib
    p = Path(path)
    try:
        spec = tomllib.loads(p.read_text())
    except (OSError, tomllib.TOMLDecodeError) as e:
        raise SystemExit(f"--preset {p}: {e}")
    unknown = set(spec) - {"tvai", "ace", "about"}
    bad = set(spec.get("tvai", {})) - SONG_PRESET_TVAI
    if unknown or bad:
        raise SystemExit(f"--preset {p}: unknown {'tables' if unknown else '[tvai] keys'} "
                         f"{', '.join(sorted(unknown or bad))}")
    if spec.get("tvai", {}).get("model") not in (None, "turbo", "sft"):
        raise SystemExit(f"--preset {p}: model must be turbo or sft")
    return {"tvai": dict(spec.get("tvai", {})), "ace": dict(spec.get("ace", {})), "path": str(p)}


def ace_cli_keys():
    """Config keys that ACE-Step's cli.py really reads (args.<key> or "<key>" in its source)."""
    src = (ACE / "cli.py").read_text()
    return set(re.findall(r"args\.(\w+)", src)) | set(re.findall(r'"(\w+)"\s*:', src))


SONG_BARS = 128        # default song length in bars (16 phrases of 8)
SONG_SPARE_BARS = 4    # asked for on top, eaten by the tempo lock and the cut to the first downbeat


def song_minutes(bars, bpm):
    """Minutes ACE-Step must render for `bars` bars of 4/4 at `bpm`, plus SONG_SPARE_BARS."""
    return (bars + SONG_SPARE_BARS) * 4 / bpm


def cmd_song(a):
    """Full song with ACE-Step 1.5 (vendor/ACE-Step-1.5, driven by its cli.py + a .toml config)."""
    if not (ACE / ".venv").exists():
        raise SystemExit("ACE-Step is not installed: cd vendor/ACE-Step-1.5 && uv sync")
    if (ACE / "instruction.txt").exists():   # cli.py would use it instead of our caption
        raise SystemExit(f"Remove {ACE / 'instruction.txt'} first (left over from the wizard).")
    preset = load_song_preset(getattr(a, "preset", None))
    # Flags given on the command line win over the preset, the preset over the built-in defaults.
    for k, default in (("model", "turbo"), ("vae", None), ("lm", "acestep-5Hz-lm-0.6B")):
        if getattr(a, k, None) is None:
            setattr(a, k, preset["tvai"].get(k, default))
    # Length (2026-11-06): from bars unless --min is given. ACE-Step renders exactly the duration asked for
    # (cli.py lets the LM choose only when duration <= 0), and the Tonverk works in bars, so ask for a bar count
    # plus SONG_SPARE_BARS: ACE-Step drifts off the BPM (123.04 for 122) and `prep song` trims up to the first
    # downbeat, so the spare keeps the wanted bars after the tempo lock and cut.
    if getattr(a, "min", None) is None:
        bars = SONG_BARS if getattr(a, "bars", None) is None else a.bars
        if bars < 1:
            raise SystemExit("--bars must be at least 1")
        a.min = song_minutes(bars, a.bpm)
        print(f"Length: {bars} bars + {SONG_SPARE_BARS} spare at {a.bpm:g} BPM = {a.min * 60:.1f} s")
    elif getattr(a, "bars", None):
        raise SystemExit("give --bars or --min, not both")
    # LoRA (B9, 2026-11-06): tools/ace_cli_codes.py loads it into the DiT when TVAI_LORA is set. Checked here,
    # before ACE-Step starts, so a wrong path costs nothing; a stray TVAI_LORA in the shell never reaches a run.
    lora = getattr(a, "lora", None)
    lora_scale = getattr(a, "lora_scale", None)
    if lora is None and lora_scale is not None:
        raise SystemExit("--lora-scale only works with --lora")
    if lora is not None:
        lora = Path(lora).resolve()
        if not (lora / "adapter_model.safetensors").is_file() or not (lora / "adapter_config.json").is_file():
            raise SystemExit(f"--lora {lora}: no adapter_model.safetensors and adapter_config.json there "
                             "(give a Side-Step checkpoint folder, e.g. out/lora/house/train/checkpoints/epoch_50)")
        lora_scale = 1.0 if lora_scale is None else float(lora_scale)
        if lora_scale < 0:
            raise SystemExit("--lora-scale must be 0 or more")
    seed = a.seed if a.seed >= 0 else random.randrange(2**31)
    kt = key_tag(a.key)
    name = a.name or slug(a.caption, 16)
    raw = raw_dir() / f"ace_{name}_{seed}"
    raw.mkdir(parents=True, exist_ok=True)
    lyrics = "[Instrumental]" if a.instrumental else Path(a.lyrics).read_text() if a.lyrics else ""
    cfg = {
        "task_type": "text2music", "caption": a.caption, "lyrics": lyrics,
        "instrumental": a.instrumental, "vocal_language": "unknown" if a.instrumental else a.lang,
        "bpm": int(round(a.bpm)), "keyscale": a.key, "timesignature": "4",
        "duration": float(a.min * 60), "batch_size": a.n, "use_random_seed": False,
        "seeds": [seed + i for i in range(a.n)], "save_dir": str(raw),
        # User's ear on the settings test (2026-11-05, docs/ai-sound-and-mix-research.md section 8): no DCW sounds
        # better on turbo too (ACE-Step turns it on for turbo by default) and DCW on sft is 10-14 dB duller.
        # wav32 instead of ACE-Step's 16-bit wav. Both can be overridden with --ace.
        "dcw_enabled": False, "audio_format": "wav32",
        # 8 GB card with ~1.4 GB taken by the desktop: the 1.7B LM ran out of memory
        # (2026-11-01). ACE-Step's GPU guide recommends the 0.6B LM and offload for 8 GB.
        "lm_model_path": a.lm, "backend": "pt", "offload_to_cpu": True, "offload_dit_to_cpu": True,
    }
    if a.own_caption:
        # ACE-Step's docs say its LM rewrites the caption by default (use_cot_caption, docs/en/INFERENCE.md), but
        # this command always passes all four metas, so the LM skips that phase and the DiT gets the caption word
        # for word anyway (llm_inference.py:1424-1428; checked in the ANCIENT ECHO v3 logs, docs/findings.md
        # 2026-11-06). The flag only makes it explicit. The DiT prompt (instruction + caption + metas) is cut at 256
        # tokens (acestep/core/generation/handler/conditioning_text.py): keep the caption under about 190 tokens.
        cfg["use_cot_caption"] = False
    if a.model == "sft":       # untested on 8 GB; 50 steps, guidance about 7, shift 3.0 (HANDOVER item 4)
        cfg.update({"config_path": "acestep-v15-sft", "inference_steps": 50, "guidance_scale": 7.0, "shift": 3.0})
    # What decides the song, kept with the LM codes so `--codes` can refuse a run that would not be the same song.
    request = {"caption": a.caption, "lyrics": lyrics, "lang": a.lang, "instrumental": a.instrumental,
               "bpm": a.bpm, "key": a.key, "min": a.min, "model": a.model, "seed": seed}
    codes_from = getattr(a, "codes", None)
    caption_from = None
    if getattr(a, "codes_caption", False) and not codes_from:
        raise SystemExit("--codes-caption only works with --codes")
    if getattr(a, "codes_model", False) and not codes_from:
        raise SystemExit("--codes-model only works with --codes")
    model_from = None
    if codes_from:
        # Same song, other decoder: the LM is not seeded for one take (docs/data/agent-X-acestep-code-reuse.md, Q1),
        # so a second run only repeats the song when it reuses the first run's codes. With audio_codes set, cli.py
        # skips its LM pass (cli.py:1741-1744); thinking and the use_cot_* flags off keep the LM out of it entirely.
        kept = json.loads(Path(codes_from).read_text())
        if a.n != 1 or not isinstance(kept.get("audio_codes"), str):
            raise SystemExit("--codes needs -n 1 and a codes.json from a one-take run")
        # --codes-caption frees the caption only (caption A/B, docs/data/agent-Z-mix-clarity.md section 5): the LM
        # codes stay, so the DiT alone hears the new caption. Every other key must still match.
        free = {"caption"} if getattr(a, "codes_caption", False) else set()
        # --codes-model frees the DiT model only (B4, docs/song-generation-reference.md): both DiTs read the same
        # 5 Hz codes of the same LM, so a turbo scout can be decoded by sft. Whether it stays the same song is
        # measured by envelope correlation, not assumed.
        if getattr(a, "codes_model", False):
            free.add("model")
        diff = [k for k, v in request.items() if k not in free and kept.get("request", {}).get(k) != v]
        if diff:
            raise SystemExit(f"--codes: {codes_from} was made with other {', '.join(diff)}; pass the same values")
        if kept.get("request", {}).get("caption") != a.caption:
            caption_from = kept.get("request", {}).get("caption")
        if kept.get("request", {}).get("model") != a.model:
            model_from = kept.get("request", {}).get("model")
        cfg.update({"audio_codes": kept["audio_codes"], "thinking": False, "use_cot_metas": False,
                    "use_cot_caption": False, "use_cot_language": False})
    extra = dict(preset["ace"])              # preset first, then --ace on top
    for kv in getattr(a, "ace", None) or []:
        # Extra ACE-Step config keys (cli.py copies every TOML key onto its args), e.g. use_adg=true,
        # dcw_enabled=true, audio_format=wav. Values are JSON when they parse, else strings.
        k, sep, v = kv.partition("=")
        if not sep or not k.strip():
            raise SystemExit(f"--ace wants KEY=VALUE, got {kv!r}")
        try:
            extra[k.strip()] = json.loads(v)
        except ValueError:
            extra[k.strip()] = v
    # cli.py copies every TOML key onto its args but passes only some of them on to GenerationParams:
    # sampler_mode, velocity_norm_threshold, latent_shift, fade_in_duration, retake_variance and others are
    # dropped without a word (cli.py:1666-1710, checked 2026-11-06). An A/B on such a key would compare two
    # identical takes, so refuse it.
    # Keys tvai sets from its own arguments: a preset or --ace that changed them would make the log row and the
    # codes.json request describe another take than the one written (premortem 2026-11-06).
    owned = sorted(k for k in extra if k in SONG_OWNED_KEYS)
    if owned:
        raise SystemExit(f"{', '.join(owned)} come from tvai song's own arguments; set them there, not in "
                         "--preset or --ace")
    dropped = sorted(k for k in extra if k not in ace_cli_keys())
    if dropped:
        raise SystemExit(f"ACE-Step's cli.py ignores {', '.join(dropped)}; it would not change the take "
                         "(docs/song-generation-reference.md, section 4)")
    cfg.update(extra)
    env = {k: v for k, v in os.environ.items() if k not in ("TVAI_LORA", "TVAI_LORA_SCALE")}
    if lora is not None:
        env["TVAI_LORA"], env["TVAI_LORA_SCALE"] = str(lora), str(lora_scale)
    if getattr(a, "vae", None):
        # ACE-Step's VAE choice is an environment variable (docs/en/ALT_VAE.md): "official", "scragvae"
        # (downloaded on first use; approved by the user 2026-11-05) or an absolute path.
        env["ACESTEP_VAE_CHECKPOINT"] = a.vae
    conf = raw / "config.toml"
    conf.write_text("".join(f"{k} = {toml_str(v) if isinstance(v, str) else json.dumps(v)}\n"
                            for k, v in cfg.items()))
    print(f"ACE-Step: {a.n} x {a.min} min, {a.bpm:g} BPM, {a.key}, seed {seed}. First run downloads ~10 GB.")
    # cli.py writes its final prompt to instruction.txt and waits for Enter so it can be edited,
    # even with --config. Send Enter so it reads the draft back unchanged, then delete the file
    # so the next run does not reuse it.
    # cli.py runs through tools/ace_cli_codes.py, which keeps the LM's audio codes in <raw>/codes.json (2026-11-06).
    codes = raw / "codes.json"
    codes.unlink(missing_ok=True)          # never pair a new take with an older run's codes
    try:
        subprocess.run(["uv", "run", "--project", str(ACE), "python", str(ROOT / "tools" / "ace_cli_codes.py"),
                        str(codes), "--config", str(conf)],
                       cwd=ACE, check=True, input="\n" * 8, text=True, env=env)
    finally:
        (ACE / "instruction.txt").unlink(missing_ok=True)
    if codes.exists():
        kept = json.loads(codes.read_text())
        kept["request"] = request
        codes.write_text(json.dumps(kept, ensure_ascii=False))
    outs = sorted(p for p in raw.rglob("*.wav"))
    if not outs:
        raise SystemExit(f"ACE-Step wrote no WAV into {raw}")
    for i, src in enumerate(outs, 1):
        stem = f"{a.bpm:g}_{kt}_{name}_{i:02d}"
        if a.eval:
            # Full song for the user's listening test only (user rule, 2026-11-05: generate the full song,
            # the user evaluates it, and only then stems, sections and kits). ACE-Step's own output is kept
            # byte for byte: its only level step is a linear peak normalisation to -1 dBFS (inference.py,
            # normalization_db), so there is no tempo lock, loudness gain, limiter or cut here.
            # After approval: `tvai prep song out/eval/<file> --bpm .. --key ..`, then `tvai stems`.
            dst = OUT / "eval" / f"{stem}.wav"
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            log({"kind": "song-eval", "model": f"ace-step-1.5-{a.model}", "caption": a.caption,
                 "lyrics": a.lyrics, "seed": seed + i - 1, "bpm": a.bpm, "key": a.key, "raw": str(src),
                 "file": str(dst), "ace": getattr(a, "ace", None) or [], "vae": getattr(a, "vae", None),
                 "codes": str(codes) if codes.exists() else None, "codes_from": codes_from,
                 "preset": preset.get("path"), "settings": extra,
                 "lora": str(lora) if lora else None, "lora_scale": lora_scale,
                 **({"caption_from": caption_from} if caption_from is not None else {}),
                 **({"model_from": model_from} if model_from is not None else {})})
            print(f"{dst.relative_to(OUT)}  (for listening; not tempo-locked, mastered or cut)")
            continue
        full, secs, info = prep_song(src, song_dir(stem), stem, a.bpm, a.cut, key=a.key)
        log({"kind": "song", "model": f"ace-step-1.5-{a.model}", "caption": a.caption, "lyrics": a.lyrics,
             "seed": seed + i - 1, "bpm": a.bpm, "key": a.key, "raw": str(src), "file": str(full),
             "preset": preset.get("path"), "settings": extra,
             "lora": str(lora) if lora else None, "lora_scale": lora_scale,
             # the list goes after **info: prep_song's info holds "sections" as a count, which hid the
             # list from `tvai stems` (found 2026-11-05, tests/check_song_log.py)
             **info, "sections": [str(p) for p in secs]})
        print(f"{full.relative_to(OUT)}  {info}")


# ---------- stems (python-audio-separator, vendor/analysis) ----------

STEM_NAMES = ("vocals", "drums", "bass", "other")


def separate(full, work):
    """Vocals with BS-RoFormer (audio-separator's default), then drums/bass/other with
    htdemucs_ft from the instrumental. Returns {name: path}, all at 48 kHz."""
    exe = ANALYSIS / "audio-separator"
    if not exe.exists():
        raise SystemExit("audio-separator is not installed in vendor/analysis")
    work.mkdir(parents=True, exist_ok=True)
    models = ROOT / "vendor" / "analysis" / "models"
    common = ["--model_file_dir", str(models), "--output_dir", str(work), "--output_format", "WAV",
              "--sample_rate", str(SR)]
    subprocess.run([str(exe), str(full), *common], check=True, capture_output=True)
    voc = next(work.glob(f"{full.stem}*(Vocals)*.wav"))
    inst = next(work.glob(f"{full.stem}*(Instrumental)*.wav"))
    subprocess.run([str(exe), str(inst), "-m", "htdemucs_ft.yaml", *common], check=True, capture_output=True)
    out = {"vocals": voc}
    for name in ("drums", "bass", "other"):
        out[name] = next(work.glob(f"{inst.stem}*({name.capitalize()})*.wav"))
    return out


def rebalance(mix, stems):
    """The separator normalises each output on its own, which loses the balance. Fit one gain
    per stem so the stems add up to the mix (least squares on every 7th sample)."""
    n = min(len(mix), *(len(v) for v in stems.values()))
    A = np.stack([v[:n:7].ravel() for v in stems.values()], axis=1)
    g, *_ = np.linalg.lstsq(A, mix[:n:7].ravel(), rcond=None)
    g = np.clip(g, 0.05, 4.0)
    return {k: v[:n] * gk for (k, v), gk in zip(stems.items(), g)}, dict(zip(stems, np.round(g, 3).tolist()))


def cmd_stems(a):
    rows = [json.loads(l) for l in (OUT / "log.jsonl").read_text().splitlines()]
    full = Path(a.song).resolve()
    row = next((r for r in rows if r.get("kind") == "song" and Path(r["file"]).resolve() == full), None)
    if row is None:
        raise SystemExit(f"{full} is not a song in out/log.jsonl; run song or prep song first")
    stem = full.stem.removesuffix("_full")
    folder = full.parent / "stems"                       # songs/<song>/stems/ (layout above)
    paths = separate(full, raw_dir() / "stems-work" / stem)   # separator work is raw, never pushed
    mix = load(full)
    stems, gains = rebalance(mix, {k: load(paths[k]) for k in STEM_NAMES})
    # one common gain so the loudest stem peaks at -1 dBFS: keeps the balance, never clips
    # (rebalance gains up to 1.14 pushed drum stems over full scale, 2026-11-01)
    # and so the four stems played together on the Tonverk also stay under -1 dBFS
    # (song 2's stems summed to +0.71 dBFS, 2026-11-01 diagnosis)
    top = max(float(np.abs(v).max()) for v in stems.values())
    top = max(top, float(np.abs(sum(stems.values())).max()))
    common = 10 ** (-1.05 / 20) / top
    stems = {k: v * common for k, v in stems.items()}
    gains = {k: round(g * common, 3) for k, g in gains.items()}
    gates(stem + " stems", next(iter(stems.values())), stem_sum=db(np.abs(sum(stems.values())).max()), crest_range=None)
    for k_, v_ in stems.items():
        if np.abs(v_).max() >= 1.0:
            print(f"GATE FAIL {stem} {k_}: samples at or above 0 dBFS", file=sys.stderr)
    res = mix[: len(next(iter(stems.values())))] - sum(stems.values())
    print(f"gains {gains}, residual {lufs(res):.1f} LUFS vs mix {lufs(mix):.1f} LUFS")
    k = int(0.001 * SR)
    tbpm = row["measured_bpm"] if row.get("stretch") == 1.0 else row["bpm"]    # tempo of the audio
    beat = 60 / tbpm * SR
    written = []
    for name, y in stems.items():
        save(folder / f"{stem}_{name}_full.wav", y)
        tag_wav(folder / f"{stem}_{name}_full.wav", tbpm, row.get("key"), f"{stem}_{name}_full")
        for sec in row["sections"]:
            m = re.search(r"_s(\d+)_bar(\d+)_(\d+)b\.wav$", sec)
            i, bar, length = int(m.group(1)), int(m.group(2)), int(m.group(3))
            a0, n = int(round((bar - 1) * 4 * beat)), int(round(length * 4 * beat))
            z = y[a0:a0 + n].copy()
            if len(z) < n or max_rms(z) < -50:          # skip silent stem sections
                continue
            z[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]
            dst = folder / f"{stem}_{name}_s{i:02d}_bar{bar:03d}_{length}b.wav"
            save(dst, z)
            tag_wav(dst, tbpm, row.get("key"), dst.stem)
            written.append(dst)
    log({"kind": "stems", "song": str(full), "gains": gains, "files": [str(p) for p in written]})
    print(f"{len(written)} stem sections in {folder.relative_to(OUT)}")


# ---------- vocal phrases (Subtracks phrase kits) ----------
# Phrase method: docs/data/agent-G-vocal-stems.md section 2. Pitch: tools/research/pitch_profile.py mono().

VOX_FRAME, VOX_HOP = 0.040, 0.010        # s: activity frames (within 30 dB of the loudest)
VOX_GAP, VOX_MIN = 0.4, 0.3              # s: merge runs closer than this, drop shorter runs
VOX_LEAD, VOX_TAIL, VOX_FADE = 0.020, 0.100, 0.010   # s: isolation before/after a part, fade
VOX_END_TAIL = 0.100                     # s: a piece must reach the phrase end plus this
NOTE_NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"]   # midi % 12


def vox_phrases(x):
    """(start, end) in seconds of each phrase in a mono signal."""
    win, hop = int(round(VOX_FRAME * SR)), int(round(VOX_HOP * SR))
    n = (len(x) - win) // hop + 1 if len(x) >= win else 0
    if n <= 0:
        return []
    c = np.concatenate([[0.0], np.cumsum(np.asarray(x, np.float64) ** 2)])
    i0 = np.arange(n) * hop
    rms = np.sqrt((c[i0 + win] - c[i0]) / win + 1e-30)
    if rms.max() < 1e-6:                     # silence (below -120 dBFS): no phrases
        return []
    act = np.flatnonzero(20 * np.log10(rms / rms.max() + 1e-30) > -30)
    if len(act) == 0:
        return []
    cut = np.flatnonzero(np.diff(act) > 1)
    first = np.concatenate([[act[0]], act[cut + 1]])
    last = np.concatenate([act[cut], [act[-1]]])
    spans = []
    for a, b in zip(first, last):
        s, e = a * hop / SR, (b * hop + win) / SR
        if spans and s - spans[-1][1] < VOX_GAP:
            spans[-1][1] = e
        else:
            spans.append([s, e])
    # A 40 ms frame turns active up to 30 ms before the onset, so a phrase on the bar line read as a
    # pickup of one 16th. Refine each start to the first 5 ms block over the same level (2026-11-05).
    thr, blk = rms.max() * 10 ** (-30 / 20), int(0.005 * SR)
    for sp in spans:
        i = int(round(sp[0] * SR))
        seg = np.asarray(x[i:i + win], np.float64)
        nb = len(seg) // blk
        if nb:
            br = np.sqrt((seg[:nb * blk].reshape(nb, blk) ** 2).mean(axis=1))
            hit = np.flatnonzero(br >= thr)
            if len(hit):
                sp[0] = (i + hit[0] * blk) / SR
    return [(s, e) for s, e in spans if e - s >= VOX_MIN]


def vox_anchor(start, bpm, pickup_steps):
    """(anchor time, pickup steps) of a phrase start. A start within pickup_steps 16ths before a
    bar line is anchored on that bar line (pk > 0); otherwise on the bar line before it (pk = 0)."""
    bar, step = 240.0 / bpm, 60.0 / bpm / 4
    b0 = np.floor(start / bar + 1e-6) * bar
    b1 = b0 + bar
    if b1 - start <= pickup_steps * step:
        return b1, int(np.ceil((b1 - start + 0.010) / step))
    return b0, 0


def vox_pieces(start, end, bpm, pickup_steps, max_bars):
    """Split one phrase into pieces: dicts with anchor, pk, bars and part (its own start and end)."""
    bar = 240.0 / bpm
    anchor, pk = vox_anchor(start, bpm, pickup_steps)
    cands = sorted({l for l in (1, 2, 4) if l <= max_bars} | {max_bars})
    out, part_start = [], start
    while True:
        fit = [l for l in cands if anchor + l * bar >= end + VOX_END_TAIL]
        bars = fit[0] if fit else max_bars      # no fit: a full max_bars piece, then go on
        out.append(dict(anchor=anchor, pk=pk, bars=bars, part=(part_start, min(end, anchor + bars * bar))))
        if fit:
            return out
        anchor += max_bars * bar
        pk, part_start = 0, anchor


def vox_cut(x, anchor, pk, bars, bpm, part):
    """One piece of mono x: starts pk 16ths before the anchor, lasts `bars` bars, and keeps only its
    own part (+ VOX_LEAD before, VOX_TAIL after) with raised-cosine fades at those edges."""
    pre = round(pk * 60 / bpm / 4 * SR)
    n = pre + round(bars * 4 * 60 / bpm * SR)
    s0 = round(anchor * SR) - pre
    seg = np.zeros(n, np.float64)
    a, b = max(s0, 0), min(s0 + n, len(x))
    if b > a:
        seg[a - s0:b - s0] = x[a:b]
    t = s0 + np.arange(n)
    i0, i1 = round((part[0] - VOX_LEAD) * SR), round((part[1] + VOX_TAIL) * SR)
    nf = round(VOX_FADE * SR)
    u = np.clip(np.minimum(t - i0, i1 - 1 - t) / nf, 0.0, 1.0)
    gain = np.where((t >= i0) & (t < i1), 0.5 - 0.5 * np.cos(np.pi * u), 0.0)
    # 3 ms fades at the file's own edges: a piece split mid-phrase starts and ends at a bar line
    # inside the voice and would click there (agent W, 2026-11-05)
    ne = min(round(0.003 * SR), n // 2)
    if ne:
        ramp = np.linspace(0.0, 1.0, ne)
        gain[:ne] *= ramp
        gain[-ne:] *= ramp[::-1]
    return seg * gain


def vox_pitch(y):
    """(median f0 in Hz, nearest note, voiced share) of mono y at 48 kHz. Method copied from
    tools/research/pitch_profile.py mono(): 40 ms frames, 10 ms hop, within 30 dB of the loudest,
    autocorrelation 120-900 Hz with parabolic interpolation, kept when ac > 0.5."""
    win, hop = int(0.04 * SR), int(0.01 * SR)
    n = (len(y) - win) // hop if len(y) >= win else 0
    if n <= 0 or np.abs(y).max() == 0:
        return None, "-", 0.0
    fr = np.lib.stride_tricks.sliding_window_view(y, win)[::hop][:n]
    rms = np.sqrt((fr.astype(np.float64) ** 2).mean(1) + 1e-12)
    act = 20 * np.log10(rms / rms.max()) > -30
    lo, hi = int(SR / 900), int(SR / 120)
    f0 = np.full(n, np.nan)
    w = np.hanning(win)
    for i in np.where(act)[0]:
        F = np.fft.rfft(fr[i] * w, 2 * win)
        ac = np.fft.irfft(np.abs(F) ** 2)[:win]
        ac /= ac[0] + 1e-12
        k = lo + np.argmax(ac[lo:hi])
        if ac[k] > 0.5:
            a, b, c = ac[k - 1], ac[k], ac[k + 1]
            f0[i] = SR / (k + 0.5 * (a - c) / (a - 2 * b + c + 1e-12))
    v = ~np.isnan(f0)
    if not v.any():
        return None, "-", 0.0
    med = float(np.median(f0[v]))
    midi = int(round(69 + 12 * np.log2(med / 440)))
    return med, f"{NOTE_NAMES[midi % 12]}{midi // 12 - 1}", float(v.mean())


def vox_stretch(x, ratio):
    """Mono x (48 kHz) stretched by the time ratio with Rubber Band R2, as lock() does."""
    with tempfile.TemporaryDirectory() as d:
        fin, fout = Path(d) / "in.wav", Path(d) / "out.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-c:a", "pcm_f32le", str(fin)],
                       input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)
        subprocess.run(["rubberband", "-q", "-t", f"{ratio:.6f}", str(fin), str(fout)],
                       check=True, capture_output=True)
        return load(fout, mono=True)[:, 0].astype(np.float64)


def vox_row(stem):
    """The song row in out/log.jsonl for <dir>/stems/<song>_vocals_full.wav, or None."""
    log_path = OUT / "log.jsonl"
    if stem.parent.name != "stems" or not stem.name.endswith("_vocals_full.wav") or not log_path.exists():
        return None
    full = (stem.parent.parent / (stem.name.removesuffix("_vocals_full.wav") + "_full.wav")).resolve()
    rows = [json.loads(l) for l in log_path.read_text().splitlines() if l.strip()]
    return next((r for r in rows if r.get("kind") == "song" and Path(r["file"]).resolve() == full), None)


def cmd_vocal_chops(a):
    """Cut a vocal stem into bar-aligned phrase one-shots for a Subtracks phrase kit."""
    if not 1 <= a.pickup_steps <= 15:
        raise SystemExit("--pickup-steps must be 1 to 15 (a 16th-note grid has 16 steps per bar)")
    if a.max_bars < 1:
        raise SystemExit("--max-bars must be at least 1")
    stem = Path(a.stem).resolve()
    row = vox_row(stem)
    if a.src_bpm:
        src = a.src_bpm
    elif row:
        src = row["measured_bpm"] if row.get("stretch") == 1.0 else row["bpm"]    # as cmd_stems
    else:
        raise SystemExit(f"no --src-bpm, and {stem.name} is not a song in out/log.jsonl: not guessing a tempo")
    key = a.key or (row.get("key") if row else None)
    ktag = key_tag(key) if key else None
    name = a.name or (Path(row["file"]).stem.removesuffix("_full") if row else stem.stem.removesuffix("_vocals_full"))
    folder = Path(row["file"]).parent / "vox" if row else OUT / "vox" / name
    bpm = a.bpm
    ratio = src / bpm
    x = load(stem).mean(axis=1).astype(np.float64)
    stretched = abs(ratio - 1) > 0.0002
    if stretched:
        x = vox_stretch(x, ratio)
    pieces = []
    for s, e in vox_phrases(x):
        pieces += vox_pieces(s, e, bpm, a.pickup_steps, a.max_bars)
    if not pieces:
        raise SystemExit(f"no phrases found in {stem.name}")
    bar = 240.0 / bpm
    prefix = f"{bpm:g}_" + (f"{ktag}_" if ktag else "") + f"vox_{name}"
    files, lines = [], []
    for i, p in enumerate(pieces, 1):
        seg = vox_cut(x, p["anchor"], p["pk"], p["bars"], bpm, p["part"])
        y = master(seg[:, None], "oneshot")
        f0, note, voiced = vox_pitch(y[:, 0])
        peak, r50 = db(np.abs(y).max()), max_rms(y)
        fname = f"{prefix}_p{i:02d}_{p['bars']}b" + (f"_pk{p['pk']}" if p["pk"] else "") + ".wav"
        save(folder / fname, y)
        files.append(folder / fname)
        bar_no = int(round(p["anchor"] / bar)) + 1
        trig_bar, trig_step = (bar_no - 1, 17 - p["pk"]) if p["pk"] else (bar_no, 1)
        lines.append((i, bar_no, trig_bar, trig_step, p["bars"], p["pk"], f0, note, voiced, peak, r50, fname))
    folder.mkdir(parents=True, exist_ok=True)
    cues = folder / f"{name}_vox_cues.txt"
    head = "NN  anchor_bar  trig_bar  trig_step  bars  pk  f0_Hz  note  voiced  peak_dBFS  rms50_dBFS  file"
    rows_txt = [f"{i:02d}  {ab:10d}  {tb:9d}  {ts:9d}  {L:4d}  {pk:2d}  "
                f"{('%.1f' % f0) if f0 else '-':>6}  {note:>4}  {100 * v:5.0f}%  {pk_db:9.1f}  {r50:10.1f}  {fn}"
                for i, ab, tb, ts, L, pk, f0, note, v, pk_db, r50, fn in lines]
    cues.write_text("\n".join([head, *rows_txt]) + "\n")
    log({"kind": "vocal-chops", "stem": str(stem), "src_bpm": src, "bpm": bpm,
         "stretch": round(ratio, 6) if stretched else 1.0, "files": [str(p) for p in files]})
    for ln in lines:
        print(f"{ln[11]}  bar {ln[1]} L{ln[4]} pk{ln[5]}  {ln[7]}  peak {ln[9]:+.1f} dBFS")
    print(f"{len(files)} phrase files in {folder}; cue sheet {cues.name}")


# ---------- drum sets for the Subtracks machine ----------
# Format copied from the factory .eldrum files (Elektron/Tonverk Factory Library/2-Drum Sets):
# TOML, one key zone per subtrack on keys 60 62 64 65 67 69 71 72, one velocity layer each,
# sample paths relative to the .eldrum. The manual does not document the format.

KIT_KEYS = [60, 62, 64, 65, 67, 69, 71, 72]
KIT_SLOTS = [  # (name, prompt, tail dB, gain dB after mastering): factory slot order
    ("Kick", "kick drum, punchy low body with a short click", -30, 0),
    ("Snare", "snare drum, tight crack", -30, 0),
    ("Tom", "low tom drum, round and short", -30, 0),
    ("Clap", "hand clap, layered, short", -30, 0),
    ("Rim", "rim shot, short wooden click", -30, 0),
    ("ClosedHat", "closed hi-hat, tight, very short", -30, 0),
    # 2026-11-01 user test: open hat and cymbal were too loud, noisy and washed out.
    ("OpenHat", "open hi-hat, clean metallic tone, short decay, close microphone, no reverb", -34, -6),
    ("Cymbal", "ride cymbal, clean bell and stick tone, close microphone, no reverb", -36, -8),
]


def eldrum(name, samples):
    out = ["# ELEKTRON DRUM SET MAPPING FORMAT", "version = 0", f'name = "{name}"', ""]
    for key, smp in zip(KIT_KEYS, samples):
        out += ["[[key-zones]]", f"pitch = {key}", f"key-center = {key}.0", "",
                "[[key-zones.velocity-layers]]", "velocity = 0.24705882", "strategy = 'Forward'", "",
                "[[key-zones.velocity-layers.sample-slots]]", f"sample = '{smp}'", "", ""]
    return "\n".join(out)              # ends with a blank line, like the factory files


def cmd_kit(a):
    name = re.sub(r"[^A-Za-z0-9 _-]+", "", a.name).strip()[:24]
    if not name:
        raise SystemExit("Give the kit a name with letters or digits.")
    tag = name.replace(" ", "")
    folder = drumset_dir(name)
    if folder.exists():
        raise SystemExit(f"{folder} already exists; pick another name.")
    slots = KIT_SLOTS
    if a.files:
        if not 1 <= len(a.files) <= 8:
            raise SystemExit("A drum set takes 1 to 8 files, in subtrack order.")
        srcs = [Path(f) for f in a.files]
        slots = [(Path(f).stem[:16], None, a.tail, 0) for f in a.files]
        prompts, seed = [None] * len(srcs), None
    else:
        seed = a.seed if a.seed >= 0 else random.randrange(2**31)
        prompts = [f"TrackType: SFX. {a.style} {desc}, recorded dry. One single hit, then silence."
                   for _, desc, _, _ in slots]
        srcs = generate(a.model, prompts, 3.0, len(prompts), seed, a.steps, None, name=slug(name))
    names = []
    for i, ((slot, _, tail, gain), src, prompt) in enumerate(zip(slots, srcs, prompts), 1):
        fn = f"{i}_{re.sub(r'[^A-Za-z0-9_-]+', '', slot)}_{tag}.wav"
        info = prep_oneshot(src, folder / fn, hit=True, tail_db=tail, force_mono=True, gain_db=gain)
        names.append(fn)
        log({"kind": "kit", "kit": name, "slot": i, "model": a.model if prompt else None,
             "prompt": prompt, "seed": seed, "source": str(src), "file": str(folder / fn), **info})
        print(f"  {i} {slot:<10} {fn}  {info}")
    (folder / f"{tag}.eldrum").write_text(eldrum(name, names))
    print(f"{folder.relative_to(OUT)}/{tag}.eldrum")


# ---------- push to the SD card (USB DISK MODE, manual p. 74-75) ----------

ELEKTRON_VID = "1935"     # USB vendor id; the Tonverk's disk-mode device reports vendor "Linux"


def ci_child(parent, name):
    try:
        for c in parent.iterdir():
            if c.is_dir() and c.name.lower() == name.lower():
                return c
    except OSError:
        pass
    return None


def samples_dir(mnt):
    """The manual says User/Samples (p. 74); OS 1.4.1 cards have User/Single Samples."""
    user = ci_child(Path(mnt), "user")
    return user and (ci_child(user, "single samples") or ci_child(user, "samples"))


def udev_vendor(dev):
    out = subprocess.run(["udevadm", "info", "-q", "property", "-n", dev],
                         capture_output=True, text=True).stdout
    return dict(l.split("=", 1) for l in out.splitlines() if "=" in l).get("ID_VENDOR_ID")


CARD_LABEL = "Tonverk"    # the card's exFAT label, as the Tonverk formats it (checked on this card 2026-11-05)


def card_candidates(tree, vendor_of):
    """exFAT volumes that can be the Tonverk card, from `lsblk -J -o PATH,FSTYPE,LABEL,MOUNTPOINT`:
    the Tonverk itself in USB DISK MODE (Elektron vendor id), or the card in a card reader
    (label Tonverk; the folder check follows in find_card). Returns [(volume, via)]."""
    out = []
    for d in tree["blockdevices"]:
        for p in [d] + d.get("children", []):
            if p.get("fstype") != "exfat":
                continue
            if vendor_of(p["path"]) == ELEKTRON_VID:
                out.append((p, "tonverk"))
            elif p.get("label") == CARD_LABEL:
                out.append((p, "reader"))
    return out


def find_card():
    """Return (mountpoint, device) of the Tonverk SD card, mounting it via udisks if needed.
    The card must be exFAT (manual p. 19). It shows up in the Tonverk's USB DISK MODE (p. 75), or,
    since 2026-11-05 (user decision), in a card reader as an exFAT volume labelled Tonverk that
    holds both User/ and Elektron/."""
    tree = json.loads(subprocess.run(
        ["lsblk", "-J", "-o", "PATH,FSTYPE,LABEL,MOUNTPOINT"], check=True, capture_output=True, text=True).stdout)
    cands = card_candidates(tree, udev_vendor)
    if not cands:
        raise SystemExit("Tonverk card not found. On the Tonverk: SETTINGS > USB DISK MODE, press [YES] "
                         "and [YES] again, or put the card (label Tonverk) in a card reader, then run this again.")
    if len(cands) > 1:
        raise SystemExit(f"More than one Tonverk card candidate: {[(c['path'], via) for c, via in cands]}")
    (vol, via), = cands
    dev, mnt = vol["path"], vol.get("mountpoint")
    if not mnt:
        out = subprocess.run(["udisksctl", "mount", "-b", dev], check=True, capture_output=True, text=True).stdout
        mnt = out.strip().split(" at ", 1)[-1].rstrip(".")
    if via == "reader" and not (ci_child(Path(mnt), "user") and ci_child(Path(mnt), "elektron")):
        raise SystemExit(f"{dev} at {mnt} is labelled {CARD_LABEL} but lacks User/ or Elektron/: not the Tonverk card.")
    if not samples_dir(mnt):
        raise SystemExit(f"{dev} is mounted at {mnt} but has no User/Samples folder.")
    return Path(mnt), dev



# ---------- library manifest (docs/library-system.md, built 2026-11-01) ----------
LIB_FIELDS = ["id", "file", "kind", "role", "style", "bpm", "key", "camelot", "bars", "seconds",
              "energy", "status", "model", "seed", "prompt", "raw", "card_path", "pushed", "note"]
ROLES = ["kick", "snare", "clap", "rim", "hat", "tom", "cym", "perc", "drum", "bass", "chord",
         "stab", "pad", "lead", "vox", "fx", "tex", "mix"]
ROLE_WORDS = [("kick", "kick"), ("snare", "snare"), ("clap", "clap"), ("rim", "rim"), ("hat", "hat"),
              ("tom", "tom"), ("cymbal", "cym"), ("ride", "cym"), ("crash", "cym"), ("perc", "perc"),
              ("bass", "bass"), ("chord", "chord"), ("stab", "stab"), ("pad", "pad"), ("lead", "lead"),
              ("vocal", "vox"), ("vox", "vox"), ("voice", "vox"), ("texture", "tex"), ("drone", "tex"),
              ("groove", "drum"), ("drum", "drum"), ("beat", "drum")]
# The user files warehouse and raw techno under "industrial" (2026-11-05, dee-jay D34). Keep them
# before "house", which "warehouse" contains.
STYLE_WORDS = [("dub", "dub"), ("industrial", "ind"), ("warehouse", "ind"), ("raw techno", "ind"),
               ("acid", "acd"), ("funk", "fnk"), ("house", "hse")]
# Camelot wheel: minor keys A, major keys B.
CAMELOT = {"G# minor": "1A", "Ab minor": "1A", "D# minor": "2A", "Eb minor": "2A", "A# minor": "3A",
           "Bb minor": "3A", "F minor": "4A", "C minor": "5A", "G minor": "6A", "D minor": "7A",
           "A minor": "8A", "E minor": "9A", "B minor": "10A", "F# minor": "11A", "Gb minor": "11A",
           "C# minor": "12A", "Db minor": "12A",
           "B major": "1B", "F# major": "2B", "Gb major": "2B", "Db major": "3B", "C# major": "3B",
           "Ab major": "4B", "G# major": "4B", "Eb major": "5B", "D# major": "5B", "Bb major": "6B",
           "A# major": "6B", "F major": "7B", "C major": "8B", "G major": "9B", "D major": "10B",
           "A major": "11B", "E major": "12B"}
KIND_FOLDERS = {"oneshots": "oneshot", "textures": "texture", "loops": "loop", "songs": "song",
                "stems": "stem"}


def lib_path():
    return OUT / "library.csv"


def lib_read():
    import csv
    if not lib_path().exists():
        return []
    with open(lib_path(), newline="") as f:
        return list(csv.DictReader(f))


def lib_write(rows):
    import csv
    tmp = lib_path().with_suffix(".csv.tmp")
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, LIB_FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in LIB_FIELDS})
    tmp.replace(lib_path())


def guess_key(text):
    m = re.search(r"\b([A-G])([#b]?)\s*(minor|major|min|maj|m)\b", text or "")
    if not m:
        m2 = re.search(r"_([A-G][#b]?)(m?)_", text or "")
        if not m2:
            return ""
        return f"{m2.group(1)} {'minor' if m2.group(2) else 'major'}"
    q = m.group(3)
    return f"{m.group(1)}{m.group(2)} {'minor' if q in ('minor', 'min', 'm') else 'major'}"


def guess_words(text, table):
    t = re.sub(r"\b(no|without)\s+\w+", "", (text or "").lower())    # "no drums" is not a drum loop
    for w, code in table:
        if w in t:
            return code
    return ""


def lib_sync():
    """Add a row for every output file in log.jsonl and every WAV under OUT (outside raw/)
    that has none yet. Existing rows and their tags are never changed."""
    rows = lib_read()
    known = {r["file"] for r in rows}
    nid = max([int(r["id"]) for r in rows] or [0]) + 1
    def add(file, kind, d):
        nonlocal nid
        rel = str(Path(file).resolve().relative_to(OUT.resolve())) if Path(file).resolve().is_relative_to(OUT.resolve()) else str(file)
        if rel in known:
            return
        text = " ".join(str(d.get(k, "")) for k in ("prompt", "caption", "kit")) + " " + Path(file).name
        key = d.get("key") or guess_key(text)
        bpm = d.get("bpm") or (re.match(r"(\d{2,3})_", Path(file).name) or [None, ""])[1]
        kind = {"stems": "stem"}.get(kind, kind)
        name = Path(file).name
        if not kind and name.endswith("_full.wav"):
            kind = "song"
        stem = re.search(r"_(vocals|drums|bass|other)(_full|_s\d\d)", name)
        if stem:
            kind = "stem"
            role = {"vocals": "vox", "drums": "drum", "bass": "bass", "other": "mix"}[stem.group(1)]
        elif kind in ("song", "section"):
            role = "mix"
        elif kind == "texture":
            role = "tex"
        elif kind == "kit":
            role = guess_words(name, ROLE_WORDS)
        elif kind == "loop":     # a groove prompt names its kick; call it a drum loop
            role = guess_words(text, [w for w in ROLE_WORDS if w[1] == "drum"]) or guess_words(text, ROLE_WORDS)
        else:
            role = guess_words(text, ROLE_WORDS)
        rows.append({"id": f"{nid:04d}", "file": rel, "kind": kind, "role": role,
                     "style": guess_words(text, STYLE_WORDS), "bpm": f"{float(bpm):g}" if bpm else "", "key": key,
                     "camelot": CAMELOT.get(key, ""), "bars": str(d.get("bars", "")),
                     "seconds": str(d.get("seconds", "")), "status": "candidate",
                     "model": str(d.get("model") or ""), "seed": str(d.get("seed") or ""),
                     "prompt": str(d.get("prompt") or d.get("caption") or "")[:200],
                     "raw": str(d.get("raw") or d.get("source") or "")})
        known.add(rel)
        nid += 1
    added = len(rows)
    if (OUT / "log.jsonl").exists():
        for line in open(OUT / "log.jsonl"):
            d = json.loads(line)
            for f in ([d["file"]] if d.get("file") else []) + list(d.get("files") or []):
                if Path(f).exists():
                    add(f, d.get("kind", ""), d)
    for f in sorted(OUT.rglob("*.wav")):
        parts = f.relative_to(OUT).parts
        if "raw" in parts or "archive" in parts:
            continue
        kind = "kit" if "kits" in parts else next((KIND_FOLDERS[x] for x in parts if x in KIND_FOLDERS), "")
        if kind == "song" and re.search(r"_s\d\d_bar\d{3}_", f.name):
            kind = "section"
        add(f, kind, {})
    rows = [{k: r.get(k, "") or "" for k in LIB_FIELDS} for r in rows]
    lib_write(rows)
    return rows, len(rows) - added


def card_name(r):
    """Short, sortable card name: role first, zero-padded BPM and Camelot, then style and id."""
    role = r["role"] or "misc"
    tag = (r["style"] or "ai") + r["id"]
    cam = r["camelot"]
    cam = (cam[:-1].zfill(2) + cam[-1]) if cam else ""
    bits = [role]
    if r["kind"] in ("loop", "section", "stem", "song") and r["bpm"]:
        bits.append(f"{int(float(r['bpm'])):03d}")
    if cam:
        bits.append(cam)
    bits.append(tag)
    return "_".join(bits) + ".wav"


def card_rel(r):
    """Folder and name on the card, below User/Single Samples/AI."""
    if r["kind"] in ("song", "section", "stem"):
        song = re.sub(r"_(full|s\d\d_bar\d{3}_\d+b)\.wav$", "", Path(r["file"]).name)
        song = re.sub(r"_(vocals|drums|bass|other)$", "", song)
        sub = "stems/" if r["kind"] == "stem" else ""
        return f"Songs/{song}/{sub}{Path(r['file']).name}"
    if r["kind"] == "texture":
        return f"Library/textures/{card_name(r)}"
    return f"Library/{r['role'] or 'misc'}/{card_name(r)}"


def cmd_list(a):
    rows, new = lib_sync()
    if new:
        print(f"library.csv: {new} new rows", file=sys.stderr)
    lo, hi = (a.bpm.split("-") + [None])[:2] if a.bpm else (None, None)
    n = 0
    for r in rows:
        if a.kind and r["kind"] != a.kind: continue
        if a.role and r["role"] != a.role: continue
        if a.style and r["style"] != a.style: continue
        if a.status and r["status"] != a.status: continue
        if a.camelot and r["camelot"].upper() != a.camelot.upper(): continue
        if a.not_pushed and r["pushed"]: continue
        if a.energy and not (r["energy"] and int(r["energy"]) >= a.energy): continue
        if lo and not (r["bpm"] and float(lo) <= float(r["bpm"]) <= float(hi or lo)): continue
        n += 1
        extra = card_rel(r) if a.card_names else r["file"]
        print(f"{r['id']}  {r['status']:<9} {r['kind']:<8} {r['role'] or '-':<5} {r['style'] or '-':<3} "
              f"{r['bpm'] or '-':>5} {r['camelot'] or '-':>3} e{r['energy'] or '-'}  {extra}")
    print(f"{n} of {len(rows)} rows", file=sys.stderr)


def cmd_tag(a):
    rows, _ = lib_sync()
    want = set(a.ids)
    hit = [r for r in rows if r["id"] in want or r["file"] in want]
    if not hit:
        raise SystemExit("No matching rows. Use the four-digit id from `tvai list`.")
    if a.role and a.role not in ROLES:
        raise SystemExit(f"role must be one of: {' '.join(ROLES)}")
    for r in hit:
        for k in ("role", "style", "status", "note"):
            if getattr(a, k) is not None:
                r[k] = getattr(a, k)
        if a.energy is not None:
            r["energy"] = str(a.energy)
        if a.key is not None:
            r["key"] = a.key
            r["camelot"] = CAMELOT.get(a.key, "")
        print(f"{r['id']}  {r['status']}  {r['role']}  {r['style']}  e{r['energy'] or '-'}  -> {card_rel(r)}")
    lib_write(rows)


def copy_new(src, dst):
    """Copy to a hidden temporary name, then rename. A copy that stops half way leaves no file under the real
    name, which matters because push skips every name that exists."""
    part = dst.with_name(f".{dst.name}.part")
    try:
        shutil.copy2(src, part)
        part.rename(dst)
    finally:
        part.unlink(missing_ok=True)


def cmd_push(a):
    if a.keep:
        rows, _ = lib_sync()
        pick = [r for r in rows if r["status"] == "keep" and r["kind"] not in ("kit", "raw")]
        if not pick:
            raise SystemExit("No rows with status keep. Mark files with `tvai tag <id> --status keep`.")
        mnt, dev = find_card()
        base = samples_dir(mnt) / "AI"
        jobs = [(OUT / r["file"], base / (r["card_path"] or card_rel(r))) for r in pick]
    else:
        src = OUT / a.date
        singles = sorted(p for p in src.glob("*/*.wav") if p.parent.name not in ("raw", "kits"))
        kits = sorted(d for d in (src / "kits").glob("*") if d.is_dir()) if (src / "kits").is_dir() else []
        if not singles and not kits:
            raise SystemExit(f"Nothing to push in {src}")
        mnt, dev = find_card()
        user = ci_child(mnt, "user")
        jobs = [(f, samples_dir(mnt) / "AI" / a.date / f.parent.name / f.name) for f in singles]
        if kits:
            drums = ci_child(user, "drum sets")
            if not drums:
                raise SystemExit("No User/Drum Sets folder on the card.")
            for k in kits:
                jobs += [(f, drums / "AI" / k.name / f.name) for f in sorted(k.iterdir()) if f.is_file()]
    free = shutil.disk_usage(mnt).free
    need = sum(f.stat().st_size for f, _ in jobs)
    print(f"Card {dev} at {mnt}, {free / 1e9:.1f} GB free. {len(jobs)} files, {need / 1e6:.1f} MB.")
    if need > free:
        raise SystemExit("Not enough space on the card.")
    copied = skipped = 0
    for f, t in jobs:
        if t.exists():                     # never overwrite: projects may already use it (p. 75)
            skipped += 1
            continue
        print(f"  {'(dry run) ' if a.dry_run else ''}{t.relative_to(mnt)}")
        if not a.dry_run:
            t.parent.mkdir(parents=True, exist_ok=True)
            copy_new(f, t)
        copied += 1
    print(f"{'Would copy' if a.dry_run else 'Copied'} {copied}, skipped {skipped} already on the card.")
    if a.keep and not a.dry_run:
        base = samples_dir(mnt) / "AI"
        for r, (f, t) in zip(pick, jobs):
            if t.exists() and not r["card_path"]:
                r["card_path"] = str(t.relative_to(base))
                r["pushed"] = datetime.date.today().isoformat()
        lib_write(rows)
    if not a.dry_run:
        subprocess.run(["sync"], check=True)
        # Never unmount here (user rule, 2026-11-01): the user ejects the card and leaves disk mode.
        print("Synced. The card stays mounted: eject it yourself, then press [NO] on the Tonverk.")


PROJ_PY = ROOT / "vendor/rocksdb/.venv/bin/python"
PROJ_TEMPLATE = ROOT / "backups/card/User-Projects-2026-11-01-before-techno01/DELICATE PLAIN"
# Device-made projects only: our own writes (AI WRITE TEST, AI_TECHNO_DEMO) would whitelist our own mistakes.
PROJ_REFERENCE = ["backups/card/User-Projects-2026-11-01/*", "backups/card/*-device-*",
                  "backups/card/User-Projects-2026-11-01-before-techno01/DELICATE PLAIN",
                  # OS 1.5.0 saves of the user's (packed layout); tvproj_check compares a build with its own layout only
                  "backups/card/User-Projects-20261211-2157/CONFIDENT TRANSITION",
                  "backups/card/User-Projects-20261211-2157/GRAINY GLORIFICATION",
                  "backups/card/User-Projects-20261211-2157/INHOSPITABLE HINT",
                  # the first device save with song rows (2026-12-12)
                  "backups/card/User-Projects-20261212-1305/CONFIDENT TRANSITION ARR"]


def cmd_project(a):
    """Spec (docs/project-spec.md) -> new local project folder -> tvproj_check. Never writes to the card."""
    import tomllib
    spec = tomllib.loads(Path(a.spec).read_text())
    if "name" not in spec:
        raise SystemExit("spec: name is required")
    name = spec["name"] + (" SOUND" if a.stage == "sound" else "")
    dest = Path(a.out) if a.out else ROOT / "out-projects" / name
    if len(dest.name) > 24:
        print(f"note: {dest.name!r} is {len(dest.name)} characters; the longest device-made name seen is 24 "
              "(no limit in the manual, docs/findings.md); --out sets a shorter one")
    if str(dest.resolve()).startswith("/run/media"):
        raise SystemExit("tvai project writes local folders only; copy to the card by hand after the check")
    if dest.exists():
        raise SystemExit(f"{dest} exists; give a new --out or remove it yourself")
    extra = []
    if any(t.get("trim") == "auto" for t in spec.get("tracks", {}).values()):
        # The rocksdb venv has no numpy, so the samples are measured here and handed over as JSON.
        sys.path.insert(0, str(ROOT / "tools"))
        import hit_envelope
        trims = hit_envelope.trim_values(spec)
        print("trim = \"auto\" (tools/hit_envelope.py; one value per track, the shortest end any trig needs):")
        for n, v in sorted(trims.items()):
            fade = "  END alone may click: shape AMP DEC by ear" if v["needs_fade"] else ""
            print(f"  T{n} {v['sample'][:28]:<28} STRT {v['strt']:.6f} END {v['end']:.6f}  {v['end_ms']:.0f} ms "
                  f"({v['reason']}, {v['pattern']} step {v['step']}), {v['level_at_end']:.0f} dB there{fade}")
        tf = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
        json.dump({str(n): v for n, v in trims.items()}, tf)
        tf.close()
        extra = ["--trim", tf.name]
    r = subprocess.run([str(PROJ_PY), str(ROOT / "tools/tvproj_build.py"), a.spec, str(a.template), str(dest),
                        "--stage", a.stage, *extra])
    if extra:
        Path(extra[1]).unlink()
    if r.returncode:
        raise SystemExit(r.returncode)
    proj_check(dest)
    print(f"Ready: {dest}. To use it, back up User/Projects, copy the folder to User/Projects/ as a NEW folder, "
          "then LOAD it on the Tonverk (never replace a project the device has open).")


def proj_check(dest):
    """tvproj_check against the device-made reference set; exit if it fails."""
    refs = sorted(str(x) for g in PROJ_REFERENCE for x in ROOT.glob(g))
    r = subprocess.run([str(PROJ_PY), str(ROOT / "tools/tvproj_check.py"), str(dest), *refs],
                       capture_output=True, text=True)
    last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip()
    print(f"tvproj_check: {last}")
    if r.returncode:
        print(r.stdout)
        raise SystemExit("Check failed: do not copy this project to the card.")


def cmd_arrange(a):
    """Stage 2: saved sound sheet + song spec -> one pattern per section, each with the sheet's A01 kit."""
    import tomllib
    spec = tomllib.loads(Path(a.spec).read_text())
    dest = Path(a.out) if a.out else ROOT / "out-projects" / f"{spec['name']} ARR"
    if dest.exists():
        raise SystemExit(f"{dest} exists; give a new --out or remove it yourself")
    r = subprocess.run([str(PROJ_PY), str(ROOT / "tools/tvproj_arrange.py"), str(a.src), a.spec, str(dest),
                        "--trigs", a.trigs])
    if r.returncode:
        raise SystemExit(r.returncode)
    proj_check(dest)
    print(f"Ready: {dest}. Back up User/Projects, copy it to User/Projects/ as a NEW folder, then LOAD it. "
          f"The chain is in {dest}.plan.json.")


def cmd_pattern(a):
    """Summary of one pattern of a local project copy (tools/tvproj_pattern.py), as JSON."""
    cmd = [str(PROJ_PY), str(ROOT / "tools/tvproj_pattern.py"), str(a.src), "--pattern", a.pattern]
    r = subprocess.run(cmd + (["--json", a.json] if a.json else []))
    if r.returncode:
        raise SystemExit(r.returncode)


def cmd_arrange_pattern(a):
    """One device-made pattern + an arrangement plan -> one pattern per section, each a copy of it."""
    import tomllib
    plan = tomllib.loads(Path(a.plan).read_text())
    dest = Path(a.out) if a.out else ROOT / "out-projects" / plan.get("name", "ARRANGED")
    if str(dest.resolve()).startswith("/run/media"):
        raise SystemExit("tvai arrange-pattern writes local folders only; copy to the card by hand after the check")
    if dest.exists():
        raise SystemExit(f"{dest} exists; give a new --out or remove it yourself")
    r = subprocess.run([str(PROJ_PY), str(ROOT / "tools/tvproj_arrange_pattern.py"), str(a.src), a.plan, str(dest)])
    if r.returncode:
        raise SystemExit(r.returncode)
    proj_check(dest)
    print(f"Ready: {dest}. Back up User/Projects, copy it to User/Projects/ as a NEW folder, then LOAD it and "
          f"play the chain in {dest}.plan.json (TRANSITION Sequential).")


def cmd_song_rows(a):
    """One device-made pattern + an arrangement plan -> song 1 rows over that pattern (tools/tvsong.py)."""
    import tomllib
    plan = tomllib.loads(Path(a.plan).read_text())
    dest = Path(a.out) if a.out else ROOT / "out-projects" / plan.get("name", "SONG")
    if str(dest.resolve()).startswith("/run/media"):
        raise SystemExit("tvai song-rows writes local folders only; copy to the card by hand after the check")
    if dest.exists():
        raise SystemExit(f"{dest} exists; give a new --out or remove it yourself")
    r = subprocess.run([str(PROJ_PY), str(ROOT / "tools/tvsong.py"), str(a.src), a.plan, str(dest)])
    if r.returncode:
        raise SystemExit(r.returncode)
    proj_check(dest)
    print(f"Ready: {dest}. Back up User/Projects, copy it to User/Projects/ as a NEW folder, then LOAD it and "
          "play song 1.")


def cmd_backup(a):
    """Back up the card's User/Projects to a new backups/card folder and byte-check it (tools/card_backup.py)."""
    if a.src:
        projects = Path(a.src)
    else:
        mnt, _ = find_card()
        user = ci_child(mnt, "user")
        projects = user and ci_child(user, "projects")
        if not projects:
            raise SystemExit(f"No User/Projects folder on the card at {mnt}")
    cmd = [sys.executable, str(ROOT / "tools/card_backup.py"), str(projects)]
    raise SystemExit(subprocess.run(cmd + (["--dest", a.dest] if a.dest else [])).returncode)


def cmd_review(a):
    """Review one device-made pattern (tools/pattern_review.py): routing, sidechain, sends, velocities, choke."""
    cmd = [str(PROJ_PY), str(ROOT / "tools/pattern_review.py"), str(a.src), "--pattern", a.pattern]
    raise SystemExit(subprocess.run(cmd + (["--out", a.out] if a.out else [])).returncode)


def cmd_ui(a):
    """tvai Studio (tools/arrange_ui.py): the local page for these commands."""
    cmd = [sys.executable, str(ROOT / "tools/arrange_ui.py"), *([str(a.src)] if a.src else []),
           "--pattern", a.pattern, "--port", str(a.port),
           *(["--plan", a.plan] if a.plan else [])]
    raise SystemExit(subprocess.run(cmd + (["--open"] if a.open else [])).returncode)


def cmd_sync_track(a):
    """Copy one track's preset from one pattern to the others (tools/tvproj_sync.py), then tvproj_check."""
    src = Path(a.src)
    dest = Path(a.out) if a.out else ROOT / "out-projects" / f"{src.name} SYNC T{a.track}"
    if dest.exists():
        raise SystemExit(f"{dest} exists; give a new --out or remove it yourself")
    cmd = [str(PROJ_PY), str(ROOT / "tools/tvproj_sync.py"), str(src), str(dest), "--track", str(a.track),
           "--from", a.frm] + (["--to", *a.to] if a.to else []) + (["--with-mix"] if a.with_mix else []) + (["--only", *a.only] if a.only else [])
    r = subprocess.run(cmd)
    if r.returncode:
        raise SystemExit(r.returncode)
    proj_check(dest)
    print(f"Ready: {dest}. Copy it to User/Projects/ as a NEW folder (or, for AI_TECHNO_DEMO, follow its "
          "update round), then LOAD or RELOAD it on the Tonverk; never SAVE the old copy over it.")


def main():
    p = argparse.ArgumentParser(prog="tvai", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def gen_args(s, model, steps=8):
        s.add_argument("prompt")
        s.add_argument("-n", type=int, default=4, help="variations (default 4)")
        s.add_argument("--seed", type=int, default=-1)
        s.add_argument("--steps", type=int, default=steps)
        s.add_argument("--model", default=model)
        s.add_argument("--neg", help="negative prompt")

    s = sub.add_parser("sfx", help="generate one-shots")
    gen_args(s, "small-sfx")
    s.add_argument("--dur", type=float, default=3.0, help="seconds to generate, at least 3 (default 3); the tail is trimmed after")
    s.add_argument("--texture", action="store_true", help="keep the whole clip (atmospheres, beds)")
    s.add_argument("--tail", type=float, default=-30, help="cut the tail this many dB below the hit (default -30)")
    s.set_defaults(func=cmd_sfx)

    s = sub.add_parser("loop", help="generate tempo-locked loops")
    gen_args(s, "small-music")
    s.add_argument("--bpm", type=float, required=True)
    s.add_argument("--bars", type=int, default=2)
    s.set_defaults(func=cmd_loop)

    s = sub.add_parser("prep", help="clean up existing audio files")
    s.add_argument("kind", choices=["oneshot", "loop", "song"])
    s.add_argument("files", nargs="+")
    s.add_argument("--bpm", type=float)
    s.add_argument("--bars", type=int, default=2)
    s.add_argument("--whole", action="store_true", help="oneshot: keep the whole clip, do not pick one hit")
    s.add_argument("--key", help='song: key for the filename, e.g. "A minor"')
    s.add_argument("--cut", type=int, default=8, help="song: section length in bars (default 8)")
    s.set_defaults(func=cmd_prep)

    s = sub.add_parser("song", help="full song with ACE-Step, locked to the BPM and cut into sections")
    s.add_argument("caption", help="style, instruments, vocal description")
    s.add_argument("--bpm", type=float, required=True)
    s.add_argument("--key", required=True, help='e.g. "A minor"')
    s.add_argument("--bars", type=int, help=f"length in bars of 4/4 (default {SONG_BARS}); "
                                             f"{SONG_SPARE_BARS} spare bars are added for the cut")
    s.add_argument("--min", type=float, help="length in minutes instead of --bars")
    s.add_argument("--lyrics", help="lyrics file with [Verse] [Chorus] tags")
    s.add_argument("--lang", default="ar", help="vocal language code (default ar)")
    s.add_argument("--instrumental", action="store_true")
    s.add_argument("--cut", type=int, default=8, help="section length in bars (default 8)")
    s.add_argument("--name", help="short name for the files")
    s.add_argument("-n", type=int, default=1, help="versions (default 1; 2 max on 8 GB)")
    s.add_argument("--seed", type=int, default=-1)
    s.add_argument("--preset", help="song preset TOML with [tvai] model/vae/lm and [ace] keys, e.g. "
                                    "specs/song/reference-sft.toml (docs/song-generation-reference.md); "
                                    "--model, --vae, --lm and --ace given here win over it")
    s.add_argument("--model", choices=["turbo", "sft"], help="ACE-Step DiT model (default turbo, or the preset's)")
    s.add_argument("--lm", help="ACE-Step language model (default acestep-5Hz-lm-0.6B; 1.7B needs more VRAM)")
    s.add_argument("--own-caption", action="store_true",
                   help="give the DiT this caption word for word (ACE-Step's LM otherwise rewrites it)")
    s.add_argument("--eval", action="store_true",
                   help="only write the full takes to out/eval/ for listening: no tempo lock, mastering or "
                        "sections (run `prep song` on the approved take)")
    s.add_argument("--ace", action="append", metavar="KEY=VALUE",
                   help="extra ACE-Step config key, repeatable (e.g. use_adg=true, dcw_enabled=true, "
                        "audio_format=wav32)")
    s.add_argument("--vae", help='ACE-Step VAE: "official", "scragvae" or a folder (ACESTEP_VAE_CHECKPOINT)')
    s.add_argument("--codes", help="codes.json of an earlier one-take run (in its raw folder): reuse its LM audio "
                                   "codes, so only the decoder or other --ace/--vae settings differ (same song, "
                                   "seed, caption, lyrics, bpm, key, length and model required)")
    s.add_argument("--codes-caption", action="store_true",
                   help="with --codes, allow the caption to differ from the one stored with the codes: an A/B test "
                        "of the caption only; the LM codes are kept and the DiT gets the new caption (logged as "
                        "caption_from)")
    s.add_argument("--codes-model", action="store_true",
                   help="with --codes, allow the DiT model to differ from the one stored with the codes (a turbo "
                        "scout decoded by sft, or the reverse); logged as model_from")
    s.add_argument("--lora", help="LoRA adapter folder for the DiT (a Side-Step checkpoint, e.g. "
                                  "out/lora/house/train/checkpoints/epoch_50); put its trigger word (tvhouse) in "
                                  "the caption. Works with --codes: same song, only the DiT differs")
    s.add_argument("--lora-scale", type=float, help="LoRA strength, default 1.0")
    s.set_defaults(func=cmd_song)

    s = sub.add_parser("stems", help="split a song into vocals/drums/bass/other, cut like its sections")
    s.add_argument("song", help="the _full.wav written by song or prep song")
    s.set_defaults(func=cmd_stems)

    s = sub.add_parser("kit", help="build a Subtracks drum set (.eldrum) from 8 generated or given sounds")
    s.add_argument("name")
    s.add_argument("files", nargs="*", help="up to 8 files in subtrack order; omit to generate")
    s.add_argument("--style", default="dub techno", help="added to every generated slot prompt")
    s.add_argument("--seed", type=int, default=-1)
    s.add_argument("--steps", type=int, default=8)
    s.add_argument("--model", default="small-sfx")
    s.add_argument("--tail", type=float, default=-30, help="tail cut for given files (default -30 dB)")
    s.set_defaults(func=cmd_kit)

    s = sub.add_parser("push", help="copy a day's files to the Tonverk SD card")
    s.add_argument("--date", default=datetime.date.today().isoformat())
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--keep-mounted", action="store_true", help="ignored: push never unmounts the card")
    s.add_argument("--keep", action="store_true",
                   help="push library rows with status keep to AI/Library/<role>/ and AI/Songs/<song>/")
    s.set_defaults(func=cmd_push)

    s = sub.add_parser("list", help="list the library (library.csv); adds rows for new files")
    s.add_argument("--kind"); s.add_argument("--role"); s.add_argument("--style"); s.add_argument("--status")
    s.add_argument("--camelot"); s.add_argument("--bpm", help="one value or a range, e.g. 120-126")
    s.add_argument("--energy", type=int, help="at least this energy")
    s.add_argument("--not-pushed", action="store_true")
    s.add_argument("--card-names", action="store_true", help="show the card path each file would get")
    s.set_defaults(func=cmd_list)

    s = sub.add_parser("tag", help="set role, style, energy, status or a note on library rows")
    s.add_argument("ids", nargs="+", help="four-digit ids from `tvai list`")
    s.add_argument("--role"); s.add_argument("--style"); s.add_argument("--key", help='e.g. "A minor"')
    s.add_argument("--energy", type=int, choices=range(1, 6))
    s.add_argument("--status", choices=["keep", "candidate", "reject", "archive", "remove-candidate"])
    s.add_argument("--note")
    s.set_defaults(func=cmd_tag)

    s = sub.add_parser("project", help="write a Tonverk project from a spec (docs/project-spec.md) into out-projects/")
    s.add_argument("spec", help="TOML spec, e.g. specs/ai_techno_demo.toml")
    s.add_argument("--template", default=str(PROJ_TEMPLATE), help="LOCAL copy of a device-made project (default DELICATE PLAIN)")
    s.add_argument("--out", help="new local folder (default out-projects/<name> SOUND, or <name> with --stage song)")
    # Default sound (user, 2026-11-03): every new project starts as a one-pattern sound sheet; the song comes
    # from `tvai arrange` on the user's saved sheet. --stage song writes all sections at once.
    s.add_argument("--stage", choices=("song", "sound"), default="sound",
                   help="sound (default): one pattern A01 where every track plays, to shape the sounds before "
                        "arranging with `tvai arrange`; song: every section pattern at once")
    s.set_defaults(func=cmd_project)

    s = sub.add_parser("arrange", help="stage 2: spread a saved sound sheet over the spec's sections (local copy)")
    s.add_argument("src", help="LOCAL backup of the sound sheet after the user's SAVE, e.g. backups/card/<date>/<name> SOUND")
    s.add_argument("spec", help="the song spec, e.g. specs/dub_techno_01.toml")
    s.add_argument("--out", help="new local folder (default out-projects/<name> ARR)")
    s.add_argument("--trigs", choices=("sheet", "spec"), default="sheet",
                   help="sheet (default): section tracks that play the full part take your saved A01 track "
                        "(trigs, locks, length); spec: always the spec's trigs")
    s.set_defaults(func=cmd_arrange)

    s = sub.add_parser("pattern", help="JSON summary of one pattern of a local project copy (sounds, roles, trigs)")
    s.add_argument("src", help="LOCAL backup of a project, e.g. backups/card/<date>/<name>")
    s.add_argument("--pattern", default="A01")
    s.add_argument("--json", help="write the summary to this file")
    s.set_defaults(func=cmd_pattern)

    s = sub.add_parser("arrange-pattern", help="arrange one device-made pattern into sections (local copy)")
    s.add_argument("src", help="LOCAL backup of the project that holds the pattern")
    s.add_argument("plan", help="arrangement plan TOML (docs/project-spec.md, 'Arrangement plan from one pattern')")
    s.add_argument("--out", help="new local folder (default out-projects/<plan name>)")
    s.set_defaults(func=cmd_arrange_pattern)

    s = sub.add_parser("song-rows", help="arrange one device-made pattern as song rows (local copy)")
    s.add_argument("src", help="LOCAL backup of the project that holds the pattern")
    s.add_argument("plan", help="arrangement plan TOML (docs/project-spec.md, 'Arrangement plan from one pattern')")
    s.add_argument("--out", help="new local folder (default out-projects/<plan name>)")
    s.set_defaults(func=cmd_song_rows)

    s = sub.add_parser("backup", help="back up the card's User/Projects to a new byte-checked backups/card folder")
    s.add_argument("--src", help="a User/Projects folder instead of the card (for tests)")
    s.add_argument("--dest", help="new backup folder (default backups/card/User-Projects-<YYYYMMDD-HHMM>)")
    s.set_defaults(func=cmd_backup)

    s = sub.add_parser("review", help="review one device-made pattern before arranging it (routing, sidechain, ghosts)")
    s.add_argument("src", help="LOCAL backup of the project")
    s.add_argument("--pattern", default="A01")
    s.add_argument("--out", help="write the review (Markdown) here")
    s.set_defaults(func=cmd_review)

    s = sub.add_parser("ui", aliases=["studio"], help="tvai Studio: the local page for these commands")
    s.add_argument("src", nargs="?", help="LOCAL copy of a project to open in Arrange")
    s.add_argument("--pattern", default="A01")
    s.add_argument("--plan", help="plan TOML that Arrange opens and saves for this project and pattern")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--open", action="store_true", help="open the page in the default browser")
    s.set_defaults(func=cmd_ui)

    s = sub.add_parser("sync-track", help="copy one track's sound from one pattern to the others (local copy)")
    s.add_argument("src", help="LOCAL backup of a device-saved project, e.g. backups/card/<date>/AI_TECHNO_DEMO")
    s.add_argument("--track", type=int, required=True, help="track 1 to 12")
    s.add_argument("--from", dest="frm", required=True, help="pattern that holds the sound, e.g. A03")
    s.add_argument("--to", nargs="+", help="target patterns (default: all other patterns)")
    s.add_argument("--with-mix", action="store_true", help="also copy LEV, ROUT and send levels")
    s.add_argument("--only", nargs="+", metavar="PART", help="only these parts: src fx1 fx2 lfo mix (buses: fx1 fx2 mix)")
    s.add_argument("--out", help="new local folder (default out-projects/<name> SYNC T<n>)")
    s.set_defaults(func=cmd_sync_track)

    s = sub.add_parser("vocal-chops", help="cut a vocal stem into bar-aligned phrase one-shots (Subtracks phrase kit)")
    s.add_argument("stem", help="vocal stem, e.g. out/songs/<song>/stems/<song>_vocals_full.wav")
    s.add_argument("--bpm", type=float, required=True, help="project tempo; the stem is stretched to it")
    s.add_argument("--src-bpm", type=float, help="tempo of the stem (default: the song row in out/log.jsonl)")
    s.add_argument("--key", help='e.g. "D minor" (default: the song row)')
    s.add_argument("--name", help="short name for the files (default: the song or the stem name)")
    s.add_argument("--max-bars", type=int, default=4, help="longest piece in bars (default 4)")
    s.add_argument("--pickup-steps", type=int, default=8,
                   help="a phrase starting within this many 16ths before a bar line gets a pickup (default 8)")
    s.set_defaults(func=cmd_vocal_chops)

    a = p.parse_args()
    if a.cmd == "prep" and a.kind in ("loop", "song") and not a.bpm:
        p.error(f"prep {a.kind} needs --bpm")
    a.func(a)


if __name__ == "__main__":
    main()
