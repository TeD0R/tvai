# Agent G: vocal stems measured for 128 BPM (A minor)

Measured on the two BS-RoFormer vocal stems already in `out/songs/`. Nothing was generated, separated or installed. All numbers come from `/tmp/claude-1000/agentG/measure.py`, `stretch.py` and `tables.py` (run with `python3 -I`). Raw JSON: `/tmp/claude-1000/agentG/song1.json`, `song2.json`, `stretch.json`, `candidates.json`.

## 1. Answer

Yes, the stems are usable at 128 BPM, but only as phrases that have been time-stretched first. Use the tempo multiplier `128 / source BPM` in `rubberband -3 -T`: 1.04031 for song 1 (123.04 BPM) and 1.04918 for song 2 (122.0 BPM). On three test phrases the stretch kept the median pitch within 1.3 cents (stretch.py). A stretched phrase is not an exact number of bars, so bar-cutting needs a separate step.

Vocal content (vocal stem, 40 ms frames, activity within 30 dB of the loudest frame):

- Song 1: 20 phrases, 93.8 s voiced (39% of the stem), 8 held notes of 1.5 s or longer, longest 3.22 s. Vocal starts at 4.34 s (bar 3) and ends at 237.8 s.
- Song 2: 28 phrases, 106.3 s voiced (30%), 4 held notes of 1.5 s or longer, longest 3.67 s (the note at file start, bar 1). Vocal ends at 290.6 s (about bar 148), not bar 153 as CLAUDE.md says.
- Pitch centre fits A minor: 88.8% of voiced time on A minor notes (song 1) and 87.9% (song 2). Chance level for a 7-note scale is 58.3%. The tonic is not well separated: E minor (87.0%) and D minor (86.6%) come close to A minor (88.8%) in song 1 (see section 3).
- Tuning sits on equal temperament at A440 (median offset +0.1 and +0.2 cents).

## 2. Phrase tables per song (phrases are runs of activity with at least 0.4 s of silence between them)

Bar positions use the song BPM with bar 1 = sample 0. Held note = voiced run whose pitch stays within 60 cents of its running median for at least 1.5 s. Clear start = first voiced frame within 150 ms of the phrase start. Unvoiced active share is the share of active frames that are not voiced (breath, noise, bleed). Levels are on the mono downmix of the stem.

### Song 1 (ya-leil, 123.04 BPM)

Phrases: 20 (runs under 0.3 s dropped: 1).

