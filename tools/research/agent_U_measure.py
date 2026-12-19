#!/usr/bin/env python3
"""Measure the ARABIAN DREAMS candidate samples on the SD card (agent U, 2026-11-05).

Read-only: this script never writes to the card. It prints one block per slot; the numbers go into
docs/data/agent-U-arabian-candidates.md.

Usage:
    python3 tools/research/agent_U_measure.py [--card /run/media/USER/Tonverk] [--only "1 " "2 "]

Method (every number is computed from the audio, not from names or the catalogue):
    level      peak and RMS (dBFS); 10 ms RMS envelope at 1 ms hop
    tNN        last time (ms after the attack) that the 10 ms RMS is within NN dB of its loudest value
    attack     first 10 ms frame within 50 dB of the loudest (the lead-in before the sound)
    body       dominant frequency 30 to 150 Hz in the 120 ms after the attack (Hann, zero-padded FFT)
    centroid   spectral centroid (Hz) of the 10 ms after the attack, and of the first 300 ms
    f0         autocorrelation f0 on the 200 ms after attack + 20 ms, searched only after the first zero
               crossing of the autocorrelation (avoids the octave-down and lag-edge errors); harmonic sum
               (HPS) is printed as a cross-check; voiced median (40 ms frames within 30 dB, CLAUDE.md
               vocal method) for the sustained sounds
    h2         level of partial 2 relative to partial 1 (dB), from the measured f0
    third      drones only: level (dB, relative to the root) of the minor third, major third and fifth
               of the measured root, from the whole-file spectrum
    chroma     magnitude-weighted pitch classes 80 to 2000 Hz, 8192-point STFT over the whole file
    planned    pitch and length at a planned MIDI note: speed factor 2^((note - 60) / 12) for both
               pitch and length (Single Player NOTE 60 = original pitch; drum-set zones play at natural pitch)
    top60      highest frequency whose average power is within 60 dB of the loudest bin (rolloff check)
    edges      first and last 10 ms RMS (dBFS) and the last sample, for the loop or retrigger click check
    header     WAV format tag, channels, rate, bits (read by hand: the wave module rejects float WAV)
"""
import argparse
import os
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 48000
DEFAULT_CARD = os.path.expandvars("/run/media/$USER/Tonverk")
NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"]
SCALE_D = ["D", "Eb", "F#", "G", "A", "Bb", "C"]   # Hijaz on D
SCALE_A = ["A", "Bb", "C#", "D", "E", "F", "G"]    # Hijaz on A

F_KICK = "Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/1-Bass drums/2-Synthetic/"
F_DRUM = "Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/"
F_BASS = "Elektron/Tonverk Factory Library/3-Single Samples/2-Tonal/Basses/"
F_DRONE = "Elektron/Tonverk Factory Library/3-Single Samples/2-Tonal/Drones/"
F_TEX = "Elektron/Tonverk Factory Library/3-Single Samples/3-Textures/"
F_SET = "Elektron/Tonverk Factory Library/2-Drum Sets/"
EK = "User/Elektron Site/EuroKlang/Melodisch/"

