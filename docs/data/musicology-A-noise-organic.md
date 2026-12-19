# Dub techno musicology: A (noise and organic sound)

Status: UNCONFIRMED. Draft written by a research agent on 2026-11-02. Nothing here is checked by the user yet. Each claim carries its source, or is labelled "inference". Measurements are from five tracks in the user's read-only library, not from a survey.

Source key (used below):
- [S1] Mark Fisher, "The Metaphysics of Crackle: Afrofuturism and Hauntology", Dancecult 5(2), 2013, pp. 42–55. https://dj.dancecult.net/index.php/dancecult/article/view/378 (abstract page; the full PDF was not readable in this session, so quotes come from secondary reproductions: https://hauntologynow.substack.com/p/the-metaphysics-of-crackle and https://www.at-commons.com/pub/3ngd8x6m/release/2).
- [S2] Aykan Esen, "Beat Dissected: Basic Channel-Style Dub Techno", Attack Magazine, 29 March 2021. https://www.attackmagazine.com/technique/beat-dissected/basic-channel-style-dub-techno/ (fetched; the tutorial uses Ableton Live, not the Tonverk).
- [S3] Angus Finlayson, article on Basic Channel, Maurizio and Rhythm and Sound, 21 September 2009, The Quietus. https://thequietus.com/interviews/strange-world-of/the-strange-and-frightening-world-of-basic-channel/ (fetched; the writer's account, not interview quotes).
- [S4] Stephen Hitchell interview, Gridface, 8 July 2008. https://www.gridface.com/stephen-hitchell-interview/ (fetched).
- [S5] Robert Henke interview, Headphone Commute, 12 December 2016 (date from the URL). https://headphonecommute.com/2016/12/12/in-the-studio-with-robert-henke/ (fetched).
- [S6] Red Bull Music Academy, Moritz von Oswald lecture. https://www.redbullmusicacademy.com/lectures/moritz-von-oswald-early-morning-freestyles/ (search snippet only; not fetched).
- [S7] RA review, Basic Channel "Phylyps Trak". https://ra.co/reviews/24143 (search snippet only; not fetched).
- [M] Manual: `references/manual/tonverk-manual-os1.4.1.txt` (OS 1.4.1). Page numbers are from the page footers in that file. Where a page is not confirmed, the file line is given.
- [H] Handbook notes: `docs/handbook-notes-tonverk.md` (not trusted over the manual).
- [R] Reference measurements: `/mnt/Storage/Music/Music/Techno/` (read only), measured by ffmpeg ebur128 and numpy, 48 kHz, script in the agent scratchpad.

## 1. Noise as a spectre in dub techno

### 1(a) What the literature says

