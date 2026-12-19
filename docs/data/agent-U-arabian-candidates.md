# ARABIAN DREAMS: measured candidates on the card (agent U, 2026-11-05)

Source of every number: `python3 tools/research/agent_U_measure.py` (read-only on `/run/media/USER/Tonverk`), run on 2026-11-05. Raw output of the last run: `/tmp/claude-1000/-mnt-Storage-tonverk-ai/051d10ab-5275-4c7e-b1dc-ce8ad4c4ad76/scratchpad/run5.txt`. Plan: `docs/arabian-dreams-plan.md`. Targets: `docs/dub-techno-musicology.md` (M1, M3, M5).

Pitch rule used: Single Player NOTE 60 plays the original pitch; a planned note n changes pitch and length by 2^((n - 60) / 12). Drum-set zones (Subtracks) are read at their natural pitch, so percussion rows use note 60. This is an assumption for the drum-set zones and is not checked on the device (see Not checked).

Verdict scale: "pick" means the measured best candidate for the slot. "reject" gives the measured reason.

## Still to measure

Nothing. All 8 slots and the budget line are measured (37 candidate files, 0 missing on the card).

## Corrections to the plan's assumptions (found by the measurement)

- Euro Flute 03 D4 is not at `User/Elektron Site/EuroKlang/Euro Flute 03 D4.wav`. It is at `User/Elektron Site/EuroKlang/Melodisch/Euro Flute 03 D4.wav`.
- Moonlit has no C1 fundamental. Its strongest partial is C2 (65.4 Hz), so the plan's note 62 for D1 would sound D2 (73.4 Hz). It is also a 16 s pad, not a hit. Reject for T4.
- Dream Melt and Tunnelvision are rooted on C3 (about 130 Hz), not on C2 as the catalogue key says. Their D2 note is 50 (not 62), and A1 is note 45.
- Soft Hum 5th has a major third (E, harmonic 5) at about -20 dB, so F# sounds on D. The plan says "no third". There is no minor third (F) in the top partials, so the "no minor pad" rule still holds.

## 1. T1 kick

Targets (M5): body about 53 Hz; decay to -30 dB 180 to 210 ms.

| Candidate | Card path | Measured | At planned note | Verdict |
|---|---|---|---|---|
| BD Hybrid Bullet (current) | `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/1-Bass drums/2-Synthetic/BD Hybrid Bullet.wav` | 48 kHz 24 bit mono, 0.274 s; body 56.4 Hz; t30 207 ms (t20 180 ms); click centroid (10 ms) 342 Hz; peak -0.3 dBFS | natural pitch (no note) | keep: inside M5 on decay |
| BD Sahara | `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/1-Bass drums/2-Synthetic/BD Sahara.wav` | 0.763 s; body 54.2 Hz (closest to 53); t30 462 ms; click centroid 337 Hz | natural | reject: decay twice the M5 target |
| BD Deep Air | `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/1-Bass drums/1-Acoustic/BD Deep Air.wav` | 0.818 s; body 36.6 Hz; t30 666 ms; click centroid 840 Hz | natural | reject: body too low, decay 3x the target |

Pick (D): BD Hybrid Bullet. It is the only candidate inside M5 on decay, and its body (56 Hz) is 3 Hz above the target.
Pick (A): BD Hybrid Bullet. The kick does not depend on the key.

## 2. T4 bass (one hit per trig, offbeats)

Targets: D1 36.7 Hz (note 50 for Polaroid, 62 for C1-rooted hits); A1 55.0 Hz (57 and 69). Decay to -30 dB should fit one 8th (246 ms). The table gives decay at the planned note in ms (t12 is the time to -12 dB, t30 to -30 dB).

