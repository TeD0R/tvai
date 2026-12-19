# Musicology C: kick drum and timbre design (dub techno)

Status: Section 1 and Section 2 drafted from fetched sources, measured samples and the OS 1.4.1 manual. Items marked "inference" are ours, not a source's. Items marked "snippet" come from search results that were not opened in full.

Measurement method (ours, reproducible): `/tmp/claude-1000/musicology-C/measure.py` and `chord.py` (scratch, not in the repo). Mono decode at 48 kHz, 10 ms RMS envelope for decay, 1 ms envelope for attack, dominant frequency by windowed FFT in 25 to 300 Hz, centroid by FFT. Accuracy is roughly one FFT bin (about 3 Hz) for pitch and about 5 ms for decay. Chord voicings come from the top spectral peaks of a 1 s sustain, so harmonics can be mistaken for chord notes.

Sources used (count: 3 fetched and read, 4 snippet only, 1 failed):
- S1 Attack Magazine, "Basic Channel-Style Dub Techno", https://www.attackmagazine.com/technique/beat-dissected/basic-channel-style-dub-techno/ (fetched)
- S2 Attack Magazine, "Dub Techno Synth Chords", https://www.attackmagazine.com/technique/synth-secrets/dub-techno-synth-chords/ (fetched)
- S3 Red Bull Music Academy, Moritz von Oswald lecture (2008, transcript), https://www.redbullmusicacademy.com/lectures/moritz-von-oswald-early-morning-freestyles/ (fetched)
- S4 Studio Brootle, "Dub Techno Tutorial: 4 Ingredients", https://www.studiobrootle.com/dub-techno-tutorial-4-ingredients/ (search snippet only; the fetch returned a verification placeholder)
- S5 EDMProd, "How To EQ Kick Drums", https://www.edmprod.com/eq-kick-drums/ (snippet)
- S6 Audiotent, "Anatomy of the Techno Kick", https://www.audiotent.com/blogs/production-tips/anatomy-of-the-techno-kick (fetch returned HTTP 429; snippet only)
- S7 Myloops, "How to Build a Hard Techno Kick From Scratch", https://www.myloops.net/creating-hard-techno-kicks (snippet; generic techno, not dub)
- S8 Dogs on Acid forum, "Techno chords like these?", https://www.dogsonacid.com/threads/techno-chords-like-these.797445/ (snippet; forum opinion)
- S9 Monosounds, "Dub Techno Chords in Serum 2", https://monosounds.studio/dub-techno-chords-serum-2/ (snippet; plug-in vendor)
- S10 Tonverk OS 1.4.1 manual, `references/manual/tonverk-manual-os1.4.1.txt` (page numbers are the printed footers)
- S11 Project handbook notes, `docs/handbook-notes-tonverk.md` and `docs/data/agent-D-handbook-pages.md` (handbook, not fully trusted; manual wins)

---

## 1. The Kick Drum

UNCONFIRMED for the Basic Channel lineage: no source we read gives the drum machine, tuning or decay of the original Basic Channel or Maurizio kicks. The RBMA transcript does not mention kicks at all (S3). The numbers below are therefore targets we derived, not a documented lineage.

### (a) What the literature says

