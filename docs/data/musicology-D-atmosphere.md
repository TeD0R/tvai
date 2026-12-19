# Musicology D: Atmosphere (reverb, delay, space)

Status: draft, written by agent musicology-D on 2026-11-02. Sections (a), (b), (c) and the measurement were written after reading the cited sources or measuring; see "Still unread" for what was not read. Nothing on the device was checked.

## (a) What the literature says

Verified by fetching each page (2026-11-02). Sources are numbered; numbers are reused in (b) and (c).

1. Veal, M. E. *Dub: Soundscapes and Shattered Songs in Jamaican Reggae* (Wesleyan UP, 2007). Read through the Afropop interview, not the book itself. Interview: <https://afropop.org/articles/interview-michael-veal>. Veal calls reverb "one of the core elements of dub music", "like the glue on the mix", a way "to create or to simulate a sound space". On echo: "created through delay units, analog delay units or digital delay units", and "fundamentally a rhythmic device". King Tubby "built into that amplifier a kind of tape delay unit". No numbers in the interview.
2. Sound on Sound, "Dub Mixing": <https://www.soundonsound.com/techniques/dub-mixing>. Aux send to a delay with time "about 0.7 seconds" (about 86 BPM as a quarter note; the article says the repeats should "develop in triplets"). Feedback "until each repeat is heard four or five times" (no percentage). Filter the return: "up an EQ or filter on the effect return channel", so that the phasing frequencies do not "enter the feedback loop". Send raised "gradually". A noise gate on the return is set "by ear". No pre-delay, decay, high-cut or low-cut numbers.
3. Sound on Sound, "Using Reverb & Delay": <https://www.soundonsound.com/techniques/using-reverb-delay>. "send effects should be set to 100 percent wet"; delays "sync'ed to Project tempo"; "a touch of feedback"; "Increasing the PreDelay value makes the space feel larger" (no figure); reverb tail on drums tuned to die "just before the next snare-hit"; stereo width from "zero percent (mono) and 100 percent (full stereo)". No numbers for decay, pre-delay, cuts or feedback.
4. Attack Magazine, "Basic Channel-Style Dub Techno": <https://www.attackmagazine.com/technique/beat-dissected/basic-channel-style-dub-techno/>. Chord layer: echo "1/8 dotted delay"; a second chord layer: "5/16 echoes"; "Filter Delay" with three delay channels each filtered, described as "the ultimate dub techno delay", followed by a reverb with "Low decay time" (no value). Percussion loop: "1/8 dotted delay" on offbeat 16ths. Chord compressor sidechained to the kick. Sub bass: EQ cuts content below about 37 Hz. No feedback, send, pre-delay or decay values.
5. Studio Brootle, "Dub Techno Effects Chains": fetched but the page returned only a verification message. NOT READ. Only the search snippet was seen (an "11%" modulation depth on a delay). Treat as unverified.
6. Roland RE-201 Space Echo, via search snippets from Universal Audio help, Guitar World and Roland Articles (not fetched; NOT VERIFIED beyond snippets): three-head tape echo with spring reverb; Repeat Rate changes tape speed; Intensity is the feedback control; a 12-position mode knob (modes 1 to 3 single heads, 5 to 11 echo with reverb, 12 reverb only, per Guitar World). Snippets disagree on the mode count. Source for the description: <https://www.guitarworld.com/features/roland-space-echo>. Wikipedia: tape "creating the impression that the echoes are receding rather than just getting quieter" (<https://en.wikipedia.org/wiki/Roland_Space_Echo>, snippet only).
7. Stephen Hitchell (Echospace), Gridface interview: <https://www.gridface.com/stephen-hitchell-interview/>. Built his own reverb "which only cost me about $20 to make"; "a wide range of analog-based effects" on Echospace. No numbers.
8. Gearspace forum, "Dub techno reverb tips and tricks?": <https://gearspace.com/board/electronic-music-instruments-and-electronic-music-production/620973-dub-techno-reverb-tips-tricks.html>. Community opinion, old. Reverb in or after the feedback path disputed. Snippets only.
9. Studio Brootle, "Dub Techno Tutorial: 4 Ingredients" and "Dub Techno Tips": not fetched (snippets only). NOT VERIFIED.
10. Wikipedia, "Dub techno": <https://en.wikipedia.org/wiki/Dub_techno>. Snippet only: Basic Channel as the duo merging dub echo with techno's minimal structures. Not fetched.

