# Tonverk: options for playing an a cappella vocal in a pattern project (draft)

Status: draft, read-only research. Based on the OS 1.4.1 manual and the handbook. Nothing was run on a device.

Citation keys:
- "manual N" = line N of `references/manual/tonverk-manual-os1.4.1.txt`. The manual page numbers are printed in its headings (for example "A.2.1 SINGLE PLAYER", page 86).
- "handbook (p. X)" = the handbook's own page references, quoted with the sentence. The handbook is `docs/handbook/tonverk-handbook.html`; a text copy is in the scratchpad, not in the repo.
- "agent-E" = `docs/data/agent-E-manual-params.md`, read for the parameter ranges only.

## Summary

- The simplest route is one Single Player track with the whole phrase on PLAY MODE FORWARD, triggered once per pattern. The playback length is set by the amp envelope, not by the trig length (manual 3249-3268; handbook AHD/ADSR entry, p. 53, 58, 59).
- Chops on the device use STRT and END on Single Player (manual 4751-4765), with per-trig parameter locks (manual 2440-2460). The manual has no slicing or onset detection. Every chop point is set by hand.
- Several phrase files can share one Single Player track through SAMPLE SLOT locks (manual 4747-4748, 4732-4748). The project pool holds 1023 samples (manual 1054, 1381).
- Reverbs cannot be insert effects on tracks 1 to 8. They go on the buses, the send tracks or the mix track (handbook, the "Reverbs cannot be inserts on tracks 1-8" passage, p. 100). Delays can be inserts.
- Ducking works only from a bus or mix compressor with SCS set to a track (manual 5661-5671). A send cannot pump.
- Resampling is possible: the Recorder takes a track, a bus, the main mix (after main FX) or a send track as source, up to 6:06 (manual 3981, 3992-4003). The result goes to USER/RECORDINGS and can be assigned to a Single Player track (manual 4061, 4066).

## Options table

