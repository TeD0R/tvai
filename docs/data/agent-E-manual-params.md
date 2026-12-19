# Tonverk OS 1.4.1 manual: parameter reference

Source: `references/manual/tonverk-manual-os1.4.1.txt` (text of `docs/device/Tonverk-User-Manual_ENG_OS1.4.1_260923.pdf`, 7124 lines). Every row cites the manual line in that text file.

## 1. Track types and numbers (verified against the text)

The sequencer has 16 tracks: 8 Audio/MIDI, 4 Bus and MIDI, 3 Send FX and 1 Mix (manual line 1059). Track 16 is the Mix track.

| Tracks | Type | Count | What it holds | Manual line |
|---|---|---|---|---|
| 1–8 | Audio (default), can be MIDI | 8 | Preset: SRC, FLTR, AMP, FX, MOD. Two insert FX slots, sends to the three Send FX, two voice LFOs, a mod envelope, two FX LFOs | 1069–1075 |
| 9–12 | Bus, can be MIDI | 4 | Two insert FX slots, sends to the three Send FX, two LFOs. Can also work as MIDI tracks | 1077–1082, 4687 |
| 13–15 | Send FX | 3 | One FX machine; two LFOs. No SRC machine | 1084–1087, 2937 |
| 16 | Mix | 1 | Mixer controls, input audio settings, one FX machine (called the main effect), two LFOs | 1089–1092 |

- MIDI: any track 1–12 can be a MIDI track once a MIDI machine is assigned with [FUNC] + [SRC] (lines 1094–1105, 1112–1114). Shape machine: only Bus and Send FX tracks (4685–4686).
- SRC machines: any of Audio tracks 1–8 (4685–4687). None for Send FX and Mix tracks (2936–2937).
- The manual calls track 16's effect the "Mix FX" (3310), the "Main FX" (3668, 3797, 3918) and the "main effect" (1091). It has one FX slot (5528–5529, "One FX slot. Track 16"). There is no FX1 or FX2 on track 16. The compressor on track 16 is listed at 5533.

### 1.1 Routing destinations (manual 4.4.1, lines 931–958)

| Source | Destinations (default first) | Manual line |
|---|---|---|
| Audio 1–8 | MIX AB (default), OUT CD, OUT EF, BUS 1–4 | 931, 3310–3314 |
| Bus 9–12 | MIX AB (default), OUT CD, OUT EF | 933, 3668–3671 |
| Send FX 13–15 | MIX AB (default), OUT CD, OUT EF. The list ends with a trailing comma, so the manual may be incomplete | 935, 3797–3800 |
| Mix 16 | MIX AB always goes through the main FX to A/B, and by default also to E/F (headphones). HP.MON sets the E/F level | 938–941, 3932–3935 |
| External USB and IN A/B (set on track 16 SRC) | MIX AB, OUT AB, OUT CD, OUT EF, BUS 1–4, TRK 1–8 | 946–951, 3914–3925 |

- External inputs go straight to the insert FX, not through the track's overdrive, filters or amp (951–952).
- AUDIO ROUTING (17.3, lines 4268–4317) is project-wide and overrides track 16's ROUT (958–960).

### 1.2 Sends

- Audio tracks have SND1 to SND3, sending to Send FX 1 to 3 (3301–3303). Bus tracks have the same (3659–3661).
- No send parameter is listed for Send FX or Mix tracks (14.4 at 3786–3800; 15.6 at 3950–3953). Not stated whether tracks 13–16 can send onward.
- Levels: the manual names an audio track's "track level (LEV)" (3286) but does not say on which page it is edited. The Mix track's AMP page sets TRACK LEVEL for tracks 1–8 (3947–3948). Not stated for buses, Send FX or the Mix track itself.

### 1.3 Sidechain

- Only the compressor sidechains. Its SCS (sidechain source) and SCF (sidechain filter) parameters are the only sidechain controls in the manual (5661–5690). The word "sidechain" appears nowhere else in the text.
- The compressor is listed for insert (5472), bus (5491), send (5511) and mix (5533) slots.
- SCS is available only on Bus and Mix tracks (5665–5666). So a compressor on tracks 1–8 (insert) and on tracks 13–15 (send) has no SCS.
- SCS sources (5667–5675):
  - MAIN: the Main L/R output.
  - TRK1–8: any audio track.
  - BUS1–4: a bus track, Mix track only (5669–5670).
  - BUS IN 1–4: the input to a bus, bus tracks only (5671–5672).
  - IN A, IN B, IN AB: the external inputs.