| Candidate | Card path | Measured (original) | At planned note D / A | Verdict |
|---|---|---|---|---|
| Polaroid Pulse | `Elektron/Tonverk Factory Library/3-Single Samples/2-Tonal/Basses/1-Hit/Polaroid Pulse.wav` | 1.500 s, 24 bit mono; f0 65.4 Hz (C2, -1 cent; autocorrelation 65.0, HPS 65.2); 2nd harmonic -1.8 dB; t30 1051 ms | note 50: f0 36.5 to 36.7 Hz, length 2.67 s, t12 1817 ms, t30 1873 ms / note 57: f0 54.7 to 55.0 Hz, length 1.78 s, t12 1213 ms, t30 1250 ms | pick: strongest 2nd harmonic, pitch within 1 cent of C2, shortest tail of the C-rooted hits at A |
| Djupet | `Elektron/Tonverk Factory Library/3-Single Samples/2-Tonal/Basses/1-Hit/Djupet.wav` | 3.456 s, stereo; f0 32.7 Hz (C1, -1 cent); 2nd harmonic -29.8 dB (almost a sine) | note 62: f0 36.7 Hz, t12 2614 ms, t30 2942 ms / note 69: f0 55.0 Hz, t12 1745 ms, t30 1963 ms | reject for small speakers: no harmonics |
| Bas Dans | `Elektron/Tonverk Factory Library/3-Single Samples/2-Tonal/Basses/3-Atmospheric/Bas Dans.wav` | 6.754 s, stereo; f0 32.8 Hz (C1, +1 cent); 2nd harmonic -19.5 dB; t30 6590 ms | note 62: t12 5408 ms, t30 5871 ms / note 69: t12 3609 ms, t30 3918 ms | reject: 6 to 7 s tail, atmospheric |
| Neon Bloom | `Elektron/Tonverk Factory Library/3-Single Samples/2-Tonal/Basses/1-Hit/Neon Bloom.wav` | 6.069 s, mono; C1 about 32.4 Hz (about -16 cents; low confidence, autocorrelation correlation 0.64); 2nd harmonic -4.7 dB; t30 4168 ms | note 62: t12 1620 ms, t30 3713 ms / note 69: t12 1081 ms, t30 2478 ms | runner-up: shortest t12 at A, but tuned about 16 cents flat and a 4 s tail |
| Moonlit | `Elektron/Tonverk Factory Library/3-Single Samples/2-Tonal/Basses/3-Atmospheric/Moonlit.wav` | 16.125 s, 32-bit float stereo (WAV format 3); no C1 peak in the spectrum, strongest C2 65.4 Hz; t30 15998 ms | note 62 sounds D2 (73.4 Hz), not D1; for D1 note 50 gives length 28.7 s | reject: pad, wrong octave in the plan, float WAV |

No candidate decays to -30 dB within 246 ms at either key. All overlap the next offbeat by 1 to 3 s. This is the answer the plan asked for: the bass rings. Shortening it is a device step (AMP decay), which this measurement does not cover.

Pick (D): Polaroid Pulse at note 50. Pitch and 2nd harmonic are the best of the set, and its tail is the shortest of the C-rooted hits. Neon Bloom is the fallback if the tail is too long.
Pick (A): Polaroid Pulse at note 57 (f0 54.7 to 55.0 Hz; t30 1250 ms, the shortest tail at A).

## 3. T5 stab (Cm9 at D, Gm9 at A)

Chord check: the chroma of CHORD Ken at note 60 is E 22%, A 15%, B 13%, C 12%, G 8%, F 6%, G# 6%, C# 5%. The five chord tones (A C E G B) are all present, so it is Am9. Its strongest partials: E4 329.6 Hz, E3 164.7 Hz, A3 219.7 Hz, A2 109.8 Hz, B4 494 Hz.