- Hauntology and crackle. Fisher argues that vinyl crackle is a principal sonic marker of hauntology and that it makes the recording surface audible again [S1, as reproduced in the secondary sources above]. The phrase quoted most often is the contrast between a "metaphysics of presence" and a "metaphysics of crackle", where crackle centres dyschronia (time out of joint) and disembodiment [S1, secondary]. The essay places Basic Channel with Tricky and Pole among artists who foregrounded crackle as records gave way to CDs [S1, secondary; the search summary is not a verified quotation]. Treat the exact page (48 is cited by one secondary source) as unverified.
- Basic Channel and hiss. A review of "Phylyps Trak" describes stabs, granular chords and tape-hiss-like noise placed over the rhythm track, and says later producers copied the crackle, hiss and saturated chords [S7, search snippet, not fetched]. Finlayson describes the Basic Channel and Maurizio sound as built on tape delay, echo and manual, hands-on-the-faders mixing [S3]. No primary statement from Maurizio or Basic Channel on noise sources was found. The forum speculation about a stuck needle, or about the hiss coming from a Space Echo, is user speculation and is not used here.
- Rhythm and Sound and Ernestus. A 2003 Wire interview, reproduced on Teletype, reports that the duo declined to discuss equipment or working methods [S8, search snippet only, not fetched]. A 2010 Wire interview frames their rhythms as set in motion and then repeatedly treated, echoed and filtered [S9, snippet only]. Ernestus helped develop the AM-1 analogue mixing console [S10, snippet only; the forum claim that both members use custom gear is not used]. No primary statement on hiss or noise was found.
- Echologist. Brendon Moeller's Inverted Audio interview about "Storming Heaven" describes moving from a big-room approach towards an organic sound, driven by the studio's gear [S11, snippet only, not fetched]. It does not discuss hiss or noise in the snippet. A Pheek production guide says the noise floor is "deep in the DNA of dub" [S12, snippet only]. These are secondary and unverified.
- Tutorial practice. The Attack Magazine breakdown of Basic Channel-style dub techno uses bit reduction (Redux at 6 bits) on the dub chord, Erosion wide noise added to every hit in the percussion loop, and a Vinyl Distortion crackle layer at about 0.14 on a percussion sound [S2]. The article gives no dB levels for the noise. This is a practical recipe in Live, not a documented Basic Channel method.
- Analogue residue as character. Hitchell describes the first Deepchord CD as "mechanical, warm, organic and authentic", a description of the record, not of its process [S4]. Henke says he likes "more dusty textures" and "the grittiness of early digital stuff" [S5]. Both are descriptions of taste, not level or placement data.
- Inference: the ghostly quality of dub techno noise comes from a low-level, continuous, decorrelated bed under a mix that is heavily delayed and filtered. No source gives a level for it. The reference measurements in 1(b) support the "continuous bed" idea for some tracks only.

### 1(b) Measurable production targets

Measured from five library tracks [R]. Integrated loudness and true peak are from ebur128. The 8–16 kHz figures are energy shares or differences of FFT power, so they include hats, cymbals and any bright synth as well as hiss. They are upper bounds on the noise, not noise levels.

| Track (library file) | Integrated LUFS | True peak dBTP | 8–16 kHz share of total energy, dB | 8–16 kHz, quietest 10% of frames minus loudest half, dB | 8–16 kHz L/R correlation | 8–16 kHz side to mid, dB |
|---|---|---|---|---|---|---|
| Dax J, "Celestial Dub" | -7.6 | -0.0 | -23.4 | -1.4 | 0.87 | -11.5 |
| Sonic Rain, "Dance" | -7.8 | -0.5 | -20.0 | -13.5 | 0.86 | -11.2 |
| Karish, "Drowning" | -7.1 | +1.3 | -23.4 | -13.9 | 0.18 | -1.5 |
| Sepehr, "Delicate Senses" | -11.7 | -0.2 | -28.6 | -7.0 | 0.75 | -8.3 |
| Konduku, "Zelve" | -9.3 | +0.3 | -34.1 | -8.3 | 0.56 | -5.4 |

Targets:
- Bed level under the mix: the 8–16 kHz share of energy in the five tracks sits between -20 and -34 dB [R]. A hiss bed should sit at or below the bottom of that range on its own. Target: -30 to -40 dB below the mix in the 8–16 kHz band. Status: inference from [R]; no source gives a hiss level.
- Ghost behaviour: one track (Dax J) keeps its 8–16 kHz energy within 1.4 dB of its loud sections. The other four drop by 7 to 14 dB in their quietest frames [R]. Target: a bed that stays audible in breaks, at about -10 dB relative to the loud sections in the 8–16 kHz band. Status: inference from [R] (one track says it can be a continuous bed; four say it is mostly mix content).
- Stereo: hiss-like HF content decorrelates to correlation 0.2 in Karish, while the others sit at 0.56 to 0.87 [R]. Target: place the bed with a stereo correlation of 0.3 or lower if it is meant to read as wide, or near mono if it is meant to be a centre ghost. Status: inference.
- Loudness of the whole track for context: -7.1 to -11.7 LUFS integrated, -0.0 to +1.3 dBTP [R]. The bed target is relative to this, not to a fixed dBFS value.
- Level in dBFS of the bed itself: not measured. Do not set it from a dBFS number. Set it by ear against the kick and bass, and check the 8–16 kHz share on the bounce.