Searches that found no usable interview content: Mark Ernestus and Basic Channel (no echo or reverb settings found; the Wire 2003 and 2010 interviews and RA.1000 were not read); Monolake and Echologist (not searched in depth).

Two of the wanted names have no evidence yet: Maurizio and Rhythm and Sound interviews are not read. Gap recorded under "Still unread".

### Inference (not sourced)

- A dotted eighth at 120 to 130 BPM is 0.346 to 0.375 s, a 1/8 dotted at 120 BPM equals 0.375 s. Arithmetic, not a source claim.
- The "0.7 s" in source 2 is about 1.4 beats at 120 BPM and 1.5 beats at 130 BPM (beat = 0.5 s and 0.46 s). It is one example, not a rule.

## (b) Measurable production targets

Each target is tagged: [S n] = source n in (a); [M] = manual, with page; [I] = inference (arithmetic or my own judgement, not sourced); [H] = handbook claim, not independently verified.

### Delay times at 120 and 130 BPM (arithmetic [I], note values from [4] and [2])

| Note value | Beats | 120 BPM | 130 BPM | Saturator Delay TIME [M p. 111-112] |
|---|---|---|---|---|
| 1/16 | 0.25 | 125.0 ms | 115.4 ms | 8 |
| 1/16 dotted | 0.375 | 187.5 ms | 173.1 ms | 12 |
| 1/8 triplet | 0.333 | 166.7 ms | 153.8 ms | 10.67 |
| 1/8 | 0.5 | 250.0 ms | 230.8 ms | 16 |
| 1/8 dotted | 0.75 | 375.0 ms | 346.2 ms | 24 |
| 1/4 triplet | 0.667 | 333.3 ms | 307.7 ms | 21.33 |
| 1/4 | 1.0 | 500.0 ms | 461.5 ms | 32 |
| 1/4 dotted | 1.5 | 750.0 ms | 692.3 ms | 48 |
| 1/2 | 2.0 | 1000.0 ms | 923.1 ms | 64 |
| 5/16 (used by [4] on the chord) | 1.25 | 625.0 ms | 576.9 ms | not in the table |

- Target: the echo is the dotted eighth (375 ms at 120, 346 ms at 130) [S4]; the triplet eighth is the second choice [S2, "develop in triplets"]. Use 1/8 dotted on the chord and 1/16 or 1/8T on the stabs for a second pulse [I].
- The manual Saturator table is in 128ths of a note: 1 beat = 32 units (inference from its table, consistent with every row).
- The Daisy Delay TIME scale is NOT given in the manual [M p. 104]: it says only "Delay Time Division controls the base repeat time". Use the Saturator table as the guess and confirm on the device.

### Feedback (% and repeats)

- Sources give repeats, not percentages. [S2] "until each repeat is heard four or five times".
- Conversion [I, threshold chosen by me]: the number of repeats above -20 dB at feedback g is n = ln(0.1) / ln(g). g = 0.50 gives 3.3 repeats, 0.55 gives 3.9, 0.60 gives 4.5, 0.65 gives 5.2. So 4 to 5 audible repeats is feedback about 55 to 63 %.
- Snippet only (not read, not verified) [H/S8]: "40-65%, by ear" in a guide. Consistent with the conversion above.
- Target: 55 to 63 % feedback on the chord echo; 40 to 50 % on a stab that should die quickly [I]. Do not go above about 70 % (g above 0.7 gives more than 6 repeats) without a filter in the loop [I, and [S2] warns of digital phasing].
- Manual [M p. 111]: "high feedback can lead to a very loud signal". Tonverk FDBK has no % scale in the manual, so set by ear with the repeat count as the check.

### Send level (wet amount)

