# Guitar jam: Tonverk beats for two beginners (plan, 2026-12-20)

Status (2026-12-20): option 1 is built and on the card as `124 TECHNO GUITAR`, waiting for the user's LOAD, hand
settings (`docs/guitar-jam-setup.md`) and SAVE. Options 2 and 3 are not built. Page for the day:
`docs/guitar-jam-day.md`. Section 9 corrects sections 1 and 2.

Brief (user, 2026-12-20): a first jam in the week of 2026-12-21. One person plays the
Tonverk, the other an ordinary guitar; neither has played in a group before and both count as beginners (the guitarist
is rusty, beginner to intermediate, with no amp and no pedal). The music must be easy to join, and there must be
options to choose from on the day. Start from AQUATIC SUBSPACE A01, samples and effects as they are, more only if
needed; one pattern per project; no arrangement until the user asks. References: Korn and Limp Bizkit, for the feel
only (no copied riff, melody or lyric). Page numbers: Tonverk OS 1.4.1 manual; "X p." is the Xone:96 user guide
(AP11645_2).

## 1. The source, read from the backup

`backups/card/User-Projects-20261220-1507/AQUATIC SUBSPACE` (byte-checked; OS 1.5.0 layout, `signal_flow_version` 59).
A01 is 130 BPM, 16 steps, swing 60 %. Patterns with trigs: A01, A02, A09, A16, B01, C01. A09 has the same kit as A01
and other trig data, and it was the selected pattern at the last save.

