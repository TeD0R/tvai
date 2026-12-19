# Listening protocol (2-minute A/B sheet)

Fill in one sheet after every new batch. Listen at one fixed volume. Compare each new file against one reference you like (a reference song from `references/house`, or the last version that scored best). Score 1 (bad) to 5 (good), and add one line in your own words.

Each check has a measured target, so a low score points at a number the tool can change. The targets come from `docs/club-mono-mix.md`, `docs/compression-guide.md` and `references/profiles/`. They are proposals until a few sheets show they match what you hear.

## Sheet

Date:            Batch or file:                       Played on (Tonverk, headphones, phone, mono speaker):

| # | Check | What to listen for | Score 1-5 | Your line |
|---|---|---|---|---|
| 1 | Kick | Punch and weight; is it clearly in front of the bass? | | |
| 2 | Bass (100 to 250 Hz) | Warm and full, or thin, or muddy? | | |
| 3 | Vocal level | Sits in the mix, or too far forward, or buried? | | |
| 4 | Treble | Bright and clean, or harsh, hissy, metallic? | | |
| 5 | Sections and chorus | Does the chorus or drop lift cleanly? Any jumps, dropouts, noise bursts? Note the time (m:ss). | | |
| 6 | Mono | On a phone or one speaker: does anything vanish or go hollow (pads, hats, vocal reverb)? | | |

Overall: keep / maybe / reject. Free line:

## What each check measures

| # | Check | Measurement | Target (proposal) | Where the method is |
|---|---|---|---|---|
| 1 | Kick | Kick-to-bass level, dB | -5.9 to -7.0 dB, as in the reference profiles | `references/profiles/`, `docs/club-mono-mix.md` section 9 |
| 2 | Bass | 100 to 250 Hz band level against the full mix, dB, per section | within 1.5 dB of the reference profile | `docs/compression-guide.md`, `references/profiles/` |
| 3 | Vocal level | Vocal stem RMS minus instrumental RMS, dB, in sections where the voice sings | set from your first scores; start at the reference songs' value | `tvai stems`, `docs/findings.md` |
| 4 | Treble | Energy above 4 kHz against the mix, dB, and spectral flatness 2 to 10 kHz (noise) | within 1.5 dB of the reference; flatness under about 0.4 | `docs/findings.md` (chorus noise entry) |
| 5 | Sections | Loudness step between neighbouring sections, LU; dropouts of 0.3 s or more | step under 3 LU unless it is a planned drop; no unplanned dropouts | `docs/findings.md`, `docs/distortion-diagnosis.md` |
| 6 | Mono | Mono-sum loss of the full mix, LU; band loss per section, dB | full mix under 1.5 LU; no band worse than -2 dB (warn at -3) | `docs/club-mono-mix.md` section 10 |

## How a score turns into a fix

- A score of 1 or 2 with a measurement outside its target: the fix aims at that number, and the next sheet checks it.
- A score of 1 or 2 with the measurement inside its target: the target is wrong. Note it here and change the target, not the audio.
- A score of 4 or 5 with the measurement outside its target: same, the target moves.

## Log

Add one row per filled sheet: date, batch, the six scores, overall.

| Date | Batch | 1 | 2 | 3 | 4 | 5 | 6 | Overall |
|---|---|---|---|---|---|---|---|---|