| Option | How on the device | Pros | Cons | Citations |
|---|---|---|---|---|
| A. Whole phrase, one hit per pattern | Single Player track. SAMPLE SLOT on SRC page. PLAY MODE FORWARD. Trig on step 1 of the pattern. AMP page: HOLD and DEC (AHD) or SUS and REL (ADSR). | Full phrase, no edits. Uses the pattern's own timing. Mono or stereo. | Length is set by the envelope, not by a visible sample length. No time-stretch, so the phrase must already be at the project tempo and bar count (project note in CLAUDE.md; manual has no stretch feature). Behaviour at pattern change is not stated. | manual 4694-4695, 4714-4725, 3249-3268; handbook AHD/ADSR entry (p. 53, 58, 59) |
| B. Sustained vowel or bed | Single Player, PLAY MODE FORWARD LOOP. LSTR, LEND, LOOP CROSSFADE on SRC page. LOOP MODE CONT in TRACK SETUP. | Holds one note or vowel for a whole section. | Loops are audible if the loop points are not clean. Only the Single Player offers LOOP MODE. | manual 2864-2870, 4728-4731, 4755-4762; handbook bed recipe (p. 51, 87) |
| C. Chops by STRT and END | Single Player. STRT and END on SRC page. Lock STRT per trig: hold TRIG, turn the knob. | No extra files. Each chop is an independent lock on one trig. | Chop points are set by hand. The manual has no onset detection or slicing. | manual 4751-4765, 2440-2460; handbook chops recipe (p. 87) |
| D. Chops with gate and mono | As C, plus PLAY MODE MONO in TRACK SETUP ([FUNC] + [TRIG]). ADSR so LEN gates each chop. ATK 1 to 2 to soften the click. | Each new chop cuts the last. The LEN length gates the slice. | MONO is not on Subtracks. The envelope must be ADSR for LEN to gate. | manual 2803-2813, 11.1.2 (line ~2818); handbook chops recipe (p. 50, 53, 58, 59) |
| E. Several phrase files on one track | Single Player. SAMPLE SLOT locked on individual trigs (sample locks). Each file loaded to the project first. | One track holds several phrases. | Every file takes one of 1023 slots per project. Each file must be loaded from the card first. | manual 4732-4748, 10.10.1 (line 2440), 1054; handbook (p. 87) |
| F. Subtracks lanes | Subtracks SRC. Up to 8 samples in one instrument, one lane each. SUBTRACKS keys play them. | Eight phrase lanes on one track, each with its own SRC, FLTR, AMP. | No LSTR or LEND in the SRC text, no PLAY MODE MONO. FX pages and routing are shared by all lanes (supertrack). | manual 4809-4815, 4851-4875, 2805, 2866 |
| G. Multi Player, key-mapped | Multi Player with an instrument (.elmulti). Each key plays a sample region. Instruments are made with the Auto Sampler or from an SFZ subset file. | Pitch per key. Eight voices. Chords possible. | Built for pitched instruments. TUNE moves pitch and timing together (no time-stretch). Making a phrase map needs an SFZ file or the Auto Sampler. How an SFZ file is loaded is not stated. | manual 4782-4788, 4112-4117, 6849-6852, 6936-6937 (SFZ offset and end); handbook Multi Player entries |
| H. Grainer, texture or stretched vowel | Grainer SRC. POS, SCAN, SIZE (10 ms to 2 s), AMNT, MODE. The manual's example: "Stretch out a vocal sample" with MODE OSC, SCAN low, amp release INF. | Turns a vocal into a pad or a texture. Eight voices of eight grains. | Not intelligible speech. The manual does not say whether SCAN changes pitch. Not a freeze control in the text. | manual 4878-4881, 4916-4917 (SIZE), 4949-4953 (SCAN), 5089-5100 (example); handbook Grainer entry (p. 89-91, 93) |
| I. Send reverb and delay | Send FX tracks 13 to 15, one FX machine each. Track sends SND1 to SND3 on FX page 1. | Shared room for all tracks. Level per track. | Send reverbs: Supervoid and Steel Box (send slot), Rumsklang (send only). Send delays: Daisy and Saturator. One FX slot per send track. | manual 1084-1088, 3295-3303; handbook slot table (p. 100-101) |
| J. Insert FX on the vocal track | Tracks 1 to 8: two insert slots (FX page 2 and 3). | Per-track processing, e.g. compressor, dirtshaper, chorus, delay. | No reverb as insert on tracks 1 to 8. Insert effects apply to all voices on the track. | manual 1074, 3333 (inserts shared by all voices), 11.5 (line 2985); handbook "Reverbs cannot be inserts on tracks 1-8" (p. 100) |
| K. Ducking pads with the vocal | Bus track (9 to 12) with a compressor. SCS = TRK of the vocal track. Pads routed to that bus (ROUT BUS 1-4). | Pads drop when the vocal plays. Works with the existing bus model. | SCS exists only on bus and mix tracks. A send cannot pump. SCS listens to the whole track. | manual 5661-5671, 3294-3314 (ROUT); handbook bus and SCS entries (p. 102-103) |
| L. Ducking the vocal with the kick | Vocal on a bus with a compressor. SCS = TRK1 (kick track). | Vocal breathes with the kick. | Same as K. The kick needs its own track, because SCS listens to the whole track. | handbook kick-track entry (p. 103); manual 5661-5671 |
| M. Recorder resample | Recorder, SAMPLING menu. SRC = TRK.1-8, BUS.1-4, MAIN (after main FX), SND.1-3, EXT IN or USB IN. R.LEN sets the length. Trim with START and END. Save to USER/RECORDINGS. | Bakes the reverb or delay into one sample. Can then be chopped or granulated. Recorder is always available, even when the pool is full. | Maximum 6:06 per recording. Each recording uses a pool slot once loaded. Recorded in real time. | manual 3981, 3992-4012, 4032-4066; handbook SAMPLING passage (p. 72, 73) |
| N. Pattern chain for a long phrase | CHAIN mode with SEQUENTIAL transition, up to 64 patterns. Pattern CHANGE and RESET set how long a pattern plays. | A phrase can span several patterns without a single long sample. | Each pattern still needs its own trig. Chains are lost when the power is off. | manual 2101-2133, 2431-2437 (CHANGE, RESET) |