- [S3] "send effects should be set to 100 percent wet": a send track's output is all wet. The manual confirms this: MIX is "not available if the effect is used on a Send FX track" [M p. 111, 112, Daisy p. 104]. So the send level, not a mix knob, sets the wet amount.
- Target [I]: chord send 40 to 60 % of the range before the echo is heard; a single throw on one step at 50 % (handbook [H] uses the same value for a dotted eighth on one note).

### Reverb decay, pre-delay, cuts (numbers are [I] except where marked)

- Decay: the sources give no seconds. [S4] "Low decay time". [S3] tail on drums ends "just before the next snare-hit" (a snare on beats 2 and 4 at 120 BPM is 1 s apart, so a tail of about 0.8 to 1 s) [I].
- Target: chord or pad reverb RT60 1.2 to 2.5 s; drum room below 1 s [I]. Measure by rendering or by recording the device output; the manual gives no seconds [M p. 110, 113 'decay phase' with no unit].
- Pre-delay: [S3] "Increasing the PreDelay value makes the space feel larger" (no figure). Target: 20 to 40 ms on chords so the attack stays clear, and up to 1/16 (115 to 125 ms) for a larger space [I].
- High cut in the return or loop: [S2] "filter out some high frequencies" (no figure). [S4] filter each repeat so each is "darker/duller" (snippet). Target: loop low-pass 5 to 8 kHz so repeats darken [I]. Handbook supervoid example LPF 70 and HPF 35 on the rumble [H, units unknown].
- Low cut (high-pass) on the reverb input: target 200 to 300 Hz so the reverb carries no bass [I]. Reason: low-frequency tails sum to mud and break the mono check [project: docs/club-mono-mix.md].

### Stereo width and mono below a frequency

- [S3] width "anywhere between zero percent (mono) and 100 percent (full stereo)" for the reverb output.
- Mono below a frequency: the sources give 120 Hz as a common club convention [search snippets, weaponsounds and mixinggpt; not fetched, S9 unverified]. The project's own test used 200 Hz [docs/club-mono-mix.md]. Target: mono below 120 Hz on bass, kick and sub [S9 snippet, I]. The project's own test (`docs/club-mono-mix.md` lines 107 to 116) cut mono at 200 Hz on the two stems with low-end width: the "other" stem went from 0.6 to 0.4 LU mono loss (song 1) and 1.2 to 1.1 LU (song 2), and its low-mid correlation rose from 0.43 to 0.63 and 0.42 to 0.57 [project measurement, not mine].
- Target width: echoes at 60 to 100 % width, ping-pong for the chord throw, mono kick and bass, reverb above 200 Hz only [I].

### Wet/dry per element (targets [I], with handbook examples [H])

| Element | Reverb wet | Echo send | Notes |
|---|---|---|---|
| Kick | 0 | 0 | Keep dry and mono: the room smears the attack [I]. Handbook rumble uses a reverb on a separate low copy [H]. |
| Bass (sub) | 0 | 0 | Mono below 120 Hz [I]. |
| Closed hat | 0 to 5 % | 0 | Handbook: reverb on 16ths "turns into a hiss" [H]. |
| Open hat | about 25 % on the downbeat steps | 0 | [H] "a little room". |
| Clap or snare | 20 to 30 % | 0 to 10 % | [H] SND1 30 on the clap. |
| Chords or stabs | 30 to 60 % | 40 to 60 % on a single step | [S4] dotted echo; [S3] send to echo. |
| Pad or drone | 60 to 80 % | 0 | It is the room [I]. |
| Vocal (when used) | 25 to 40 % | 20 to 40 % on a phrase end | [S1] "the glue"; no source number [I]. |

### Dub sound-system references (context, not targets)

- [S1] Veal: echo is "fundamentally a rhythmic device", and the mix is a set of sounds "spiralling out" then "flying in and out of the mix". Target intent: throws land on the offbeat and fade out [I, reading of S1].
- [S1] King Tubby "built into that amplifier a kind of tape delay unit". Target: the echo unit is part of the mix, not a separate effect [S1, reading].


## (c) Mapping to the Elektron Tonverk

### What the device has (manual, not handbook)

