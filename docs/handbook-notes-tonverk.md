# Tonverk handbook notes for tvai

Style word (user, 2026-11-05): the handbook's "warehouse" is the user's `industrial` (warehouse and raw techno). Use `industrial` in specs, names and replies.

Source: `/mnt/Storage/tonverk/tonverk-handbook.html` (Drum types, Genre patterns, Atmosphere). Section ids such as `#d-kick` point into it. Values are the handbook's ear-based starting points, not manual settings, unless marked (manual).

Pattern data: `[VEL, µTime, condition, RTRG, note]`. One µTime notch is 1/24 of a step, so `4` is +16.7 per cent.

## 1. Tempo, swing and key

| Style | BPM range | Start | Swing | µTime in use |
|---|---|---|---|---|
| Dub (`#g-dub`) | 126 to 128 | 126 | 57% | -4.2 to +16.7 |
| Warehouse (`#g-warehouse`) | 130 to 135 | 133 | 50% (off) | -8.3 to 0 |
| Acid (`#g-acid`) | 132 to 139 | 136 | 54% | -4.2 to +4.2 |
| Funk (`#g-funk`) | 128 to 134 | 131 | 58% | -8.3 to +25 |

Deep house, Arabic and maqam material: not in the handbook. No handbook tempo for 122 BPM.

Swing runs 50 to 80 per cent (manual p. 29). The handbook's model: 54% moves even steps 8 per cent of a step, 57% moves 14, 58% moves 16.7, 66.7% moves 33.3. The manual does not say which steps move.

At 130 BPM: 4.2 per cent is 4.8 ms, 8.3 per cent is 9.6 ms, 16.7 per cent is 19.2 ms.

Key: every bass and acid line is in A minor. Pentatonic minor or aeolian for the line, phrygian for acid chord colour (`#d-acid`). Kick TUNE sits on the bassline root (`#d-kick`).

## 2. Genre patterns

Steps 1 to 16, written step:VEL.

- **Dub**: kick 1, 5, 9, 13 at 110. Offbeat hat 3, 7, 11, 15 at 92 to 96, +8.3. Shaker on every even step, 70 per cent on 6 and 14. Rim 5 (+16.7), 11 (+12.5), 13 (+16.7). Chord stab 3 and 11 at -4.2, 8 at 84. Dub-push bass late on 3, 8, 11.
- **Warehouse**: kick 1, 5, 9, 13 at 120. Rumble on 3, 7, 11, 15 at 100 and 4, 8, 12, 16 at 74. Closed 16ths with -4.2 on 4, 8, 12, 16. Open hat 3, 7, 11, 15 at 104. Ride -4.2. Clap 5 and 13 at 100. Rolling-16ths bass with no notes on kick steps.
- **Acid**: kick 1, 5, 9, 13 at 127, plus 15 at 86 on `4:4`. Clap 5 and 13 at 112. Snare 5 and 13 at 92 (+4.2), FILL roll on 15. Open hat 3, 7, 11, 15 at 110.
- **Funk**: kick 1, 5, 9, 13 at 118, plus 14 at 64 on `2:2`. Clap A 5 and 13 at 110 (+8.3), clap B at 62 (+25). Tambourine on all 16 steps at 70, 40, 96, 52. Congas on 4, 7, 8, 12, 14, 15, 16. Loop chop A, B, C, B, D.

**Bass and acid notes** (`#d-bass`, `#d-acid`; `+` octave up, `~` slide): the offbeat-octave bass is A on 3, 7, 11, A+ on 4, 8, 12, G on 15, E on 16. The acid classic runs 16 notes with accents at 127 on 3, 7, 12 and slides on 5, 10, 15.

**Chords** (`#d-chords`): stabs on the offbeats (3, 7, 11, 15) at 70 to 100, minor 7th or 9th, lowest note above middle C.

**Atmosphere** (`#a-layers`): bed (no pitch, changes every 6 to 13 bars), pad (pitched, changes every 4 or 8 bars), space (shared reverb and echo), events (rare one-shots at PROB 35 to 50).

## 3. Sound design

- **Kick** (`#d-kick`): velocity 118, never moved. Own track into MIX AB, since it is the sidechain source. TUNE to the bassline root, NOTE left alone (both move pitch, manual p. 55, 86). AHD, ATK 0, DEC 40 for a tool kick, 65 for dub. Filter low-pass FREQ 100, ENV +20, DEC 16, RSET on. BASE just off 0, WDTH 127 (narrower is hollow). OVER 20 for small speakers. A tool kick rings about a third of a beat, about 150 ms at 130 BPM.
- **Rumble** (`#d-rumble`): kick copy on BUS 1, TUNE -5, long reverb with MIX 127 so no dry hit leaks. Compressor keyed from TRK1, release about one step.
- **Bass** (`#d-bass`): ADSR, DEC 45, SUS 60, REL 12, OVER 12. Low-pass FREQ 55, RESO 20, ENV +30, BASE 20. Dirtshaper DRV 20, MIX 45.
- **Acid** (`#d-acid`): ADSR, SUS 90, REL 8, OVER 24. Low-pass FREQ 35, RESO 90, ENV +45, DEC 40, BASE 15. Dirtshaper DRV 35, MIX 60 after the filter. MONO LEG with PORT on.
- **Hats** (`#d-closed-hat`): DEC 14, OVER 0 ("drive on a hat turns into hiss"), high-pass about two-thirds, FREQ 70, BASE 38, WDTH 127. Degrader on the supertrack with SRR before BR.
- **Clap and snare** (`#d-clap`, `#d-snare`): clap DEC 55, OVER 0 ("claps distort badly"), VOL 105. Snare DEC 45, OVER 10, VOL 92, FREQ 88, RESO 10, sitting one notch behind the clap.
- **Chords and pads** (`#d-chords`): stab ADSR, ATK 2, DEC 35, SUS 0, REL 20, LEN one step. Pad ATK 55, SUS 100, REL 70, LEN 16. Low-pass FREQ 65, RESO 20, ENV +25, OVER 0.
- **Grainer pad** (`#a-recipes`): SIZE 64 to 96 (manual range 10 ms to 2 s), SCAN 0.25, MODE RAND, ATK 70, SUS 110, REL 90.
- **Buses and sends** (`#d-chains`): BUS 2 glue Dirtshaper DRV 10, MIX 45; compressor THR 50, RAT 3.00, MIX 90. Send 1 Steel Box SIZE 40. Send 2 Saturator Delay TIME 24 (dotted 1/8), FDBK 45. Send 3 Supervoid DEC 110. Shape LO.G -64 before reverbs, so tails carry no low end.
- **Headroom**: samples play 22 dB down (manual p. 19). Mix compressor 1 to 2 dB (dub), 2 to 3 dB (acid). Drum VOL sits 80 to 108, layers 55 to 80. "If you need VOL above 105, the sample is wrong, not the level" (`#d-rim`). Drive is added on the Tonverk (OVER, Dirtshaper), so drums can arrive clean.