| Candidate | Card path | Measured (original) | At planned note D / A | Verdict |
|---|---|---|---|---|
| CHORD Ken | `User/Elektron Site/Twin Shot Sound Pack/CHORD Ken.wav` | 0.929 s (matches plan), 44.1 kHz 16 bit mono; t12 200 ms, t30 491 ms; top 60 dB at 1992 Hz | note 63 (Cm9): 0.781 s, t12 168 ms, t30 413 ms; chroma C 15%, Eb 12%, G 22%, Bb 8%, D 13%; inside D Hijaz 75.8%, inside A Hijaz 56.9% / note 58 (Gm9): 1.043 s, t12 224 ms, t30 551 ms; chroma D 22%, G 15%, A 13%, Bb 12%, F 8%, Eb 6%; inside D Hijaz 75.9%, inside A Hijaz 75.8% | pick (only candidate): chord confirmed, lengths match the plan |

The share inside the scale is the chroma energy on the scale's pitch classes. About 24% of each chord is outside the scale. The residual is mostly G# and C# (not analysed further, so it is unknown whether it is chord colour or harmonic bleed).

Pick (D): CHORD Ken at note 63. Cm9 is all inside D Hijaz (C Eb G Bb D).
Pick (A): CHORD Ken at note 58. Gm9 is all inside A Hijaz (G Bb D F A).
Caveat: the file is 44.1 kHz, not 48 kHz (see Found, not fixed).

## 4. T8 drone (4-bar retrigger, 7.869 s)

| Candidate | Card path | Measured (original) | At planned note D / A | Verdict |
|---|---|---|---|---|
| Soft Hum 5th | `Elektron/Tonverk Factory Library/3-Single Samples/2-Tonal/Drones/Soft Hum 5th.wav` | 14.0 s, stereo; root 65.3 Hz (C2, -3 cents); partials G3 -10 dB (fifth), G4 -19 dB, E4 -20 dB (major third), C3 and C4 -21 dB; no minor third; 8 to 16 kHz 0.00%; top 60 dB at 1172 Hz; first 50 ms -15.1 dBFS, last 50 ms -16.3 dBFS; last sample 0.004 | note 62: D2 (73.4 Hz) with A (fifth) and F# (major third, in D Hijaz), length 12.47 s, inside D Hijaz 74.1%, inside A Hijaz 73.0% / note 57: A1 (55.0 Hz), length 16.65 s, chroma E 35%, A 13%, inside A Hijaz 74.1%, inside D Hijaz 37.5% | pick: darkest of the set, root right, plays on D and A. Cut at 7.87 s (mid-cycle) at both keys |
| Dream Melt | `Elektron/Tonverk Factory Library/3-Single Samples/2-Tonal/Drones/Dream Melt.wav` | 16.0 s, stereo; root C3 (130 Hz), not C2; G4 pair at 390 and 395 Hz (5 Hz beating); top 60 dB at 2367 Hz | note 62 sounds D3 (an octave high); note 50 for D2, length about 20 s | reject: C3 root, shimmer, octave for the plan |
| Tunnelvision | `Elektron/Tonverk Factory Library/3-Single Samples/2-Tonal/Drones/Tunnelvision.wav` | 16.0 s, stereo; root C3 (131.7 Hz, with a 3 Hz partner at 128.5 Hz); C#3 partial at -15 dB; E4 -12 dB | note 62 sounds D3; note 50 for D2 | reject: C3 root, C# partial sits outside D Hijaz |
| Wet Amp | `Elektron/Tonverk Factory Library/3-Single Samples/2-Tonal/Drones/Wet Amp.wav` | 9.0 s, stereo; root C2 65.4 Hz (-1 cent); E4 third -13 dB; G3 -9 dB; C5 523 Hz -7 dB (bright); top 60 dB at 2613 Hz; first 50 ms -23.3 dBFS, last 50 ms -25.0 dBFS | note 62: D2, length 8.02 s (only 0.15 s more than 4 bars, the cut is almost the natural end) / note 57: A1, length 10.70 s | runner-up: right length on D, but brighter (C5 partial) |