## 1. Whole-phrase playback

Answer: yes, a single Single Player track can play one long phrase once per pattern. Confirmed from the manual:

- PLAY MODE options on Single Player are REVERSE, REVERSE LOOP, FORWARD LOOP and FORWARD. FORWARD "will be played back once every time it is triggered" (manual 4714-4725). The same four options exist on Subtracks, with the same wording (manual 4851-4861).
- Length. In both loop modes the manual says the loop time is set by LEN on the TRIG page, limited by the amp envelope's HOLD and DEC (manual 4719-4724). For FORWARD, the manual does not name LEN. The handbook says: "In AHD, HOLD and DEC fix the length, and the trig's LEN is ignored unless HOLD is set to NOTE." In ADSR "LEN decides the length" (handbook, AHD or ADSR entry, p. 53, 58, 59).
- Envelope modes are set per track (manual 2977-2978, "ENVELOPE MODE: AHD or ADSR"). HOLD is 0 to 126 or NOTE, and only in AHD (manual 3249-3258). With a fixed HOLD, Note Off (including Trig Length) is ignored (manual 3250-3252). DEC in AHD works as the release (manual 3267-3268).
- Trig length. The sequencer's Trig Length sets the note length (manual 3076). Handbook examples use LEN in steps (bed recipe "LEN 16 steps"; chord recipe "LEN 1 step").
- Time values for HOLD and DEC are not stated in the manual, so the maximum phrase length in seconds cannot be given. agent-E lists them as "Not stated".
- Pattern length. A pattern holds up to 256 steps across 16 pages of 16 (manual 2372-2374). At 16 steps to the bar (handbook, "Sixteen steps make a bar") this is up to 16 bars per pattern.
- Crossing a pattern change. Not stated. The manual says only that STOP "will cut off" the sound, while delay tails continue (manual 2092-2094). The manual does not say what happens to a FORWARD voice that is still sounding at a pattern change (SEQUENTIAL, DIRECT JUMP, DIRECT START, TEMP JUMP; manual 2134-2157) or at a track reset (RESET, manual 2431-2437).

Practical reading: a FORWARD phrase keeps sounding as long as the amp envelope is open and the sample has not reached its end. Whether a pattern change cuts it is not in the manual.

## 2. Chopping on the device

- Single Player: STRT and END define the played part. In reverse modes they swap roles (manual 4751-4765). Each one is a parameter, so it can be locked per trig (manual 2440-2460: "Parameter locks make it possible to set every trig to have its unique parameter values"). The handbook's break-chop recipe uses STRT locks at a quarter, a half and three quarters of the break (handbook, "Loop and chop", p. 87).
- Subtracks and Multi Player: STRT and LEN define the played part, and L.ST sets the loop start (manual 4864-4875). Single Player has no LEN on its SRC page, so STRT and END are the chop tools there. The manual's own text for the Single Player SRC page lists STRT, LSTR, LEND and END (manual 4751-4765).
- Sample locks: SAMPLE SLOT can be locked on any step. Each lock changes the sample (manual 4747-4748). The handbook uses this to let one track pull slices from several breaks (handbook, chop entry, p. 87).
- Click control: ATK on AMP page (handbook, chop recipe: "ATK 1 softens the click at each chop point", p. 53).
- Mono: PLAY MODE MONO (TRACK SETUP) makes "the envelope always triggered by each note on" (manual 2812). The handbook's chop recipe depends on it: "Each chop cuts the last" (handbook chop recipe, p. 50, 87). MONO is not offered for Subtracks (manual 2803-2805; handbook "PLAY MODE is not available" for Subtracks).
- Limits: minimum sample size 96 samples (manual 1024). Maximum 45 minutes per track (manual 1023). 1023 samples per project (manual 1054).
- The manual has no slicing feature, no onset detection and no transient mapping. Every chop point is typed in by hand (STRT or END values, or a locked trig).

## 3. Multi Player and Grainer