## 4. Arrangement

The handbook gives phrase units, not section lengths in bars:
- 2:2 and 4:4 conditions repeat every second or fourth pass. 8:8 marks the top of an eight-bar phrase. The tom fill plays every fourth pass.
- **Intro**: a trig on `1ST` plays only on the first pass (`#a-arrange`).
- **Build**: FILL roll on snare or tom (RTIM 1/32, RVEL +0.5, 1/64 in the last bar). Riser filter LFO at SPD 32 opens over two bars.
- **Breakdown**: pattern mutes, half-time kick on the same sample, a held chord as the only element (`#d-kick`, `#d-chords`).
- **Drop**: crash on the phrase top, kick returns. Mute the ride for eight bars after a breakdown (acid).
- **Outro**: each song row has its own tempo (`#a-arrange`). A 16-bar loop at 126 BPM is about 30 seconds (`#a-layers`).

## 5. Common problems and fixes

| What you hear | Handbook cause | Fix |
|---|---|---|
| Boomy, muddy low end | Too much below the note | Raise BASE a little |
| Kick blurs into the next | DEC too long | Lower DEC |
| Bass drones | Long REL or PLAY MODE POLY | MONO, shorten REL |
| Reverb muddies the mix | Low end in the tail | HPF 45 to 55 before reverb |
| Hats hiss | Reverb or drive on 16ths | SND1 down, OVER 0 |
| Clap distorted | OVER | OVER 0 |
| Atmosphere becomes a wall | Tails accumulate | Less SND3, shorter REL |
| Atmosphere sounds like a loop | Same bar every time | Lock SAMPLE SLOT or PROB per trig |

Vocals: the handbook has no vocal guidance.

## Use in tvai

### (a) Captions and structure

Stable Audio 3 (one-shots, loops): describe source, strike and room. Handbook phrases:
- Dub: "round short 909 kick, dusty 808 closed and open hats, brushy shaker, minor seventh stab, dotted eighth echo, long dark reverb tail, vinyl crackle bed."
- Warehouse: "saturated 909 kick with a tail, low rumble, metal and pipe percussion, machine room texture."
- Acid: "single saw, squelchy resonant low-pass sweep, slides and accents, 909 kit."
- Funk: "909 kick, two claps, tambourine, congas, open 808 hat, filtered funk loop."

ACE-Step (songs): set bpm and keyscale in the parameters. Dub 126, warehouse 133, acid 136, funk 131, all A minor. Keep the user's 122 BPM A minor for house, which the handbook does not cover. The handbook has no structure tags. `[Intro]`, `[Build]`, `[Breakdown]`, `[Drop]`, `[Outro]` are a proposal to test.

### (b) Measurable targets

- BPM inside the style range above.
- Swing: even 16ths late by 0, 8, 14, 16.7 per cent of a step at 50, 54, 57, 58 per cent.
- Kick body on the bassline root (pitch detection).
- Tool kick tail about 150 ms at 130 BPM. No handbook figure for dub tails.
- Chord lowest note above middle C.
- Kick alone should barely move the master gain reduction (handbook check). No LUFS or dBFS target in the handbook.
- Phrase lengths of 2, 4, 8 and 16 bars. Bed changes every 6 to 13 bars. No intro, build or drop lengths in bars.
- No kick fundamental range. The handbook gives only "BASE near 30 Hz" by ear.

### (c) Better on the Tonverk

Swing, µTime, ghost notes, ducking (SCS TRK1), sends and reverb, drive (OVER, Dirtshaper), acid slides and filter moves, and breakdowns, fills and phrase endings (pattern mutes, FILL, 8:8 and 4:4). The AI audio can stay straight and clean.

## Not covered and unread

- Not in the handbook: vocals, deep house, Arabic scales, LUFS and dBFS targets, kick fundamental range, intro, build and drop lengths in bars.
- Read, not extracted: `#w-saving`, `#w-sound`, `#w-week`.
- Not read: `#w-shape`, `#w-screen`, `#w-panel`, `#w-first`, `#w-gestures`, `#w-traps`, `#w-words`, `#w-keys` (interface only), `#g-words`, `#a-words` (glossaries).
- Skimmed: `#d-trig` knob notes, `#d-machines` (read through the effect list).