Pick (D): Soft Hum 5th at note 62. Darkest, root within 3 cents, fifth and major third both inside D Hijaz.
Pick (A): Soft Hum 5th at note 57 (A1 55.0 Hz).
Retrigger: at D the drone is 12.5 s long and every trig cuts it at 7.87 s, mid-cycle. Wet Amp at D (8.02 s) is the fallback if the cut is heard. Click risk at the cut is not measured on the device; the file's own start and end are both within 0.005 of zero, so the file edges sit near zero (no edge step beyond 0.005).

## 5. T3 key 71 wind bed

Target: the replacement for the record crackle (M1 noise bed, 8 to 16 kHz, 30 to 40 dB under the mix). The clean measure is the share above 8 kHz.

| Candidate | Card path | Measured | At planned note | Verdict |
|---|---|---|---|---|
| Moza Winds | `Elektron/Tonverk Factory Library/3-Single Samples/3-Textures/Field/Moza Winds.wav` | 13.0 s, stereo; 8 to 16 kHz 0.00%; 1 to 8 kHz 0.45%; 100 to 1000 Hz 45%; top 60 dB at 480 Hz; 10 ms RMS sd 5.8 dB (p5 to p95 19 dB); first 50 ms -17.8, last 50 ms -23.7 dBFS; edges 10 ms: -24.7 and -24.6 dBFS; last sample -0.099 | natural (60), length 13.0 s; the loop level matches, but the last sample is -0.099 against a first sample of 0 (a small step at each retrigger) | pick: edge levels match, but no air |
| Wind Heck | `Elektron/Tonverk Factory Library/3-Single Samples/3-Textures/Soundscapes/Wind Heck.wav` | 10.0 s, stereo; 8 to 16 kHz 0.00%; 1 to 8 kHz 1.8%; top 60 dB at 1617 Hz; 10 ms sd 4.1 dB (p5 to p95 12 dB); edges -32.7 and -23.3 dBFS (9 dB step at the loop); last sample 0.003 | natural (60) | reject: 9 dB level step at the 4-bar retrigger |
| Alt Dusky | `Elektron/Tonverk Factory Library/3-Single Samples/3-Textures/Field/Dusky.wav` | 12.0 s; peak -33.4 dBFS (very quiet); 8 to 16 kHz 0.36%; 10 ms sd 1.8 dB | natural | reject: 33 dB too quiet unless gained |
| Alt Mabati | `Elektron/Tonverk Factory Library/3-Single Samples/3-Textures/Field/Mabati.wav` | 13.0 s; 8 to 16 kHz 0.22%; 1 to 8 kHz 9%; edges -40.0 and -43.2 dBFS | natural | reject: no air |
| Alt Natur Signals | `Elektron/Tonverk Factory Library/3-Single Samples/3-Textures/Field/Natur Signals.wav` | 6.0 s; 8 to 16 kHz 1.1%; 10 ms sd 9.5 dB | natural | reject: 6 s, very dynamic |
| Alt Kilifi | `Elektron/Tonverk Factory Library/3-Single Samples/3-Textures/Field/Kilifi.wav` | 6.0 s; 8 to 16 kHz 11.2%; 1 to 8 kHz 9.7%; edges -31.9 and -32.8 dBFS; last sample -0.012 | natural | possible air layer, 6 s only; not chosen |
| Alt Blöta Dagar | `Elektron/Tonverk Factory Library/3-Single Samples/3-Textures/Field/Blöta Dagar.wav` | 12.0 s; 8 to 16 kHz 56.6%; 1 to 8 kHz 29.5%; peak -0.1 dBFS; 40 ms of digital silence at the start; last sample 0.042 (step at a loop); title is Swedish for "wet days" (possibly rain, not checked by ear) | natural | hiss source to audition, not a wind bed; reject as the key 71 bed |
| Reference: Recordcrackles_7 (current M1 layer) | `Elektron/Tonverk Factory Library/2-Drum Sets/3-Utility Drums/Record Crackles/Recordcrackles_7.wav` | 0.756 s; 8 to 16 kHz 10.6%; 1 to 8 kHz 56% | natural | reference only: it is not a bed |