Multi Player:
- Plays "polyphonic multi-sampled instruments using mono or stereo samples", eight voices (manual 4782-4784).
- An instrument "contains the samples and the sample mapping used to create a multi-sample ... It also includes information such as Sample level, Loop length, Tune, and Play Mode" (manual 1778-1786).
- Instruments come from the Auto Sampler (manual 4070-4117). It asks for a note range (START, END), a note step (SAMPLE EVERY), velocity layers (VEL LAYERS) and a note hold time (LENGTH). It writes an .elmulti for Multi Player and one WAV with all notes in a row for Single Player (manual 4104-4117). The Auto Sampler's source is the audio input or USB (manual 4079-4085). Whether the Tonverk's own tracks can be the source is not stated.
- SFZ subset: the manual says a subset of SFZ can be loaded. Supported: offset and end (integers in audio samples), loop_start and loop_end, loop_mode, note_offset and octave_offset (manual 6852-6853, 6936-6944). Loading steps and the file location for an SFZ file are not stated.
- Loop mode: not available for Multi Player (manual 2866).
- Key mapping means a phrase at a different key is pitched. The manual does not offer a time-preserving pitch change.

Grainer:
- "Cuts a sample into tiny pieces (grains)"; eight voices, each with up to eight grains (manual 4878-4881).
- SRC page 1: TUNE, DENS, SIZE (10 ms to 2 s), SAMPLE SLOT, POS, SCAN, SPRD, PAN (manual 4905-4990). SCAN "controls the speed and direction of playback from the start position" (manual 4949-4953).
- SRC page 2: AMNT, DIR, FADE, SHAPE, MODE (RAND, SYNC, OSC) (manual 4962-4990).
- The manual's own starting point for a vocal is MODE OSC, AMNT 8, FADE 127, SHAPE 64, DIR 100% forward, DENS 64, SIZE about 16, SPRD 0, PAN 0, SCAN low, amp release INF. The text: "Stretch out a vocal sample" (manual 5089-5100).
- Freeze: the manual has no freeze control. The closest is SCAN near zero with the amp release at INF (manual 5095-5100).
- Not stated: whether SCAN changes pitch, or whether pitch and speed are linked.

## 4. Effects for vocals

- Send tracks 13 to 15: each holds one FX machine that is one of the pattern's Send FX (manual 1084-1088). Each audio track has separate sends SND1 to SND3 on its FX page 1 (manual 3295-3303). Parameter locks apply to the parameter pages (manual 2440-2445), so a send level can be locked per trig. Not checked on a device.
- Reverb choice (handbook slot table, p. 100-101): Supervoid Reverb and Steel Box Reverb have send slots; Rumsklang Reverb is send only. None of the reverbs is offered as an insert on tracks 1 to 8.
- Delay choice: Daisy Delay and Saturator Delay are offered on tracks 1 to 8 (two slots), buses (two slots), sends (one slot) and the mix track (one slot) (handbook slot table).
- Insert FX on the vocal track: two insert slots (manual 1074; FX pages 2 and 3, manual 3316 and 3333). Insert effects are shared by all voices on the track (manual 3333).
- Ducking: SCS "is only available when the compressor is used on the Bus or Mix tracks" (manual 5665-5666). Source options include TRK1-8 and IN A/B (manual 5667-5674). Example from the manual: "if you set SCS to TRK1 where you have a kick drum, every time the kick drum plays, the compressor lowers the overall sound of the mix" (manual 5663-5666).
- The handbook says: "A send cannot pump" (handbook, rumble recipe, p. 103), so a duck must sit on a bus or the mix track.
- Routing for a pad duck: the pad track routes ROUT BUS 1-4 (manual 3294-3314). A bus only routes to MIX AB or the outputs, never to another bus (handbook, p. 65, 103).

## 5. Recorder: resampling a vocal through FX