- Example at 5663–5665: SCS set to TRK1 with a kick on track 1 makes the compressor duck the whole mix on each kick.
- SCF runs from low-pass (negative values) to high-pass (positive values) (5678–5680). A low-pass setting makes the compressor react mostly to bass, which gives the pumping sound (5681–5682).
- Not stated: the SCS range or default, and whether SCS can name a Send FX or Mix track as its source.

### 1.4 Naming differences in the manual

- 11.1.11 is headed PITCH BEND but its text describes aftertouch (2907–2910). 11.1.12 is also aftertouch (2912).
- 13.2 RVEL and 14.2 RVEL refer to "VFAD" where RVEL is meant (3639, 3774, 3892).
- 17.3.5 PRE/POST FADER is printed as 14.3.5 (4317). 16.1.6 R.STRT is printed as 13.1.6 (398). 10.9.2 PER TRACK MODE is printed as 9.9.2 (2406).

## 2. Track page parameters (verified against the text)

Conventions. "Not stated" means the manual gives no range or default. Knob ranges written as "bipolar" are only what the manual says. Parameters on TRIG pages are saved with the pattern. Parameters on SRC, FLTR, AMP, FX and MOD pages are saved with the preset (1069–1071, 3031–3034). Parameter locks work on any of them (2440–2445).

### 2.1 Audio tracks 1 to 8: TRIG pages (12.2, 12.3; lines 3059–3120)

| Parameter | Range | Default | What it does | Manual line |
|---|---|---|---|---|
| NOTE | Not stated | Not stated | Pitch of the trig. Keys played in live recording override it. Not available with the Subtracks machine | 3067–3070 |
| VEL | Not stated | Not stated | Velocity of the trig | 3072–3073 |
| LEN | Not stated | Not stated | Length of the trig. In live recording the key hold time overrides it | 3075–3077 |
| PROB | Percentage; 100% is the default. Range not stated | 100% | Chance that a trig plays. Re-checked each time. Can be locked per trig | 3079–3083 |
| RTRG | On/off (DATA knob A) | Not stated | Turns retrig repeats on for placed trigs | 3092–3094 |
| RTIM | Not stated. 1/16 is named nominal; 1/12 or 1/24 for triplets | Not stated | Retrig rate. 1/32 gives two trigs per step | 3096–3098 |
| RVEL | -1 to 1 (examples given; range not stated as a limit) | Not stated | Velocity fade across retriggers. -1 fades out fully, 0 is flat, 1 fades in fully. Depends on VEL | 3100–3105 |
| COND | Not stated | Not stated | Trig condition for conditional parameter locks | 3107–3110 |
| PTIM | Not stated | Not stated | Portamento time | 3116–3117 |
| PORT | On/off | Not stated | Portamento on/off. Only has an effect in MONO or MONO LEG play mode | 3119–3120, 2857–2859 |

### 2.2 Audio tracks 1 to 8: SRC, Single Player (A.2.1; lines 4693–4766)

Single Player plays a sample linearly, eight voices, mono or stereo (4694–4695). Use SAMPLE SLOT to assign it (4695–4696). Loop mode for the track is in the TRACK SETUP menu (2864–2870).

| Parameter | Range | Default | What it does | Manual line |
|---|---|---|---|---|
| SAMPLE SLOT | Bank A slot 1 (OFF) to 1023 samples per project | Not stated | Chooses the sample. The sample must be loaded to the project first. Can be sample-locked | 4732–4748 |
| TUNE | ±5 octaves; 0 leaves pitch unchanged. FUNC + knob snaps to octaves, knob + press to semitones | Not stated | Pitch of the sample | 4701–4705 |
| PLAY MODE | REVERSE, REVERSE LOOP, FORWARD LOOP, FORWARD | Not stated | How the sample plays when triggered. Loop modes run for LEN on the TRIG page, limited by AMP HLD and DEC | 4714–4725 |
| LOOP CROSSFADE | Not stated | Not stated | Crossfade at the loop points. Only used in the loop modes | 4727–4730 |
| STRT | Not stated | Not stated | Start position. In reverse modes it sets the end | 4750–4752 |
| LSTR | Not stated | Not stated | Loop start position | 4754–4758 |
| LEND | Not stated | Not stated | Loop end position | 4760–4762 |
| END | Not stated | Not stated | End position. In reverse modes it sets the start | 4764–4766 |

### 2.3 Audio tracks 1 to 8: SRC, Multi Player (A.2.2; lines 4782–4806)

Eight voices. An instrument is chosen from a list on assignment (4783–4788). Loop mode does not apply to Multi Player (2866).

