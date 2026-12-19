# ARABIAN DREAMS: project plan (2026-11-05)

Status: VERSION 2 (2026-11-05, later; section 14). The user heard the six wave 2 songs: "fine but not to my taste". They removed the dub requirement, asked for new instruments and lyrics, a clean vocal first, their eight keywords in every prompt, a better kick and bassline balance and less bass and treble, and a new order of work: the full song first, their listening test, then stems and the rest (D11). The wave 1 and 2 files are deleted from this computer; the six songs are only on the MacBook (`Music/ARABIAN DREAMS 2026-11-05`). Sections 4 to 11 describe the version 1 project and are on hold until the user picks a version 2 song. Earlier status: PLAN, waves 1 and 2 done (2026-11-05; vocal results in section 7, D8 and D10; percussion, oud and ney in section 8, D9); wave 3 (the user's picks) is next: measured factory picks in `docs/data/agent-U-arabian-candidates.md`, instrument prompts and gates in `docs/data/agent-V-arabic-instruments.md`, `tvai vocal-chops` built; the user approved the GPU runs (keyscale test and wave 2) and the card-reader route in `find_card()`. Nothing copied to the card yet. Every sound claim below is a target or a prediction until the user auditions it on the Tonverk. Device facts cite `references/manual/tonverk-manual-os1.4.1.txt` (manual pages) or `docs/tonverk-project-format.md`; dub targets cite `docs/dub-techno-musicology.md` (M1 to M7).

## 1. Brief (user, 2026-11-05)

- New Tonverk project `ARABIAN DREAMS`: Arabic deep melodic house blended with dub musicology, in Maqam Hijaz. "A transcendent fusion of Sufi devotion and subtle techno architecture"; Middle Eastern melodies and instruments with electronic energy, enchanting vocals, hypnotic desert textures.
- Similar to our song `122_Am_ya-leil-v2_01`. Vocal hook like the chorus of the AI song in `references/ai_songs/videoplayback.webm` (YouTube ZqEgnlPa0X8): female voice, short lyrics, repetitive open syllables ("OooOYE (oye, oye, oye)", "Eeee (eeee)"), few rough consonants.
- Factory samples first; generative AI for the vocal and for instruments the card lacks.
- Plan the 8 audio tracks, 4 buses and the percussion grouping.
- Do not fill the card with samples unless they are certain to be used.

## 2. What the references measure (2026-11-05)

Method: Beat This! for beats; BS-RoFormer ep317 (audio-separator) for the vocal stem of the reference; `tools/research/pitch_profile.py` (autocorrelation f0, 120 to 900 Hz, frames within 30 dB of the loudest, the CLAUDE.md vocal method) and `tools/research/vocal_blocks.py` (per 8 bars). Pitch classes are shares of voiced frames.

| Measure | AI reference (videoplayback) | ya-leil-v2 (ours) |
|---|---|---|
| Length, tempo | 398 s, 123 BPM (fit over 30 s to the end: 123.0, 123.0, 122.9 per third) | 6 min, 122 BPM |
| Vocal pitch classes | D 51 %, G 17 %, Eb 9 %, F# 8 %, A 6 %; E 0.8 %, F 1.2 % | A 22 %, E 18 %, D 18 %, G 12 %, C 7 %, B 6 %; Bb 1.5 %, C# 4.5 % |
| Scale read from it | **Hijaz on D** (jins Hijaz D Eb F# G plus A); 94 % of voiced frames inside D Eb F# G A Bb C | A natural minor (87 % inside A minor). The caption asked for "Hijaz melodies"; ACE-Step did not follow it |
| Vocal range, centre | 174 to 441 Hz (F3 to A4), median 295 Hz (D4) | 221 to 467 Hz, median 330 Hz |
| Voiced share | 71 % of the song | 35 % |
| Held notes (within 60 cents) | 24 of 1.5 s or longer, longest 5.9 s (mostly on D, then G) | 6 of 1.5 s or longer, longest 3.7 s |
| Onsets in the hook blocks (6 dB rise in 50 ms) | 1.15 to 1.28 per second (bars 41 to 56, 121 to 128, 161 to 176), about 2.4 per bar | 0.3 to 1.1 per second |
| Instrumental | D 49 % of chroma; low band peaks at 37 Hz (D1 bass) and 51 to 54 Hz (kick body) | A minor, bass on A |

What makes the reference hook catchy, by these numbers: a chant on the tonic (D4 held 3 to 6 s), a range of a fourth (D Eb F# G) plus A, the Eb to D half step and the Eb to F# augmented second as the only "colour", very few syllables per bar, and a voice that is present almost all the time. That is the target for our vocal (section 7).

Two more facts: the reference holds tempo within 0.2 BPM; quarter tones are not used (frames more than 30 cents off 12-TET: 11 %, which is slides and melisma, not a steady offset), so Hijaz works on the Tonverk's 12-TET.

## 3. Working decisions (2026-11-05)

Each one is the default until the user says otherwise; the reversal is named.

- **D1. Maqam Hijaz on D, 122 BPM.** Confirmed by the user, 2026-11-05. Scale D Eb F# G A Bb C (Hijaz on D, upper jins Nahawand on G; the 7th may rise to C# as a leading tone in the bass turn, as the reference instrumental shows C# 14 %). Why D: the reference is D-centred; D is Hijaz's usual home (Dukah); a D1 bass (37 Hz, as the reference) sits below a 50 to 55 Hz kick body, and its octave D2 (73 Hz) carries on small speakers. Why 122: ya-leil-v2 and the reference (123). Reverse: Hijaz on A (closer to ya-leil-v2) moves every note down a fourth: stab Gm9 (CHORD Ken at note 58), drone at note 57, bass on A1.
- **D2. Harmony without thirds under the voice.** A D pedal (bass and drone D5, `Soft Hum 5th` at note 62: D plus A) and one dub stab, Cm9 (C Eb G Bb D), all inside the scale. Over the D pedal it sounds as D7sus4(b9), the Phrygian dominant colour. No minor pad on D: its F would clash with the vocal's F#. Cm9 is the proven `CHORD Ken` (Am9 at note 60, M6) at note 63. Reverse: a pad with a third only on a passage that avoids F# in the vocal.
- **D3. What is generated.** Factory and `User/Elektron Site` samples for kick, club percussion, bass, stab, drone and textures. AI only for: the vocal (ACE-Step), darbuka, riq, frame drum and finger cymbals (Stable Audio 3 small-sfx), oud and ney phrases (ACE-Step instrumental solos; small-music as fallback). This refines the 2026-11-01 rule "no new AI samples" for this project, by the user's brief.
- **D4. Card budget.** At most 30 new files and 100 MB on the card for this project, all referenced by the project, in three drum-set folders `User/Drum Sets/AI/ARABIAN DREAMS <kit>/` and none elsewhere. Every AI file passes a measurement gate and the user's audition on the computer before `push`. Candidates and rejects stay in `out/`, never pushed. (The card already holds 1.6 GB under `User/Single Samples/AI`.)
- **D5. Vocal and melody as Subtracks phrase kits.** The writer cannot write sample locks (p-locks are decoded read-only, `docs/data/agent-M-plocks.md`), so a phrase per trig needs one subtrack per phrase: 8 phrases per track, each with its own mute key (manual A.2.3, p. 88; the user's mute rule). Phrases are cut to whole bars at 122 BPM (1 bar is 94426 samples, 2 bars 188852, 4 bars 377705).
- **D6. No third-party audio as conditioning.** ACE-Step `reference_audio` (style from three 10 s excerpts, `docs/data/agent-I-acestep-acapella.md` section 4) is not fed the YouTube reference; we copy its measured traits, not its sound. Reverse only on the user's word.
- **D7. Lyric words.** "Hu" and "Aman" stay (user, 2026-11-05). Vocables (Oye, Eee, Aah, Huuu) plus soft Arabic words: Layla (the beloved of Sufi poetry), leil (night), nour (light), hawa (both "love" and "air, wind": the desert wind pun), ahlam (dreams: the title), aman (mercy). "Hu" is a Sufi dhikr syllable; it appears only as a chant vocable in the intro, bridge and outro. Reverse: drop "Hu" or any word the user does not want.
- **D8. Vocal keyscale "G minor" (2026-11-05, working decision from the keyscale test, section 7).** No keyscale passed the whole gate. "G minor" (Hijaz on D is the fifth mode of G harmonic minor) gave the best clip: seed 1102 put D at 48 % of voiced frames, kept 86 % inside the Hijaz set and E at 2.2 %. "D major" gets the F# but sings E (the plain 2nd) about 21 %, which is the opposite of Hijaz's flat 2nd; "D minor" sings E and F and lost the tonic. Wave 2 uses "G minor" with more seeds and one `--model sft` run (section 7, step 5). Reverse: if the G minor songs fail the gate where a D major song passes, switch to D major.
- **D10. The vocal comes from the sft model (2026-11-05, working decision from wave 2, section 7).** Both `--model sft` songs pass 7 of 9 checks and sing the flat 2nd (Eb 13 % of voiced frames), which no turbo clip did (0.5 to 3.0 % in ten clips). They skip the major third (F# 0 to 0.9 %) and sing F only 3 %, so the voice moves on D, Eb, G, A, Bb and C, the notes Hijaz shares with Maqam Kurd (D Phrygian); the Hijaz F# is left to the instruments (the drone's quiet major third). The stab (Cm9: C Eb G Bb D) fits both. The user picks between `advox-sft_01` and `advox-sft_02` by ear. Reverse: if the user wants the augmented second in the voice, more sft seeds with the F# check as the filter, or the chant fallback.
- **D11. Version 2 brief (user, 2026-11-05, later; section 14).** No dub: D2's dub stab and the tape-delay and dub words leave the captions. New instruments: qanun, violin and cello (palette A) or nylon-string guitar, handpan, kalimba and felt piano (palette B), with shakers, bongos or congas and light claps or snaps instead of darbuka, riq, frame drum and zills; oud and ney are out (supersedes D3 for the song). New lyrics on love (`lyrics/arabian-dreams-love.txt`; D7's Hu and Aman are not in them, as the user asked for new lyrics). Order of work: full song first with `tvai song --eval --own-caption`, the user listens, then `prep song`, stems and kits. Kept: Hijaz on D at 122 BPM (D1), keyscale "G minor" (D8). Reverse: any of it on the user's word.
- **D12. Version 2 takes: two palettes by two DiT models (working decision, 2026-11-05).** The user's first priority is a clean vocal, and ACE-Step's own guide says the sft model's "audio clarity may be slightly inferior to Turbo" (`vendor/ACE-Step-1.5/docs/en/Tutorial.md`, SFT Model), while D10 chose sft for its Hijaz notes. So both run, with the same seeds per palette (4101 and 4102 for A, 4201 and 4202 for B): eight 4-minute takes. Reverse: drop a model or a palette once the user has heard them.

## 4. Tracks, buses, sends

Version 1 plan (sections 4 to 11): on hold since D11. The version 2 song decides the instruments and so the tracks.

Rules applied (user, `tonverk-project-defaults`): kick alone on T1 (the sidechain listens to a whole track, manual p. 103 SCS); percussion on Subtracks for mutes; the bass bus keyed by TRK1; buses decided before building. Manual facts: buses route to MIX AB or outputs only, not to another bus (p. 65, bus ROUT); a bus compressor can key from BUS IN 1 to 4 (SCS, manual p. 103; BUS1 to 4 only on the mix track); all subtracks of one track share its FX pages, sends and routing on the supertrack (p. 88), while SRC, FLTR, AMP and MOD are per subtrack (TUNE +/- 5 octaves per subtrack).

### Audio tracks

| Track | Machine | Role | Source | ROUT | Sends (start values, inference) |
|---|---|---|---|---|---|
| T1 | Single Player | Kick | `BD Hybrid Bullet` (M5: body 53 Hz, decay 180 to 210 ms); A/B on the device with `BD Sahara` or `BD Deep Air` by Sample Pool REPLACE (p. 27) | MIX AB | dry |
| T2 | Subtracks "AD Darbuka" | Hand percussion | AI slots 1 to 6, factory 7 and 8 (table below) | BUS 1 | SND1 20 |
| T3 | Subtracks "AD Club" | Club percussion and the noise bed | factory (table below), same key layout as DUB TECHNO 01 | BUS 1 | SND1 15 |
| T4 | Single Player | Bass, D1 | factory bass hit measured at the planned note (candidates: `Polaroid Pulse` C2 at note 50; C1-rooted `Djupet`, `Bas Dans`, `Neon Bloom`, `Moonlit` at note 62) | BUS 2 | dry |
| T5 | Single Player | Dub stab Cm9 | `User/Elektron Site/Twin Shot Sound Pack/CHORD Ken.wav` at note 63 (Am9 up 3: Cm9, 929 ms becomes about 780 ms) | BUS 3 | SND2 40, SND3 20 |
| T6 | Subtracks "AD Oud Ney" | Melody phrases | AI oud riffs (slots 1 to 4), AI ney phrases (5 to 7), held ney D4 (slot 8: `User/Elektron Site/EuroKlang/Melodisch/Euro Flute 03 D4.wav` (path corrected 2026-11-05, agent U) or AI) | BUS 3 | SND3 40, SND2 20 |
| T7 | Subtracks "AD Vox" | Vocal phrases | AI vocal phrases cut from the ACE-Step vocal stem (table in section 7) | BUS 4 | SND2 30, SND3 50 |
| T8 | Single Player | Drone | `Soft Hum 5th` at note 62 (D2 plus A2, no third), 64-step track; alternatives `Dream Melt`, `Tunnelvision`, `Wet Amp` (all C2) at note 62 | BUS 3 | SND3 60 |

### Subtracks layouts

T2 "AD Darbuka" (keys 60 62 64 65 67 69 71 72):

| Key | Slot | Sound | Source |
|---|---|---|---|
| 60 | 1 | Darbuka doum (centre, low) | AI small-sfx |
| 62 | 2 | Darbuka tek (rim, bright) | AI small-sfx |
| 64 | 3 | Darbuka ka (other hand, quieter) | AI small-sfx |
| 65 | 4 | Frame drum (bendir or daf), low boom with snare buzz | AI small-sfx |
| 67 | 5 | Riq jingles | AI small-sfx |
| 69 | 6 | Finger cymbals (zills) | AI small-sfx |
| 71 | 7 | Conga | factory `PC Conga Old Head` |
| 72 | 8 | Tambourine | factory `PC Tambourine Alu` |

T3 "AD Club" (the DUB TECHNO 01 layout, so the user's hands know it): 60 clap, 62 closed hat, 64 open hat (choke A with 62), 65 rim, 67 shaker, 69 ride, 71 desert wind bed (`Moza Winds` or `Wind Heck`; the M1 noise spectre, in place of record crackle), 72 crash. Track length 64 steps, so the wind sample (10 to 13 s) restarts every 4 bars (7.87 s).

### Buses, sends and mix

| Track | Purpose | Setting (start) | Written by |
|---|---|---|---|
| T9 BUS 1 | Percussion glue: T2 and T3 | FX1 compressor, RAT 2, slow attack, MIX about 60 (parallel); FX2 Dirtshaper at low MIX (M3, organic) | compressor: spec; FX2: device |
| T10 BUS 2 | Bass ducked by the kick | FX1 compressor SCS TRK1, the user's bus values (SCF -6, THR 46, RAT 1.5, ATK 5, REL 11, MUP 9, MIX 60) | spec |
| T11 BUS 3 | Music: stab, oud and ney, drone; ducks 1 to 2 dB under the vocal | FX1 compressor SCS BUS IN 4; FX2 Low-pass filter for break sweeps (M6) | compressor: spec; SCS BUS IN 4 and FX2: device (not in the spec format) |
| T12 BUS 4 | Vocal | FX1 compressor, RAT 3, MIX 127 (levelling, no sidechain) | spec |
| T13 Send 1 | Short room, "courtyard": hand percussion, clap | Steel Box Reverb, short decay | device |
| T14 Send 2 | Dub echo: vocal throws ("oye, oye, oye"), stab | Saturator Delay (default), TIME 24 = 1/8 dotted = 369 ms at 122 BPM, 4 or 5 repeats, HPF 200 to 300 Hz, LPF 5 to 8 kHz (M7) | device |
| T15 Send 3 | Desert hall: vocal, ney, drone, stab tails | Supervoid Reverb, 2 to 3 s, high-passed (M7 gives 1.2 to 2.5 s for dub; vocal and ney a little longer, inference) | device |
| T16 Mix | Mix compressor | the user's default (SCF -14, THR 91, RAT 1.50, ATK 28, REL 31, MUP raw 5, MIX 127) | spec |

Device technique worth learning here: the vocal track's sends are shared by all its subtracks, so a constant SND2 echoes every phrase. For a dub throw on one word, select the supertrack ([TRK] + [TRIG 7] twice), hold that step and turn SND2 up: a parameter lock on the supertrack (manual p. 88, p. 44). One vocal slot also holds a version with the echo rendered in, for when no lock is wanted.

## 5. Arrangement: 192 bars, 6:18 at 122 BPM

Shape from M2 and M4: sections of 8, 16 and 32 bars, the deep break at 46 to 54 % of the track, a thinning outro. Patterns change on CHANGE 64 (4 bars). Until song rows are decoded, sections are patterns played in a chain (`docs/arrangement-plan.md`).

| Bars | Section | What plays | Prediction (how it should feel) |
|---|---|---|---|
| 1 to 16 | Intro | kick, wind bed, drone, darbuka skeleton (doum 1 and 9, tek 13); "Huuu" chant at bar 9 | a dry pulse in a wide, windy space; the chant names the tonic D before any harmony |
| 17 to 32 | Enter | + bass, closed hats, full maqsum with ghosts, riq; held ney D4 at bar 25 | the floor locks in; the ney doubles the vocal's tonic an octave above the drone |
| 33 to 48 | Verse | + Cm9 stab on the malfuf cell into the delay, shaker; vocal "Ya Layla", "Hawa el-leil" | the D7sus4(b9) colour appears; stab echoes fill the gaps between words |
| 49 to 64 | Hook 1 | + clap, open hat, tambourine; OYE call and EEEE hold | the lift: call on bar 1 of each 4, the echo answers "oye, oye, oye" |
| 65 to 80 | Oud groove | vocal out except OYE throws; oud riff, conga, zills | instrumental answer; oud on the same Hijaz cell |
| 81 to 88 | Thin | kick, wind, doum, stab echo | the floor drops away before the descent |
| 89 to 104 | Break (the descent, M2) | no kick, bass or hats: drone, ney phrases, "Aman" and "Aaah" in the long reverb, frame drum once per 2 bars, riq roll in the last 4 bars | night in the desert: voice, breath and wind; low band down 3 to 6 dB (M2 target) |
| 105 to 112 | Build | kick back, darbuka baladi, riq sixteenths, "Huuu" every bar, wind swell, crash on bar 113 | dhikr-like insistence, rising |
| 113 to 144 | Main (hook 2) | everything; hook phrases; oud and ney call and response | the full return within 0.2 dB of the hook level (M2) |
| 145 to 160 | Groove B | vocal echoes only, oud, stab variation | space after the peak |
| 161 to 176 | Final hook | hook, all elements | last lift |
| 177 to 192 | Outro | thins over 16 bars: kick, hand percussion, wind, drone; last "Huuu" at bar 185 | DJ-friendly beat-led end; mid and high down 2 to 5 dB (M2) |

Stage 1 (sound sheet, `tvai project`) writes only A01 with every track playing, as in section 6. Stage 2 (`tvai arrange`) writes one pattern per section from the user's saved A01.

## 6. The sound sheet A01 (trigs)

Rhythms (sources: Wikipedia "Maqsoum", tapadum.com, rythm.organology.net, search 2026-11-05): maqsum D-T---T-D---T--- on 16 slots; baladi D-D---T-D---T---; malfuf D--T--T- (3+3+2) on 8 slots; the usual filled maqsum D-T-tkT-D-tkT-tk. The malfuf cell is the same 3+3+2 as the dub chord rhythm the user liked in AI_TECHNO_DEMO A04 (steps 1 4 7): one figure, two traditions.

| Track | Length | Trigs (step numbers; 17 to 32 is bar 2) |
|---|---|---|
| T1 kick | 16 | 1 5 9 13, VEL 116, LEV 76 (the user's DUB TECHNO 01 V2 values) |
| T2 darbuka | 32 | bar 1 maqsum, bar 2 baladi. Doum 1 9 / 17 19 25; tek 3 7 13 / 23 29; ka ghosts 5 6 11 12 15 16 / 21 22 27 28 31 32, 16 to 40 velocity below the main hits (M3); frame drum 1; riq 3 7 11 15 19 23 27 31 with velocity variation; zills 29; conga 10 14 26 30; tambourine 5 13 21 29 |
| T3 club | 64 | clap 5 13; closed hat 3 7 11 15; open hat 15 every second bar (choke A); shaker sixteenths with accents; rim on the malfuf 4 7 12 15; ride off in the sheet; wind 1; crash none in the sheet |
| T4 bass | 32 | offbeats 3 7 11 15 / 19 23 on D1; turn 27 Eb1, 31 C1 (the Hijaz half step and the leading-tone approach) |
| T5 stab | 32 | 1 4 7 / 19 23 27 at note 63 (Cm9) |
| T6 oud and ney | 32 | oud riff A on 1 (a 2-bar phrase) |
| T7 vocal | 128 | OYE call 1, EEEE 33, "Ya Layla" 65, "Aman" 97 |
| T8 drone | 64 | 1, note 62 |

## 7. The vocal

### Lyrics

File: `lyrics/arabian-dreams.txt` (Arabic script, ACE-Step tags). Transliteration of the parts:

- Intro, bridge, outro chant: "Huuu... (hu... hu)", "Aaaaah... ya leil", "Aman... aman..."
- Verse: "Ya Layla... ya Layla / Hawa el-leil... aaah / Ya nour... ya nour / Ahlam el-leil... aaah"
- Chorus: "Ooooo-YE! (oye... oye... oye) / Eeeeeh... (eeeh) / Ya Layla... aaaah" twice, then "Aman... aman... aaah"

Consonants are l, y, n, m, h, w and the soft breathed ḥ in ahlam; no q, kh, gh, k or emphatic consonants. Two to six syllables per line, below ACE-Step's advice of 6 to 10 (`vendor/ACE-Step-1.5/docs/en/Tutorial.md:513`), on purpose: the reference hook carries about 2.4 onsets per bar. Parentheses are ACE-Step's backing-vocal convention (agent I, section 3), so the echoes are sung; on the Tonverk the dry call goes through Send 2 instead.

### Generation (ACE-Step, `tvai song`)

Caption draft: "Arabic deep melodic house meets dub techno, hypnotic Sufi trance in Maqam Hijaz on D (D, E-flat, F-sharp, G, A, B-flat, C) over a D drone. Deep rolling sub bass on D, soft round four-on-the-floor kick, darbuka maqsum rhythm, frame drum, riq, finger cymbals, oud riff, breathy ney flute, dub chord stabs echoing into tape delay, desert wind. Enchanting breathy female Arabic vocal, chant-like, few words, long held notes on the tonic, melismatic oooh and eeeh vowels, call and response echoes. Warm, spacious, high-fidelity club mix, no dropouts." (The genre vocabulary has "Arabic deep house", "Arabic Maqam", "Arabic, Sufi, spiritual"; no "Hijaz", `acestep/genres_vocab.txt`.)

ACE-Step takes only major or minor keyscales (`acestep/constants.py:28-42`), and it ignored "Hijaz" in ya-leil-v2. So step 1 is a test:

1. Keyscale test, turbo, 2 minutes, two seeds each: "D minor", "G minor" (Hijaz on D is the fifth mode of G harmonic minor) and "D major" (has the F#). Six clips, about 1 minute of generation each; then the vocal stem only (BS-RoFormer), about 2 minutes each.
2. Gate each vocal stem (thresholds from the reference, section 2): D among the two most common pitch classes; Eb at least 5 % and F# at least 5 %; E and F each at most 3 %; at least 85 % of voiced frames inside D Eb F# G A Bb C; median f0 260 to 340 Hz; at least 3 held notes of 1.5 s or longer per minute; voiced share at least 50 %.
3. With the best keyscale: 4-minute songs, `-n 2`, two runs (four candidates), `prep song` (tempo lock, grid), `tvai stems`, gate again, plus the hook onset rate (at most 1.5 per second in the chorus blocks).
4. The user listens to the two best on the computer and picks one.
5. If no keyscale passes: more seeds; then `--model sft`; then a chant fallback, since a hook on D and Eb alone passes most of the gate.

Keyscale test result (2026-11-05, turbo, 2 minutes, `lyrics/arabian-dreams-keytest.txt`, seeds 1101 and 1102; gate `tools/research/vocal_gate.py` on the BS-RoFormer vocal stems in `out/raw/arabian-keytest/songs/*/stems/`, git-ignored):

| Keyscale | Seed | Pass | Top pitch classes (% of voiced frames) | Eb (b2) | E (2) | F (b3) | Inside Hijaz | Median f0 | Held 1.5 s per minute | Voiced |
|---|---|---|---|---|---|---|---|---|---|---|
| D minor | 1101 | 2 of 9 | A 25, G 17, D 16 | 1.1 | 7.4 | 8.1 | 71 % | 390 Hz | pass | 44 % |
| D minor | 1102 | 2 of 9 | E 19, F# 18, D 12 | 2.4 | 19.0 | 9.9 | 55 % | pass | 0.0 | 35 % |
| G minor | 1101 | 4 of 9 | D 26, A 20, G 17 | 0.5 | pass | 3.5 | 86 % | 388 Hz | 0.5 | 35 % |
| G minor | 1102 | 6 of 9 | D 48, C 17, C# 8 | 2.6 | 2.2 | 0.7 | 86 % | 293 Hz | 1.0 | 46 % |
| D major | 1101 | 6 of 9 | D 25, E 21, A 20 | 3.0 | 21.5 | pass | 67 % | pass | pass | pass |
| D major | 1102 | 4 of 9 | D 40, E 22, C# 17 | 1.9 | 21.8 | pass | 55 % | pass | 1.0 | 39 % |

Every clip fails the flat 2nd (Eb at least 5 %): ACE-Step does not sing the Hijaz colour from any keyscale. G minor 1102 is closest (D 48 %, E and F under 3 %), so D8 picks G minor. Clips measured 122.0 to 123.04 BPM, all within 1 %, so `prep song` locked them without a stretch. If the 4-minute songs also miss Eb, the vocal-chops cut can still choose the phrases that sing D and Eb, and the chant fallback stays.

Wave 2 songs (2026-11-05, "G minor", 4 minutes, full `lyrics/arabian-dreams.txt`, `out/raw/arabian-dreams/wave2_songs.sh`; copies of the six `_full.wav` files are on the user's MacBook in `Music/ARABIAN DREAMS 2026-11-05`, byte-checked):

| Song | Model | Seed | Pass | Top pitch classes | Eb (b2) | F# (3) | E (2) | F (b3) | Inside Hijaz | Median f0 | Held 1.5 s per minute | Voiced |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| advox-a_01 | turbo | 3101 | 2 of 9 | D 32, G 24, A 15 | 1.7 | 0.9 | 5.0 | 8.0 | 83 % | 342 Hz | 2.5 | pass |
| advox-a_02 | turbo | 3102 | 5 of 9 | D 30, F# 19, A 16 | 2.2 | 18.7 | 6.0 | pass | pass | 345 Hz | 1.8 | pass |
| advox-b_01 | turbo | 3201 | 4 of 9 | D 27, G 18, A 16 | 0.7 | 12.9 | 4.4 | 7.9 | 80 % | 370 Hz | pass | pass |
| advox-b_02 | turbo | 3202 | 4 of 9 | D 26, G 23, Bb 14 | 1.4 | 7.8 | 1.3 | 5.2 | pass | 390 Hz | 0.3 | 39 % |
| advox-sft_01 | sft | 3301 | 7 of 9 | D 22, G 20, Eb 13 | 13 | 0.9 | 1.0 | 3.5 | 91 % | 295 Hz | 3.5 | 65 % |
| advox-sft_02 | sft | 3302 | 7 of 9 | D 39, C 25, Eb 13 | 13 | 0.0 | 0.6 | 3 | 91 % | 292 Hz | 2.0 | 61 % |

Hook onset rate (`tools/research/vocal_blocks.py <vocal stem> 123.04 0`, per 8-bar block): at most 0.45 per second in sft_01 and 0.51 in sft_02, well under the 1.5 limit. All six songs measured 122.0 to 123.04 BPM and were not stretched; all passed the song gate (true peak -1.0 to -1.5 dBTP). Working decision D10 (section 3): the vocal comes from an sft song; the user picks which.

### Phrase kit T7 "AD Vox"

| Key | Phrase | Length |
|---|---|---|
| 60 | OYE call, dry | 1 or 2 bars |
| 62 | OYE call with the echo rendered in (1/8 dotted, 4 repeats) | 2 bars |
| 64 | EEEE held | 2 bars |
| 65 | "Ya Layla... aaah" | 2 bars |
| 67 | "Ya nour" or "Hawa el-leil" | 2 bars |
| 69 | "Aman... aman" | 2 or 4 bars |
| 71 | "Huuu" chant | 1 or 2 bars |
| 72 | breath or "aaah" texture (break) | up to 4 bars |

Cut on the bar grid with the pickup kept before the bar (`docs/vocal-plan.md`, option A), mono, 48 kHz, plain PCM, the one-shot level. Needs the new `tvai vocal-chops` (vocal plan, work item 1), without the stretch when the song is already locked at 122.

## 8. Missing instruments

| Sound | Route | Gate (targets are inference; calibrate against the factory conga) |
|---|---|---|
| Darbuka doum, tek, ka | `tvai sfx`, small-sfx, `TrackType: SFX.` prompts naming the stroke ("goblet drum, single centre stroke, dry, close"), at least 3 s, then trimmed; 4 to 8 candidates each | one hit per clip (`onsets()`); doum centroid below about 400 Hz and decay 200 to 400 ms; tek centroid 2 to 5 kHz and decay under 150 ms |
| Frame drum, riq, zills | as above | frame drum low boom under 200 Hz with buzz; riq centroid above 6 kHz; zills tonal, ringing 1 to 2 s |
| Oud riffs | ACE-Step `--instrumental`, caption "solo oud riff, Maqam Hijaz on D, 122 BPM, dry, no percussion", 1 minute; fallback `tvai loop` (small-music, follows a BPM in the prompt) | pitch classes inside the scale at least 85 %; tempo within 0.5 BPM, else Rubber Band; cut to exact 1 or 2 bars |
| Ney phrases | as oud, "solo breathy ney flute, Maqam Hijaz on D" | same; long notes on D, G and A |

The ACE-Step song of section 7 has darbuka, oud and ney in its drums and other stems too. Use them only where one instrument plays alone; stems of a full mix carry bleed.

Percussion round 1 (2026-11-05, `out/raw/arabian-dreams/wave2_perc.sh`: agent V's prompts 1 and 2, 4 candidates each, seeds 2101 to 2602; gate `tools/research/perc_gate.py`, agent V's numbers). Every candidate has exactly one onset and a lead under 2 ms.

| Sound | Prompt 1 | Prompt 2 | Centroid (Hz) | t30 (ms) | Gate verdict | With D9 (decay soft) |
|---|---|---|---|---|---|---|
| Doum | goblet-drum-doum | darbuka-bass-stroke | 347 to 544 (gate 150 to 900) | 658 to 1365 (gate 150 to 400) | 0 of 8 | 8 of 8 |
| Tek | darbuka-tek-stroke | bright-high-darbuka | 1181 to 1312; 1898 to 2726 (gate 2000 to 5000) | 276 to 612 (gate under 150) | 0 of 8 | 3 of 8 (bright-high-darbuka 02, 03, 04) |
| Ka | darbuka-ka-accent | darbuka-left-hand-edge | 1320 to 1947 (gate 2000 to 5000) | 65 to 1065 | 0 of 8 | 0 of 8 |
| Frame drum | bendir-frame-drum | bendir-one-stroke | about 330, low body 85 to 89 %, buzz 0.0 %; 2019 to 2788, low body 7 to 27 %, buzz 1.4 to 2.1 % | 155 to 1347 | 0 of 8 | 0 of 8 |
| Riq | riq-jingles-single | riq-tambourine-one | 9913 to 11190 (gate 5000 to 10000) | 105 to 825 | 2 of 8 (riq-tambourine-one 03, 04) | 2 of 8 |
| Zills | finger-cymbals-a-single | egyptian-finger-cymbals | 7635 to 8695 (gate 3000 to 8000) | 670 to 1155 | 2 of 8 (egyptian 02, 03) | 2 of 8 |

- **D9 (2026-11-05, working decision): a decay longer than the gate is accepted.** Each subtrack has its own AMP page (manual A.2.3, p. 88), so AMP DEC shortens a long doum or tek per slot on the device, and each subtrack is one voice, so the next trig on that slot cuts the ring anyway. Centroid, one onset and the lead stay hard. Reverse: if the user hears the ring through the groove, trim the tail in prep with a decay fade to the gate's t30.
- Ka: agent V accepts a ka with the tek's centroid ("the difference is the velocity"). Round 2 runs prompts 3 and 4 for ka and for the frame drum (bendir prompt 1 has the low body but no buzz; prompt 2 has buzz but no low body). If round 2 also misses, the ka slot takes a second tek candidate played quieter.

Percussion round 2 (2026-11-05, `wave2_perc2.sh`, agent V's prompts 3 and 4, seeds 2303 to 2404):

| Sound | Prompt 3 | Prompt 4 | Centroid (Hz) | t30 (ms) | Pass | With D9 |
|---|---|---|---|---|---|---|
| Ka | goblet-drum-ornament | soft-darbuka-edge | 709 to 919; 1011 to 1422 (gate 2000 to 5000) | 43 to 208 | 0 of 8 | 0 of 8 |
| Frame drum | daf-frame-drum | frame-drum-with-internal-snares | 523 to 628, low body 81 to 91 %, buzz 0.3 to 0.7 %; 1470 to 1854 | 254 to 1078 | 3 of 8 (daf 01, 02, 04) | 4 of 8 (daf 03 too) |

Ka: 16 candidates, none bright enough; the ka slot takes a second tek played quieter (as agent V allows), or the nearest ka (`darbuka-ka-accent-st`, 1.5 to 1.7 kHz, 84 to 120 ms) if the user prefers it by ear.

Oud and ney (2026-11-05, ACE-Step `--instrumental`, "G minor", 1 minute, agent V's caption 1, seeds 3401 and 3501; gate `tools/research/inst_gate.py`):

| Take | Pass | Top pitch classes | Eb | Inside Hijaz | Median f0 | Other |
|---|---|---|---|---|---|---|
| oud 01 | 3 of 4 | G 37, A 23 | 2.0 | 88 % | 220 Hz | tonic on G, not D |
| oud 02 | 4 of 4 | D 46, G 26 | 2.1 | 91 % | 291 Hz | voiced 76 % |
| ney 01 | 3 of 5 | D 58, Eb 13 | 12.7 | 94 % | 589 Hz | no held note of 1.5 s; breath 3 % (gate 10 to 40) |
| ney 02 | 3 of 5 | A 25, Bb 23 | 1.8 | 94 % | 440 Hz | 0.36 held notes per 2 bars; breath 5 %; tempo misread (133.88 BPM), so `prep song` stretched it 9.7 % slower |

Neither ney holds long notes or breathes as the caption asks. Ney 01 carries the Hijaz colour (D and Eb); its phrases suit slots 5 to 7, and the held D4 on slot 8 stays the factory `Euro Flute 03 D4`. Audition files: `out/raw/arabian-dreams/audition/T2-darbuka-candidates.wav` (slots in order, cue sheet `.txt` next to it) and `T6-oud-ney-takes.wav` (both lowered 2.0 dB as a whole so the peak sits at -1 dBFS).

## 9. Card policy (D4)

- Nothing goes to the card before the user has heard it on the computer. Each kit gets one audition file in `out/arabian-dreams/audition/` (slots in order, 1 s of silence between, the slot list printed).
- Only the 24 kit slots plus at most 6 single samples. `push --dry-run` first; every target path must be new (CLAUDE.md).
- The project goes to the card as a NEW folder after a backup of `User/Projects`, and `tools/tvproj_check.py` must PASS.

## 10. Device steps the spec format cannot write

1. Send machines: Send 1 Steel Box Reverb, Send 3 Supervoid Reverb; Send 2 TIME 24 and feedback (M7).
2. BUS 3 compressor SCS BUS IN 4 (the vocal ducks the music), and the BUS 1 and BUS 3 FX2 machines.
3. Vocal and melody subtracks: check that a 2 to 4 bar phrase plays to its end (AMP envelope per subtrack); set HOLD or play mode where it stops early.
4. Swing about 54 % on T2 and T3 (M3, optional), micro timing on ka ghosts.
5. Supertrack SND2 locks for throws (section 4).

## 11. Work waves (for the next session; agents haiku-5-5, medium, per the user's rule)

| Wave | Unit | Who | Writes | Done when |
|---|---|---|---|---|
| 0 | Access: card visible to `find_card()` (section 12, first risk) | user | nothing | `push --dry-run` lists the card |
| 1 | Factory candidates measured: kick, bass at D, stab at note 63, drone at 62, wind, club percussion | agent (read-only on the card) | `docs/data/agent-U-arabian-candidates.md` | every slot of section 4 has a measured pick |
| 1 | `tvai vocal-chops` and its synthetic test | agent (only writer of `tvai.py`) | `tvai.py`, `tests/check_vocal_chops.py` | the new test and `tests/check_prep.py` pass |
| 1 | Instrument targets and prompts for section 8; reads `docs/dub-techno-musicology.md` first | agent | `docs/data/agent-V-arabic-instruments.md` | prompts and gates for 8 sounds, sources listed |
| 1 | ACE-Step keyscale test (section 7, steps 1 and 2) | main thread (GPU) | `out/` only | gate table for 6 clips |
| 2 | Vocal songs, instrument generation, stems, gates, audition files | main thread (GPU jobs run one at a time on 8 GB) | `out/` | audition files ready |
| 3 | Audition and picks | user | | picks named |
| 4 | Kits (`tvai kit`), `specs/arabian_dreams.toml`, `tvai project` (sound sheet), `tvproj_check`, offline render (`tools/tvproj_render.py`: kick against bass, masking), push dry run | main thread or one agent | `specs/`, `out-projects/ARABIAN DREAMS SOUND` | check PASS; kick-to-bass -6 to -7 dB in the render (`docs/club-mono-mix.md` section 9) |
| 5 | Push, project to the card as a new folder, LOAD, shape, SAVE; then `tvai arrange` | user and main thread | card | the user's verdict |

## 12. Risks and open points

- **Card access (2026-11-05):** the card is mounted at `/run/media/USER/Tonverk` through a USB card reader (Genesys Logic 05e3:0764, `/dev/sdb1`), not through the Tonverk's USB DISK MODE. `find_card()` matches the Elektron vendor id 1935 only, so `push` and `trim = "auto"` stop with "card not found". Either the card goes back into the Tonverk for disk mode, or `find_card()` learns to accept an exFAT volume labelled `Tonverk` with `User/` and `Elektron/` (user's call: the vendor check is a safety check).
- ACE-Step may ignore the maqam again (ya-leil-v2 did). The gate catches it; the fallback is in section 7.
- Separator bleed in the vocal phrases; check the quiet gaps of each phrase (the noise floor between words).
- Subtracks voices may stop a long phrase early (device step 3). Subtracks LEN per voice is not written by the writer (`docs/findings.md`, 2026-11-03).
- Pitching by NOTE changes speed: CHORD Ken at +3 plays 19 % faster, the drone at +2 12 % faster. Acceptable for a stab and a drone; check the drone's 4-bar retrigger in the render.
- The wind bed restarts every 4 bars on T3; if the restart is heard, use PLAY MODE FORWARD LOOP on that subtrack (manual p. 89; loop time is limited by the trig LEN and the AMP HLD and DEC) or a 4-bar loop cut from the factory file.
- Song rows are still not decoded, so the arrangement lives in a chain, which the device does not save.
- The reference `references/ai_songs/videoplayback.webm` is third-party audio: ignored by git, never pushed, never used as conditioning (D6).

## 13. Musicology applied

| Target | Where |
|---|---|
| M1 noise as a spectre | desert wind bed on T3 key 71, 30 to 40 dB under the mix in 8 to 16 kHz, kept in the break |
| M2 Orphic descent | break at bars 89 to 104 (46 to 54 %), no kick or bass, voice and ney alone in the hall; full return |
| M3 organic | darbuka ghosts 16 to 40 below the main hits; riq velocity variation; Dirtshaper on BUS 1; optional swing |
| M4 repetition | 8, 16 and 32 bar sections; small changes every 4 to 8 bars by vocal phrase choice and subtrack mutes |
| M5 kick | BD Hybrid Bullet, dry |
| M6 timbre | Cm9 stab (CHORD Ken at note 63), filtered, into the delay; malfuf rhythm |
| M7 atmosphere | Send 2 at 1/8 dotted (369 ms at 122 BPM); kick and bass dry; Send 3 hall for voice, ney, drone |

Not applied yet: filter movement and delay feedback are device settings; per-section loudness is measured in the render, not set.

## 14. Version 2 (2026-11-05, later)

### Brief (user, 2026-11-05)

"songs are fine but not to my taste". The user's points, in their order:
- Keep the files only on the MacBook and delete the rest from this computer. Done: `out/raw/arabian-dreams` and `out/raw/arabian-keytest` (1221 files, 9.8 GB) were deleted after the six `_full.wav` copies on the Mac were listed again; they had been md5-checked 6 of 6 when copied.
- New order of work: the full song is generated first; after the user's manual evaluation come the stem split and the rest.
- The first priority in generated sound is the vocal: no artefacts, distortion, unnecessary saturation, clipping, overdrive or loudness. Keep it simple and clean.
- Every generative prompt includes "love, organic sound, orphic repetition, timbre, deep atmosphere, sonic field, integrated loudness, noise spectre". Most of these words name the targets of `docs/dub-techno-musicology.md`: noise as a spectre (M1), Orphic experience (M2), organic sound (M3), repetition (M4), timbre (M6), atmosphere (M7). So the musicology targets stay, though the dub genre goes.
- Regenerate; all GPU use is allowed. Change the instruments and the lyrics; the dub requirement is removed.
- The bassline and the kick should be better balanced; the bass and the treble are too much.

These rules are saved in the session memory, so they apply to later projects too.

### What version 1 measured (before the deletion)

Measured with `tools/research/song_balance.py`, which uses `tvai_ref.py`. Bands are in dB relative to the total. Kick-to-bass is the HPSS percussive 30 to 150 Hz over the harmonic 30 to 250 Hz. "clip" counts samples at or above 0.999 of full scale.

| File | LUFS | True peak | Crest | clip | sub | bass | low-mid | mid | high | kick/bass |
|---|---|---|---|---|---|---|---|---|---|---|
| ref HAFT et al., The Shahoor's Palace | -14.3 | -1.8 | 14.0 | | -7.5 | -2.4 | -7.0 | -18.4 | -15.2 | -6.24 |
| ref Notre Dame, Inception | -11.0 | 1.1 | 12.8 | | -3.5 | -4.7 | -7.1 | -19.0 | -21.9 | -6.95 |
| ref PAAX, Ilusiones Paralelas | -10.3 | -0.4 | 10.6 | | -2.9 | -4.1 | -11.3 | -20.2 | -19.4 | -5.87 |
| advox-a_01 full | -12.4 | -1.0 | 12.1 | 0 | -5.0 | -3.8 | -6.2 | -17.2 | -19.4 | -5.01 |
| advox-a_02 full | -14.8 | -1.2 | 13.1 | 0 | -2.7 | -5.8 | -7.2 | -20.0 | -22.4 | -7.60 |
| advox-b_01 full | -12.7 | -1.3 | 12.1 | 0 | -4.3 | -4.0 | -6.9 | -17.8 | -19.7 | -6.13 |
| advox-b_02 full | -13.5 | -1.4 | 12.9 | 0 | -4.8 | -4.2 | -6.0 | -16.7 | -18.4 | -5.97 |
| advox-sft_01 full | -14.3 | -1.2 | 13.9 | 0 | -3.4 | -5.8 | -6.7 | -15.6 | -15.4 | -8.81 |
| advox-sft_02 full | -13.4 | -1.5 | 12.3 | 0 | -2.6 | -6.0 | -8.4 | -14.9 | -17.2 | -7.48 |

ACE-Step's raw files for the same six songs measured -14.4 to -16.8 LUFS, crest 15.1 to 16.8 dB, true peak -0.9 to -1.0 dBTP, with the same band balance within 0.2 dB. So `prep_song`'s mastering raised them by about 2 dB and its limiter took up to 3 dB off the peaks (crest down by about 3 dB). That is the loudness push the user's vocal rule now excludes from listening files. Nothing clipped at full scale. In the sft songs the bass sits furthest over the kick (-8.8 and -7.5 dB against a target of -6 to -7).

### What changed, and why

- **No mastering on listening files.** `tvai song --eval` copies ACE-Step's takes byte for byte to `out/eval/`. ACE-Step's only level step is linear: the decoder output is divided by its peak when it exceeds 1.0 (`acestep/core/generation/handler/generate_music_decode.py`), then peak-normalised to -1 dBFS (`acestep/inference.py`, `normalization_db`). The approved take goes through `tvai prep song` afterwards.
- **The caption reaches the DiT word for word.** ACE-Step's LM rewrites the caption by default (`use_cot_caption`, `vendor/ACE-Step-1.5/docs/en/INFERENCE.md`), and the DiT gets the rewrite. By that code path (`cli.py`, where `params.caption` takes the LM's caption), every caption before today, version 1 included, most likely reached the DiT only as the LM's paraphrase; the version 1 logs that would show it are deleted. `--own-caption` turns the rewrite off, so the keywords and the mix words are what the DiT reads. The DiT prompt (instruction, caption, metas) is cut at 256 tokens (`conditioning_text.py`); the version 2 prompts measure 205 and 209 tokens with the Qwen3 tokenizer.
- **Lyrics** (`lyrics/arabian-dreams-love.txt`, Arabic, on love): 4 to 8 syllables a line, with no stretched vowels (ACE-Step's guide calls those "unstable, sometimes ignored or mispronounced", `Tutorial.md`, Lyric Text Writing Tips) and no parenthesised echoes, so there are no sung backing layers. The words are qalbi ma'ak (my heart is with you), habibi, ya rouhi (my soul), al-hubb nour wa salam (love is light and peace), khodni leek fooq al-rimal (take me to you over the sand), najma ba'ida (a distant star). The section tags carry no instrument names, so one file fits both palettes.
- **Captions** are positive words only, without "no ..." phrases, and use a clean, unprocessed female vocal, a soft round kick, a light melodic bassline in balance, restrained sub, warm mids, gentle highs and a dynamic mix with headroom. Both begin with the user's keywords. Verbatim, from `out/raw/arabian-dreams-v2/captions.py` (git-ignored):
  - Palette A: "love, organic sound, orphic repetition, timbre, deep atmosphere, sonic field, integrated loudness, noise spectre. Organic Arabic melodic house in Maqam Hijaz on D, calm, warm and hypnotic. Plucked qanun melody, warm violin and cello phrases, soft shakers, bongos and light hand claps. A soft round kick drum and a light melodic bassline in balance, the kick clearly heard, restrained sub bass, warm natural mids, smooth gentle highs. Clean, simple female vocal, soft and natural, close and dry, clear words, long gentle notes, unprocessed. Acoustic, intimate, spacious, high-fidelity, dynamic mix with headroom."
  - Palette B: the same, with "Nylon-string guitar, handpan, kalimba and soft felt piano over a warm low pad, soft shakers, congas and light finger snaps." in place of the palette A instruments.
- **Run** (`out/raw/arabian-dreams-v2/run.sh`, git-ignored, `TVAI_OUT` there): 122 BPM, "G minor", 4 minutes, `--lang ar`, -n 2. The four runs are adlove-a-sft (seed 4101), adlove-b-sft (4201), adlove-a-turbo (4101) and adlove-b-turbo (4201); D12 gives the reasons.

### Version 2 results (2026-11-05, 20:54 to 21:05)

Eight takes in 11 minutes (sft about 3.5 minutes per pair, turbo about 2 minutes). The log of the first run shows the DiT prompt holding the caption word for word, with metas 122, 4, G minor, 240 seconds (`use_cot_caption=False`). The takes are in `out/raw/arabian-dreams-v2/eval/` (git-ignored). Copies went to the MacBook, `Music/ARABIAN DREAMS 2026-11-05 v2`, and were md5-checked.

| Take | LUFS | True peak | Crest | clip | sub | bass | low-mid | mid | high | low 0-250 | kick/bass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| adlove-a-sft_01 | -15.0 | -0.9 | 15.3 | 0 | -3.7 | -5.1 | -6.1 | -17.9 | -22.9 | -1.3 | -10.63 |
| adlove-a-sft_02 | -14.6 | -1.0 | 15.9 | 0 | -6.0 | -5.7 | -3.7 | -14.6 | -16.1 | -2.8 | -8.96 |
| adlove-a-turbo_01 | -14.4 | -0.7 | 15.1 | 0 | -5.8 | -3.6 | -5.7 | -16.6 | -18.9 | -1.6 | -9.02 |
| adlove-a-turbo_02 | -14.7 | -1.0 | 15.5 | 0 | -6.3 | -3.8 | -4.9 | -18.2 | -20.8 | -1.9 | -8.81 |
| adlove-b-sft_01 | -16.1 | -1.0 | 17.2 | 0 | -6.0 | -5.4 | -3.9 | -15.2 | -16.1 | -2.7 | -5.96 |
| adlove-b-sft_02 | -15.7 | -0.9 | 16.1 | 0 | -4.3 | -3.5 | -8.2 | -16.7 | -18.3 | -0.9 | -5.02 |
| adlove-b-turbo_01 | -15.8 | -1.0 | 16.7 | 0 | -7.2 | -3.0 | -5.6 | -17.3 | -18.9 | -1.6 | -6.07 |
| adlove-b-turbo_02 | -15.3 | -0.8 | 15.5 | 0 | -4.5 | -3.1 | -8.8 | -19.9 | -20.6 | -0.7 | -5.98 |

"low 0-250" is the sub and bass bands summed: version 1 measured -1.0 to -1.5, the references -0.4 to -1.2.

What the numbers say, and what they cannot:
- **Clean level:** no sample at full scale in any take, true peak -0.7 to -1.0 dBTP (ACE-Step's -1 dBFS peak normalisation; a-turbo_01 and b-turbo_02 sit 0.2 to 0.3 dB over the -1 dBTP club target by inter-sample peaks), crest 15.1 to 17.2 dB against 12.1 to 13.9 for the version 1 listening files. No loudness push.
- **Kick and bassline:** all four palette B takes sit at -5.0 to -6.1 dB, three of them within 0.1 dB of -6.0, inside or next to the -6 to -7 dB target. All four palette A takes are at -8.8 to -10.6 dB, the bass further over the kick than version 1. Caution: the measure counts every harmonic sound from 30 to 250 Hz as "bass", so palette A's cello adds to it.
- **Bass:** two takes have clearly less low end than version 1 (a-sft_02 -2.8, b-sft_01 -2.7 against -1.0 to -1.5); four are about the same; b-sft_02 and b-turbo_02 have slightly more.
- **Treble:** no change. The high band (above 6 kHz) is -16.1 to -22.9 dB against -15.4 to -22.4 in version 1. The caption words "smooth gentle highs" did not move it measurably. If the user still hears too much treble, the remedy is a gentle shelf in `prep song` after approval, not more caption words.
- **Vocal:** not measured. Clean-vocal checks need the vocal stem, which comes after the user's pick (D11). Whether each take has a clean, simple vocal is the user's listening test.
- By the numbers alone, the closest to the brief are adlove-b-turbo_01 (kick/bass -6.07, high -18.9) and adlove-b-sft_01 (kick/bass -5.96, the least low end, but the brightest top with a-sft_02).