**Correction (main session, 2026-11-02):** the first draft of this section read the send list as four entries. That was wrong. In the manual text the SEND EFFECTS list (p. 100) runs across the page break: p. 101 continues it with Panoramic Chorus, Rumsklang Reverb, Saturator Delay, Steel Box Reverb and Supervoid Reverb, and only then does the heading "MIX EFFECTS (One FX slot. Track 16)" start (`references/manual/tonverk-manual-os1.4.1.txt`, A.3 FX MACHINES). The list is alphabetical across the break, and Steel Box's own note ("MIX is not available if the effect is used on a Send FX track", p. 112) agrees. So each send track takes ONE of: Bypass, Compressor, Daisy Delay, Filter Folder, Panoramic Chorus, Rumsklang Reverb, Saturator Delay, Steel Box Reverb, Supervoid Reverb. Rumsklang is a send-only reverb.

| Effect | Insert T1-8 | Bus T9-12 | Send T13-15 | Source |
|---|---|---|---|---|
| Daisy Delay | yes | yes | yes | [M p. 100, 104] |
| Saturator Delay | yes | yes | yes | [M p. 100-101, 111] |
| Steel Box Reverb | no | yes | yes | [M p. 100-101, 112] |
| Supervoid Reverb | no | yes | yes | [M p. 100-101, 113] |
| Rumsklang Reverb | no | no | yes (send only) | [M p. 101, 110] |
| Compressor | yes | yes | yes | [M p. 100] |
| Filter Folder | yes | yes | yes | [M p. 100] |

The Mix track (T16) list was not re-read here; see the manual, A.3 "MIX EFFECTS".

The project note that Send 2 is Saturator Delay agrees with the manual. The handbook's atmosphere plan (Steel Box on Send 1, Saturator or Daisy on Send 2, Supervoid or Rumsklang on Send 3) is possible as written.

### Parameter ranges and roles (manual)

- Daisy Delay [M p. 104]: DRV (input saturation), TIME (division; scale not given), FDBK (feedback into the input), WIDH (pan width of input and feedback), MOD (delay time modulation), SKEW (relative delay times L/R), FILT (tilt filter: left low-pass, right high-pass on the delayed signal), MIX (not on a send). FILT and FDBK together: the manual does not say whether FILT sits inside the loop. Test on the device: set FDBK 60 %, sweep FILT, and listen to whether the later repeats change.
- Saturator Delay [M p. 111-112]: TIME (128ths, table above), X ping pong (OFF/ON), WID (width, bipolar), FDBK, HPF, LPF, MIX (not on a send). The manual does not say whether HPF and LPF sit in the loop [M says only "feed back into the input"]. Test on the device as above.
- Steel Box Reverb [M p. 112]: SIZE, FDBK (decay with brightness and low cut), BRIT (damping AND filtering in the feedback path, stated), PRE (pre-delay), WDTH (stereo width of the tapped output), DIFF (diffusion before the tank), LOWC (low cut inside the feedback path, stated), MIX (not on a send).
- Supervoid Reverb [M p. 113]: PRE, DEC (decay, no unit), FREQ and GAIN (feedback shelf: damping above FREQ, stated to be in the reverberated signal), HPF and LPF (on the input to the reverb, stated), MIX (bus and mix only, stated).
- Rumsklang Reverb [M p. 110]: PRE, EARLY, DAMP, SIZE, LOWC, HPF. Note the manual says "LOWC sets the cutoff of the reverb's low-pass filter", which reads backwards for a low cut. Treat its filter roles as unclear.
- Compressor on a bus or send: the bus compressor MIX default is 0 [project docs]; SCS exists only on Bus and Mix tracks [M, SCS entry, manual line 5666, p. 103-ish SCS entry; agent-E line 43]. So a send compressor cannot duck. A bus is needed for the duck.
- Mono below a frequency: no such control on the device. The Base-width filter is a series high-pass and low-pass [M p. 57 and FLTR page 2] for a band, not a mono crossover. Do mono in the sample (the tool writes mono when L = R) or keep bass, kick and sub on a centred mono track [I].

### Recommended settings per send or effect (for the AI_TECHNO_DEMO / next project)