| Parameter | Range | Default | What it does | Manual line |
|---|---|---|---|---|
| TUNE | ±5 octaves; 0 leaves pitch unchanged | Not stated | Pitch of the instrument | 4793–4797 |
| VIBR | Not stated | Not stated | Vibrato depth | 4799–4800 |
| SPD | Not stated | Not stated | Vibrato speed | 4802–4803 |
| FADE | Not stated | Not stated | Time for vibrato to fade in or out | 4805–4806 |

### 2.4 Audio tracks 1 to 8: SRC, Subtracks (A.2.3; lines 4809–4875)

Eight samples, one per subtrack, each sequenced separately with its own SRC, FLTR, AMP and MOD settings (4810–4812). Eight voices, one per subtrack (4814). The supertrack holds the FX pages and the FX LFOs (4815–4822). Open it with [TRK] + [TRIG 1–8] twice (4822–4823). Subtracks selection and sample loading: 4831–4840.

| Parameter | Range | Default | What it does | Manual line |
|---|---|---|---|---|
| TUNE | ±5 octaves; 0 leaves pitch unchanged | Not stated | Pitch of the subtrack's sample | 4845–4849 |
| PLAY MODE | REVERSE, REVERSE LOOP, FORWARD LOOP, FORWARD | Not stated | As for Single Player. Loop time is set by LEN on the TRIG page, limited by AMP HLD and DEC | 4851–4861 |
| STRT | Not stated | Not stated | Start position | 4863–4864 |
| LEN | Not stated | Not stated | Duration. STRT + LEN is the end point | 4866–4868 |
| L.ST | Not stated | Not stated | Loop start. Loops between LEN and L.ST in the loop modes | 4870–4875 |

Subtracks has no LSTR, LEND or LOOP CROSSFADE in the text (4845–4875). Track-level settings it does not have: NOTE (3070), the poly/mono PLAY MODE (2805), MONO NOTE PRIO (2818–2819), PORTAMENTO (2858–2859), OCTAVE (2875). Note the name clash: the TRACK SETUP PLAY MODE (2803) is poly/mono, the SRC PLAY MODE (4852) is sample playback.

### 2.5 Audio tracks 1 to 8: FLTR pages (12.5, 12.6; lines 3134–3238)

FLTR page 1 and 2 apply to Single Player, Multi Player and Subtracks (3137, 3178–3179). Grainer and Shape have their own (3138–3139).

| Parameter | Range | Default | What it does | Manual line |
|---|---|---|---|---|
| ATK (filter env) | Not stated | Not stated | Attack of the filter envelope | 3150–3151 |
| DEC (filter env) | Not stated | Not stated | Decay of the filter envelope | 3153–3154 |
| SUS (filter env) | Not stated | Not stated | Sustain level of the filter envelope | 3156–3157 |
| REL (filter env) | Not stated | Not stated | Release of the filter envelope | 3159–3160 |
| FREQ | Not stated | Not stated | Cutoff of the Multimode filter. Centre frequency of the EQ | 3162–3163 |
| RESO | Not stated | Not stated | Resonance; peak at the cutoff | 3165–3167 |
| TYPE | Not stated | Not stated | Morphs the Multimode filter from low-pass to band-pass to high-pass | 3169–3170 |
| ENV | Bipolar; range not stated | Not stated | Depth of the filter envelope on cutoff | 3172–3174 |
| DEL | Not stated | Not stated | Delay before the filter envelope attack. Affects only the Multimode filter on FLTR 1 | 3213–3217 |
| SPRD | Not stated | Not stated | Cutoff offset between left and right channels | 3219–3220 |
| KEY.T | Not stated | Not stated | How much the cutoff follows the note. Single Player and Multi Player only | 3222–3225 |
| BASE | Not stated (0 gives a pure low-pass with WDTH) | Not stated | Base frequency of the base-width filter | 3227–3228, 3205–3211 |
| WIDTH (printed WDTH at 3207–3211) | 0 to 127 in the examples; not stated as a range | Not stated | Width above BASE. 127 makes a high-pass with BASE; 0 makes a band-pass | 3230–3231, 3205–3211 |
| RSET | ON or OFF | OFF | ON restarts the filter envelope attack on each trig. Affects only the Multimode filter on FLTR 1 | 3233–3238 |

### 2.6 Audio tracks 1 to 8: AMP page (12.7; lines 3240–3291)

