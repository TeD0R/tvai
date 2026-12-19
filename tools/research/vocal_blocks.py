"""Per-8-bar vocal profile of a vocal stem: voiced share, onset (syllable) rate, held-note seconds, top pitch classes,
and a self-similarity score (which 8-bar blocks repeat). Written 2026-11-05 for ARABIAN DREAMS.
Usage: python3 tools/research/vocal_blocks.py <vocal.wav> <bpm> <first_downbeat_s>"""
import sys, subprocess, numpy as np
NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"]
SR = 16000
p, bpm, t0 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True, check=True).stdout, np.float32)
win, hop = int(0.04 * SR), int(0.01 * SR)
n = (len(x) - win) // hop
fr = np.lib.stride_tricks.sliding_window_view(x, win)[::hop][:n]
rms = np.sqrt((fr ** 2).mean(1) + 1e-12); db = 20 * np.log10(rms / rms.max())
act = db > -30
lo, hi = int(SR / 900), int(SR / 120)
f0 = np.full(n, np.nan); w = np.hanning(win)
for i in np.where(act)[0]:
    F = np.fft.rfft(fr[i] * w, 2 * win); ac = np.fft.irfft(np.abs(F) ** 2)[:win]; ac /= ac[0] + 1e-12
    k = lo + np.argmax(ac[lo:hi])
    if ac[k] > 0.5:
        f0[i] = SR / k
midi = 69 + 12 * np.log2(f0 / 440)
# onsets: rise of 10 ms energy by >= 6 dB over 50 ms, min gap 120 ms
e = np.convolve(db, np.ones(5) / 5, "same")
rise = e[5:] - e[:-5]
on = np.where((rise[1:] >= 6) & (rise[:-1] < 6) & act[6:])[0] + 5
on = on[np.insert(np.diff(on) > 12, 0, True)]
bar = 4 * 60 / bpm
seg = 8 * bar
nseg = int((len(x) / SR - t0) // seg)
prof = []
print("bars     voiced  syll/s  held>=1s(s)  top pitch classes")
for s in range(nseg):
    a, b = int((t0 + s * seg) / 0.01), int((t0 + (s + 1) * seg) / 0.01)
    m = midi[a:b]; v = ~np.isnan(m)
    pc = np.round(m[v]).astype(int) % 12
    h = np.bincount(pc, minlength=12) / max(1, v.sum())
    prof.append(np.concatenate([h, [v.mean()]]))
    # held: runs within 60 cents
    held, st = 0.0, None
    for i in range(len(m)):
        if np.isnan(m[i]):
            if st is not None and (i - st) * 0.01 >= 1.0: held += (i - st) * 0.01
            st = None; continue
        if st is None: st = i; continue
        if abs(m[i] - np.nanmedian(m[st:i])) > 0.6:
            if (i - st) * 0.01 >= 1.0: held += (i - st) * 0.01
            st = i
    if st is not None and (len(m) - st) * 0.01 >= 1.0: held += (len(m) - st) * 0.01
    rate = ((on >= a) & (on < b)).sum() / seg
    top = " ".join(f"{NAMES[i]}{100*h[i]:.0f}" for i in np.argsort(-h)[:4])
    print(f"{s*8+1:3d}-{s*8+8:3d}  {100*v.mean():4.0f} %  {rate:5.2f}   {held:6.1f}       {top}")
P = np.array(prof); P = P / (np.linalg.norm(P, axis=1, keepdims=True) + 1e-9)
C = P @ P.T
print("most similar block pairs (cosine of pitch-class profile):")
pairs = sorted(((C[i, j], i, j) for i in range(nseg) for j in range(i + 2, nseg)), reverse=True)[:12]
for c, i, j in pairs:
    print(f"  bars {i*8+1}-{i*8+8} ~ bars {j*8+1}-{j*8+8}: {c:.3f}")
