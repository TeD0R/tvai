# Compression for Arabic deep house with AI stems on the Tonverk

Status: complete, checked against the sources at the end. Start values are by ear unless a source is named. Anything the manual or the sources do not settle is marked UNCONFIRMED.

Manual references are to the Tonverk OS 1.4.0 manual, cited as (p. N). Stem measurements come from the project's 2026-11-01 output, read only.

Terms: THR is threshold, ATK attack, REL release, MUP makeup gain, RAT ratio, SCS sidechain source, SCF sidechain filter, MIX dry/wet. Glue is light compression that makes separate parts sit as one. Ducking is a short dip in one signal each time another one hits.

## 0. What the stems already are

- Each full song is mastered before separation. `prep_song` raises the whole track to -10 LUFS and limits it at -0.8 dBFS, with at most 4 dB of gain added before the limiter (`tvai.py`, `master()`). Every stem comes from that limited mix.
- Measured peaks: vocal stems median -6.1 dBFS (max -1.3), bass -5.3, other -5.2, drums -2.8. Two drum stems reach full scale, with 4 samples at 0 dBFS: `122_Am_ya-leil-v2_01_drums_full.wav` and `122_Am_ya-leil-v2_01_drums_s32_bar173_8b.wav`. `save()` writes 24-bit with no ceiling (`tvai.py`, `save()`), so these are write-time clips. Re-export them before loading.

## 1. Compression by element

Ratios: use the Tonverk's steps only: 1.50, 2.00, 3.00, 4.00, 6.00, 8.00, 16.00, 20.00 (p. 103). The manual gives no dB scale for THR. Read gain reduction (GR) from the bar beside THR and RAT (p. 102). The bar's dB scale is UNCONFIRMED, so judge GR by ear. The compressor has no knee control (p. 103).

**Kick (your own Tonverk kick, T1)**
- Problem: keep the click and body. Often no compression is needed.
- Start: RAT 2.00, GR 2 dB on the loudest hits, ATK slow enough that the click survives, REL by ear, MUP matched (section 3).
- You should hear the same level on every hit with the click intact. No source was read for kick compression.

**Bass and kick/bass ducking**
- Problem: kick and sub share the low end.
- Bass control: RAT 4.00, GR 4 to 6 dB, ATK medium. Attack Magazine suggests "a ratio of 2:1 or 4:1" and "4-6 dB of gain reduction", and warns that very fast attack and release "can lead to audible distortion on low frequency material, which is most noticeable on sub-bass parts" (Attack Magazine). Set REL so the bass recovers between notes.
- Duck on each kick: bus 10 compressor, SCS set to T1, RAT 4.00, GR 4 dB, ATK fast enough that the bass is down before the click, REL so the bass is back before the offbeat hi-hat. At 122 BPM the offbeat is about 246 ms after the kick. REL has no ms scale, so use the hat as the test.
- SCF: start at 0. Negative values key on the bass and give "a characteristic pumping compressor sound". Positive values "react less to bass" and avoid pumping (p. 103).
- You should hear the click arrive over a bass that dips briefly, then rises before the offbeat. iZotope's dead-patch method does this with an aux key (iZotope Bass Compression Part 2). SCS does the same job here.

**Drum bus (glue)**
- Start: RAT 2.00, GR 1 to 2 dB. iZotope gives "a ratio of 2:1" and "around 1 to 2 dB of gain reduction" for glue (iZotope Drum Bus). A slower attack lets more transient through, and a release tied to the tempo lets the drums recover before the next kick (iZotope Mix Bus Compression 101).
- You should hear the drums as one unit with the transients intact.

**Female vocal with long melismatic phrases**
- Problem: held vowels drift in level. Levelling and character are two jobs. The Tonverk has no de-esser.
- Levelling (slot 1, T5): RAT 2.00, GR 2 to 3 dB. Sound On Sound suggests "a moderate ratio of between 2:1 and 4:1" with an attack "in the region of 10ms" and a release of "50-100 ms", and says it works while peaks take about 5 dB or less (Sound On Sound, Vocal Production). The Tonverk gives no ms values, so set ATK so word starts pass and REL so a held vowel does not wobble.
- Character (slot 2, serial): RAT 4.00, GR 2 to 4 dB. Sound On Sound's "Double Up" approach has a first stage "set slower and at a lower ratio (maybe 2:1)" handle long-term level, with a second stage for colour (Sound On Sound, Vocal Production).
- Parallel (send 13, fed by SND1 on T5): RAT 8.00, THR set so the send compressor shows 10 to 20 dB. Sound On Sound cites "gain reduction values in excess of 20dB" (Sound On Sound, Vocal Production). SND1 has no dB scale (p. 59), so set the blend by ear (UNCONFIRMED): raise it until the vocal feels fuller, and stop before it congests.
- De-essing: parallel paths "tend to be very prone to sibilance" (Sound On Sound, Vocal Production). The nearest Tonverk tool is a bus compressor with SCF positive, keyed from BUS IN (p. 103). It turns the whole signal down on sibilance, so it is crude (UNCONFIRMED). De-ess the vocal stem in a DAW first.