| Parameter | Range | Default | What it does | Manual line |
|---|---|---|---|---|
| ATK | Not stated | Not stated | Attack of the amp envelope | 3246–3247 |
| HOLD | Fixed 0 to 126, or NOTE. Only in AHD mode | Not stated | Hold time. Fixed values ignore note-off. NOTE holds for the key press | 3249–3258 |
| DEC | Not stated | Not stated | Decay. In AHD mode it is the release time, from the end of HOLD to 0 | 3266–3268 |
| SUS | Not stated. Only in ADSR mode | Not stated | Sustain level | 3270–3272 |
| REL | Not stated. Only in ADSR mode | Not stated | Release time | 3274–3276 |
| OVER | Not stated | Not stated | Overdrive and clipping before the filter | 3278–3279 |
| PAN | Bipolar, L64 to R63; 0 is centre | Not stated | Stereo position of each voice | 3281–3283 |
| VOL | Not stated | Not stated | Volume of the amp. Unlike LEV, it can be locked and is saved with the preset. On Subtracks it is per subtrack | 3285–3288 |

Envelope mode (AHD or ADSR) is set in the TRACK SETUP menu (3290–3291, 2977–2978).

### 2.7 Audio tracks 1 to 8: FX pages and MOD pages (12.8 to 12.16; lines 3294–3492)

FX page 1 (track routing):

| Parameter | Range | Default | What it does | Manual line |
|---|---|---|---|---|
| SND1, SND2, SND3 | Not stated | Not stated | Send level to Send FX 1, 2, 3 | 3301–3303 |
| ROUT | MIX AB, OUT CD, OUT EF, BUS 1–4 | MIX AB | Where the track's audio goes. Mirrors the ROUTING menu | 3305–3314 |

FX pages 2 and 3 (insert FX 1 and 2): the parameters depend on the machine chosen (3317–3319, 3328–3330). See section 3. All voices share the insert FX (3333).

Track setup values for the FX slots (11.5, lines 2985–3016): FX 1 IN LEV (gain into insert 1, 2996–2999), FX 2 IN LEV (3006–3008, not on Mix), POST FX PAN (3010–3012, not on Mix), SWAP FX1/FX2 (3014–3016). Ranges are not stated.

MOD page 1 (VOICE LFO 1, 12.12) and MOD page 2 (VOICE LFO 2, 12.13, same parameters at 3399–3400):

| Parameter | Range | Default | What it does | Manual line |
|---|---|---|---|---|
| SPD | Bipolar; negative runs the cycle backwards. Range not stated | Not stated | LFO speed. 8, 16 or 32 sync to straight beats | 3349–3351 |
| MULT | Not stated | Not stated | Multiplies SPD. Uses the project BPM, or a fixed 120 BPM | 3353–3355 |
| FADE | -64 to 63 | Not stated | Fade in or out. Positive values fade out, negative fade in | 3357–3359 |
| DEST | Destinations in Appendix B (115) | Not stated | Modulation destination. YES confirms, NO reverts | 3361–3365 |
| WAVE | Triangle, Sine, Square, Sawtooth, Random (bipolar); Exponential, Ramp (unipolar) | Not stated | Waveform | 3367–3369 |
| SPH | Not stated. 0 starts at the cycle start, 64 at the centre. Becomes SLEW with RND | Not stated | Start phase or slew | 3371–3375 |
| MODE | FREE, TRIG, HOLD, ONE, HALF | FREE | How the LFO reacts to a trig | 3377–3393 |
| DEP | Bipolar; 0.00 is no modulation | Not stated | Depth and polarity | 3395–3397 |

MOD page 3 (mod envelope, 12.14):

| Parameter | Range | Default | What it does | Manual line |
|---|---|---|---|---|
| ATK, DEC, SUS, REL | Not stated | Not stated | Envelope stages. The text says "amp envelope" in each row (3410, 3413, 3416, 3419) | 3409–3419 |
| RSET | ON or OFF | OFF | ON restarts the attack on each trig | 3421–3426 |
| DEST | Appendix B | Not stated | Modulation destination | 3427–3431 |
| DEP | Bipolar; 0.00 is no modulation | Not stated | Depth and polarity | 3433–3435 |

MOD pages 4 and 5 (FX LFO 1 and 2, 12.15 and 12.16; same layout at 3448–3492):

| Parameter | Range | Default | What it does | Manual line |
|---|---|---|---|---|
| SPD, MULT, DEST, WAVE, SPH, MODE, DEP | As for VOICE LFO | MODE FREE (3478) | As for VOICE LFO. Modulates the selected insert FX | 3448–3489 |
| FADE | Not stated | Not stated | Fade in or out. **Positive values fade in here (3457), the opposite of VOICE LFO (3358)** | 3456–3458 |

LFO speed table (3546–3561): rows are SPD values (1 to 64), columns are MULT values (1 to 2K). Each cell is the LFO cycle length in sequencer steps, for a BPM value set in the project. Example: SPD 8 at MULT 1 gives 256 steps per cycle (row 8, first column).