| # | start s | bar.beat (song BPM) | length s | length bars | median Hz | nearest note | cents off | held >=1.5 s | longest note s | voiced share | unvoiced active share | clear start | peak dBFS | RMS dBFS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4.34 | 3.1+0.90 | 5.19 | 2.66 | 289.3 | D4 | -26.1 | 1 | 1.97 | 0.92 | 0.08 | yes | -16.3 | -28.4 |
| 2 | 19.45 | 10.4+0.89 | 7.24 | 3.71 | 318.8 | D#4 | +42.1 | 1 | 2.53 | 0.73 | 0.26 | yes | -8.1 | -22.7 |
| 3 | 27.77 | 15.1+0.95 | 3.47 | 1.78 | 300.8 | D4 | +41.4 | 0 | 0.47 | 0.81 | 0.19 | yes | -4.8 | -18.0 |
| 4 | 35.20 | 19.1+0.18 | 2.47 | 1.27 | 427.8 | A4 | -48.7 | 0 | 0.24 | 0.84 | 0.10 | yes | -8.5 | -20.9 |
| 5 | 38.19 | 20.3+0.31 | 3.72 | 1.91 | 291.4 | D4 | -13.4 | 0 | 0.40 | 0.85 | 0.15 | yes | -4.4 | -17.1 |
| 6 | 44.72 | 23.4+0.71 | 4.33 | 2.22 | 261.4 | C4 | -1.7 | 1 | 2.72 | 0.96 | 0.04 | yes | -8.3 | -20.5 |
| 7 | 52.55 | 27.4+0.76 | 4.69 | 2.40 | 261.3 | C4 | -1.9 | 1 | 2.72 | 0.93 | 0.04 | yes | -7.4 | -19.8 |
| 8 | 59.30 | 31.2+0.60 | 1.35 | 0.69 | 330.4 | E4 | +4.1 | 0 | 0.37 | 0.76 | 0.24 | no | -3.8 | -17.7 |
| 9 | 61.29 | 32.2+0.69 | 7.37 | 3.78 | 335.0 | E4 | +27.9 | 0 | 0.50 | 0.79 | 0.17 | no | -3.9 | -17.9 |
| 10 | 69.09 | 36.2+0.68 | 5.73 | 2.94 | 350.7 | F4 | +7.2 | 0 | 0.43 | 0.83 | 0.11 | no | -4.5 | -18.0 |
| 11 | 107.70 | 56.1+0.86 | 7.20 | 3.69 | 293.4 | D4 | -1.5 | 0 | 0.52 | 0.76 | 0.18 | yes | -3.3 | -18.9 |
| 12 | 115.31 | 60.1+0.46 | 3.53 | 1.81 | 326.9 | E4 | -14.6 | 0 | 0.18 | 0.53 | 0.42 | yes | -3.4 | -20.1 |
| 13 | 119.21 | 62.1+0.46 | 21.72 | 11.14 | 329.6 | E4 | +0.1 | 1 | 2.19 | 0.77 | 0.20 | yes | -3.3 | -19.2 |
| 14 | 141.75 | 73.3+0.68 | 7.05 | 3.61 | 330.8 | E4 | +6.0 | 1 | 3.22 | 0.94 | 0.05 | yes | -5.2 | -20.2 |
| 15 | 149.62 | 77.3+0.82 | 7.43 | 3.81 | 380.4 | F#4 | +48.1 | 0 | 1.43 | 0.81 | 0.18 | yes | -5.1 | -19.6 |
| 16 | 157.43 | 81.3+0.84 | 7.37 | 3.78 | 402.8 | G4 | +46.9 | 1 | 1.73 | 0.90 | 0.09 | yes | -4.9 | -16.9 |
| 17 | 165.22 | 85.3+0.81 | 3.24 | 1.66 | 519.5 | C5 | -12.4 | 0 | 0.26 | 0.97 | 0.03 | yes | -9.5 | -25.3 |
| 18 | 202.81 | 104.4+0.90 | 4.00 | 2.05 | 291.0 | D4 | -15.8 | 0 | 0.89 | 0.83 | 0.14 | yes | -6.4 | -21.3 |
| 19 | 208.28 | 107.4+0.11 | 3.43 | 1.76 | 293.4 | D4 | -1.8 | 0 | 1.02 | 0.54 | 0.41 | yes | -9.2 | -26.7 |
| 20 | 233.18 | 120.3+0.17 | 4.66 | 2.39 | 299.2 | D4 | +32.2 | 1 | 1.81 | 0.93 | 0.07 | yes | -7.9 | -22.1 |

### Song 2 (ya-leil-v2, 122.0 BPM)

Phrases: 28 (runs under 0.3 s dropped: 8).