| Slot | Effect (manual) | Settings | Notes |
|---|---|---|---|
| Send 1 (T13) | Daisy Delay, or Steel Box / Rumsklang reverb (corrected: reverbs are allowed on sends) | TIME 1/8 dotted (24 units on the Saturator scale, check on device), FDBK 55 to 60 % (ear), WIDH wide, SKEW 0, FILT slight low-pass tilt, MOD off or slow | The echo for chords and stabs. Lock SND1 on one or two steps [I]. |
| Send 2 (T14) | Saturator Delay (project default, allowed on a send) | TIME 1/8 dotted, FDBK 40 to 60 %, HPF 200 to 300 Hz, LPF 5 to 8 kHz | The dub echo. |
| Send 3 (T15) | Supervoid or Rumsklang Reverb (corrected) | DEC 1.2 to 2.5 s by ear, HPF 200 to 300 Hz | The shared room; the user's AI TECHNO 01 A06 sends BUS 4 into Send 3 (machine id 11, not yet mapped). |
| Bus 4 (T12) | Supervoid Reverb on FX1, Compressor on FX2 with SCS TRK1 | DEC: 1.2 to 2.5 s by ear (the manual gives no seconds), FREQ 3 to 5 kHz (ear), GAIN 40 to 60 %, HPF 200 to 300 Hz, LPF 6 to 8 kHz, MIX 100 % on the bus (chords get wet level from the track send level) | The room that pads, chords and hats share. Bus feeds sends via SND1 to 3 [M p. 65]. |
| Bus 3 (T11) | Daisy or Saturator on FX1 | As Send 1, with MIX 30 to 50 % (the bus gives per-element wet/dry) | Chord bus with its own echo. |
| Mix (T16) main FX | Steel Box Reverb | SIZE and DIFF by ear, BRIT and LOWC for the tail, PRE 20 to 40 ms, WDTH 100 %, MIX 15 to 25 % | A master room, not a dub echo. Keep it low so the drums stay dry [I]. |

Per-track wet/dry: use track SND1 to SND3 (per track per pattern) for wet amount, and bus routing to choose the reverb. The bus is the per-element control: kick and bass on Bus 1 or straight to MIX AB with no reverb; chords on Bus 3 with the room.

### What `docs/project-spec.md` can set, and what must be set on the device

Settable in the spec [`docs/project-spec.md` lines 62 to 65]:
- Send levels snd1, snd2, snd3 per AUDIO track (1 to 8) per pattern, 0 to 127, in the pattern's kit. Bus sends (T9 to T12) are not in the spec: `docs/project-spec.md` line 34 lists only `compressor` and `scs` for buses, and `[patterns.tracks.N]` is 1 to 8 only.
- Track level lev, rout (MIX AB, OUT CD, OUT EF, BUS 1 to 4).
- Compressors on buses and the mix (scf, thr, rat, atk, rel, mup, mix).

Not in the spec, so set on the device (or add to the builder):
- Which machine sits on each send (T13 to T15) and its parameters (the format notes say send machine ids are not decoded: `docs/tonverk-project-format.md` line 111).
- Any insert or bus FX machine other than the compressor (Supervoid, Steel Box, Daisy Delay as insert or bus effect).
- Bus SND1 to SND3 levels (format notes say bus node X06 holds them: line 109, not exposed in the spec).
- The Mix track's main FX machine and its parameters.
- Send-track FX parameters (FDBK, TIME, etc.) and any parameter lock on sends.
- Trig-level sends (p-locks): the spec has no lock on SND.

