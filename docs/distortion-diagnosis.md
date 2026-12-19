# Distortion diagnosis: Arabic deep house songs (2026-11-01)

Two ACE-Step 1.5 turbo songs at 122 BPM. The master chain was rebuilt from `tvai.py` and matches the saved files to one 24-bit step. Scripts: `/tmp/claude-1000/-mnt-Storage-tonverk/5871f860-555c-4d4c-b74c-ed73cb61729e/scratchpad/diag/`. No file under `tvai.py` or `out/` was changed.

## Ranked causes

1. **Summing on the Tonverk (strongest for song 2).** The four stems sum to +0.71 dBFS, with 23 samples at full scale. Song 1 sums to -0.45 dBFS: no clip, no headroom. Separation error at the peaks is the likely cause, mainly in the other and bass stems. Device behaviour: UNCONFIRMED.
2. **Master pushed too hard (my limiter).** The +4 dB gain cap puts pre-limit peaks at +3.2 dBFS, and the -0.8 dBFS sample ceiling leaves +0.2 dBTP in song 2. A steady 50 Hz tone at +3.2 dB gets a 3rd harmonic at -35 dB.
3. **Rubber Band R3 at 1.0085 (song 1 only).** Against RAW it lowers 1 to 4 kHz by 2.9 dB and raises peaks by 1 dB. The identity render (ratio 1) has identical level statistics, so the stretch causes this.
4. **Separator and rebalance (small).** The song 2 drum stem clips at save: 1.141 gain gives +0.23 dBFS, and two samples clip.
5. **ACE-Step output: not the cause.** RAW is normalised to -1.00 dBFS, with no flat tops and crest 16 to 17 dB.

## Measurements

| Stage | Song | Sample peak | True peak | LUFS | Crest | Flat tops |
|---|---|---|---|---|---|---|
| RAW | 1 | -1.00 dBFS | -1.0 dBTP | -16.3 | 17.1 dB | 0 |
| RAW | 2 | -1.00 dBFS | -0.7 dBTP | -16.1 | 16.1 dB | 0 |
| Rubber Band R3, 1.0085 | 1 | -0.01 dBFS | +0.1 dBTP | -17.3 | 19.0 dB | 0 |
| Rubber Band R2, 1.0085 | 1 | -1.71 dBFS | -1.7 dBTP | -16.5 | 16.5 dB | 0 |
| MASTER | 1 | -0.8 dBFS | -0.3 dBTP | -14.1 | 15.0 dB | 0 |
| MASTER | 2 | -0.8 dBFS | +0.2 dBTP | -11.9 | 12.1 dB | 0 |
| Sum of 4 stems | 1 | -0.45 dBFS | -0.3 dBTP | -14.2 | 15.4 dB | 0 |
| Sum of 4 stems | 2 | +0.71 dBFS | +0.5 dBTP | -12.1 | 13.8 dB | 23 samples |

Limiter: gain reduction exceeds 1 dB in 1.3% of 100 ms windows in song 2 (0.5% in song 1), and 3 dB in about 0.1%. Kick attack-to-body is unchanged (6.1 to 6.0 dB).

## What each complaint maps to

- **Vocal rough, not compressed.** Nothing in the pipeline compresses vocals; the vocal stem crest is 19 to 23 dB. Separation holes are small (2 to 4% of vocal-dominant bins). Roughness already in RAW: UNCONFIRMED.
- **Bass weak.** Not reduced by mastering (30 to 60 Hz balance matches RAW in song 2). The bass is sub-heavy, so it will sound thin on small speakers.
- **Bass distorted or clipped.** The bass stem peaks at -2 to -4 dBFS and does not clip. The clipping comes from the stem sum.
- **Kick.** The kick sits 95 to 99% in the drum stem, so the bass stem does not double it. The limiter does not reshape it.
- **Mids distorted.** Likely the summed overshoot; the 1 to 4 kHz balance matches RAW.

## Fixes

1. **Master:** gain +1 dB (not +4), sample ceiling -2.0 dBFS, attack 1.5 ms, release 200 ms. Song 2 measures -14.9 LUFS, largest reduction 2.2 dB, nothing over 3 dB, and -1.3 dBTP (at release 60). Raise the track level on the Tonverk instead.
2. **Stems:** a common -3 dB on all four before saving gives a sum near -2.3 dBFS (song 2). This is arithmetic, not re-measured. It also stops the save clip.
3. **Rubber Band:** drop `-3` (R2 was measured cleaner at 0.85%), or ask ACE-Step for the measured tempo and skip stretching. The stretched file is 16-bit, so write float or 24-bit.
4. **Vocal stem:** compress on the Tonverk, starting around 3:1 and setting by ear. No excess 4 to 8 kHz energy was found, so no de-esser or low-pass.
5. **ACE-Step:** no change needed for clipping. Settings (more steps, non-turbo model, guidance) are untested.

## Still unmeasured (UNCONFIRMED)

- Tonverk bus behaviour at 0 dBFS, and each fix's perceived effect (no device or listening tests).
- Vocal roughness in RAW versus separation (no clean vocal reference).
- Musical-noise proxy (0 to 1% everywhere, so inconclusive). ACE-Step settings. Stems after the new master.
