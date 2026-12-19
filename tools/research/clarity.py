"""Clarity measures for one song (agent Z, 2026-11-06; project tool from agent B, 2026-11-06).

Usage: python3 tools/research/clarity.py <mix.wav> <name> [--stems VOC DRM BAS OTH] [--json out.json]

The script prints one JSON object (and writes it to --json when given). Every key is a measure of the mix or,
with --stems, of the four stems (vocals, drums, bass, other) refitted to the mix by tvai.rebalance.

What the measures mean and how to read them:

- mix_band_db: power in eight bands (40-120 Hz to 8-16 kHz), dB relative to the total power of the mix. Higher means
  more energy there. Use it to see where the mix is heavy or thin.
- mud_250_500_vs_1_2k_db: power in 250-500 Hz over power in 1-2 kHz, dB. High values (about +8 dB and up) mean a
  boxy, muddy low-mid against the presence band.
- mix_side_mid_db: side over mid power per band, dB. Side is (L - R) / 2 and mid is (L + R) / 2. Near -20 dB is a
  narrow, centred image in that band. Mono gives a value far below -80 dB. Values near 0 dB mean the band is
  mostly stereo spread.
- mix_valley_db: valley depth of the 5.3 ms band envelope, 500 Hz to 8 kHz and 2 to 8 kHz. It is the 5th percentile
  minus the 95th percentile of the envelope in dB, over the active frames (within 50 dB of the loudest). Near 0 dB
  means the sound never falls between hits (wash or drone); very negative (below -30 dB) means dry and gapped.
- mix_rise_ms_2_8k: median 10 to 90 % rise time of the 2-8 kHz envelope at each drum onset, ms. Short means a crisp
  attack; long means a soft or smeared one.
- gains: the gain each stem needed to add up to the mix (least squares, tvai.rebalance). Near 1 means the separator
  kept the balance.
- stem_band_db_rel_mix: stem power per band, dB relative to the total power of the mix. Compare the stems with
  each other in one band to see what dominates it.
- share_250_500_pct: each stem's share of the 250-500 Hz energy, per cent. A stem holding most of the 250-500 Hz
  energy is the main source of low-mid mud.
- overlap_target_by_masker: for each pair "target<masker", the share of the target's energy in a band that falls
  under the masker's energy in that band, sum of min(Pt, Pm) over sum Pt (0 to 1). High means the masker covers
  the target there. Entries are null where the two stems are more than 15 dB apart in that band (rule below).
- level_target_minus_masker_db: for each pair "target-masker", the band level of the target over the masker, dB.
  Use it to read the overlap entries (0 dB means both are equally loud in that band).
- stem_valley_db: valley depth per stem, as mix_valley_db.
- stem_rise_ms_2_8k: rise time per stem at the drum onsets, as mix_rise_ms_2_8k.
- drum_onsets: number of drum onsets found in the drum stem (the reference for the rise times).
- stem_side_mid_db: side over mid per stem and band, dB, as mix_side_mid_db.
- stem_side_mid_2_8k_db: side over mid per stem over the whole 2 to 8 kHz band as one band, dB. This is measure P2
  of the caption A/B (one number per stem; lower means narrower).

The 15 dB rule (2026-11-06, docs/findings.md): the bin overlap is a ratio artefact where the target stem is 15 dB
or more under the masker. Example: bass against other above 250 Hz gave overlap values that looked high only
because the bass was far quieter there, so the min over the sum is simply the small target. So an overlap entry is
written as null where abs(level_target_minus_masker_db) > 15 for that pair and band, and also where either stem
is more than 90 dB under the mix total in that band (near silence, the ratio is rounding noise). Read the level
shares instead for those bands. Every other value keeps its meaning and key name.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import tvai  # noqa: E402

SR = 48000
BANDS = [(40, 120), (120, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 16000)]
BNAME = ["40-120", "120-250", "250-500", "500-1k", "1-2k", "2-4k", "4-8k", "8-16k"]
STEM_NAMES = ["vocals", "drums", "bass", "other"]
NULL_LEVEL_DB = 15.0          # the 15 dB rule for overlap entries
FLOOR_DB = -90.0              # and the floor: no overlap where a stem is this far under the mix total in a band


def frames(x, N, hop):
    w = np.hanning(N).astype(np.float32)
    n = (len(x) - N) // hop + 1
    idx = np.arange(N)[None, :] + hop * np.arange(n)[:, None]
    return np.fft.rfft(x[idx] * w, axis=1)


def spec(mono, N=4096, hop=2048):
    """Power spectrogram (frames x bins) as float32."""
    return (np.abs(frames(mono.astype(np.float32), N, hop)) ** 2).astype(np.float32)


def bins(N=4096):
    f = np.fft.rfftfreq(N, 1 / SR)
    return [(f >= lo) & (f < hi) for lo, hi in BANDS], f


def band_db(P, masks, total):
    """dB of each band relative to `total` (the mix's total power, so stems are comparable with the mix)."""
    t = float(total)
    return [float(10 * np.log10(float(P[:, m].sum()) / float(t) + 1e-20)) for m in masks]


def side_mid(x, masks, N=4096, hop=2048):
    """Side over mid power per band, dB (one value per mask). Side is (L - R) / 2, mid is (L + R) / 2.
    The numerator has a floor too, so an exact mono signal gives a very low finite value, not -inf."""
    M = spec((x[:, 0] + x[:, 1]) / 2, N, hop)
    S = spec((x[:, 0] - x[:, 1]) / 2, N, hop)
    return [float(10 * np.log10((float(S[:, m].sum()) + 1e-20) / (float(M[:, m].sum()) + 1e-20))) for m in masks]


def side_mid_2_8k(x, N=4096, hop=2048):
    """Side over mid over the whole 2 to 8 kHz band as one band, dB (stem_side_mid_2_8k_db)."""
    f = np.fft.rfftfreq(N, 1 / SR)
    m = (f >= 2000) & (f < 8000)
    return side_mid(x, [m], N, hop)[0]


def env(mono, lo=500, hi=8000, N=1024, hop=256):
    """Band power envelope at 5.3 ms hops, 500 Hz to 8 kHz by default."""
    P = spec(mono, N, hop)
    f = np.fft.rfftfreq(N, 1 / SR)
    m = (f >= lo) & (f < hi)
    return P[:, m].sum(1), np.arange(len(P)) * hop / SR


def onsets(mono):
    """Drum-event times from the broadband 200 Hz to 8 kHz envelope: local maxima within 25 dB of the top, 80 ms apart."""
    e, t = env(mono, 200, 8000)
    d = 10 * np.log10(e + 1e-12)
    pk = [i for i in range(2, len(d) - 2) if d[i] == d[i - 2:i + 3].max() and d[i] > d.max() - 25]
    out, last = [], -1.0
    for i in pk:
        if t[i] - last >= 0.08:
            out.append(i)
            last = t[i]
    return out


def valley(mono, lo=500, hi=8000):
    """Valley depth: 5th percentile over 95th percentile of the 5 ms band envelope, over active frames (within
    50 dB of the loudest). Near 0 dB = the sound never falls between hits (wash or drone); very negative = dry, gapped."""
    e, _ = env(mono, lo, hi)
    d = 10 * np.log10(e + 1e-12)
    a = d[d > d.max() - 50]
    return float(np.percentile(a, 5) - np.percentile(a, 95)) if len(a) > 10 else float("nan")


def wash_and_rise(mono, ons, lo=500, hi=8000):
    """Wash: late (80-400 ms) over early (0-40 ms) band power after each onset, dB; T20 = time the envelope falls
    20 dB under its peak (ms, capped at 400). Rise: 10 to 90 % rise time of the 2-8 kHz envelope before its peak (ms)."""
    e, t = env(mono, lo, hi)
    e2, _ = env(mono, 2000, 8000, N=256, hop=48)   # 1 ms hop for the rise time (5.3 ms hop is too coarse)
    hop = t[1] - t[0]
    ratio, t20, rise = [], [], []
    for i in ons:
        j0 = i
        early = e[j0:j0 + int(0.04 / hop)].mean() + 1e-12
        late = e[j0 + int(0.08 / hop):j0 + int(0.4 / hop)].mean() + 1e-12
        ratio.append(10 * np.log10(late / early))
        seg = e[j0:j0 + int(0.4 / hop)]
        if len(seg) > 2:
            pk = int(np.argmax(seg))
            dbs = 10 * np.log10(seg / (seg[pk] + 1e-12) + 1e-12)
            below = np.flatnonzero(dbs[pk:] <= -20)
            t20.append((below[0] * hop * 1000) if len(below) else 400.0)
        k1 = int(round(j0 * hop / 0.001))             # index on the 1 ms envelope
        s = e2[max(k1 - 30, 0):k1 + 31]
        if len(s) > 2:
            pk2 = int(np.argmax(s))
            pre = s[:pk2 + 1]
            p10 = np.flatnonzero(pre <= 0.1 * s[pk2])
            p90 = np.flatnonzero(pre >= 0.9 * s[pk2])
            if len(p10) and len(p90):
                rise.append((pk2 - p10[-1]) * 1.0)    # frames of 1 ms
    med = lambda v: float(np.median(v)) if len(v) else float("nan")
    return med(ratio), med(t20), med(rise), len(ons)


def overlap_and_levels(Ps, masks, names=STEM_NAMES, total=None):
    """Masking overlap and level per ordered pair, from stem spectra `Ps` (name -> frames x bins power).

    Returns (M, R): M["i<j"] is the list of overlap values per band, sum of min(Pi, Pj) over sum Pi, with None
    where abs(R["i-j"][band]) > NULL_LEVEL_DB (the 15 dB rule); R["i-j"] is the band level of i over j, dB.
    With `total` (the mix's total power), also None where either stem's band power is more than -FLOOR_DB dB under
    it: there both stems are near silence (float32 rounding noise sits at -135 to -155 dB) and the ratio is noise
    (main session, 2026-11-06, from agent B's synthetic test)."""
    M, R = {}, {}
    for i in names:
        for j in names:
            if i == j:
                continue
            ov, lv = [], []
            for m in masks:
                pi, pj = float(Ps[i][:, m].sum()), float(Ps[j][:, m].sum())
                lvl = float(10 * np.log10(pi / (pj + 1e-20) + 1e-20))
                lv.append(lvl)
                o = float(np.minimum(Ps[i][:, m], Ps[j][:, m]).sum() / (pi + 1e-20))
                quiet = total is not None and min(pi, pj) < float(total) * 10 ** (FLOOR_DB / 10)
                ov.append(None if abs(lvl) > NULL_LEVEL_DB or quiet else round(o, 3))
            M[f"{i}<{j}"] = ov
            R[f"{i}-{j}"] = [round(v, 2) for v in lv]
    return M, R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mix")
    ap.add_argument("name")
    ap.add_argument("--stems", nargs=4, metavar=("VOC", "DRM", "BAS", "OTH"))
    ap.add_argument("--json")
    a = ap.parse_args()
    mix = tvai.load(Path(a.mix))
    n = len(mix)
    res = {"name": a.name}
    masks, f = bins()
    mono = mix.mean(1)
    P = spec(mono)
    res["mix_band_db"] = dict(zip(BNAME, [round(v, 2) for v in band_db(P, masks, P.sum())]))
    mud = 10 * np.log10(float(P[:, masks[2]].sum()) / float(P[:, masks[4]].sum()))
    res["mud_250_500_vs_1_2k_db"] = round(float(mud), 2)
    sm = side_mid(mix, masks)
    res["mix_side_mid_db"] = dict(zip(BNAME, [round(float(v), 2) for v in sm]))
    ons = onsets(mono)
    # onsets() indexes the 5.3 ms envelope; wash_and_rise maps them to the 1 ms envelope above
    _, _, rise, k = wash_and_rise(mono, ons)
    res["mix_valley_db"] = {"500-8k": round(valley(mono), 2), "2-8k": round(valley(mono, 2000, 8000), 2)}
    res["mix_rise_ms_2_8k"] = round(rise, 2)
    if a.stems:
        st = {nm: tvai.load(Path(p))[:n] for nm, p in zip(STEM_NAMES, a.stems)}
        st, gains = tvai.rebalance(mix, st)
        res["gains"] = gains
        Ps = {nm: spec(st[nm].mean(1)) for nm in STEM_NAMES}
        res["stem_band_db_rel_mix"] = {nm: dict(zip(BNAME, [round(v, 2) for v in band_db(Ps[nm], masks, P.sum())]))
                                       for nm in STEM_NAMES}
        tot250 = {nm: Ps[nm][:, masks[2]].sum() for nm in STEM_NAMES}
        s250 = sum(tot250.values())
        res["share_250_500_pct"] = {nm: round(float(100 * tot250[nm] / s250), 1) for nm in STEM_NAMES}
        M, R = overlap_and_levels(Ps, masks, total=P.sum())
        res["overlap_target_by_masker"] = M
        res["level_target_minus_masker_db"] = R
        ons_d = onsets(st["drums"].mean(1))
        res["stem_valley_db"] = {nm: {"500-8k": round(valley(st[nm].mean(1)), 2),
                                      "2-8k": round(valley(st[nm].mean(1), 2000, 8000), 2)} for nm in STEM_NAMES}
        res["stem_rise_ms_2_8k"] = {nm: round(wash_and_rise(st[nm].mean(1), ons_d)[2], 2) for nm in STEM_NAMES}
        res["drum_onsets"] = len(ons_d)
        res["stem_side_mid_db"] = {nm: dict(zip(BNAME, [round(float(v), 2) for v in side_mid(st[nm], masks)]))
                                   for nm in STEM_NAMES}
        res["stem_side_mid_2_8k_db"] = {nm: round(side_mid_2_8k(st[nm]), 2) for nm in STEM_NAMES}
    txt = json.dumps(res, indent=1)
    print(txt)
    if a.json:
        Path(a.json).write_text(txt)


if __name__ == "__main__":
    main()