### 2.8 Bus tracks 9 to 12 (13; lines 3567–3700)

Bus tracks have six parameter pages (13.1, 3581). Bus SRC, FLTR and AMP pages show parameters only for a MIDI or Shape machine (3647–3650).

| Page | Parameter | Range | Default | What it does | Manual line |
|---|---|---|---|---|---|
| TRIG (13.2) | NOTE, VEL, LEN, PROB, RTRG, RTIM, RVEL, COND | As for audio TRIG (2.1) | PROB 100% | Same meaning as audio. RVEL text says VFAD (3639) | 3602–3645 |
| FX 1 (13.4) | SND1–3 | Not stated | Not stated | Send levels to Send FX 1–3 | 3659–3661 |
| FX 1 (13.4) | ROUT | MIX AB, OUT CD, OUT EF | MIX AB | Routing. Routes the bus audio, not BUS 1–4 | 3663–3671 |
| FX 2 and 3 (13.5, 13.6) | Insert FX parameters | Per machine | Per machine | See section 3 | 3673–3681 |
| MOD 1 and 2 (13.7, 13.8) | LFO 1 and 2 | As for audio VOICE LFO (2.7) | FREE (MODE) | Text refers to 12.12 (3693–3700) | 3690–3700 |

The bus ROUT list has no BUS destination (3668–3671). BUS 1–4 and TRK 1–8 destinations for external audio are on track 16 only (3922–3925).

### 2.9 Send FX tracks 13 to 15 (14; lines 3706–3818)

Three parameter pages (14.1, 3716–3717). The SRC, FLTR and AMP page is Shape only (3782–3784).

| Page | Parameter | Range | Default | What it does | Manual line |
|---|---|---|---|---|---|
| TRIG (14.2) | NOTE, VEL, LEN, PROB, RTRG, RTIM, RVEL, COND | As for audio TRIG (2.1) | PROB 100% | Same meaning as audio. RVEL text says VFAD (3774) | 3737–3780 |
| FX 1 (14.4) | ROUT | MIX AB, OUT CD, OUT EF | MIX AB | Routing. Diagram switches labelled C | 3792–3800 |
| FX 2 (14.5) | Send FX machine parameters | Per machine | Per machine | See section 3. The send's machine receives audio from SND1–3 on audio and bus tracks | 3802–3806 |
| MOD 1 and 2 (14.6, 14.7) | LFO 1 and 2 | As for audio VOICE LFO | FREE | Text refers to 12.12 | 3808–3818 |

### 2.10 Mix track 16 (15; lines 3827–3965)

Five parameter pages (15.1, 3834). The track has no SRC-type machine (2937).

| Page | Parameter | Range | Default | What it does | Manual line |
|---|---|---|---|---|---|
| TRIG (15.2) | NOTE, VEL, LEN, PROB, RTRG, RTIM, RVEL, COND | As for audio TRIG (2.1) | PROB 100% | Same meaning as audio. RVEL text says VFAD (3892) | 3855–3898 |
| SRC (15.3) | IN A, IN B | Not stated | Not stated | Input level for the external inputs (USB and IN A/B) | 3906–3907 |
| SRC (15.3) | APAN, BPAN | Bipolar, L64 to R63 | Not stated | Pan for each input | 3909–3912 |
| SRC (15.3) | ROUT/ROUT (one per input) | MIX AB, OUT AB, OUT CD, OUT EF, BUS 1–4, TRK 1–8 | MIX AB | Where each external input goes. Project-wide AUDIO ROUTING overrides it (958–960) | 3914–3925 |
| FLTR (15.4) | HP.MON | Not stated | Not stated | Level of the mixer sent to the headphones (E/F) | 3932–3935 |
| AMP (15.5) | TRK1 to TRK8 | Not stated | Not stated | TRACK LEVEL of tracks 1 to 8 | 3947–3948 |
| FX (15.6) | Main FX machine parameters | Per machine | Per machine | One FX slot. See section 3 | 3950–3953 |
| MOD 1 and 2 (15.7, 15.8) | LFO 1 and 2 | As for audio VOICE LFO | FREE | Text refers to 12.12 | 3955–3965 |

No SND (send) parameter is listed for track 16 in 15.1 to 15.8 (3834–3965).

## 3. FX machines (verified against the text)

The manual lists 20 FX machines, A.3.1 to A.3.20 (contents lines 456–476). It gives no numeric machine IDs. The only numbers are the appendix section numbers and the printed page numbers. The lists are in alphabetical order.

Slot types (5464–5465): I = insert, two slots per track 1–8 (5467). B = bus, two slots per track 9–12 (5486). S = send, one slot per track 13–15 (5508). M = mix, one slot on track 16 (5528).