Pick (D): Moza Winds at note 60. Its two ends match in level, so a 4-bar retrigger does not step in level. It has no 8 to 16 kHz air, so the M1 noise bed is not met by any wind file.
Pick (A): Moza Winds at note 60 (no key dependence).
Gap: no card wind file reaches the M1 air band. The 8 to 16 kHz hiss needs a separate layer (Blöta Dagar, Kilifi or a non-AI noise source), which is the user's call.

## 6. T3 other keys (clap, closed hat, open hat, rim, shaker, ride, crash)

Each row is the current DUB TECHNO 01 pick. Alternatives are measured for the shaker, ride and tambourine.

| Key | Candidate | Card path | Measured (original, note 60) | Verdict |
|---|---|---|---|---|
| 60 clap | CP Classic Bullet | `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/6-Claps/1-Universal/CP Classic Bullet.wav` | 0.354 s; t30 96 ms; centroid 4.4 kHz; 8 to 16 kHz 5.8% | keep: short, fits one 8th |
| 62 closed hat | HH Vinyl | `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/3-Hihats/1-Natural/HH Vinyl.wav` | 0.191 s; t30 64 ms (shorter than a 16th, 123 ms); centroid 7.3 kHz; 8 to 16 kHz 26% | keep: M3 length met |
| 64 open hat | HH Hybrid Bullet open | `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/3-Hihats/1-Natural/HH Hybrid Bullet open.wav` | 0.521 s; t30 303 ms; t12 120 ms; centroid 10.4 kHz; 8 to 16 kHz 55% | keep: rings to the next closed hat (choke) |
| 65 rim | RS Hybrid Bullet | `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/7-Rimshots/RS Hybrid Bullet.wav` | 0.086 s; t30 35 ms; centroid (10 ms) 2.4 kHz (matches the rim target) | keep |
| 67 shaker | Royalty (current) | `Elektron/Tonverk Factory Library/2-Drum Sets/1-Synthetic Drums/Royalty/7_Shaker_Royalty.wav` | 0.533 s; t30 232 ms; centroid 9.9 kHz; 8 to 16 kHz 19% | keep: the only shaker with air at a short tail |
| 67 alt | PC Dub Shaker | `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/8-Percussion/2-Processed/PC Dub Shaker.wav` | 1.385 s; t30 71 ms; centroid 3.7 kHz; 8 to 16 kHz 0% | a darker dub shaker; fits if the shaker is to sit under the mix |
| 67 alt | PC Short Shaker (Twin Shot) | `User/Elektron Site/Twin Shot Sound Pack/PC Short Shaker.wav` | 0.388 s, 44.1 kHz 16 bit; t30 168 ms; 8 to 16 kHz 56% | 44.1 kHz; brighter; not chosen |
| 69 ride (current) | Hybrid Bullet ride | `Elektron/Tonverk Factory Library/2-Drum Sets/1-Synthetic Drums/Hybrid Bullet/8_Ride_HybridBullet.wav` | 1.001 s; t30 872 ms; centroid 9.1 kHz; 8 to 16 kHz 42% | keep: no clear winner; the ride is off in the sheet |
| 69 alt | CY Ride Room | `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/4-Cymbals/1-Universal/CY Ride Room.wav` | 1.537 s; t30 787 ms; centroid 7.8 kHz; 8 to 16 kHz 35% | a darker ride, no clear gain |
| 69 alt | PC Ride Bell Nat (Twin Shot) | `User/Elektron Site/Twin Shot Sound Pack/PC Ride Bell Nat.wav` | 2.140 s, 44.1 kHz 16 bit; t30 343 ms; centroid 5.9 kHz; 8 to 16 kHz 1% | 44.1 kHz; a bell ride, could suit the Arabic side; not chosen |
| 72 crash (current) | CY Hybrid Crash | `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/4-Cymbals/1-Universal/CY Hybrid Crash.wav` | 1.045 s; t30 947 ms; centroid 8.8 kHz; 8 to 16 kHz 29% | keep (plan has no crash in the sheet) |