Build order [I]: set the send machines and reverbs on one template on the device (the user's SAVE is then a template copy), then let the builder write per-pattern snd1 to snd3.

### Device checks before the next project

1. Confirm Send 2's machine (Conflict 1) and Steel Box on a send (Conflict 3). Method: FUNC + FX on T13 to T15.
2. Read Daisy Delay TIME against the Saturator table: set TIME to 1/8, read the repeat spacing on a click. (The table in [M p. 111] is for Saturator; Daisy may differ.)
3. Decide whether FILT (Daisy) and HPF or LPF (Saturator) sit in the loop: sweep while the repeats play.
4. Measure the reverb tail: render or record one 16th-note click into Supervoid DEC 50, 75 and 100; the manual has no seconds.


## Optional measurement: side/mid and echo spacing on a dub reference

Reference: `/mnt/Storage/Music/Music/Techno/Dax J - Celestial Dub.flac` (read only; 326.9 s, 44.1 kHz stereo). Decoded to float32 in `/tmp/claude-1000/musicology-D/celestial.f32` (temp). Scripts: `/tmp/claude-1000/musicology-D/measure_d.py` and `/tmp/claude-1000/musicology-D/echo_d.py`. Nothing else was written. The file is not tagged, moved or copied to the repo. Method: 2048-point Hann FFT every 4096 samples; side/mid energy per band (energy ratio, not loudness-weighted).

Side/mid and correlation (whole file):

| Band (Hz) | Side/mid (energy dB) | Side/mid (amplitude) | L/R correlation |
|---|---|---|---|
| 20 to 120 | -30.4 | 0.030 | 0.999 |
| 120 to 500 | -18.0 | 0.126 | 0.969 |
| 500 to 2000 | -5.8 | 0.511 | 0.589 |
| 2000 to 8000 | -9.4 | 0.340 | 0.793 |
| 8000 to 16000 | -11.5 | 0.267 | 0.867 |

Overall RMS: L -8.4 dBFS, R -8.6 dBFS, M -8.6 dBFS, S -23.8 dBFS.

Reading (my measurement; [M] = measured):
- Below 120 Hz the file is effectively mono (side -30 dB, correlation 0.999). This supports the mono-below-120 Hz target [M].
- The width sits in 500 Hz to 2 kHz, where correlation drops to 0.59 and side/mid is -5.8 dB: this is the echo and reverb band [M, inference that the width comes from reverb or echo].
- Echo spacing: the autocorrelation of the high-passed (above 500 Hz) onset envelope has a regular grid at 0.42 s (strongest peaks at 0.42, 0.84, 1.26, 1.68, 2.10 s; heights 0.69 to 0.77), which is a 1/8 at 71.4 BPM or a 1/4 at 142.9 BPM. Peak heights do NOT decay across the lags (0.769, 0.751, 0.718, 0.754, 0.686), so this is the rhythm grid, not a repeat tail. Echo spacing could not be separated from the rhythm with this method. Not resolved.
- Tempo from this file (not resolved): either about 71 BPM with the echo on the eighths or 143 BPM with the echo on the quarters. The file's BPM was not in the tags and was not read.

Limits: the envelope method cannot separate an echo tail from a rhythm that repeats at the same spacing. The next check would be a decay fit on isolated onsets (a clap or stab after silence), not run.


## Still unread

- Sources not read (search snippets only, or not searched): Studio Brootle effects-chain and tips pages (fetch returned a verification page; the 4 Ingredients page not read); Gearspace thread (snippets); the Wire 2003 and 2010 interviews with Ernestus and von Oswald (Basic Channel, Rhythm and Sound); RA.1000 Ernestus; Maurizio and Rhythm and Sound interviews; Monolake (Robert Henke) and Echologist; Veal's book itself (only the Afropop interview read); Riemann Kollektion analog chains article; houseofloop chord article; Echospace interviews on Dubstepforum and Igloo.
- Weaponsounds mono-sub article: rate limited (429). The 120 Hz figure rests on snippets.
- Roland RE-201: the manual PDFs of Universal Audio and Roland were not read; the Guitar World page was not fetched.
- Manual: Daisy Delay TIME scale (not in the manual); whether Daisy FILT, Saturator HPF/LPF and Steel Box filters sit inside the loop (not stated); Rumsklang slot (orphan list, p. 101).
- Device (user): Send 2 machine (Saturator or not), Steel Box on a send, Daisy TIME scale, FDBK units, reverb seconds. Not checked by me; the user must test on the Tonverk.
- Measurement: the echo-tail decay on isolated onsets in the reference track (not run; the autocorrelation grid cannot separate echo from rhythm).