| Machine | Section line | I | B | S | M | Manual lines of the slot lists |
|---|---|---|---|---|---|---|
| Bypass | A.3.1, 5549 | y | y | y | y | 5469, 5488, 5510, 5530 |
| Chrono Pitch | A.3.2, 5553 | y | y | | y | 5470, 5489, 5531 |
| Comb ± Filter | A.3.3, 5589 | y | y | | y | 5471, 5490, 5532 |
| Compressor | A.3.4, 5629 | y | y | y | y | 5472, 5491, 5511, 5533 |
| Daisy Delay | A.3.5, 5698 | y | y | y | y | 5473, 5492, 5512, 5534 |
| Degrader | A.3.6, 5731 | y | y | | y | 5474, 5493, 5535 |
| Dirtshaper | A.3.7, 5771 | y | y | | y | 5475, 5494, 5536 |
| Filter Folder | A.3.8, 5809 | y | y | y | | 5476, 5495, 5513 |
| Filterbank | A.3.9, 5844 | y | y | | y | 5477, 5496, 5537 |
| Frequency Warper | A.3.10, 5882 | y | y | | y | 5478, 5497, 5538 |
| Infinite Flanger | A.3.11, 5922 | y | y | | y | 5479, 5498, 5539 |
| Low-pass Filter | A.3.12, 5948 | y | y | | y | 5480, 5499, 5540 |
| Multimode Filter | A.3.13, 5985 | | | | y | 5541 |
| Panoramic Chorus | A.3.14, 6018 | y | y | y | y | 5481, 5500, 5521, 5542 |
| Phase 98 | A.3.15, 6047 | y | y | | y | 5482, 5501, 5543 |
| Rumsklang Reverb | A.3.16, 6079 | | | y | | 5522 |
| Saturator Delay | A.3.17, 6113 | y | y | y | y | 5483, 5502, 5523, 5544 |
| Steel Box Reverb | A.3.18, 6181 | | y | y | y | 5503, 5524, 5545 |
| Supervoid Reverb | A.3.19, 6222 | | y | y | y | 5504, 5525, 5546 |
| Warble | A.3.20, 6263 | | y | | y | 5505, 5547 |

Counts: insert 15, bus 18, send 9, mix 18. Check: the slot lists at 5469–5547 contain these entries and no others.

Points for the user:

- The sidechain (SCS, SCF) appears only on the Compressor (see 1.3). The Compressor is in all four slot types, but SCS is only available on Bus and Mix tracks (5665–5666).
- Track 16 (mix) has one FX slot (5528–5529). The manual does not name it FX1. The user's "track 16 MIX FX1" would be the only slot. The Compressor is in its list (5533).
- Track 16 does not have a Multimode Filter in the insert lists, only in the mix list (5541). Rumsklang Reverb is send only (5522).

### 3.1 Compressor parameters (A.3.4; lines 5629–5692)

The gain reduction is shown as a bar next to THR and RAT (5630–5632). Ranges and defaults for each parameter are not stated, except where noted.

| Parameter | Range | Default | What it does | Manual line |
|---|---|---|---|---|
| THR | Not stated | Not stated | Threshold. Lower threshold means more of the signal is compressed | 5641–5643 |
| ATK | Not stated | Not stated | Attack time | 5645–5647 |
| REL | Not stated | Not stated | Release time | 5649–5651 |
| MUP | Not stated. Shown in dB | Not stated | Makeup gain | 5653–5655 |
| RAT | 1.50, 2.00, 3.00, 4.00, 6.00, 8.00, 16.00, 20.00 | Not stated | Compression ratio | 5657–5659 |
| SCS | MAIN; TRK1–8; BUS1–4 (Mix only); BUS IN 1–4 (Bus only); IN A; IN B; IN AB | Not stated | Sidechain source. Available only on Bus and Mix tracks | 5661–5675 |
| SCF | Negative = low-pass, positive = high-pass. Range not stated as a limit | Not stated | Filters the sidechain signal before analysis | 5677–5683 |
| MIX | 0 (dry) to 127 (wet only). Values between give parallel compression | Not stated | Dry and compressed mix | 5685–5689 |

Compressor sidechain example (5663–5665): SCS set to TRK1 with a kick on track 1 makes the compressor lower the mix on each kick.

## 3 note: Sections of the appendix not read

Per-machine parameters for the other 19 FX machines (5553–6300) are not read. Only the list and the Compressor were needed for this brief.

## 4. Pattern and track length, speed, pattern change, reset (verified against the text)

