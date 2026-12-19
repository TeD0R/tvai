# Handbook notes for DJ-friendly generation (draft)

Overridden by the user (2026-11-05): the cue map is dee-jay's map C (`~/Music/dee-jay/docs/PLAN.md` section 4, D28), not the handbook's 6 pads below; and the user's word for warehouse and raw techno is `industrial`. Read "warehouse" below as industrial.

Source: `/mnt/Storage/tonverk/techno-dj-handbook.html`, read in full as text. Section ids are in brackets. Where the handbook gives no number, this file says so.

## 1. Tempo and key

- Style tempos ([#s-styles]): dub 126, funk 131, warehouse 133, acid 136. Blend lengths: dub 64 bars, warehouse 32, acid 16, funk 16 and cuts. The handbook cites the Tonverk tempo map for these; that map was not checked here.
- Night tempo ranges ([#s-night]): dub 126 to 128, funk 128 to 134, warehouse 130 to 135, acid 132 to 139. "Starting points chosen by ear, not rules."
- Library: BPM range containing 120 to 150 ([#p-track] step 0). Keys shown as Camelot codes, 1A to 12B.
- Tempo steps: "No step bigger than 2 BPM" between blocks ([#s-build] step 4). Half a BPM every 8 bars is "a starting number" ([#m-tempo]).
- Keys ([#s-keys]): same number, other letter shares notes; one step is the same letter, next number; one semitone up is seven steps round (8A to 3A). The 24-row table in [#r-keys] agrees with the wheel when checked.
- Keylock is Shift + Range. With it off, 6% of tempo is about one semitone ([#r-pitch]).
- Key clash: "Two tonal lines in the mids at once is the usual cause of a sour blend" ([#m-bands]).

## 2. Track structure

- Mixable ends are "usually 16 or 32 bars of drums" ([#r-words]). The long blend is drawn on a 32-bar intro and outro ([#m-blend]). No minimum is given.
- Out of date, use dee-jay map C instead (user, 2026-11-05). Cue map ([#p-cues]): pad 1 IN is bar 1 of the first block; pad 2 GROOVE is the first full-groove bar; pad 3 BREAK; pad 4 DROP is bar 1 after the breakdown; pad 5 OUT is bar 1 of the outro; pad 6 LAST 16. Each pad starts on a kick on the first beat of a bar.
- Blocks of 8 bars, grouped into 16 and 32. Parts arrive and leave on bar 1 ([#m-phrase]). "Some tracks change on bar 7 or run a 12-bar section" ([#m-phrase]).
- "Most techno breakdowns stop the kick" ([#m-break]). A kick from the next track can run under a break with its fader up over 4 bars, "not to full".
- Loop 1 is "an 8-bar loop of the cleanest drums" ([#p-cues]). A 2-bar loop "sounds like a stuck record" ([#m-loop]).

## 3. Levels, EQ and low end

- "Every track should arrive at the same loudness with its fader in the same place" ([#m-levels]).
- Serato Auto Gain is 92 dB, "Serato's recommended level"; the handbook does not say what that measures. Track Gain Adjust is ±24 dB ([#m-levels] step 1).
- Deck meter: "Loudest part in the yellow, never red." Main peaks "below the top" ([#m-levels]).
- No LUFS, true-peak or dBFS figure appears anywhere.
- Low end: "two kicks and two basslines make a boom", so one track owns LOW at a time ([#m-bands]). The FOUR EQ is full kill (FOUR p. 12). "Cut rather than boost"; "a boosted LOW is the usual cause of a red meter" ([#m-levels]). No frequency figure is given.
- Hard to mix ([#m-beatmatch], [#m-decks], [#m-stems], [#m-traps]): a tempo that drifts ("one track was not recorded to a steady tempo"); kicks that gallop; off-grid changes; two tonal lines in the mids; "Three sets of hats are too many"; "Smeared hats or a thin kick in the drum stem"; two quiet sections together, which "empty a floor".

## 4. Energy and set building

- Energy is rated 1 to 5 per track ([#p-tags]).
- Roles ([#p-tags]): Opener ("sparse and patient"); Tool ("drums and little else, made to be mixed"); Roller (a full groove, "most of a set"); Peak; Breather (lower energy "without losing the kick"); Closer ("memorable, often melodic or strange").
- Slots ([#s-night]): opening energy 1 to 2 from 124; warm-up 2 to 3, rising; peak 4 to 5 in waves; closing from the peak tempo, falling to 2.
- Joins ([#s-build] step 4): tempo step at most 2 BPM; energy up by one at most; key a wheel neighbour, or cross on a drum section.
- Arc ([#s-arc]): build for three or four tracks, release for one, build higher again. Change one of tempo, key, texture or energy per mix.
- Transition tools: long blend, filter blend over 16 bars ([#m-filter]), Stems swap ([#m-stems]), Echo Out or Duck Echo ([#m-echo]), roll into the last bar before a change ([#m-roll]), 8-bar loop over an outro ([#m-loop]), drum tool on a third deck ([#m-decks]).
- "Ending on a tool" is a listed mistake ([#s-traps]). [#s-night] has loose numbers: "about 1 BPM every 20 minutes" does not match its own chart.

## 5. References (by style)

Artist, label and year as the handbook gives them ([#r-listen]). Use for words about the sound, not for copying a track.

- Dub and hypnotic: Basic Channel, "BCD" (1995); Porter Ricks, "Biokinetics" (Chain Reaction, 1996), kick under "the wash"; Donato Dozzy, "RA.105" (RA Podcast, no year) and "Boiler Room Rome" (2025), slow-moving energy.
- Warehouse: Marcel Dettmann, Berghain 02 (Ostgut Ton, 2008); Len Faki, Berghain 03 (2009); Ben Klock, Berghain 04 (2010) and "Subzero" (Ostgut Ton, 2009).
- Acid: Phuture, "Acid Tracks" (Trax Records, 1987); Hardfloor, "Hardtrance Acperience" (1992); Josh Wink, "Higher State of Consciousness" (Strictly Rhythm, 1995).
- Funk and groove: Robert Hood, "Minimal Nation" (Axis, 1994), loops that keep moving; Jeff Mills, "The Bells" (Purpose Maker, no year); Ben Sims, fabric 73 (2013).
- Performance: Jeff Mills, Live at the Liquid Room, Tokyo (1995, released 1996); Richie Hawtin, DE9: Closer to the Edit (2001).
- Not covered: no deep house or Arabic-influenced house reference exists in the handbook.

## Use in tvai

Numbers are the handbook's unless marked as a pipeline choice.

### (a) Targets for generated songs

- Tempo: one steady BPM in the style band: dub 126, funk 131, warehouse 133, acid 136. Drift tolerance: none given.
- Key: one key, stated as a Camelot code. No preferred key is given.
- Structure: 8-bar blocks; every change on bar 1; sections of 16 or 32 bars. Bar 7 and 12-bar sections are flagged, not banned.
- Intro: a kick on the first beat of bar 1. Mark the first full-groove bar (GROOVE).
- Outro: drums for 16 or 32 bars (32 suits the long blend; dub blends run 64 bars, no outro length stated).
- Breakdown: the kick may stop; keep breakdown edges on 8-bar multiples so the drop lands on bar 1.
- Low end: one kick and one bass part, both cuttable by LOW. No frequency or level given.
- Loudness: peaks below full scale. No ceiling is given; any ceiling is a pipeline choice.
- Metadata: Rating 1 to 5; Grouping as one role word; Comment tags #dub #warehouse #acid #funk #perc #vocal.

### (b) Caption phrases and structure tags

- "steady kick, changes only on bar 1 of an 8-bar block"
- "drums and little else, made to be mixed" (tool)
- "sparse and patient, with room to grow" (opener)
- "driving, dark and loopy" (warehouse); "sparse chords drowned in echo over a steady kick" (dub); "one 303 line, the filter opening and closing" (acid); "loopy, percussive and swung" (funk)
- Structure tags as words: Intro (drums), Groove, Breakdown, Drop, Outro (drums). The handbook does not define ACE-Step 1.5 tag syntax; confirm the format before use.

### (c) Checks the pipeline can measure

1. Kick onset within a tolerance of the bar 1 line (tolerance: pipeline choice).
2. Inter-onset interval steady over 8 bars (the handbook's test: "8 bars without touching anything").
3. Section changes on bars 1, 9, 17, 25; other positions flagged.
4. Drums in the first 16 bars. "No vocal in the first 16 bars" is not in the handbook; use only as a house rule.
5. At least 16 bars of drums at the end.
6. Peak below full scale (ceiling: pipeline choice).
7. Key code present; neighbour step at most one wheel step, or a 1 to 2 semitone lift at a join.
8. Tempo step between neighbours at most 2 BPM.
9. Loops are whole multiples of 8 bars.

## Unread or not covered

Every text section of the handbook was read (Library, Mixing, Set building, References, including the Sounds wrong? and What bites tables). Interactive widgets (phrase clock, trainer, key wheel, set calculator) were not extracted; their figures are in [#r-time] and [#r-pitch]. Missing from the handbook: deep or Arabic-influenced house, vocals, LUFS or peak values, kick and bass frequencies, intro minimums, ACE-Step syntax.