- Sound: the Basic Channel-style kick sample in S1 is a Sample Magic dub kick, described as "thumpy with subby low end and little sustain". The sub bass fills the low end, so the kick does not need a long tail (S1).
- Filter and saturation: start from a 909-type kick, take the aggression off with a filter, and shorten the amp release so it does not ring (S4 snippet). Low-pass the sub layer, then saturate lightly (S5 snippet, S4 snippet). Layer a sub tail under a punchier top (S4 snippet; S6 was not read).
- Sidechain and mix: the kick ducks the chord stabs, percussion and sub bass through sidechain compression (S1). The kick is also the sidechain source for the whole stab layer, so it sits alone in its own group (S1, S11 handbook: "own track into MIX AB, since it is the sidechain source").
- Pitch: the kick body sits on the track's root. The handbook says TUNE goes to the bassline root (S11, `docs/handbook-notes-tonverk.md` line 41). Generic guides put a techno kick at 45 to 55 Hz (A1 at 55 Hz) and a pitch envelope starting 24 to 48 semitones above the root, settling within 20 to 60 ms (S7 snippet). Those are generic, not dub.
- Tempo: S1 uses 145 BPM with no swing; S4 snippet suggests 120 BPM as a starting point. The two disagree, so no tempo target is set here.
- Dub mix (S3): the bass is "more like a pulse" and not always recognisable as a bass. Basic Channel built a track from a vocal track to an instrumental, and left room for "the six or eight elements that are working together" (RBMA transcript, middle section).

### (b) Measured targets

Measured on the card and factory library (paths below in section 1c). Target column marked "inference" where we set it.

| Parameter | Target | Basis | Measured: BD Hybrid Bullet (project T1) | Measured: BD Sahara | Measured: BD Equator |
|---|---|---|---|---|---|
| Fundamental (body) | 45 to 60 Hz | Inference, from S7 snippet (45 to 55) and A1 = 55 Hz | 53 Hz at 50 ms (61 at 20 ms, 79 at 5 ms) | 53 Hz at 50 ms | 67 Hz, flat |
| Pitch sweep | under 1 octave, settled in 20 to 60 ms | Inference, S7 snippet | about 0.6 octave (79 to 53 Hz) | about 0.5 octave (73 to 53 Hz) | none |
| Decay to -30 dB (from peak) | 200 to 450 ms for dub | Inference: S7 snippet gives 200 to 400 ms punchy, 400 to 600 ms rolling; S11 handbook DEC 65 for dub | 210 ms | 470 ms | 400 ms |
| Attack, 10 to 90% of peak | 0.5 to 3 ms (sharp) | Inference | 0.5 ms | 0.6 ms | 1.0 ms |
| Spectral centroid, first 30 ms | 200 to 250 Hz | CLAUDE.md "kicks about 200 Hz"; measured | 228 Hz | 206 Hz | 222 Hz |
| Spectral centroid, first 500 ms | 80 to 120 Hz | Inference (body under 120 Hz so the sub reads) | 97 Hz | 82 Hz | 271 Hz (too bright for dub) |
| Level, RMS of first 500 ms | about -7 dBFS (kick is the loudest low element) | Inference, from CLAUDE.md one-shot target of -8 dBFS for the loudest 50 ms RMS (a different window, so not a direct match); measured | -6.9 dBFS | -6.6 dBFS | -14.4 dBFS |
| Click band 2 to 5 kHz, 5 to 15 ms | present but quiet | S7 snippet; not measured here | not measured | not measured | not measured |

Other measured kicks, for range:
- BD Lounge Box 1: decay to -30 dB 120 ms, body 76 to 59 Hz, attack centroid 123 Hz, 500 ms centroid 182 Hz (too bright and too short for dub).
- BD Undiscovered: decay 200 ms, body 67 to 41 Hz (drops below A1), attack centroid 238 Hz, 500 ms centroid 115 Hz.
- BD Sludge: attack 10 to 90% of 39 ms (soft), decay 360 ms, centroid 585 Hz in the first 30 ms (not a dub kick: the attack is too soft and bright).
- BD Deep Sweep: attack 38 ms (soft), decay 770 ms, body 123 to 70 Hz.
- BD Cult: decay 1840 ms (too long for a tail that must leave room for the chords).
- BD Hauntology: peak +2.7 dBFS on decode, attack centroid 6350 Hz (a click or clipped transient). Not used. Flag this to the user as a file that may clip.
- Not measured: BD Classic Bullet decodes to 4.75 s with a 2.7 s decay, so it is a long hit, not a dub kick.