Source: PAGE SETUP menu, 10.9 (lines 2372–2437). Two modes: PER PATTERN (all tracks share one length, 2379–2404) and PER TRACK (each track has its own length and speed, 2406–2437). Toggle with [FUNC] + [YES] (2376–2377). Open the menu with [FUNC] + [PAGE] (2376).

| Parameter | Mode | Range | Default | What it does | Manual line |
|---|---|---|---|---|---|
| LENGTH | Per pattern | Up to 256 steps across 16 pages of 16 (2373–2374). [FUNC] + E changes it in steps of 16 (2388) | Not stated | Number of steps on the current page. Extending copies the trigs onto the new pages (2393–2402) | 2385–2388 |
| LENGTH | Per track | Same as above (2373–2374) | Not stated | Steps for the active track only (2413–2414, 2417–2420) | 2413–2420 |
| SPEED | Per pattern | Not stated. Examples run from 1/8 to 2 (2389–2392) | Not stated | Playback rate as a multiple of the tempo. 1/8 is one-eighth speed, 3/4 is three-quarters, 2 is double speed | 2389–2392 |
| SPEED | Per track | Not stated. Same examples (2421–2424) | Not stated | Same as above, for the active track only | 2421–2424 |
| CHANGE (pattern change) | PER TRACK mode only, PATTERN column (2415–2416). Per pattern mode: not stated | Not stated | Not stated | Number of steps the active pattern plays before it changes to a cued or chained pattern | 2415–2416, 2431–2432 |
| RESET (pattern reset) | PER TRACK mode only, PATTERN column (2415–2416). Per pattern mode: not stated | Not stated. INF is named as a value (2434) | Not stated | Number of steps before all tracks reset to the first step of the first page. INF makes the tracks loop without restarting | 2415–2416, 2433–2435 |

Interaction and notes:

- Track SPEED also changes the rate of all LFOs, the delay times, the arpeggiator and the retrig speed (2426–2427).
- SPEED 2 gives a base resolution of 32nd notes. SPEED 3/4 suits triplets alongside other gear at the same BPM (2428–2430).
- The RESET value also sets how long a pattern plays before a chained pattern starts (2435–2436). CHANGE overrides it when CHANGE is smaller than RESET (2436–2437). With RESET INF and CHANGE 32, the active pattern changes after 32 steps.
- Pattern changes take effect at the end of the current pattern in the default SEQUENTIAL transition mode (2143–2145). DIRECT JUMP, DIRECT START and TEMP JUMP change at once (2146–2150). This is the transition setting, not CHANGE.
- Song rows: ROW LENGTH defaults to the pattern's CHANGE value (2685–2687). Its range is 2 to 1024 steps, with the last 25 values written K00 to K24 (2687).
- MIDI tracks have their own track length and time signature (1094–1097).
- Trig conditions A:B count loops of the pattern, or of the track if its length is shorter than the pattern length (2507–2509).

### 4.1 Your settings: track 1 length 16, speed 1, change 32, reset INF

- Length 16: valid. It is one page of 16 steps (2374) and LENGTH moves in steps of 16 (2388). The manual does not state it as a default.
- Speed 1: the manual does not name 1. SPEED is a multiple of the current tempo (2389–2392), so 1 would be normal tempo. The default is not stated.
- Change 32 and reset INF: INF is an option for RESET (2434). The manual does not state 32 as a default for CHANGE, and it gives no default for RESET. The defaults you describe are your own choices, not manual defaults.
- Only the PATTERN column holds CHANGE and RESET (2415–2416). Per-track mode has no CHANGE or RESET per track.

### 4.2 Track pages and the pattern

- The TRIG page values are stored with the pattern, not the preset (3031–3034). Parameter locks apply at each step (2440–2445).
- Track 1 in PER TRACK mode: the TRACK column (length, speed) applies only to the active track (2413–2414).

## 5. Stated and unstated

### 5.1 Not stated in the manual

- Ranges and defaults for almost every track parameter. Exceptions are in section 2 (TUNE ±5 octaves, PROB 100%, RSET OFF, MODE FREE, FADE -64 to 63, ROUT MIX AB, HOLD 0 to 126).
- Defaults for track length, speed, pattern change and pattern reset. The text gives no values for these, so the defaults you described (length 16, speed 1, change 32, reset INF) are not manual defaults (section 4.1).
- The maximum speed and the range of SPEED (only examples, 2389–2392).
- The maximum CHANGE and RESET values. Only the song row range is given (2–1024, 2687).
- Which page holds the audio track level (LEV). The text names it at 3286 without a page. The Mix AMP page sets TRACK LEVEL for tracks 1 to 8 (3947–3948). Not stated for buses, Send FX or track 16.
- Whether Send FX tracks and track 16 can send onward. No SND parameter is listed for them (3786–3800, 3834–3965).
- Whether the external inputs can go to a Send FX track. No Send FX destination is listed for them (3918–3925).
- The end of the Send FX routing list. It ends with a comma at 935.
- Whether a Compressor on an insert (tracks 1–8) or a send (13–15) has a sidechain. SCS is only shown for Bus and Mix (5665–5666), so the answer is no for those slots.
- The track length rule when a track is shorter than the pattern. Only 2507–2508 mention it, in the trig condition A:B.
- Whether the Mix track's FX is named FX1. The manual calls it the one FX slot (5528–5529).