| Track | Machine and sound | Trigs in A01 | Insert FX (FX1, FX2) | ROUT |
|---|---|---|---|---|
| T1 kick | Single, `ATL_Kick_203` | 1 5 9 13 15 16 | Dirtshaper, Compressor | MIX AB |
| T2 rumble | Single, the same kick filtered down | 3 7 11 15 | Dirtshaper, Compressor (MIX 0) | BUS 2 |
| T3 | Subtracks: 1 `ATL_Clap_301`, 2 `ATL_Snare_301`, 3 `RS Rötjut`, 4 `CB Pulse`; 5 to 8 empty | clap and snare on 5 and 13, snare 15, rim and cowbell between | none | MIX AB |
| T4 | Subtracks: 1 `HH Hybrid Brit closed`, 2 `HH Hybrid Brit open` (choke A), 3 `ATL_Hat_215`; 4 to 8 empty | closed 8ths, open 3 7 11 15 16 | none | MIX AB |
| T5 | Grainer (probably `Artemisia C-ish`) | one note, A (33), on 1 | id 19 (not in our table), Infinite Flanger | BUS 4 |
| T6 bass | Wavefinder | 11 notes: A 33 and 45, G 31, C 36, D 26 | FX2 id 0 | BUS 2 |
| T7 | Grainer | none: free | Phase 98, Saturator Delay (MIX 0) | MIX AB |
| T8 | Multi Player, 32 steps (its link reads as T4's hat set: check on the device) | Bb (58) seven times, C (60) at step 33, past the end | Infinite Flanger, Daisy Delay | BUS 3 |

- BUS 2 has a compressor in FX2 keyed by TRK1 with MIX at full: rumble and bass already duck under the kick.
- No track uses BUS 1 in A01, and it holds no insert FX: free for the guitar.
- GLOBAL mutes in the save: T5, T6, T7, T8 and Send 2; T3 cowbell; T4 `ATL_Hat_215`. The user was hearing drums and
  rumble only.
- LEV, ROUT, send and FX positions are read with the OS 1.4.x table; confirm on the device before relying on one.

## 2. The options for the day

Three small projects, one pattern each (64 steps, 4 bars). All share the track layout, the root A and the same chord
shapes, so the guitarist learns one thing and it fits all three.

| | 1. Techno (build first) | 2. Nu-metal | 3. Bounce (spare) |
|---|---|---|---|
| Project | `124 TECHNO GUITAR` | `103 NU METAL GUITAR` | `97 BOUNCE GUITAR` |
| Feel | Minimal, kick on every beat | Heavy and syncopated | Hip-hop rock, half-empty |
| Reference | Korn "Got the Life": 123 to 124 BPM with a disco beat | Korn "Freak on a Leash", 103 BPM; Limp Bizkit "Break Stuff", 108 to 110 | Limp Bizkit "Nookie", 97 to 98; "Rollin'", about 96 |
| Swing | 60 %, as in A01 (it moves the 16ths, not the beats) | 50 % | chosen when built |
| Guitar sound | Clean and dark, ducked by the kick, with delay | Distorted, short | Light distortion, muted strings |
| How hard | Easiest | Medium | Medium |

Recommendation: start the day with option 1. The kick gives both players every beat, it stays closest to A01, and a
guitar without an amp suits dark techno chords better than heavy riffs. "Got the Life" shows that Korn works there.

Tempos come from public databases; that "Got the Life" has a disco beat comes from secondary sources. None of the
songs is in the music library; with audio files from the user, measure them.

Working decisions (2026-12-20; the user can reverse each):
- Separate projects, because the brief says one pattern. Reverse: one project with A01 to A03, quicker to switch live.
- Option 1 is A01 thinned out: kick on 1 5 9 13 in every bar (A01's extra 15 and 16 only in bar 4), rumble kept, clap
  on 5 and 13, fewer rims, bass cut to a few notes on A, T5 as a quiet drone. Options 2 and 3 reuse the same sounds
  with new trigs; bass and kick play together.
- Unmute T6 (bass) in all three. Other saved mutes stay. T8 plays Bb, a half step above the root: keep it muted.
- 200 Hz to 4 kHz stays open for the guitar.
- T7 (no trigs in A01) becomes Single Player for the recorded guitar (section 4, way C).
- The notes A C D E G come from the user's own A01; tense, not mournful (memory `no-sad-music`). No vocals.

## 3. What the guitarist plays

The same four bars in every option. Start on A5 alone; add the change when it feels safe: A5, A5, C5, G5.

| Level | What to play |
|---|---|
| 1 | One chord a bar, let it ring |
| 2 | Muted 8ths on the open A string, the chord on beat 1 |
| 3 | Short chords between the beats (techno) or with the kick (nu-metal) |

Standard tuning, strings low to high. One shape, moved along the neck: G5 `355xxx`, A5 `577xxx`, C5 `8-10-10-xxx`.
Easier A5: open A string and one finger across fret 2, `x022xx`. Lost? Play A5 on beat 1.

## 4. Getting the guitar in without an amp or pedal

Facts the three ways rest on:
- The Tonverk inputs are 28 kOhm (p. 84); a passive pickup wants about 1 MOhm. Estimate with typical pickup values
  (6 to 8 kOhm, 2.5 to 4.5 H): about 2 dB quieter, and dull above roughly 1.3 to 2.2 kHz. Usable, not bright.
- Sent to a track, the live input reaches only that track's insert effects, not its overdrive, filters or amp (p. 18).
  So the track's OVER does nothing to a live guitar. Dirtshaper does that job as an insert. A bus also has two
  inserts, plus three sends (p. 65) and a compressor that can follow the kick (p. 103): use BUS 1, free in A01.
- The manual gives no figure for the delay through the box. Forum users report 18 to 20 ms (October 2025) and about
  11 ms (2026, seen only in search results).

**Way A: with the Xone:96, which works as the amp**
1. Guitar into RTN A, socket L/M, and the LN/Hi-Z switch on Hi-Z (X p. 22). The block diagram shows +20 dB there
   (X p. 34). Never the MIC sockets: the guide forbids high-impedance sources.
2. CH A: source RTN, GAIN until the meter sits around 0 with peaks at +6 (X p. 8, 9).
3. CH A filter switch to FILTER 1, FILTER 1 ON, LPF at about 5 kHz as a rough speaker cabinet. CRUNCH is the
   distortion: 0 for techno, up for nu-metal (X p. 13).
4. MST 2 left, one jack cable, to Tonverk IN A. Not the SEND outputs: they leave before the filter, so without CRUNCH
   (X p. 34).
5. Speakers on the Tonverk's OUT A/B. Do not plug the Tonverk back into the Xone here: that makes a feedback loop.
- If the delay disturbs: speakers on the Xone, Tonverk OUT into CH 1 LINE, SND 2 left to IN A, SEND 2 up on CH A only
  and fully down on CH 1. The dry guitar then has no delay, and the Tonverk returns only its effects.
- Not confirmed: nobody was found who plugged a bare guitar into RTN A. The guide means the switch for pedals.

**Way B: straight into the Tonverk**
1. Speakers down, guitar into IN A with an ordinary guitar cable. Guitar volume and tone on 10, bridge pickup.
2. SETTINGS > AUDIO ROUTING: EXT AUDIO IN = PATTERN, then EXT INPUT GAIN up until the hardest strum just stays clean
   (p. 77).
3. Mix track T16, SRC page: IN A up, IN B 0, APAN 0, ROUT = BUS 1 (p. 70; saved per pattern).
4. BUS 1 (T9), Shape FLTR page: lows down, highs up to win back treble (p. 96; up to +12 dB).

BUS 1 effects, for A and B:

| | FX1 | FX2 | Send |
|---|---|---|---|
| Techno | Compressor, SCS = TRK1, MIX up: a held chord pumps with the kick | Saturator Delay | a little reverb |
| Nu-metal, way B | Compressor, MUP up: raises and evens a weak signal | Dirtshaper: DRV up, HPF left to clean the lows, LPF down to tame the fizz | none or little |
| Nu-metal, way A | Compressor | Bypass (CRUNCH did it) | none or little |

**Way C: record one good chord and let the Tonverk play it.** Best for beginners, and the one way to get the track's
own gain and overdrive on a guitar:
1. T7 is a Single Player track (only those accept a recording, p. 73).
2. SAMPLING > RECORDER: SRC = BUS 1 (with effects) or EXT IN A (dry), THRES just above the noise, ARM, play one chord
   (p. 72, 73). Trim, [UP] to normalise, name it, press [TRACK 7].
3. Place trigs on T7: the chord is now always in time, with OVER, filters, envelope and effects.
4. For a loop: R.LEN 4/1 and R.STRT on PLAY records four bars from the start (the 4/1 name is inferred from p. 72).

Turn IN A down between takes: there is no noise gate in the FX list (p. 100).

## 5. The day (one page for both)

1. Set up: tune with a phone app, speakers down while plugging, then levels.
2. Option 1, kick alone. Guitar plays A5 once a bar. Stay there for a few minutes.
3. Tonverk player adds one track every 8 bars with [MUTE] + [TRIG] (p. 32): hats, clap, bass.
4. Guitar moves up one level, or adds the C5 and G5 change. One person changes something at a time.
5. Break: mute the kick for 4 bars, the guitar lets a chord ring, kick back in together.
6. Record the best four bars to T7 (way C). Now the loop holds the song and both can play over it.
7. Then try option 2 or 3, or stay. Record a take with the Recorder, SRC = MAIN, up to 6:06 (p. 72).

Bring: electric guitar, guitar cable (6.3 mm), picks, fresh strings, tuner app; for way A also one jack cable (MST 2
to IN A). A borrowed pedal or DI box would help way B, but nothing depends on it.

## 6. Build order

1. `unpack_mapping` refuses this project (findings, 2026-12-20), so `tvai review`, `tvai pattern` and the inventory
   stop. Fix with a test first; `repack_mapping_samples` must return the Limbo mapping byte for byte.
2. Copy the newest backup to `out-projects/124 TECHNO GUITAR`. Remove `patterns/` and `sequences/` of every pattern
   but A01 and give their kits the unused-kit form (a device save with one pattern still holds 128 kits: HEATED
   WIGGLE BEAT, backup 20261215-1533). Set `master_track/data/pattern_id` to 0; it is 8 (A09) now. Leave unused
   samples in the pool.
3. Tempo, length, mutes and trigs of option 1. A01's kit stays byte-identical except for what is added on purpose;
   list every addition. `tools/tvproj_check.py` PASS against OS 1.5.0 saves, plus a readback of trigs and kit (the
   offline renderer does not read OS 1.5.0).
4. Copy to the card as a NEW folder (dry run, then sha256). AQUATIC SUBSPACE on the card stays untouched.
5. User on the device: LOAD, set the guitar input, BUS 1 and T7 by hand (sections 2 and 4), SAVE. Our writers do not
   write these on OS 1.5.0.
6. Back up, then build options 2 and 3 from that save, so the hand settings carry over and only BUS 1 differs. Option
   3 only when 1 and 2 are approved.
7. Write the sheet for the day from sections 3 and 5, with the user's hand settings. Rehearse ways B and C before the
   day with any sound source in IN A, for example a phone.
8. Practice recording for the guitarist: option 1 at 124 BPM and slower at 100, Recorder SRC = MAIN.

## 7. Candidates if something is missing

Factory first: cymbals `CY Crashiest`, `CY Punchline Crash`, `CY Ride Room`; snares `SD Tajt`, `SD Slap It`; drum set
`Acoustic`; basses `Rubber Bass`, `Nice Bass`, `Foul Slap`. Names only, not measured or heard.

## 8. Open questions (the defaults above hold until answered)

1. Is the guitar electric? An acoustic without a pickup cannot be plugged in at all: it needs a microphone, and the
   Xone's MIC input or another preamp.
2. Which day, and will the Xone:96 have arrived? Way B must work without it.
3. Tonverk OS 1.5.0 or 1.5.1? The card holds the 1.5.1 update; our writers were only tested on 1.5.0.
4. Audio files of the reference songs, to measure them?

User's answers (2026-12-20): the guitar is electric; the day and the Xone:96 are not known ("we proceed as is"), so
both ways stay open; no local reference songs, so tempos stay from databases. The OS version was left blank: default,
built in the 1.5.0 layout like every build that has loaded so far.

## 9. Corrections and working decisions from the build (2026-12-20)

Read once the per-step settings were decoded (`docs/tonverk-project-format.md`, "Packed trig modifiers"):
- A01's kicks on 15 and 16 and the snare on 15 carry a FILL condition: they play only while [FILL] is held. Section 1
  listed them as plain trigs. The open hat on 16 has PROB 49.
- T8 plays the hat set of T4 on Multi Player through flanger and delay, so its Bb is a pitched hat, not a tonal part.
  It stays muted.
- T9 (BUS 1) seems to be on the MIDI machine (node 910 index 0 = 1, only seen together with MIDI settings), so its
  Shape EQ needs [FUNC] + [SRC], SHAPE first. Not checked on the screen.
- The external inputs on T16 are nodes 1613 and 1614 (level, ROUT, pan). ROUT is 0 in A01 and A09 (MIX AB, the default)
  and 3 in A02, A16, B01 and C01. 3 is BUS 1 in the order the tracks use, but OUT EF in the order the manual lists for
  the inputs (p. 70). Not written by us; the user's next save decides it.
- T7 still held its Grainer settings (tune -6, amp attack 70, default note 53), which would play a recorded chord far
  too low and fade it in.

Working decisions, option 1 (each can be reversed by editing `OPTIONS` in `tools/build_guitar_jam.py`):
- The FILL trigs stay on [FILL] in bars 1 to 3; in bar 4 the two kicks always play, which marks the end of the loop for
  both players. Reverse: remove "always".
- Rims on 4 and 11, A01's five in bar 4. Bass on 4, 7, 11 and 12 (plus 16 in bar 4), only A (33 and 45), never on a
  beat: any of the three chords fits over it.
- T2, T4 and T5 keep 16 steps, so an edit there is heard in every bar. T1, T3 and T6 have 64.
- T6 and T7 are off the GLOBAL mute; T7 was not in the plan, but a mute would silence the recorded chord. T7's default
  note is 60. Cowbell, `ATL_Hat_215`, T5, T8 and Send 2 stay muted.