**Pads and the other stem**
- Start: RAT 2.00, GR 1 to 2 dB, a slow ATK so swells pass, REL of at least one beat (by ear; no pad source was read).
- You should hear pads swell evenly. Breathing on every kick means REL is too short or GR too large.

**Mix bus glue (Main FX, track 16)**
- Start: SCS MAIN, RAT 2.00, GR 1 to 2 dB, MUP matched. iZotope calls more than 3:1 on a full mix "too much" and warns against "more than 2-3 dB of gain reduction on a regular basis" (iZotope Mix Bus Compression 101).
- You should hear a steady mix, hats no louder, and a bypassed version that sounds looser and smaller.

## 2. Changing compression across the arrangement

Three Tonverk tools do the work. Parameter locks work on all track types: hold [TRIG] and turn a DATA ENTRY knob (p. 44). Patterns chain in song mode, and each row sets its own pattern and length (p. 19, 47 to 49). VOL can be parameter-locked, but LEV cannot (p. 59), so use VOL for fades.

The section moves are derived from the Tonverk features and the release rule above. No source was read for them (UNCONFIRMED).

| Section | Bass duck (bus 10) | Vocal (T5) | Glue | Moves |
| --- | --- | --- | --- | --- |
| Intro | Off: MIX 0, locked at step 1 | Levelling only, SND1 at 0 | 1 dB | VOL fade in on T3 and T4 |
| Build | Off, since there is no kick | Levelling, SND1 raised a little every 8 bars | 1 dB | Pull VOL down on T4 to thin the pads |
| Breakdown | Nothing to key. Keep the kick out of the pattern | Exposed: RAT 3.00, GR 2 to 3 dB, SND1 at 0 | 1 dB or MIX 0 | Lock THR up on the Main FX |
| Chorus or drop | Full: GR 4 to 5 dB, short REL for kick accent | SND1 back up for a fuller vocal | Drum bus to 2 dB | Keep the mix glue under 2 to 3 dB |
| Outro | Off by step | Levelling only, SND1 to 0 before the last phrase | 1 dB | VOL fades on T3, T4 and T5 |

Why: a fast release gives "the accentuation of the kick but with less noticeable effect on the rest of the music", while a longer release makes the rest of the mix pump more (Sound On Sound, Side-chain Compression in Reason). An exposed vocal needs more levelling and less colour because nothing masks it (UNCONFIRMED, reasoning).

## 3. Diagnosing bad compression

Match the loudness first. "Even one decibel is enough to bias the comparison" (Monosounds). On the Tonverk, MIX 0 is the uncompressed path and MIX 127 the compressed one (p. 103). Set MUP until the two agree within a few tenths of a dB, then run a blind test of about 16 trials (Monosounds). Mute the other tracks while you listen (MUTE mode, p. 31).

| What you hear | Usually | Check | Fix |
| --- | --- | --- | --- |
| Flat and tired, bypass sounds bigger but harsher | Over-compression, GR above 3 dB on most bars | Count how often the GR bar hits the top | RAT down one step, THR up |
| Kick loses its click under the bass | Duck ATK too slow | Bypass the duck and compare the click | ATK faster on bus 10 |
| Bass cuts out or clicks at each kick | Duck ATK too fast, or REL too short | Solo bass and kick | ATK slower, REL longer |
| Grit on sub notes only | Distortion from fast ATK or REL on sub-bass, or OVER drive | Set OVER to 0 on the bass track | Slower ATK and REL, less OVER (p. 59) |
| Pads or vocal breathe on every beat | REL too short or duck too deep | Listen to the pad alone across a few kicks | Longer REL, less GR, SCF positive |
| Vocal pumps with the kick | Kick bleed in the vocal stem | Solo the vocal stem, listen for the kick | Fix at separation, or lower the vocal stem |
| Sibilance worse with the parallel path | Heavy parallel compression | Mute the send | SND1 lower, parallel RAT lower |
| A click on each drum hit | Full-scale samples in the drum stem | Check the two named files | Re-export at -1 dBFS |

Compressor artefacts change when you bypass. Separation artefacts stay. Demucs "suffers from some bleeding, especially between the vocals and other source" (Défossez et al.), so kick bleed into the vocal stem is the likely cause of a pumping vocal. Separators also impose "a systematic, model-specific bias on the dynamic profile" (Ding, arXiv 2609.04224). The project cannot listen, so audition each symptom yourself.

## 4. Mapping onto the Tonverk

### 4.1 Verified facts