### 5.2 Places where the manual contradicts itself or uses the wrong name

- VOICE LFO FADE (3357–3359): positive values fade out. FX LFO FADE (3456–3458): positive values fade in. The two are opposite.
- RVEL on Bus, Send FX and Mix TRIG pages says "VFAD" (3639, 3774, 3892).
- Filter WDTH is written WDTH at 3207–3211 and WIDTH at 3230.
- 11.1.11 is headed PITCH BEND but its text describes aftertouch (2907–2910). 11.1.12 is also aftertouch (2912).
- The mod envelope rows say "amp envelope" (3410, 3413, 3416, 3419).
- "Mix FX" (3310), "Main FX" (3668, 3797, 3918) and "main effect" (1091) name the same thing, track 16's effect.
- The route list in 4.4.1 for Send FX ends with a comma (935).
- Headings numbered wrongly: 14.3.5 printed for 17.3.5 (4317); 13.1.6 for 16.1.6 (398); 9.9.2 for 10.9.2 (2406).
- "PLAY MODE" means two things. TRACK SETUP PLAY MODE is poly or mono (2803–2814). SRC PLAY MODE is sample playback (4714, 4851). The Subtracks text (2805) refers to the first.
### 5.3 Routing and sidechain details the manual leaves open

- Whether a Send FX track can be a sidechain source. It is not in the SCS list (5667–5675).
- BUS1–4 as a sidechain source is listed for the Mix track only (5669–5670). Bus tracks can use BUS IN 1–4 (5671–5672).

## Running notes: sections read and not read

Read and used in this report:

- 508 to 760: not read (conventions, front panel). Not needed for the brief.
- 761 to 1000: read (4.1 to 4.4.1; routing diagrams are garbled in the text, so the text lines were used).
- 1058 to 1120: read (5.3).
- 1178 to 1186: read (6.1 volume only).
- 1845 to 1867: read (9.1.2 and 9.1.3, pattern clear options).
- 2067 to 2160: read (10.1 pattern control, chains, transition modes).
- 2356 to 2445: read (10.8 quantize, 10.9 page setup).
- 2500 to 2510: read (trig condition A:B only).
- 2684 to 2692: read (song row length, one line).
- 2796 to 3040: read (11.1 to 11.6 track setup).
- 3042 to 3580: read (12.1 to 12.16 audio track pages).
- 3580 to 3715: read (13.1 to 13.8 bus).
- 3715 to 3833: read (14.1 to 14.7 send FX).
- 3833 to 3970: read (15.1 to 15.8 mix).
- 4660 to 4877: read (A.1, A.2.1 Single Player, A.2.2 Multi Player, A.2.3 Subtracks).
- 5463 to 5700: read (A.3 slot lists, A.3.4 Compressor).
- 2980 to 2983 and 3290 to 3291: read (ENVELOPE MODE and RESET).
- 2937 and 2980: read.

Not read:

- 1986 to 2040: arpeggiator (9.4). Only SPEED at 2011 was seen by grep. Not needed for the brief.
- 2160 to 2355: editing a pattern, grid, live, step edit, micro timing, transform. Not needed for pattern settings.
- 2440 to 2500 and 2510 to 2796: parameter locks, fill, copy and paste, trig conditions beyond A:B. Not needed.
- 2641 to 2770: song mode and perform mode. Not needed.
- 3979 to 4165: sampling (16). Not needed except for the SRC options.
- 4184 to 4320: MIDI config and audio routing (17.2, 17.3). Only 4268–4317 headings seen. The project-wide AUDIO ROUTING override was taken from 958–960 instead.
- 4878 to 5330: Grainer, Wavefinder, Shape, MIDI machine parameters. Shape is only referred to in 3782–3784 and 4685–4686.
- 5553 to 6300: parameters for the other 19 FX machines. Only the compressor was read. Not needed for the brief.
- 6302 onward: Appendix B (LFO and mod envelope destinations). The DEST rows cite it without listing destinations.
- 1000 to 1057: not read (5.2 data structure, patterns and samples).