### 1(c) Mapping to the Tonverk

Where the device can put a bed:
- Factory sample route. The factory catalogue lists these noise-like sources (exact paths from `docs/data/factory-catalogue.csv`):
  - Drum set `Elektron/Tonverk Factory Library/2-Drum Sets/3-Utility Drums/Record Crackles/Recordcrackles.eldrum`.
  - Drum set `Elektron/Tonverk Factory Library/2-Drum Sets/1-Synthetic Drums/Analog Noise/AnalogNoise.eldrum`.
  - Drum set `Elektron/Tonverk Factory Library/2-Drum Sets/1-Synthetic Drums/12 Bit Vinyl/12BitVinyl.eldrum`.
  - Single sample `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/2-Snares/2-Processed/SD Noise hi.wav` (1.654 s, mono).
  - Single sample `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/2-Snares/2-Processed/SD Noise low.wav` (1.364 s, mono).
  - Single sample `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/2-Snares/2-Processed/SD Digital Crackle.wav` (1.875 s, stereo).
  - Single sample `Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/3-Hihats/1-Natural/HH Vinyl.wav` (0.191 s, mono).
  - Multi-sample `Elektron/Tonverk Factory Library/1-Multi-sampled Instruments/3-Acoustic Hybrid/Leo Tape/Leo Tape.elmulti` (zone 26.131 s, stereo) for a long tape bed.
  - Multi-sample `Elektron/Tonverk Factory Library/1-Multi-sampled Instruments/1-Polyphonic Synths/The Wind/The Wind.elmulti` (zone 10.947 s, stereo).
  - Multi-sample `Elektron/Tonverk Factory Library/1-Multi-sampled Instruments/1-Polyphonic Synths/Noise RR/Noise RR.elmulti` (zone 3.085 s, mono).
  Status: the catalogue gives length and channels only. Their level and spectrum are not measured yet.
- Subtracks or a single audio track playing a looped bed. Subtracks machines take a sample per subtrack [M, p. 88 A.2.3]. A bed on its own track can be level-set with VOL and panned with PAN [M, p. 59, line 3273]. PAN is bipolar with L64 to R63 [M, p. 59].
- Warble. The Warble effect adds its own noise through N.LEV, with N.HPF to high-pass it, and the manual says that "the noise level is not affected by the MIX setting" [M, A.3.20, p. 114]. Use N.LEV for the bed only if you want the noise to stay under the mix regardless of MIX. Inference: the noise is present whenever the effect is on, so keep N.LEV low until measured.
- Dirtshaper NOIS. NOIS ring-modulates noise with the distorted input; N.FRQ and N.RES shape it [M, A.3.7, p. 105]. This colours the sound rather than adding a separate bed. Do not use it as a hiss bed.
- Degrader. BR (bit reduction, 16 to 1 bits), OVER and SRR (sample-rate reduction) [M, A.3.6, pp. 103–104]. Useful for the crackly, lo-fi character in [S2], on a hat or a chord rather than a bed.
- Sends. Each track has a send level set on the FX page 1 [M, line 3295, and section 14, p. 67]. Send 2 is Saturator Delay [H; manual A.3.17 at p. 111 gives TIME in 128th notes, so a dotted eighth is TIME 24 per the table]. Use Send 1 or Send 2 to let the bed sit in the echo, not on the dry track.
- Handbook claim, not verified against the manual: "drive on a hat turns into hiss" and OVER 0 for hats [H]. The manual defines OVER as the overdrive and clipping amount into the filter [M, p. 59, line 3279], so the claim is plausible but not confirmed.

Suggested first test (inference, to be auditioned by the user): a Subtracks or single track with `Recordcrackles` or `SD Noise hi` at a low VOL, sent to Send 2 for the echo, measured with the 8–16 kHz test in 1(b). Check the bed at -30 to -40 dB in that band against the mix.