- The compressor has THR, ATK, REL, MUP (in dB), RAT, SCS, SCF and MIX. There is no knee, and ATK and REL have no ms values (p. 102 to 103). It sits on track inserts, bus inserts, send tracks and the Mix track Main FX (p. 100 to 101).
- SCS exists only on Bus and Mix tracks. Bus sources: MAIN, TRK1 to 8, BUS IN 1 to 4. Mix sources: MAIN, TRK1 to 8, BUS1 to 4, IN A, IN B, IN AB (p. 103). Send tracks cannot pump.
- The machine list has no de-esser or dynamic EQ (p. 100 to 101).
- Tracks 1 to 8 and buses 9 to 12 have two insert slots each (p. 20, 100). A send track has one slot, fed by SND1 to 3 (p. 68).
- ROUT: tracks reach MIX AB, OUT CD, OUT EF or BUS 1 to 4 (p. 59). Buses reach MIX AB, OUT CD or OUT EF (p. 65), and send tracks the same three (p. 68). MIX AB goes through the Mixer and Main FX.
- OVER is on audio tracks only, and sets "the amount of overdrive and clipping distortion of the signal entering the filter" (p. 53, 59). Other distortion stages: Degrader OVER (p. 104), Dirtshaper DRV (p. 105), Filter Folder DIST (p. 106).
- Samples play back at -22 dB "to maintain headroom in the device", and the file is unchanged (p. 19).

### 4.2 Routing for these stems

| Element | Track | ROUT | Insert FX | Notes |
| --- | --- | --- | --- | --- |
| Own kick | T1 | OUT CD | None, or light compressor in slot 1 | Bypasses the Main FX, so a mix-wide duck does not hit it (p. 59) |
| Drums stem | T2 | BUS 9 | Bus 9 slot 1: compressor, SCS MAIN, RAT 2.00 | Bus 9 ROUT MIX AB |
| Bass stem | T3 | BUS 10 | Bus 10 slot 1: compressor, SCS TRK1, RAT 4.00 | Bus 10 ROUT MIX AB. The kick is the key |
| Other stem | T4 | MIX AB | Slot 1: light compressor, no SCS | Pads and percussion |
| Vocal stem | T5 | MIX AB | Slot 1: levelling. Slot 2: character | SND1 to send 13 |
| Parallel vocal | Send 13 | MIX AB | Compressor, RAT 8.00 | Output runs through the Main FX |
| Mix glue | 16 (Main FX) | none | Compressor, SCS MAIN, RAT 2.00 | Level set by MUP |

LEV sets each track's balance and is saved with the pattern (p. 36). The Mix track's TRK1 to 8 sets the same LEV (p. 71). FX 1 IN LEV and FX 2 IN LEV set insert input levels (p. 53 to 54).

Open questions (UNCONFIRMED): whether SCS reads a track before or after its LEV; whether SCS still reads T1 when the kick goes to OUT CD (test by ear: the bus 10 duck should pump on each kick); whether a compressor on a send track shows MIX; and where the mixer clips when several hot tracks sum.

### 4.3 Headroom

- At -22 dB playback (p. 19), a file peaking at -1 dBFS leaves room inside the device. Set balance with LEV and the insert input levels, not by raising the files.
- The manual gives no mixer clip point, so keep margin below 0 dBFS on the mix bus (UNCONFIRMED).
- Keep OVER, Degrader OVER and Dirtshaper DRV at 0 on the stems unless you want grit. A compressor placed before any distortion stage keeps the dynamics cleaner.

## Sources

- Sound On Sound, "Advanced Vocal Compression": https://www.soundonsound.com/techniques/advanced-vocal-compression
- Sound On Sound, "Vocal Production": https://www.soundonsound.com/techniques/vocal-production
- Sound On Sound, "Side-chain Compression in Reason": https://www.soundonsound.com/techniques/side-chain-compression-reason
- iZotope, "Mix Bus Compression 101": https://www.izotope.com/en/learn/mix-bus-compression
- iZotope, "What is a drum bus?": https://www.izotope.com/en/learn/drum-bus
- iZotope, "Essential Bass Compression Guide Part 2": https://www.izotope.com/en/learn/bass-compression-part2.html
- Attack Magazine, "Ten Production Tips For Better Basslines" (page 3): https://www.attackmagazine.com/technique/tutorials/ten-production-tips-for-better-basslines/3/
- Monosounds, "How to Hear Compression": https://monosounds.studio/how-to-hear-compression/
- Défossez et al., "Music Source Separation in the Waveform Domain": https://arxiv.org/abs/1911.13254
- Ding, "Beyond SDR: How Music Source Separation Reshapes Rhythm-Relevant Signal Properties" (abstract only): https://arxiv.org/abs/2609.04224

## Pages and sources still unread

- MusicRadar sidechain articles: the fetched text was truncated, so no automation advice from them is used.
- Sound On Sound "Mix tips for kick and bass" and Rys Up Audio's parallel vocal article: not read in full.
- Manual: p. 45 to 49 (trig conditions and song mode in full), p. 86 to 87 (Single Player).
- Separator documentation for BS-RoFormer and htdemucs_ft: not read. No source on vocal stem artefacts was read in full.