Reference track: not measured. `/mnt/Storage/Music/Music/Techno/Dax J - Celestial Dub.flac` (327 s). A low-band (20 to 150 Hz, then 30 to 120 Hz) onset pass returned 1073 and 1449 onsets with median gaps of 0.28 s and 0.21 s. That is the bassline, not the kick, so the decay figure from it (median 158 ms, then 68 ms) is not usable. The only figure we would keep is that the track's low band sits around 49 to 50 Hz in its dominant frequency, which is a bassline reading and says nothing about the kick. No dub kick reference number is claimed.

### (c) Tonverk mapping and factory samples

Manual references (S10):
- TUNE: Single Player sets sample pitch, ±5 octaves, semitone snap with [FUNC] (manual p. 86). TUNE moves pitch in octaves and semitones; NOTE also moves pitch (S11), so tune with one of them only.
- PLAY MODE FORWARD: plays once per trig (manual p. 87).
- STRT: start position, used to cut the silent head (manual p. 87).
- AMP envelope: ATK, HOLD, DEC, SUS, REL. The text we read at manual lines 3245 to 3280 is the audio track page, printed p. 58 to 59. The same envelope names are used by the machines, but the Single Player amp page text itself was not read in full, so check on the device.
- DEC is a 0 to 127 dial. The manual gives no millisecond mapping, so the decay target has to be set by ear and by measurement on the device. Handbook DEC 65 for dub (S11 `docs/data/agent-D-handbook-pages.md` line 25) is the starting point.
- CHOKE GROUPS: manual p. 50 (used for hats in the demo, not for the kick).

Recommended kick: BD Hybrid Bullet. It fits every target in the table: 53 Hz body, 210 ms decay, 0.5 ms attack, 228 Hz attack centroid, 97 Hz overall centroid, -6.9 dBFS RMS. It is already in use as T1 (`docs/ai-techno-demo.md` line 20). Keep it.

Alternative for a rounder tail: BD Sahara. It has the same body (53 Hz) and a 470 ms decay, which is at the top of the target range. Use it only with DEC lower on the device.

Factory paths (relative to the factory library root, as in `docs/project-spec.md` line 79):
- `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/1-Bass drums/2-Synthetic/BD Hybrid Bullet.wav` (recommended)
- `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/1-Bass drums/2-Synthetic/BD Sahara.wav` (alternative)

Kick to bass: the handbook TUNE rule (S11) puts the body on the bassline root. With A minor, the body should sit at A1 (55 Hz). Hybrid Bullet at 53 Hz is about 0.6 semitones (about 62 cents) flat of A1. The manual gives TUNE in semitones when snapped (p. 86) but does not say whether the unsnapped knob reaches a fraction of a semitone. Check on the device, or accept the offset by ear.

---

## 2. Timbre Design

UNCONFIRMED for the exact minor 9th voicing in the literature: S2 does not give a voicing and S8 says that many Basic Channel-style stabs are plain minor triads. Measured chords below carry the voicing evidence.

### (a) What the literature says