### 1 Sources used
[S1], [S2], [S3], [S4], [S5], [S6] (not fetched), [S7] (not fetched), [M], [H], [R].

## 2. Organic sound

### 2(a) What the literature says

- Analogue character as a deliberate choice. Henke calls the PPG "the perfect mix of digital grittiness and analogue filtering" and says he "cannot get tired of its sound" [S5]. He describes a "linear continuum" whose slight changes over time define a track's shape, from a 2006 Vague Terrain interview (search snippet only, not fetched). He describes treating old machines' limitations and dirt as character, not flaws, in a 2016 interview about VLSI (search snippet only, not fetched).
- Hitchell says the Echospace sound was made with "analog sequencers, a wide range of analog-based effects, vintage samplers", and that the group "refused to incorporate a computer into the production process" [S4]. The choice is a stated rule of method, not a sound target.
- Organic method by others. Moeller (Echologist) says the gears in his studio dictated the direction of "Storming Heaven", after an eight-month build of a hand-built modular synth [S11, snippet only]. Ernestus is reported as treating rhythms with repeated echo and filtering rather than programming them clean [S9, snippet only]. Both are process descriptions without numbers.
- Manual mixing. Finlayson writes that von Oswald insisted on mixing "all mixing manually, hands on faders", and that the "distinctive manual mixing technique" breathes life into each permutation [S3, the writer's account]. The Red Bull lecture reportedly says many producers touch the faders too much [S6, snippet only]. Inference: fader movement is part of the organic sound, and the target is that level changes come from the hand, not from a quantised automation lane.
- Saturation as part of the mix bus. Esen's breakdown keeps a Drum Buss active while producing the rest, "because its saturation shapes the sound" [S2]. The article gives no numeric saturation amount beyond Drum Buss settings (Boom 8% around 37 Hz, Damp about 8.5 kHz).
- Drift and irregularity. No primary source in this session gave a cents or milliseconds figure for dub techno drift, pitch wobble or swing. Inference: drift is a design choice made by hand, not a fixed number.

### 2(b) Measurable production targets

These are the best figures found. Most are device settings or manual ranges, not measured in the references.

| Target | Value | Basis |
|---|---|---|
| Swing | 50% (straight) to 80% | Manual range, p. 29 [M, line 1547]. Default 50%. |
| Trig velocity steps | Trig 1 = 8 up to Trig 16 = 127, steps of 8 | Manual, trig velocity table [M, lines 1739–1749]. |
| Velocity variation for a ghost hit | Inference: 16 to 40 velocity units below the main hits, i.e. trig VEL about 2 to 5 steps of 8 down | Steps from the manual table [M, lines 1739–1749]; VELOCITY RANDOMIZE on a track [M, p. 42]. The range itself is not sourced. |
| Velocity to volume curve | LOG or LIN for multi-velocity sampling; OFF for performance | Manual [M, p. 53 (11.4.1); line 4119 points to it]. |
| Micro timing | Offset per trig, adjustable; the increment is not given | Manual [M, p. 42, 10.5]. |
| Amp overdrive (OVER) | 0 to 127; 0 means none | Manual definition [M, p. 59, line 3279]. The amount is not given in the manual. |
| Warble speed | 0 means random | Manual [M, A.3.20, p. 114]. |
| Warble depth and noise | DEPTH, N.LEV, N.HPF, STEREO, MIX | Manual [M, A.3.20, p. 114]. No numeric range given for pitch depth in cents. |
| Saturator Delay time | TIME 24 is a dotted eighth (1/8.); 32 is a quarter | Manual [M, A.3.17, p. 111]. |
| Filter movement (dub chord) | Bandpass, 12 dB slope, cutoff about 450 Hz, resonance slightly up, LFO amount about 10 at a slow rate | Esen [S2], in Ableton Live. Inference for the Tonverk. |
| Tempo | 145 BPM, no swing (tutorial) | [S2]. The user's project is 126 to 128 [H]. |

Saturation amount, drift in cents and ms, and timing jitter in ms: no numeric target found in the sources. Inference for a starting point, to be checked by ear and by measuring a bounce: drum saturation small enough that the 40 to 200 Hz envelope keeps its attack within 1 to 2 ms of the dry version; timing offset on hats of plus or minus 5 to 15 ms, no more.

### 2(c) Mapping to the Tonverk

- Swing and micro timing give the groove its drift. Use SWING (p. 29) for the whole pattern and micro timing (p. 42) only on hats, shakers and ghost notes, so the kick stays on the grid. The manual gives no millisecond value for the micro timing steps, so measure one step on a bounce before you set a target.
- Velocity. Use the trig VEL steps (lines 1739–1749) or VELOCITY RANDOMIZE (p. 42). VELOCITY MOD (p. 52) can send incoming velocity to a parameter such as filter cutoff. VELOCITY TO VOL (p. 53) is a preset setting, not a sequencer setting; it applies to MIDI keyboard playing only.
- Saturation. Amp OVER (p. 59) and the Dirtshaper DRV (p. 105) are the two Tonverk saturation controls in the track path. Degrader OVER (A.3.6, pp. 103–104) is a third. Inference: keep OVER at 0 on hats and use DRV only on the bus.
- Filter movement. The Multimode and base-width filters have envelopes and LFOs (manual sections 11 and A.3). The Esen recipe (bandpass, 12 dB slope, slow LFO) maps to the base-width filter. Confirm the slope and mode in the manual before use.
- Mixing by hand. Use the track VOL and send levels as performance moves, not as a quantised lane, when the aim is von Oswald-style fader work [S3].
- Analogue and warble character. Warble (p. 114) gives tape-style wow, flutter and a noise bed in one effect. Its noise level is not controlled by MIX [M, p. 114], so set N.LEV before the MIX.

### 2 Sources used
[S2], [S3], [S4], [S5], [S6] (not fetched), [M], [H], [R] (not used for drift numbers).

Additional sources (search snippets only, not fetched):
- [S8] The Wire 236, October 2003, Rhythm and Sound interview. https://teletype.in/@alxpsr/rhythmnsoundwire
- [S9] The Wire 312, February 2010, Mark Ernestus interview. https://teletype.in/@alxpsr/markernestusthewire2010
- [S10] Black Rhino Radio, "Mark Ernestus: Crossing Borders and Decades". https://blackrhinoradio.com/explore/article/mark-ernestus-crossing-borders-decades
- [S11] Inverted Audio, "Echologist on Storming Heaven". https://inverted-audio.com/feature/echologist-on-storming-heaven/
- [S12] Pheek's Mixdown and Mastering, "Pheek's Guide To Making Dub Techno". https://audioservices.studio/production/pheeks-dub-techno-making-guide

## Still unread

- Section 1(a): Full text of Fisher [S1] (PDF not readable here). Full RBMA lecture [S6]. Full Wire interviews [S8], [S9]. Chain Reaction label history beyond Wikipedia (not read). The Quietus Basic Channel interview beyond the Finlayson article [S3]. Full Echologist interview [S11].
- Section 1(a): Maurizio and Basic Channel primary interviews (none found). Monolake primary interview (none found).
- Section 1(b): measure the 8–16 kHz band in the factory noise samples listed in 1(c) (level and spectrum). Not measured.
- Section 1(b): a dedicated noise-only test on a bounce from the Tonverk. Not run, and no SD card access was used.
- Section 2(a): Monolake and Henke's Sound on Sound interview (not found; forum mention only). Deepchord full interview (only the Gridface page was read).
- Section 2(b): micro timing increment in ms (manual gives none). Pitch drift in cents for analogue sources (no source found). Saturation amounts measured in the references (not measured).
- Section 2(c): the Tonverk's exact base-width filter slope and mode (confirm in manual section A.3 before use).
- Manual pages 103–104 and 111–112 were read as line ranges only, not as full pages.