| # | start s | bar.beat (song BPM) | length s | length bars | median Hz | nearest note | cents off | held >=1.5 s | longest note s | voiced share | unvoiced active share | clear start | peak dBFS | RMS dBFS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.00 | 1.1 | 6.10 | 3.10 | 329.9 | E4 | +1.6 | 1 | 3.67 | 0.81 | 0.00 | yes | -13.1 | -26.6 |
| 2 | 22.61 | 12.2+0.97 | 6.80 | 3.46 | 494.9 | B4 | +3.4 | 2 | 1.54 | 0.89 | 0.00 | yes | -12.0 | -25.1 |
| 3 | 30.42 | 16.2+0.85 | 0.56 | 0.28 | 394.4 | G4 | +10.6 | 0 | 0.18 | 0.93 | 0.07 | yes | -17.0 | -29.0 |
| 4 | 35.37 | 18.4+0.92 | 5.38 | 2.73 | 328.4 | E4 | -6.6 | 1 | 2.38 | 0.92 | 0.08 | yes | -5.7 | -19.8 |
| 5 | 42.86 | 22.4+0.15 | 4.59 | 2.33 | 293.4 | D4 | -1.5 | 0 | 0.86 | 0.84 | 0.12 | yes | -5.7 | -18.8 |
| 6 | 49.37 | 26.1+0.39 | 3.23 | 1.64 | 292.7 | D4 | -5.7 | 0 | 0.37 | 0.53 | 0.44 | yes | -3.5 | -20.1 |
| 7 | 53.38 | 28.1+0.54 | 4.32 | 2.20 | 292.5 | D4 | -6.7 | 0 | 0.41 | 0.72 | 0.18 | yes | -6.3 | -18.5 |
| 8 | 58.83 | 30.4+0.62 | 0.44 | 0.22 | 329.4 | E4 | -1.3 | 0 | 0.15 | 0.61 | 0.38 | yes | -21.5 | -33.8 |
| 9 | 62.26 | 32.3+0.60 | 1.76 | 0.89 | 294.5 | D4 | +4.9 | 0 | 0.37 | 0.76 | 0.11 | yes | -8.0 | -24.2 |
| 10 | 68.57 | 35.4+0.43 | 0.73 | 0.37 | 329.9 | E4 | +1.3 | 0 | 0.29 | 0.61 | 0.00 | yes | -15.3 | -30.6 |
| 11 | 70.19 | 36.3+0.72 | 13.37 | 6.80 | 418.1 | G#4 | +11.5 | 0 | 0.54 | 0.67 | 0.29 | yes | -2.8 | -20.2 |
| 12 | 85.70 | 44.3+0.26 | 6.45 | 3.28 | 265.9 | C4 | +27.9 | 0 | 0.42 | 0.68 | 0.26 | yes | -2.7 | -19.6 |
| 13 | 123.79 | 63.4+0.71 | 7.03 | 3.57 | 293.1 | D4 | -3.4 | 0 | 0.42 | 0.67 | 0.26 | yes | -5.1 | -19.5 |
| 14 | 131.49 | 67.4+0.36 | 3.01 | 1.53 | 262.0 | C4 | +2.5 | 0 | 0.18 | 0.37 | 0.62 | yes | -4.9 | -20.9 |
| 15 | 135.38 | 69.4+0.27 | 3.05 | 1.55 | 229.4 | A#3 | -27.5 | 0 | 0.23 | 0.72 | 0.27 | yes | -1.9 | -19.1 |
| 16 | 140.70 | 72.3+0.09 | 1.58 | 0.80 | 348.9 | F4 | -1.4 | 0 | 0.64 | 0.88 | 0.10 | yes | -18.5 | -31.7 |
| 17 | 142.88 | 73.3+0.52 | 1.81 | 0.92 | 294.3 | D4 | +4.0 | 0 | 0.42 | 0.83 | 0.01 | yes | -8.7 | -22.4 |
| 18 | 150.83 | 77.3+0.69 | 13.18 | 6.70 | 416.0 | G#4 | +2.8 | 0 | 0.73 | 0.67 | 0.30 | yes | -2.6 | -19.9 |
| 19 | 166.34 | 85.3+0.22 | 1.64 | 0.83 | 294.8 | D4 | +6.5 | 0 | 0.25 | 0.58 | 0.39 | yes | -5.4 | -20.4 |
| 20 | 168.36 | 86.3+0.33 | 4.20 | 2.13 | 260.3 | C4 | -8.9 | 0 | 0.41 | 0.69 | 0.31 | yes | -5.6 | -19.6 |
| 21 | 186.47 | 95.4+0.16 | 0.31 | 0.16 | 329.4 | E4 | -1.4 | 0 | 0.20 | 0.86 | 0.00 | yes | -33.1 | -38.5 |
| 22 | 188.17 | 96.3+0.61 | 22.30 | 11.34 | 391.9 | G4 | -0.5 | 0 | 1.12 | 0.71 | 0.20 | yes | -5.2 | -22.3 |
| 23 | 211.70 | 108.3+0.46 | 16.85 | 8.57 | 439.9 | A4 | -0.4 | 0 | 1.24 | 0.71 | 0.24 | yes | -3.1 | -21.5 |
| 24 | 231.28 | 118.3+0.27 | 1.59 | 0.81 | 293.6 | D4 | -0.2 | 0 | 0.21 | 0.59 | 0.38 | yes | -4.9 | -20.5 |
| 25 | 233.28 | 119.3+0.34 | 4.17 | 2.12 | 249.4 | B3 | +17.3 | 0 | 0.39 | 0.71 | 0.29 | yes | -4.1 | -18.2 |
| 26 | 272.62 | 139.3+0.33 | 9.15 | 4.65 | 332.4 | E4 | +14.3 | 0 | 0.51 | 0.69 | 0.26 | yes | -2.7 | -18.6 |
| 27 | 284.39 | 145.3+0.26 | 1.52 | 0.77 | 292.7 | D4 | -5.7 | 0 | 0.21 | 0.47 | 0.53 | yes | -4.0 | -18.9 |
| 28 | 286.37 | 146.3+0.29 | 4.19 | 2.13 | 250.3 | B3 | +23.4 | 0 | 0.40 | 0.70 | 0.29 | yes | -2.9 | -17.1 |