- Filter (the central move): S1 bandpasses a sampled chord at about 450 Hz with a 12 dB slope, then raises resonance "a bit" so the delays have a colour to grab. S1 does not give a resonance figure.
- Filter in S2 (Diva): high-pass, not low-pass. Cutoff "80 or so", resonance about 20 (Diva dial values). The article wants the chord to float above the sub, "thin and airy". Filter LFO at about 1 o'clock rate, depth 9 o'clock on the cutoff.
- Envelope (S2): amp attack about 11 (a slight fade-in), decay 35 (short), sustain 15 (the article first says 8, then 15). Filter envelope attack 80 ("slow onset", described as the key to the sound), sustain 90. Dial values, not milliseconds. The article states no release.
- Voicing: S2 says "some chords", "nudge the notes for a looser feel" and gives no voicing or chord type. S1 identifies the chord as D sharp minor (pitched down from a sampled chord) and does not give the notes. S11 handbook: stabs "minor 7th or 9th, lowest note above middle C" (`docs/handbook-notes-tonverk.md` line 35). S8 (snippet): many Basic Channel-style stabs are plain minor triads, and a 9th sounds harsher. Basic Channel-style voicing is not settled in the sources we read.
- Delay (S1, S2): dotted 1/8 echo, then a filter delay with three channels, each filtered (S1). S2: a 264 ms tape echo at about 85% feedback, plus a 1/8 dotted tap at about 20% feedback. S2 runs the tape echo at high feedback. S2 also high-passes the delay send at 280 Hz with a low-resonance LFO at 0.25 Hz.
- Reverb and colour (S2, S1): plate reverb with a low wet level, and a phaser set for a resonant peak. S1: low decay reverb.
- EQ (S2): cut about -7 dB at 600 Hz with a wide Q, because dub chords have "a particularly hollow sound". Cleanup suggestions: high-pass or low-pass near 100 Hz and 4.5 kHz (the article's wording is ambiguous, so we do not use it as a cutoff).
- Dub mix (S3): Basic Channel's guitar-like synth chords return on later tracks (RBMA middle). The drum and echo are treated as live mix moves: "this track was done completely live in the mix" (RBMA middle), and "touch the faders too much" is what to avoid (RBMA early).

### (b) Measured targets

Measured from the factory and card chord files (`chord.py`, 1 s sustain).

| Sample | Length | Decay to -30 dB | Top sustain peaks (note, approximate) | Centroid, first 1 s | High to low ratio (2 to 8 kHz vs 60 to 500 Hz) |
|---|---|---|---|---|---|
| CHORD Ken (T6) | 929 ms | 480 ms | A2, E3, A3, C4, E4, G4, B4 (Am9 spread) | 939 Hz | -36 dB |
| CHORD Bibblan | 658 ms | 480 ms | C3, Eb3, F3, Bb3, D4, F4 (Cm11-type) | 701 Hz | -50 dB |
| CHORD Takbar | 684 ms | 460 ms | B1, D#3, F#3, A#3, C#4, G#5 (tritone-mixed, not a clean minor) | 1185 Hz | -24 dB |
| Foggy 81 Cm (factory) | 4066 ms | 3790 ms | C2 to G3 with Eb4 | 737 Hz | -56 dB (pad) |
| Bare Gelum Cm (factory) | 9910 ms | 9860 ms | C4, F#4, G4 | 799 Hz | -34 dB (pad) |
| Phantom Cm9 Eb (factory) | 5837 ms | 4170 ms | C2, G2, C3, Eb3, G3, D4, A5 | 2196 Hz | -3 dB (bright pad) |
| The Mood Cm add9 (factory) | 5530 ms | 4520 ms | C2, G2, C3, G3, A#3, B3 | 1799 Hz | -13 dB |

Targets (inference unless marked):
- Chord voicing: minor 9th (A C E G B, or C Eb G Bb D) on a spread of two octaves, lowest note around A2 to C3. Handbook (S11) and the measured Ken agree on this. The Basic Channel minor triad (S8, forum) is a fallback, not a target.
- Stab length: decay to -30 dB 400 to 500 ms, file length 650 to 950 ms. Measured Ken and Bibblan both sit at 460 to 480 ms. Inference, from handbook stab DEC 35 with LEN one step (S11).
- Filter cutoff: a bandpass around 450 Hz at 12 dB (S1). Handbook low-pass FREQ 65 (S11) is a dial value, not Hz. The manual (S10, p. 108 and p. 109) gives no Hz scale for FREQ. Cutoff in Hz is not known until measured on the device.
- Resonance: about 20 on the Diva dial (S2) and RESO 20 in the handbook (S11). Dimensionless. Measure on the device.
- Centroid of the stab: 700 to 1000 Hz for a dark dub stab (inference; Ken 939 Hz, Bibblan 701 Hz).
- Delay time and feedback: dotted 1/8 echo (S1, S2). Feedback about 20% on the tap, about 85% on the tape echo (S2, one article's preset).

### (c) Tonverk mapping and factory samples

Manual references (S10):
- Single Player: a sample on a track, forward or loop play modes (manual p. 86 to 87). The chord is a Single Player sample.
- LOW-PASS FILTER: 4-pole, 24 dB per octave, with FREQ, RESO, LFO SPD (tempo-synced, in steps) and DEP (manual p. 108). Resonance "introduces a peak in the spectrum at the cutoff frequency" (manual p. 109).
- MULTIMODE FILTER: morphs low-pass, band-pass, high-pass. Has ATK, DEC, SUS, REL for its envelope (manual p. 109). This is the closest manual page to S1's bandpass.
- ENV: a filter envelope amount exists on the audio track filter page (manual line 3172, meaning not read in full).
- Daisy Delay (manual p. 104) and Saturator Delay (manual p. 111). The default Send 2 is Saturator Delay (`docs/ai-techno-demo.md` line 51), a dub throw.
- Choke groups (manual p. 50): not used for chords.

Recommended stab: CHORD Ken. It is the only short sample with a minor 9th voicing and a 480 ms decay, both on target. The Twin Shot pack is a user sample, not a factory one, so it is on the card, not in the factory library.
- Card path: `/run/media/USER/Tonverk/User/Elektron Site/Twin Shot Sound Pack/CHORD Ken.wav`
- Project-relative path: `User/Elektron Site/Twin Shot Sound Pack/CHORD Ken.wav`

Alternative, darker stab: CHORD Bibblan (same length and decay, centroid 701 Hz, 50 dB high to low). Its C minor 11th-type voicing is a good fit for a minor key other than A. Card path: `/run/media/USER/Tonverk/User/Elektron Site/Twin Shot Sound Pack/CHORD Bibblan.wav`.

Factory chords: none of the 11 factory files in `3-Single Samples/2-Tonal/Chords/` is a short stab. All decay over 3.7 s, so they are pads, not stabs (see the table above). Use them for pads only: Foggy 81 Cm (centroid 737 Hz, dark, C minor) is the closest factory match.
- `Elektron/Tonverk Factory Library/3-Single Samples/2-Tonal/Chords/Foggy 81 Cm.wav`

Filter settings to try on the device (not in the spec format, state as device settings): low-pass, FREQ set by ear to the 700 to 1000 Hz centroid, RESO about 20 (handbook), ATK short for a stab, DEC about 35 (handbook stab), SUS 0. Then a Saturator Delay send with a dotted 1/8 repeat (S1, S2). These are starting points, not measured device values.

---

## Still unread

- S4 Studio Brootle: fetch returned a placeholder. Retry the page for its tuning, decay and filter numbers.
- S5 EDMProd, S6 Audiotent, S7 Myloops, S8 Dogs on Acid, S9 Monosounds: search snippets only. Read in full before relying on any number from them. S6 was rate-limited (HTTP 429), so retry later.
- Basic Channel and Maurizio primary sources (Wikipedia pages and the Mod Wiggler and Gearspace threads named in search): not opened. The drum machine and kick tuning of the original records are unconfirmed.
- Reference track `/mnt/Storage/Music/Music/Techno/Dax J - Celestial Dub.flac`: kick measurement failed (bassline contamination). A kick-specific method is needed (for example, percussive separation on the 30 to 120 Hz band), or a labelled kick track.
- Device measurements not done: the Tonverk filter cutoff in Hz at FREQ 65, the decay in ms at DEC 65, and the Single Player amp page text (manual lines 3245 to 3280 were audio track). These need the device, not the card.
- Not measured: 2 to 5 kHz click level of the kicks, and the resonance of the chord filter (only the dial value is known).
- The Hauntology file (+2.7 dBFS on decode) was not checked against the source for clipping.
