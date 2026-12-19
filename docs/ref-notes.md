# Reference song profiles: working notes

Status: DRAFT (2026-11-01). Script: `tvai_ref.py`. Profiles: `references/profiles/<name>.json`, one per song. Checks below are the ones run on 2026-11-01. Nothing here has been listened to.

## Inputs (ffprobe, 2026-11-01)

- `HAFT, Hrag Mikkel, Pambouk - The Shahoor's Palace (Hrag Mikkel & Pambouk Remix).flac`: FLAC 44.1 kHz stereo, 408.1 s, embedded cover art.
- `Notre Dame - Inception.mp3`: MP3 44.1 kHz stereo, 404.0 s, 320 kbps.
- `PAAX (Tulum) - Ilusiones Paralelas.flac`: FLAC 44.1 kHz stereo, 466.2 s, embedded cover art.
- The house folder was only read. The script never opens a write handle on it; the three files keep their 2026-10 timestamps (ls, 2026-11-01).

## Tools (checked 2026-11-01)

- System python3 3.14.8, numpy 2.5.4. Nothing installed.
- ffmpeg has `ebur128` (with `peak=true`).
- `vendor/analysis/.venv/bin/beat_this` runs on the MP3 and FLAC files directly (no copy). Output rows are `time  beat_position`.
- `tvai.py` imported unchanged: `load`, `load_array`, `db`, `SR`, `ANALYSIS`, `measure_bpm`.

## Loudness, true peak, LRA, crest (verified)

- Integrated LUFS from `ebur128` on the file: -14.3, -11.0, -10.3. Matches `tvai.lufs` on the 48 kHz decode for all three (-14.3, -11.0, -10.3).
- True peak is at or above the sample peak in all three (Shahoor -1.8 vs -1.97; Notre Dame +1.1 vs +0.6; PAAX -0.4 vs -0.38). Notre Dame is over 0 dBTP, which matters for any master it is used to set.
- Crest = sample peak minus RMS over both channels, in dB (defined in the script).
- Draft, UNCONFIRMED against an independent meter: LRA values (5.8, 6.1, 2.2 LU).

## Band balance and stereo width (sanity-checked on synthetic signals only)

- Balance is the mid signal's band power over its total, in dB. Bands: sub < 60, bass 60-250, low-mid 250-2000, mid 2000-6000, high > 6000 Hz.
- A 1 kHz mono tone gives 0.0 dB in low-mid and about -130 dB elsewhere. Correct.
- Independent noise in L and R gives side/mid RMS about 1.0 in every band. Correct.
- Antiphase input now gives a guarded result (no NaN). The width ratio is not meaningful when the mid is zero.
- Notre Dame has side/mid above 1 in mid (1.04) and high (1.76). Measured, not explained. Could be real width or phase problems. Not checked by ear or by correlation meter (UNCONFIRMED).

## Kick-to-bass (sanity-checked on synthetic signals only)

- A sustained 60 Hz tone gives -41 dB. Correct: no percussive energy.
- A 2 Hz train of decaying 55 Hz sine bursts gives -3.2 dB. The synthetic kick is tonal, so HPSS classes most of it as harmonic. Real kicks have a click and are expected to score higher. Not validated on a real kick (UNCONFIRMED).

## Tempo (verified by two methods)

- Beat This! times are rounded to 20 ms, and a median of single intervals is biased. Shahoor gave 115.38 that way; the period scan gives 117.01 with 784 of 786 beats on the grid and residual std 6.7 ms.
- Cross-check with `tvai.measure_bpm` (autocorrelation, target = the scan value): Shahoor 117.01, Notre Dame 120.00, PAAX 117.99 vs scan 118.0. Agrees within 0.01 BPM.
- Notre Dame has 742 of 841 beats on the grid (duplicated and missed beats). Residual std 9.0 ms.

## Downbeats (Beat This!, bar regularity checked)

- Downbeat counts are 233, 282 and 273. A regular 4/4 grid would give about a quarter of the beat count (about 196, 210, 223).
- Only 48% to 72% of gaps between consecutive downbeats are 4 beats (`bar_regular_fraction`: 0.72, 0.48, 0.61). Many gaps are 2 beats. So Beat This! downbeats are not a reliable bar grid on their own. Use them only with a vote or a check against the kick grid (UNCONFIRMED for any bar-level use).

## Key (synthetic check; real songs UNCONFIRMED)

- Synthetic chords give the right key: A minor (8A), C major (8B), D# minor (2A).
- All three real songs come out as C# minor (12A) with correlations 0.53 to 0.66. Shahoor's runner-up (E major, 0.528) is almost tied. Three identical results may be a bias (bass, tuning, modal scales), so the profile marks the key UNCONFIRMED.

## Not checked

- Downbeats against the kick grid (not compared to `song_grid`).
- LRA against a second meter.
- Real-kick behaviour of the kick-to-bass ratio.
- Key by ear or by a second method. Tuning (A4 = 440 assumed) not estimated.
- Phrase starts and part lengths (handover lists them for `tvai ref`; not in the task spec, so not built).
- Stem separation metrics (later step).

## Found, not fixed

- Beat This! downbeat gaps are often 2 beats (see Downbeats). `tvai.beat_this_downbeat` takes a majority vote over these. Its reliability on this kind of track is not checked (UNCONFIRMED). Not changed: `tvai.py` is out of scope for this task.