## 3. Pitch centre against A minor

Share of voiced frames by pitch class (nearest semitone to the measured pitch, %):

| Song | C | C# | D | D# | E | F | F# | G | G# | A | A# | B | A minor (A B C D E F G) | Top minor-tonic fits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Song 1 | 12.6 | 3.6 | 14.8 | 1.4 | 30.6 | 3.5 | 1.6 | 9.0 | 2.2 | 13.8 | 2.3 | 4.5 | 88.8 | Am 88.8, Em 87.0, Dm 86.6 |
| Song 2 | 7.1 | 4.6 | 18.0 | 1.6 | 18.4 | 4.6 | 0.8 | 11.7 | 3.3 | 22.7 | 1.8 | 5.4 | 87.9 | Am 87.9, Dm 84.2, Em 84.1 |

Reading: the pitch set fits A minor, and C major has the same set, so the share cannot tell them apart. The tonic is weak evidence. Song 1 puts most time on E (30.6%), the fifth of A minor, so it could be heard as E minor on a Tonverk track. Song 2 leans on A (22.7%) and D (18.0%), which fits A minor better. Keep the 88% figure as the measure of fit and leave the tonic to the ear.

## 4. Stretch to 128 BPM and pitch check

Method: phrase cut from the stereo stem with 20 ms of padding at each end, then `rubberband -q -3 -T <128/bpm>` (R3 finer engine; `tvai.py` notes that `-3` once dulled 1-4 kHz, so the audio should be listened to). Pitch measured with the same estimator before and after.

| Phrase | Source BPM | Tempo ratio | Length before s | Length after s | Expected after s | Length at 128 (bars) | Median Hz before | Median Hz after | Shift cents | Voiced frames before / after |
|---|---|---|---|---|---|---|---|---|---|---|
| song1 phrase 6 (23.4+0.71) | 123.04 | 1.04031 | 4.370 | 4.201 | 4.201 | 2.24 | 261.37 | 261.43 | +0.4 | 413 / 400 |
| song1 phrase 14 (73.3+0.68) | 123.04 | 1.04031 | 7.090 | 6.815 | 6.815 | 3.64 | 330.77 | 330.63 | -0.7 | 661 / 628 |
| song2 phrase 2 (12.2+0.97) | 122.00 | 1.04918 | 6.840 | 6.519 | 6.519 | 3.48 | 494.30 | 494.67 | +1.3 | 662 / 631 |

Output files (scratch, not in `out/`): `/tmp/claude-1000/agentG/song1_p06_128.wav`, `/tmp/claude-1000/agentG/song1_p14_128.wav`, `/tmp/claude-1000/agentG/song2_p02_128.wav`, with the `_orig` cuts next to them. Pitch is kept. Lengths scale by the ratio exactly (after = before / ratio). The stretched phrase lengths are fractional bars (2.24, 3.64, 3.48), so the phrase does not start and end on a bar line after stretching. Cut it to the nearest bar line, or use it as a one-shot.

## 5. Ten best phrases for one-shot use

### Ten best one-shot phrases