Pick (D): keep all seven current picks. Reason: each meets its role (short clap, M3 closed hat, ringing open hat, 2.4 kHz rim, air on the shaker). The alternatives are either 44.1 kHz or darker without a clear gain.
Pick (A): same seven picks.

## 7. T2 keys 71 and 72 (conga and tambourine)

| Key | Candidate | Card path | Measured (original, note 60) | Verdict |
|---|---|---|---|---|
| 71 | PC Conga Old Head | `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/8-Percussion/1-Acoustic/PC Conga Old Head.wav` | 0.210 s; t30 101 ms; centroid (10 ms) 1.3 kHz; pitch E3 +32 cents (f0 167.9 Hz; autocorrelation 169.6 Hz, HPS 167.7 Hz, correlation 0.70); 2nd harmonic -29 dB | pick: a pitched thump at E3, not a tuned note |
| 72 | PC Tambourine Alu (current) | `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/8-Percussion/1-Acoustic/PC Tambourine Alu.wav` | 0.818 s; t30 678 ms; centroid 9.7 kHz; 8 to 16 kHz 61% | keep: rings 0.7 s |
| 72 alt | PC Tambourine Hit | `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/8-Percussion/1-Acoustic/PC Tambourine Hit.wav` | 0.163 s; t30 98 ms; centroid 7.9 kHz; 8 to 16 kHz 29% | shorter; a candidate if the tambourine on the darbuka track clutters |

Pick (D): PC Conga Old Head (E3 +32 cents) on key 71. E is outside D Hijaz (D Hijaz has Eb), so the conga's pitch is a colour note on D and an in-scale note on A (E is the fifth of A).
Pick (A): same conga. On A the E sits inside A Hijaz.
Tambourine: PC Tambourine Alu on key 72 (current). Keep unless the sheet needs a shorter hit.

## 8. T6 key 72 held ney (D key and A key)

| Candidate | Card path | Measured (original, note 60) | Verdict |
|---|---|---|---|
| Euro Flute 03 D4 (D key) | `User/Elektron Site/EuroKlang/Melodisch/Euro Flute 03 D4.wav` | 10.875 s, 48 kHz 16 bit mono; voiced median 292.7 Hz (D4 is 293.7, -6 cents); held run 9.38 s, cents sd 8.1; chroma D 58%, A 18%; first 10 ms -21.3 dBFS, last sample 0 | pick (D): a steady held D4 without a speed change |
| Euro Flute 10 A4 (A key) | `User/Elektron Site/EuroKlang/Melodisch/Euro Flute 10 A4.wav` | 10.875 s, 48 kHz 16 bit mono; voiced median 440.4 Hz (A4 +1.5 cents); held run 9.44 s, cents sd 11.0; chroma A 61%, E 16% | pick (A): the A4 file exists on the card, so no +7 shift and no 1.5x speed (the D flute at +7 would play 7.3 s) |

Pick (D): Euro Flute 03 D4 at note 60, length 10.875 s. Held note 9.4 s, steady within 8 cents.
Pick (A): Euro Flute 10 A4 at note 60, length 10.875 s. Held note 9.4 s, steady within 11 cents.

## 9. Budget and card check

- Candidate files measured: 37 (the picks plus the alternatives and the reference). Distinct files: 37. Missing on the card: 0.
- Picks for D: 16 files (kick, bass, stab, drone, wind, seven club percussion, conga, tambourine, D flute). For A: the same 16 with the A flute.
- All picks are factory or Elektron Site files. They are already on the card, so they count 0 against the 30-file and 100 MB AI budget. Bytes read by the script: 50.7 MB (reads only).
- The AI budget is still free for the vocal and the darbuka, riq, frame drum, finger cymbals, oud and ney phrases (plan D3).
- Missing on the card: none. Path checks passed for every candidate in the table.

## Summary (one pick per slot)