- SAMPLING menu: SRC chooses EXT IN A, EXT IN B, EXT IN, MAIN, TRK.1-8, BUS.1-4, USB IN L/R/both, or SND.1-3 (manual 3992-4003). MAIN is "sampled after the main FX" (manual 3997).
- Threshold and arm: THRES and ARM start recording when the input exceeds the threshold (manual 4005-4011, 16.1.7).
- R.LEN: 1/16 to 16/1 counts sequencer steps (1/16 = 1 step, 16/1 = 256 steps). MAX records until the maximum or until stopped (manual 4012-4017).
- Maximum: 6:06 (manual 3981, "6.06.06 minutes", available even when the project RAM is full).
- After recording: START and END trim, LOOP preview, normalise to 0 dB with [UP] (manual 4046-4053). Save to USER/RECORDINGS (manual 4061), then assign to a track (manual 4066: only tracks with a Single Player SRC machine).
- Handbook: "record the main mix with the drums muted, then give the recording to Grainer on the same track" (handbook, resample passage, p. 72-73).
- The handbook also says IN A/B can be routed to a track or bus, and "Sent to a track it skips the overdrive, filters and amp and goes directly into the insert effects" (handbook, p. 18, 70, 77).

## 6. Limits

- Samples per project: 1023 (manual 1054; manual 1381; handbook SD card and project diagram, "Sample pool: 1023 samples, up to 4 GB of RAM").
- Memory per project: up to 4 GB of samples in RAM (manual 1381; handbook diagram). The Sample browser shows the use in MB and as a percentage (manual 1378-1381).
- Wavetables: 127 per project (manual 1054-1055). Not used for vocals.
- Each sample played on a track is attenuated by 22 dB (manual 1028-1029). The files are unchanged.
- Preferred rate 48 kHz. Other rates load but "gracefully degrade" (manual 1021-1023). Formats: WAV, AIFF, M4A, CAF, FLAC (manual 1019-1023).
- Minimum sample size 96 samples (manual 1024). Maximum sample length per track 45 minutes (manual 1023).
- Polyphony: Single Player 8 voices (manual 4695); Multi Player 8 voices (manual 4784); Subtracks 8 voices, one per subtrack (manual 4814); Grainer 8 voices, each with up to 8 grains (manual 4881).
- Mono or stereo: Single Player, Multi Player and Subtracks take mono or stereo samples (manual 4694, 4783, 4810-4811). Stereo width on the AMP page: 0 is full mono, 63 is normal stereo (manual 5310-5311).
- Chains: up to 64 patterns in one chain (manual 2112). Chains are lost when the power is off (manual 2128).

## Not stated in the manual or handbook

- Whether a FORWARD voice keeps sounding across a pattern change, a DIRECT JUMP, DIRECT START or TEMP JUMP, or a track RESET. Only STOP is said to cut sound (manual 2092-2094).
- Whether a trig's LEN can run past the end of the pattern.
- The time values for HOLD, DEC, ATK and REL in seconds or milliseconds. Only the ranges (HOLD 0-126, DEC 0-127 in the handbook's recipes) are given.
- Whether Single Player FORWARD ends at the sample's END position or at the end of the amp envelope, when the two differ.
- Whether SCAN in Grainer changes pitch, and whether there is a freeze control.
- Whether the Auto Sampler can sample the Tonverk's own tracks.
- How an SFZ subset file is loaded on the device, and where it must sit on the card.
- Whether a time-stretch or pitch-shift that keeps duration exists. The manual has no such feature; the only "stretch" in the text is the Grainer example (manual 5089).
- Whether a recording made with the Recorder keeps any stereo image after the trim.
- Whether the -22 dB attenuation (manual 1028-1029) applies to Recorder playback in the same way.
- Whether the handbook's trig LEN "steps" unit is the same as the manual's (the manual says only "length of the note trig", manual 3076).

## Unread or not checked

- Handbook sections on the Wavefinder and Shape machines (not in scope for a vocal).
- Manual section 9 (presets and instruments) beyond the instrument definition (manual 1778-1790).
- Manual 11.5 FX pages: only the summary (manual 2985-2990) was read, not the per-machine pages.
- Manual 16.3 Auto Sampler steps 9 to 11 read; the step-level screens were not checked against a device.
- Nothing was checked on a device. The card and the project files were not touched.