| rank | song | phrase | start s | bar.beat | length bars | median Hz | nearest note | held >=1.5 s | longest note s | voiced share | unvoiced active share | rho median | peak dBFS | score |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | song2 | 2 | 22.61 | 12.2+0.97 | 3.46 | 494.9 | B4 | 2 | 1.54 | 0.89 | 0.00 | 0.997 | -12.0 | 13.72 |
| 2 | song1 | 6 | 44.72 | 23.4+0.71 | 2.22 | 261.4 | C4 | 1 | 2.72 | 0.96 | 0.04 | 0.966 | -8.3 | 13.69 |
| 3 | song1 | 14 | 141.75 | 73.3+0.68 | 3.61 | 330.8 | E4 | 1 | 3.22 | 0.94 | 0.05 | 0.983 | -5.2 | 13.65 |
| 4 | song1 | 7 | 52.55 | 27.4+0.76 | 2.40 | 261.3 | C4 | 1 | 2.72 | 0.93 | 0.04 | 0.964 | -7.4 | 13.59 |
| 5 | song2 | 1 | 0.00 | 1.1 | 3.10 | 329.9 | E4 | 1 | 3.67 | 0.81 | 0.00 | 0.993 | -13.1 | 13.43 |
| 6 | song2 | 4 | 35.37 | 18.4+0.92 | 2.73 | 328.4 | E4 | 1 | 2.38 | 0.92 | 0.08 | 0.982 | -5.7 | 13.25 |
| 7 | song1 | 1 | 4.34 | 3.1+0.90 | 2.66 | 289.3 | D4 | 1 | 1.97 | 0.92 | 0.08 | 0.982 | -16.3 | 12.42 |
| 8 | song1 | 2 | 19.45 | 10.4+0.89 | 3.71 | 318.8 | D#4 | 1 | 2.53 | 0.73 | 0.26 | 0.932 | -8.1 | 12.28 |
| 9 | song1 | 20 | 233.18 | 120.3+0.17 | 2.39 | 299.2 | D4 | 1 | 1.81 | 0.93 | 0.07 | 0.952 | -7.9 | 12.13 |
| 10 | song1 | 16 | 157.43 | 81.3+0.84 | 3.78 | 402.8 | G4 | 1 | 1.73 | 0.90 | 0.09 | 0.972 | -4.9 | 11.86 |

Candidates: phrases 1 to 4 bars long at the source BPM, with the score `2 x held notes + 2 x min(longest note, 2.5 s) + 3 x voiced share + 2 x median periodicity - 3 x unvoiced active share + 2 (clear start)`. The score was chosen by me; it has not been tested against listening. Bar positions are at the source BPM; after stretching to 128 they keep the same bar count.



## 6. Commands run and counts

- `python3 -I measure.py <song 1 vocals> 123.04 song1 song1.json`: 20 phrases, 1 short run dropped (under 0.3 s), 8 held notes, 93.8 s voiced. Run twice (the second after fixing two placeholder fields in the output; the first run's `rho_median` values were wrong and are not used).
- `python3 -I measure.py <song 2 vocals> 122.0 song2 song2.json`: 28 phrases, 8 short runs dropped, 4 held notes, 106.3 s voiced.
- `python3 -I rank.py`: 31 phrases of 1 to 4 bars scored; top 10 written to `candidates.json`.
- `python3 -I tailcheck.py`: song 2 level per 10 s from 270 s. Frames within 30 dB of the peak end at about 291 s; from 300 s on, frames sit at -33 to -60 dB and none is active.
- `python3 -I stretch.py`: 3 phrases stretched with `rubberband -q -3 -T`, each measured before and after. Durations match the expected values to 0.001 s.
- `python3 -I tables.py`: wrote `tables.md`.
- Counts of rows in the tables above come from `tables.md` (20 + 28 phrase rows, 10 one-shot rows).
- No `tvai.py`, `out/`, `tools/`, `lyrics/` or card changes. No installs, no model runs.

Discrepancy with the notes in CLAUDE.md (song 2): the vocal stem goes silent at about 291 s (bar 148), not at bar 153. The held-note count is 4 of 1.5 s or longer, not 5. The longest held note is 3.67 s (at file start), not 2.5 s. Possible cause: different thresholds in the earlier check. Not resolved here.

## 7. Not checked

- Nobody listened. Audio quality, bleed from other stems, and musical use are not judged by ear.
- The BPMs (123.04, 122.0) were taken from the notes and cue files, not re-measured.
- Phrase start is the first active frame, which is 10 ms accurate. Song 2 phrase 1 starts at sample 0 of the file, so its "clear start" is a file-edge artefact.
- Bleed is measured only as a proxy (unvoiced active share and periodicity), not against the other stems.
- Held notes use pitch only. Vibrato wider than 60 cents, or glides, break a note into two.
- The stretch test covered 3 phrases. Other phrases were not stretched, and the 128 BPM bar cuts were not made.
- The one-shot score is my own choice of weights.
- Pitch estimator is my own autocorrelation; it was not compared with another tracker.
- Hindsight: three `draft:` documents ingested (phrase tables, pitch and stretch, song 2 discrepancy). Not yet checked by the user; no Correction document was written.

## Found, not fixed

- CLAUDE.md song 2 facts (silence from bar 153, 5 held notes, longest 2.5 s) do not match this measurement (silence from about bar 148, 4 held notes, longest 3.67 s). Not changed; the notes are outside my scope.