# slot -> (kind, [(label, card path relative to the root, planned notes (D, A) or None)])
SLOTS = {
    "1 T1 kick": ("kick", [
        ("BD Hybrid Bullet (current)", F_KICK + "BD Hybrid Bullet.wav", None),
        ("BD Sahara", F_KICK + "BD Sahara.wav", None),
        ("BD Deep Air", F_DRUM + "1-Bass drums/1-Acoustic/BD Deep Air.wav", None),
    ]),
    "2 T4 bass": ("bass", [
        ("Polaroid Pulse", F_BASS + "1-Hit/Polaroid Pulse.wav", (50, 57)),
        ("Djupet", F_BASS + "1-Hit/Djupet.wav", (62, 69)),
        ("Bas Dans", F_BASS + "3-Atmospheric/Bas Dans.wav", (62, 69)),
        ("Neon Bloom", F_BASS + "1-Hit/Neon Bloom.wav", (62, 69)),
        ("Moonlit", F_BASS + "3-Atmospheric/Moonlit.wav", (62, 69)),
    ]),
    "3 T5 stab": ("stab", [
        ("CHORD Ken", "User/Elektron Site/Twin Shot Sound Pack/CHORD Ken.wav", (63, 58)),
    ]),
    "4 T8 drone": ("drone", [
        ("Soft Hum 5th", F_DRONE + "Soft Hum 5th.wav", (62, 57)),
        ("Dream Melt", F_DRONE + "Dream Melt.wav", (62, 57)),
        ("Tunnelvision", F_DRONE + "Tunnelvision.wav", (62, 57)),
        ("Wet Amp", F_DRONE + "Wet Amp.wav", (62, 57)),
    ]),
    "5 T3 key 71 wind": ("wind", [
        ("Moza Winds", F_TEX + "Field/Moza Winds.wav", (60, 60)),
        ("Wind Heck", F_TEX + "Soundscapes/Wind Heck.wav", (60, 60)),
        ("ref current M1 layer: Recordcrackles_7 (replaced on key 71)", F_SET + "3-Utility Drums/Record Crackles/Recordcrackles_7.wav", (60, 60)),
        ("alt Dusky", F_TEX + "Field/Dusky.wav", (60, 60)),
        ("alt Mabati", F_TEX + "Field/Mabati.wav", (60, 60)),
        ("alt Blöta Dagar", F_TEX + "Field/Blöta Dagar.wav", (60, 60)),
        ("alt Natur Signals", F_TEX + "Field/Natur Signals.wav", (60, 60)),
        ("alt Kilifi", F_TEX + "Field/Kilifi.wav", (60, 60)),
    ]),
    "6 T3 other keys": ("perc", [
        ("60 clap CP Classic Bullet", F_DRUM + "6-Claps/1-Universal/CP Classic Bullet.wav", (60, 60)),
        ("62 closed hat HH Vinyl", F_DRUM + "3-Hihats/1-Natural/HH Vinyl.wav", (60, 60)),
        ("64 open hat HH Hybrid Bullet open", F_DRUM + "3-Hihats/1-Natural/HH Hybrid Bullet open.wav", (60, 60)),
        ("65 rim RS Hybrid Bullet", F_DRUM + "7-Rimshots/RS Hybrid Bullet.wav", (60, 60)),
        ("67 shaker Royalty", F_SET + "1-Synthetic Drums/Royalty/7_Shaker_Royalty.wav", (60, 60)),
        ("alt 67 PC Dub Shaker", F_DRUM + "8-Percussion/2-Processed/PC Dub Shaker.wav", (60, 60)),
        ("alt 67 PC Short Shaker (Twin Shot)", "User/Elektron Site/Twin Shot Sound Pack/PC Short Shaker.wav", (60, 60)),
        ("69 ride Hybrid Bullet", F_SET + "1-Synthetic Drums/Hybrid Bullet/8_Ride_HybridBullet.wav", (60, 60)),
        ("alt 69 CY Ride Room", F_DRUM + "4-Cymbals/1-Universal/CY Ride Room.wav", (60, 60)),
        ("alt 69 PC Ride Bell Nat (Twin Shot)", "User/Elektron Site/Twin Shot Sound Pack/PC Ride Bell Nat.wav", (60, 60)),
        ("72 crash CY Hybrid Crash", F_DRUM + "4-Cymbals/1-Universal/CY Hybrid Crash.wav", (60, 60)),
    ]),
    "7 T2 keys 71 and 72": ("perc", [
        ("71 conga PC Conga Old Head", F_DRUM + "8-Percussion/1-Acoustic/PC Conga Old Head.wav", (60, 60)),
        ("72 tambourine PC Tambourine Alu", F_DRUM + "8-Percussion/1-Acoustic/PC Tambourine Alu.wav", (60, 60)),
        ("alt 72 PC Tambourine Hit", F_DRUM + "8-Percussion/1-Acoustic/PC Tambourine Hit.wav", (60, 60)),
    ]),
    "8 T6 ney": ("ney", [
        ("Euro Flute 03 D4 (D key)", EK + "Euro Flute 03 D4.wav", (60, 60)),
        ("Euro Flute 10 A4 (A key)", EK + "Euro Flute 10 A4.wav", (60, 60)),
    ]),
}