| Track | Key | Pick | Note for D | Note for A |
|---|---|---|---|---|
| T1 kick | both | BD Hybrid Bullet | natural | natural |
| T4 bass | both | Polaroid Pulse | 50 (36.5 to 36.7 Hz) | 57 (54.7 to 55.0 Hz) |
| T5 stab | both | CHORD Ken | 63 (Cm9) | 58 (Gm9) |
| T8 drone | both | Soft Hum 5th | 62 (D2 with A and F#) | 57 (A1) |
| T3 key 71 | both | Moza Winds | 60 | 60 |
| T3 key 60 | both | CP Classic Bullet | 60 | 60 |
| T3 key 62 | both | HH Vinyl | 60 | 60 |
| T3 key 64 | both | HH Hybrid Bullet open | 60 | 60 |
| T3 key 65 | both | RS Hybrid Bullet | 60 | 60 |
| T3 key 67 | both | 7_Shaker_Royalty | 60 | 60 |
| T3 key 69 | both | 8_Ride_HybridBullet | 60 | 60 |
| T3 key 72 | both | CY Hybrid Crash | 60 | 60 |
| T2 key 71 | both | PC Conga Old Head | 60 | 60 |
| T2 key 72 | both | PC Tambourine Alu | 60 | 60 |
| T6 key 72 | D: Euro Flute 03 D4 / A: Euro Flute 10 A4 | see section 8 | 60 | 60 |

## Not checked

- Listening. Nothing here is auditioned. Every verdict is a measurement; the user hears the picks on the device.
- Device loading of the float WAV (Moonlit) and the 44.1 kHz files (CHORD Ken, PC Short Shaker, PC Ride Bell Nat). The preferred rate is 48 kHz (project notes cite manual p. 19 to 20; not re-read here); whether the device loads 44.1 kHz or float WAV without conversion is not checked.
- Drum-set zone pitch. The percussion rows assume that a Subtracks zone at key k plays its sample at natural pitch (note 60). This is the DUB TECHNO 01 layout, not verified on the device.
- Retrigger click. No test of the 4-bar retrigger on the device; only the file edges (first and last samples and 10 ms levels) were measured.
- Decay shortening. The bass tail (1 to 3 s) can only be shortened by the device's AMP decay; this was not measured.
- Mix levels. The M1 noise bed (30 to 40 dB under the mix) was not measured in the mix, only as a share above 8 kHz.
- Ney and oud AI phrases, darbuka, riq and the vocal (AI slots, not in this brief).
- Full catalogue sweep. Only the names in the plan and the alternatives listed above were measured.

## Found, not fixed

- Plan path error: Euro Flute 03 D4 is in `User/Elektron Site/EuroKlang/Melodisch/` (plan section 4, T6 row, gives the wrong folder). Not changed (plan owner is another agent).
- Catalogue root note error: Moonlit (catalogue key C1) is C2-rooted (65.4 Hz) with no C1 partial; the plan's note 62 would sound D2.
- Catalogue root note error: Dream Melt and Tunnelvision (catalogue key C2) are C3-rooted (about 130 Hz).
- Plan claim "no third" for Soft Hum 5th: a major third (E, harmonic 5) is present at about -20 dB (F# on D). No minor third.
- M1 gap: none of the card's wind textures reaches the 8 to 16 kHz band. The current M1 layer (Recordcrackles_7) is 10.6% above 8 kHz. Needs a separate hiss source or a user decision.
- Sample rates: CHORD Ken, PC Short Shaker and PC Ride Bell Nat are 44.1 kHz 16 bit (the device prefers 48 kHz).
- Float WAV: Moonlit is 32-bit float (WAV format 3).
- The catalogue's f0_hz for CHORD Ken (A1 54.7 Hz) is a low partial, not the chord root; for chords the catalogue f0 is not a pitch.
- Blöta Dagar (Swedish "wet days"): strong hiss (56.6% above 8 kHz), peak 0 dBFS, starts from silence. Possibly rain; not auditioned.