# ---------------------------------------------------------------- file and signal helpers
def header(path):
    with open(path, "rb") as f:
        head = f.read(4096)
    if head[:4] != b"RIFF" or head[8:12] != b"WAVE":
        return "not RIFF"
    pos = 12
    while pos + 8 <= len(head):
        cid = head[pos:pos + 4]
        size = struct.unpack("<I", head[pos + 4:pos + 8])[0]
        if cid == b"fmt ":
            tag, ch, rate, _, _, bits = struct.unpack("<HHIIHH", head[pos + 8:pos + 24])
            kind = {1: "PCM", 3: "float", 0xFFFE: "extensible"}.get(tag, "other")
            return f"format {tag} ({kind}), {ch} ch, {rate} Hz, {bits} bit"
        pos += 8 + size + (size & 1)
    return "no fmt chunk in first 4 KB"


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-12))


def env10(x):
    """10 ms RMS at 1 ms hop: (linear envelope, frame start in samples)."""
    w, hop = 480, 48
    n = max(1, (len(x) - w) // hop + 1)
    c = np.concatenate([[0.0], np.cumsum(x * x)])
    starts = np.arange(n) * hop
    return np.sqrt((c[starts + w] - c[starts]) / w), starts


def envelope(x):
    e, s = env10(x)
    pk = int(np.argmax(e))
    above = np.where(db(e) >= db(e[pk]) - 50)[0]
    att = int(above[0]) if len(above) else pk
    return e, s, att


def t_ms(e, s, att, drop_db):
    ok = np.where(db(e) >= db(e.max()) - drop_db)[0]
    last = int(ok[-1]) if len(ok) else 0
    return (s[last] - s[att]) / SR * 1000.0


def fft_mag(seg, nfft=2 ** 16):
    w = np.hanning(len(seg))
    return np.abs(np.fft.rfft(seg * w, nfft)), np.fft.rfftfreq(nfft, 1 / SR)


def band_peak(seg, lo, hi):
    m, f = fft_mag(seg, 2 ** 16)
    sel = (f >= lo) & (f <= hi)
    return float(f[np.argmax(np.where(sel, m, 0))])


def centroid(seg, nfft=2 ** 12):
    m, f = fft_mag(seg, nfft)
    return float((m * f).sum() / max(m.sum(), 1e-12))


def hps_f0(seg):
    m, f = fft_mag(seg, 2 ** 16)
    df = f[1] - f[0]
    best, best_v = None, -1.0
    for i in np.where((f >= 25) & (f <= 400))[0]:
        v = sum(m[int(round(f[i] * h / df))] / h for h in range(1, 6) if int(round(f[i] * h / df)) < len(m))
        if v > best_v:
            best_v, best = v, f[i]
    return float(best)


def acf_f0(seg, lo_hz=25.0, hi_hz=400.0):
    """Autocorrelation peak after the first zero crossing (the standard guard against the lag-edge error)."""
    seg = seg - seg.mean()
    n = len(seg)
    ac = np.correlate(seg, seg, "full")[n - 1:]
    ac = ac / (ac[0] + 1e-12)
    lo, hi = int(SR / hi_hz), min(int(SR / lo_hz), n - 1)
    neg = np.where(ac[lo:hi] < 0)[0]
    start = lo + (int(neg[0]) if len(neg) else 0)
    lag = start + int(np.argmax(ac[start:hi]))
    return float(SR / lag), float(ac[lag])


def second_harmonic_db(seg, f0):
    m, f = fft_mag(seg, 2 ** 16)

    def near(freq):
        sel = (f >= freq * 0.98) & (f <= freq * 1.02)
        return float(m[sel].max()) if sel.any() else 0.0
    return float(db(near(2 * f0) / max(near(f0), 1e-12)))


def partial_db(x, f0, mult):
    """Level of the partial at mult * f0 relative to the root, from the whole-file spectrum (dB)."""
    nfft = 2 ** 18
    w = np.hanning(len(x))
    m = np.abs(np.fft.rfft(x * w, nfft))
    f = np.fft.rfftfreq(nfft, 1 / SR)

    def near(freq):
        sel = (f >= freq * 0.99) & (f <= freq * 1.01)
        return float(m[sel].max()) if sel.any() else 0.0
    return float(db(near(f0 * mult) / max(near(f0), 1e-12)))


def chroma(x, lo=80.0, hi=2000.0):
    nfft, hop = 8192, 2048
    if len(x) < nfft:
        x = np.concatenate([x, np.zeros(nfft - len(x))])
    w = np.hanning(nfft)
    n = (len(x) - nfft) // hop + 1
    f = np.fft.rfftfreq(nfft, 1 / SR)
    sel = (f >= lo) & (f <= hi)
    pcs = np.round(12 * np.log2(f[sel] / 440.0) + 69).astype(int) % 12
    acc = np.zeros(12)
    for i in range(n):
        m = np.abs(np.fft.rfft(x[i * hop:i * hop + nfft] * w))[sel]
        np.add.at(acc, pcs, m)
    return acc / max(acc.sum(), 1e-12)


def spectral_peaks(x, n=8, lo=20.0, hi=2000.0):
    """Top n spectral peaks of the first 10.9 s (nfft 2^19): (Hz, nearest 12-TET note, cents, dB re strongest)."""
    seg = x[:2 ** 19]
    w = np.hanning(len(seg))
    m = np.abs(np.fft.rfft(seg * w, 2 ** 19))
    f = np.fft.rfftfreq(2 ** 19, 1 / SR)
    sel = np.where((f >= lo) & (f <= hi))[0]
    idx = [i for i in sel if 3 <= i < len(m) - 3 and m[i] == m[i - 3:i + 4].max() and m[i] > 0]
    keep = []
    for i in sorted(idx, key=lambda i: -m[i]):           # strongest first, at least 3 Hz apart
        if all(abs(f[i] - f[j]) >= 3.0 for j in keep):
            keep.append(i)
        if len(keep) == n:
            break
    idx = keep
    top = m[idx[0]] if idx else 1.0
    out = []
    for i in idx:
        midi = 69 + 12 * np.log2(f[i] / 440.0)
        note = NAMES[int(round(midi)) % 12] + str(int(round(midi)) // 12 - 1)
        out.append((float(f[i]), note, float((midi - round(midi)) * 100), float(db(m[i] / top))))
    return out


def pc_line(ch, top=6):
    order = np.argsort(-ch)[:top]
    return ", ".join(f"{NAMES[i]} {100 * ch[i]:.0f}%" for i in order)


def scale_share(ch, names):
    return 100 * float(ch[[NAMES.index(n) for n in names]].sum())


def shift_chroma(ch, semis):
    return np.roll(ch, semis % 12)


def voiced_f0(x, hop_s=0.01, win_s=0.04):
    """Autocorrelation f0 per 40 ms frame within 30 dB of the loudest (CLAUDE.md vocal method)."""
    win, hop = int(win_s * SR), int(hop_s * SR)
    n = (len(x) - win) // hop
    if n <= 0:
        return np.array([]), np.array([])
    fr = np.lib.stride_tricks.sliding_window_view(x, win)[::hop][:n]
    rms = np.sqrt((fr ** 2).mean(1) + 1e-12)
    act = db(rms) > db(rms.max()) - 30
    times, f0s = [], []
    for i in np.where(act)[0]:
        f, c = acf_f0(fr[i], 120.0, 900.0)
        if c > 0.5:
            times.append(i * hop_s)
            f0s.append(f)
    return np.array(times), np.array(f0s)


def held_runs(times, f0s, min_s=1.5, tol=60):
    """Longest run that stays within tol cents of its start and of its median: (seconds, median Hz, cents sd)."""
    best = (0.0, 0.0, 0.0)
    n = len(f0s)
    if n == 0:
        return best
    start = 0
    for i in range(1, n + 1):
        ended = i == n or abs(times[i] - times[i - 1]) > 0.02 or \
            abs(1200 * np.log2(f0s[i] / f0s[start])) > tol
        if ended:
            seg = f0s[start:i]
            med = float(np.median(seg))
            dur = times[i - 1] - times[start] + 0.01
            cents = 1200 * np.log2(seg / med)
            if dur >= min_s and np.all(np.abs(cents) <= tol) and dur > best[0]:
                best = (float(dur), med, float(cents.std()))
            start = i
    return best


def rms_db(seg):
    return float(db(np.sqrt((seg ** 2).mean()))) if len(seg) else -999.0


def top60_hz(x):
    nfft, hop = 4096, 2048
    w = np.hanning(nfft)
    n = max(1, (len(x) - nfft) // hop + 1)
    acc = np.zeros(nfft // 2 + 1)
    for i in range(n):
        acc += np.abs(np.fft.rfft(x[i * hop:i * hop + nfft] * w)) ** 2
    f = np.fft.rfftfreq(nfft, 1 / SR)
    ok = np.where(db(acc) > db(acc.max()) - 60)[0]
    return float(f[ok[-1]])


def share_above(x, lo, hi):
    nfft, hop = 4096, 2048
    w = np.hanning(nfft)
    n = max(1, (len(x) - nfft) // hop + 1)
    f = np.fft.rfftfreq(nfft, 1 / SR)
    sel = (f >= lo) & (f <= hi)
    tot = hit = 0.0
    for i in range(n):
        p = np.abs(np.fft.rfft(x[i * hop:i * hop + nfft] * w)) ** 2
        tot += p.sum()
        hit += p[sel].sum()
    return 100 * hit / max(tot, 1e-12)


# ---------------------------------------------------------------- measurement per kind
def measure(kind, x, rel):
    e, s, att = envelope(x)
    a = int(s[att])
    out = {
        "seconds": len(x) / SR,
        "peak_dbfs": float(db(np.abs(x).max())),
        "rms_dbfs": rms_db(x),
        "t12_ms": t_ms(e, s, att, 12),
        "t20_ms": t_ms(e, s, att, 20),
        "t30_ms": t_ms(e, s, att, 30),
        "t40_ms": t_ms(e, s, att, 40),
        "attack_lead_ms": a / SR * 1000.0,
        "top60_hz": top60_hz(x),
        "edge_first10_dbfs": rms_db(x[:int(0.01 * SR)]),
        "edge_last10_dbfs": rms_db(x[-int(0.01 * SR):]),
        "edge_last_sample": float(x[-1]),
    }
    if kind == "kick":
        out["body_hz"] = band_peak(x[a:a + int(0.12 * SR)], 30, 150)
        out["click_centroid_10ms_hz"] = centroid(x[a:a + int(0.01 * SR)])
    if kind in ("bass", "drone") or rel.endswith("Conga Old Head.wav"):
        w0 = x[a + int(0.02 * SR):a + int(0.22 * SR)]
        if len(w0) < int(0.2 * SR):
            w0 = x[a:a + int(0.2 * SR)]
        f_acf, c = acf_f0(w0)
        f_hps = hps_f0(w0)
        out["f0_acf_hz"] = f_acf
        out["f0_acf_corr"] = c
        out["f0_hps_hz"] = f_hps
        out["f0_hps_vs_acf_pct"] = 100 * (f_hps - f_acf) / f_acf
        out["h2_db"] = second_harmonic_db(w0, f_acf)
        out["centroid_300ms_hz"] = centroid(x[a:a + int(0.3 * SR)])
        out["f0_hz"] = f_acf
        out["peaks"] = spectral_peaks(x)
    if kind == "perc":
        out["centroid_10ms_hz"] = centroid(x[a:a + int(0.01 * SR)])
        out["centroid_300ms_hz"] = centroid(x[a:a + int(0.3 * SR)])
        if rel.endswith("Conga Old Head.wav"):
            f_acf, c = acf_f0(x[a:a + int(0.15 * SR)], 80.0, 400.0)
            out["f0_acf_hz"] = f_acf
            out["f0_acf_corr"] = c
    if kind in ("stab", "drone", "ney"):
        out["chroma"] = chroma(x)
    if kind in ("wind", "drone", "ney", "stab", "perc", "kick"):
        out["share_8_16khz_pct"] = share_above(x, 8000, 16000)
    if kind == "stab":
        out["peaks"] = spectral_peaks(x)
    if kind == "drone":
        out["first50_dbfs"] = rms_db(x[:int(0.05 * SR)])
        out["last50_dbfs"] = rms_db(x[-int(0.05 * SR):])
        out["peaks"] = spectral_peaks(x)
    if kind == "wind":
        out["share_1_8khz_pct"] = share_above(x, 1000, 8000)
        out["share_100_1000hz_pct"] = share_above(x, 100, 1000)
        act = db(e) > db(e.max()) - 60
        ea = db(e[act])
        out["level_sd_db"] = float(ea.std())
        out["level_p5_p95_db"] = float(np.percentile(ea, 95) - np.percentile(ea, 5))
        out["first50_dbfs"] = rms_db(x[:int(0.05 * SR)])
        out["last50_dbfs"] = rms_db(x[-int(0.05 * SR):])
    if kind == "ney":
        times, f0s = voiced_f0(x)
        if len(f0s):
            out["voiced_median_hz"] = float(np.median(f0s))
            out["voiced_cents_sd"] = float(1200 * np.log2(f0s / np.median(f0s)).std())
            hd, hm, hsd = held_runs(times, f0s)
            out["held_s"] = hd
            out["held_hz"] = hm
            out["held_cents_sd"] = hsd
            out["voiced_s"] = len(f0s) * 0.01
        out["f0_hz"] = out.get("voiced_median_hz", out.get("f0_acf_hz"))
    return out


def planned(kind, m, note):
    k = 2 ** ((note - 60) / 12.0)
    res = {"note": note, "speed": k, "length_s": m["seconds"] / k,
           "t12_ms": m["t12_ms"] / k, "t30_ms": m["t30_ms"] / k}
    if m.get("f0_hz"):
        res["f0_hz"] = m["f0_hz"] * k
    return res


def report(kind, label, rel, m, notes, file_info):
    print(f"- {label}")
    print(f"  path: {rel}")
    print(f"  file: {file_info}; {m['seconds']:.3f} s; peak {m['peak_dbfs']:.1f} dBFS; rms {m['rms_dbfs']:.1f} dBFS")
    print(f"  decay from loudest 10 ms RMS: t12 {m['t12_ms']:.0f} ms, t20 {m['t20_ms']:.0f} ms, t30 {m['t30_ms']:.0f} ms, "
          f"t40 {m['t40_ms']:.0f} ms (lead-in {m['attack_lead_ms']:.0f} ms)")
    print(f"  top60 {m['top60_hz']:.0f} Hz; edges: first 10 ms {m['edge_first10_dbfs']:.1f} dBFS, last 10 ms "
          f"{m['edge_last10_dbfs']:.1f} dBFS, last sample {m['edge_last_sample']:.4f}")
    for key in ("body_hz", "click_centroid_10ms_hz", "f0_acf_hz", "f0_acf_corr", "f0_hps_hz", "f0_hps_vs_acf_pct",
                "h2_db", "centroid_300ms_hz", "centroid_10ms_hz", "share_8_16khz_pct", "share_1_8khz_pct",
                "share_100_1000hz_pct", "first50_dbfs", "last50_dbfs",
                "level_sd_db", "level_p5_p95_db", "voiced_median_hz", "voiced_cents_sd", "held_s", "held_hz",
                "held_cents_sd", "voiced_s"):
        if key in m:
            print(f"  {key}: {m[key]:.2f}")
    if "peaks" in m:
        print("  spectral peaks (Hz, note, cents, dB re strongest): " + "; ".join(
            f"{hz:.1f} {nt} {c:+.0f}c {d:.0f}" for hz, nt, c, d in m["peaks"]))
    if "chroma" in m and m["chroma"] is not None:
        print(f"  chroma (original): {pc_line(m['chroma'], 12)}")
    if notes and kind != "kick":
        for nt, lab in zip(notes, ("D", "A")):
            pl = planned(kind, m, nt)
            line = (f"  planned note {nt} ({lab} key): speed x{pl['speed']:.3f}; length {pl['length_s']:.3f} s; "
                    f"t12 {pl['t12_ms']:.0f} ms; t30 {pl['t30_ms']:.0f} ms; "
                    f"decay within one 8th (246 ms) to -30 dB: {'yes' if pl['t30_ms'] <= 246 else 'no'}")
            if "f0_hz" in pl and kind == "bass":
                line += f"; f0 {pl['f0_hz']:.2f} Hz"
            print(line)
            if "chroma" in m and m["chroma"] is not None and kind in ("stab", "drone"):
                sh = shift_chroma(m["chroma"], nt - 60)
                print(f"    predicted chroma at note {nt}: {pc_line(sh, 12)}; share inside D Hijaz "
                      f"{scale_share(sh, SCALE_D):.1f}%, inside A Hijaz {scale_share(sh, SCALE_A):.1f}%")
            if kind == "ney":
                print(f"    held run at note {nt}: {m.get('held_s', 0):.2f} s (cents sd {m.get('held_cents_sd', 0):.1f})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--card", default=DEFAULT_CARD)
    ap.add_argument("--only", nargs="*", default=None, help="slot-name prefixes, e.g. '1 ' '2 '")
    args = ap.parse_args()
    card = Path(args.card)
    if not card.is_dir():
        print(f"card not mounted at {card}", file=sys.stderr)
        sys.exit(2)

    measured, missing, budget_paths, slots_filled = 0, [], set(), 0
    for slot, (kind, cands) in SLOTS.items():
        if args.only and not any(slot.startswith(o) for o in args.only):
            continue
        print(f"\n## SLOT {slot}")
        ok = 0
        for label, rel, notes in cands:
            p = card / rel
            if not p.is_file():
                missing.append(rel)
                print(f"- MISSING {label}: {rel}")
                continue
            ok += 1
            measured += 1
            budget_paths.add(p)
            m = measure(kind, load(p), rel)
            report(kind, label, rel, m, notes, header(p))
        slots_filled += 1 if ok else 0
    print("\n## BUDGET AND CARD CHECK")
    total = sum(os.stat(p).st_size for p in budget_paths)
    print(f"candidate files measured: {measured}; distinct files: {len(budget_paths)}; missing on the card: {len(missing)}")
    for r in missing:
        print(f"  missing: {r}")
    print(f"bytes read (factory and Elektron Site, free against the 30-file / 100 MB AI budget): {total / 1e6:.1f} MB")
    print(f"slots with at least one measured candidate: {slots_filled} of {len(SLOTS)}")


if __name__ == "__main__":
    main()
