# Musicology B: orphic descent and repetition in dub techno

Status: draft, written by a subagent on 2026-11-02. Every section is UNCONFIRMED until the user checks it. Nothing here has been listened to: all figures are measured from the mix or taken from the sources named.

## 1. Dub Techno as Orphic Experience (UNCONFIRMED)

### 1.1 Reference measurements (verified by script, 2026-11-02)

Method. ffmpeg decodes each file to mono 22.05 kHz. Tempo comes from a kick-band (40–200 Hz) rising-dB onset envelope, detrended over 1 s, autocorrelated and searched over 100–160 BPM. Bars use 4 beats at that tempo. Band levels are mean power per bar, in dB relative to the loudest 8-bar block of the same track (not K-weighted). Loudness is short-term LUFS from ffmpeg `ebur128` (BS.1770, 3 s windows every 100 ms), averaged in power per 8-bar block. Band names: low 20–150 Hz, low-mid 150–800 Hz, mid 800 Hz–4 kHz, high 4–10 kHz. Scripts and per-frame loudness files are in `/tmp/claude-1000/musicology-B/` (`tempo.py`, `sections.py`, `lufs_blocks.py`, `*_S.txt`).

| Track (library folder `Techno/`) | BPM (est.) | Length | Bars at that BPM | Tempo confidence |
|---|---|---|---|---|
| Dax J – Celestial Dub | 138.9 | 326.9 s | 189.2 | Clear peak |
| Planetary Assault Systems – Labyrinth | 133.4 | 331.5 s | 184.3 | Clear peak |
| Rene Wise – Lizard Lurker | 128.4 | 348.7 s | 186.6 | Weak plateau, ±1 BPM at most |

Tempo caution. The first attempt (raw autocorrelation) locked to 70 BPM, a bias toward short lags. The full-band unnormalised run gave 134.25 for Celestial Dub; the kick band gave 138.9. Treat any single tempo as ±2 BPM until a beat grid is checked by ear or a downbeat tracker. Bar phase was not solved: 8-bar blocks start at bar 0 of the file, so block boundaries may be off by a bar.

Short-term loudness, 8-bar blocks (LUFS relative to the loudest block, which sits at −7.1 / −7.9 / −6.2 LUFS absolute):

- Celestial Dub: bars 0–88 between −0.1 and −0.9 dB. Dips: bar 56 −1.5, bar 96 −2.2, bar 104 −1.6. Bars 112–152 within 0.2 dB. Bar 176 −1.0.
- Labyrinth: bar 0 −2.6 (fade-in). Bar 80 −1.5. Every other block within 0.7 dB.
- Lizard Lurker: bar 0 −0.4. Bar 88 −2.5. Bar 96 −1.4. Every other block within 0.6 dB.

Band levels, 8-bar blocks (dB relative to the loudest block by band-power):

Dax J – Celestial Dub (138.9 BPM, 189 bars):
- Bars 0–88: full mix within 1.1 dB of the loudest block. The mid band (800 Hz–4 kHz) rises from −13.8 dB at bar 0 to −10.0 dB at bar 32 and stays there. Low-mid stays near −11.5 to −12.5 dB.
- Bar 56 and bars 96–104 are the two dips. The low band falls to −5.2 (bar 56), −5.9 (bar 96) and −4.6 (bar 104). The full mix falls to −2.7, −3.8 and −2.7 dB.
- Bars 112–168: full mix back to within 0.2 dB. High band steady at −15 to −16 dB across the whole track.
- Bars 176–189: mid falls to −17.1 dB and high to −16.4 dB (thinning).
- Novelty peaks (bar, dB change over 4 bars): 31 (6.9), 62 (12.5), 94 (8.8), 109 (14.9), 172 (7.2), 184 (8.7).

Planetary Assault Systems – Labyrinth (133.4 BPM, 184 bars):
- Bar 0: quietest block. Low −3.3, low-mid −13.6, mid −19.9, high −21.4 dB; full −2.8.
- Bars 8–72: low band within 1.5 dB of the loudest block; low-mid steady at −11 to −12 dB; mid around −18 to −20 dB.
- Bar 80: the only dip. Low band −3.0, low-mid −10.4, mid −17.7 dB; full −2.1.
- Bars 152–184: low-mid down about 2 dB (to −13 to −14), mid down about 3 dB (to −21 to −22.5). High band unchanged (about −21 to −22).
- Novelty peaks: bar 4 (23.9, the intro edge), 28 (7.3), 52 (5.0).

Rene Wise – Lizard Lurker (128.4 BPM, 187 bars):
- Bars 0–23: the opening is bass-led. Low band at −0.5 dB, low-mid at −10 dB, mid at −26 dB and high at −32 dB.
- Bars 32–80: mid and high both about −20 dB.
- Bar 88: the main drop. Low band only −3.1 dB, but low-mid falls to −17.6 dB (about 7 dB down), mid to −19.4 dB, high to −28.7 dB. So the body of the sound (150–800 Hz) leaves while the low band stays near the kick level.
- Bars 104–152: back to the full mix (within 0.2 dB), mid and high at −19 to −24 dB.
- Bars 176–187: high falls to −30.5 dB at the tail.
- Novelty peaks: 85 (21.7), 101 (19.4), 155 (12.8), 31 (8.5), 178 (6.1).

Reading across the three tracks. Each has its deepest dip between bars 56 and 104 (about 30–60% into the track, using 189, 184 and 187 bars). Each dip lasts one or two 8-bar blocks. Each returns to within 0.2 dB of the loudest block in the next block. Each ends in a thinning tail of 8 to 16 bars. The element that leaves differs: the low band (Celestial), the low-mid body (Lizard) or the mid band (Labyrinth tail). This is three tracks, not a corpus. The claims hold for these tracks only.

### 1.2 What the literature says (sources read or snippet-checked, 2026-11-02)

Read in full (fetched text):

- L1. Basic Channel was founded in 1993 in Berlin by Moritz von Oswald and Mark Ernestus. The article says the incorporation of delay effects inspired by dub reggae "helped to define the nascent dub techno scene". Source: https://en.wikipedia.org/wiki/Basic_Channel (fetched 2026-11-02, secondary).
- L2. Dub techno merges dub's echo-heavy production with techno's minimal structure. Delay and reverb are applied to percussive and melodic elements "creating a sense of space and depth". Structure is minimal with sparse chords and subtle changes that build over time. Source: https://en.wikipedia.org/wiki/Dub_techno (fetched 2026-11-02, secondary). The same article gives a tempo of 110–125 BPM. That conflicts with the three measured tracks (128–139 BPM). I did not verify the tempo figure against a primary source. Our measurements are the better guide for this project.
- L3. Chain Reaction is an offshoot of Basic Channel (fetched Basic Channel article). The founding date was not in the fetched text.
- L4. Garcia, "On and On: Repetition as Process and Pleasure in Electronic Dance Music", Music Theory Online 11(4), 2005. Quoted in section 2; used here for the claim that a long process is itself a source of pleasure. Source: https://www.mtosmt.org/issues/mto.05.11.4/mto.05.11.4.garcia.html (fetched).
- L5. Butler, "Turning the Beat Around", Music Theory Online 7(6), 2001, reads the layering of EDM with long persistent patterns as encouraging listeners to follow individual layers. Source: https://www.mtosmt.org/issues/mto.01.7.6/mto.01.7.6.butler.html (fetched). Relevant here because a dip that removes one layer lets the others be heard alone.

Search snippet only (not read in full, weight accordingly):

- L6. Moritz von Oswald, Red Bull Music Academy lecture: his dub work has "more room in it" than the earlier Basic Channel records. Snippet, https://www.redbullmusicacademy.com/lectures/moritz-von-oswald-early-morning-freestyles/. The snippet did not give the full sentence.
- L7. The Wire, 2003 interview (copy on Teletype): Basic Channel tracks add "cavernous spaces and overlapping rhythms" to basic beats. Snippet, https://teletype.in/@alxpsr/rhythmnsoundwire. Not checked against The Wire itself.
- L8. Mark Fisher, Ghosts of My Life (2014), uses Berardi's phrase "the slow cancellation of the future". Snippet only, from a search result; the book was not read. Fisher's essay "The Metaphysics of Crackle" is tagged dub and texture in a search snippet. Not read.
- L9. Butler, Unlocking the Groove (Indiana University Press, 2006), is the book on rhythm, metre and musical design in EDM. Publisher and Google Books pages only; the book was not read.

No source found:

- No source applies the Orpheus or descent frame to dub techno. The search returned only general Orpheus material (katabasis: "a going down"; the rule that Orpheus must not look back until he has left the underworld; his song moves the rulers of the dead). Source for those points: secondary web pages (talesfromtheenchantedforest.com, thecollector.com), snippet only. Treat the frame as my interpretation (label: inference).
- Notes on "depth" from a Japanese column (monumental-movement.jp) and a Vice guide were search snippets only. Not used as evidence.

### 1.3 Production targets (measured from the three tracks; the first column is the target)

| Target | Value | Basis |
|---|---|---|
| Total length | 180–190 bars (5.5–5.8 min at 128–139 BPM) | Measured, 3 tracks |
| Opening (bass-led, before the first full build) | 8–24 bars | Measured: first novelty peaks at bars 4 to 8, 23 to 32 |
| Main section length | 16 or 32 bars, with 8-bar transitions | Measured: boundaries at about 15–17, 23–24 and 31–32 bars apart. Inference for the 8-bar transitions |
| First deep break | between 30% and 60% of the track (bar 56 to 104 of ~185) | Measured, 3 tracks |
| Break depth (low band) | −3 to −6 dB below the loudest block | Measured: −3.0, −3.1, −4.6 to −5.9 |
| Break depth (full mix) | −2 to −4 dB; never silence | Measured: −2.1, −2.7, −2.8, −3.8 |
| Break length | 8 bars (one block) or 16 bars (two blocks) | Measured: 8 and 16 |
| Return | full mix within 0.2 dB of the loudest block in the block after the break | Measured, all 3 tracks |
| Thinning tail | 8 to 16 bars; mid or high band down 2 to 5 dB | Measured: Celestial 176–189 (mid −17), Labyrinth 152–184 (mid −3) |
| Relative LUFS curve | within about 3 dB of the loudest block across the track; breaks at −1.5 to −2.5 LUFS | Measured: quietest block −2.2, −2.6, −2.5 dB |
| Element that leaves in a break | low band (kick and sub) or the low-mid body; not every element at once | Measured: Celestial (low), Lizard (low-mid), Labyrinth (low-mid, mild) |

Caveat: these numbers come from three tracks with a single loudness meter and a 8-bar grid whose phase is unknown. A reviewer should treat them as a starting range, not a rule.

### 1.4 Mapping to the Tonverk (what the spec can write, what needs the device)

Manual references are to `references/manual/tonverk-manual-os1.4.1.txt`, with the printed page number. The spec format is `docs/project-spec.md`.

- Pattern length and change: the sequencer holds up to 256 steps across 16 pages of 16 steps (p. 43, lines 2375–2376). CHANGE sets how long a pattern plays before the next one, in steps (p. 44, lines 2431–2437). Base resolution is 16th notes (SPEED 2 gives 32nd notes, p. 44, line 2429), so 16 steps is one bar in 4/4. This is an inference from that line, not a stated fact. CHANGE 64 is four bars. A 16-bar section needs CHANGE 256 or four chained 4-bar patterns; a 32-bar section needs two 16-bar patterns in a chain.
  - Spec: `change`, `steps`, `[[patterns]]` and `chain` express this (`docs/project-spec.md`, top level, `[[patterns]]`).
- Chain: up to 64 patterns, Sequential transition only (p. 38, lines 2101–2116; transition mode p. 39). Spec: `chain` (plan file only; the device does not store chains, per `docs/project-spec.md`).
- Element in and out per section: trigs are per pattern, so a break is a pattern with the low-band trigs removed. Mute mode mutes tracks live (p. 32, lines 1697–1700). Spec: express the break as a pattern with fewer trigs on T1 (kick) and T5 (bass). Device: mute mode for a live drop.
- Track level per section: `lev` per track and per pattern kit (`docs/project-spec.md`, `[patterns.tracks.N]`). Track level is the AMP volume, an LFO destination (Appendix B, p. 116, lines 6372–6373: "AMP: Volume", "AMP: Pan").
- Sends for the tail and the return: `snd1`–`snd3` per pattern (spec). Send amounts are also LFO destinations (Appendix B, p. 116, line 6400: "Routing: Send 1 Amount", and the Send 2 and 3 lines beside it).
- Filter sweep for the descent: the FILTER page 1 knob A is an LFO destination (SRC machine dependent, Appendix B, p. 115, line 6345). Not in the spec format. Device: set the LFO on MOD page 1 (p. 60, SPD and MULT; the manual suggests 8, 16 or 32 "to sync the LFO to straight beats", line 3350), or p-lock the FREQ value (p. 29 for FREQ; p. 44 for p-locks, `10.10.1`).
- Delay feedback for the backward glance: Daisy Delay FDBK (p. 104, line 5711) and Saturator Delay feedback (p. 112, line 6192). The FX knob is machine dependent and an LFO destination (p. 116, line 6382). Not in the spec format. Device only.
- Micro timing (p. 42, `10.5`): pulls a trig ahead or behind the grid. Not in the spec format. Device only.
- Song rows: each row has a pattern, play count, length, tempo and mute (p. 47–48, line 2684 onward: ROW PLAY COUNT, ROW LENGTH, ROW MUTE). The spec has no song-row key (`docs/project-spec.md` says song rows are not decoded). This is the route for a long, scripted descent once decoded.

What the spec can express now: section lengths, the chain, element in and out per pattern, levels and sends per pattern. What needs the device: any movement during a pattern (filter, feedback, pan, micro timing), and any song-row arrangement. So the descent and the return can be written as a pattern chain; the glow of the filter and the echo tail is a device job.

## 2. Repetition in Electronic Music (UNCONFIRMED)

### 2.1 What the literature says

Read in full (fetched text):

- R1. Garcia, "On and On: Repetition as Process and Pleasure in Electronic Dance Music", Music Theory Online 11(4), 2005. Quotes, with the paragraph numbers the fetch returned: repetition "functions as a sort of process, structuring activity in a manner that optimizes opportunities to exercise mastery of listening/dancing" [3.6]; "repetition is not beyond the pleasure principle, but a prime bearer of process pleasure" [3.6]; "prolonging the process pleasure of an ever-changing same" [5.2]; "looping is the practice of layering, adding and subtracting loops" [3.9]; a frequency profile that "shifts gradually upward and downward over a period of 4 measures of 4 quarter notes or every 16 beats" [5.3]. Garcia also argues against Freud's account of repetition. Source: https://www.mtosmt.org/issues/mto.05.11.4/mto.05.11.4.garcia.html
- R2. Butler, "Turning the Beat Around", Music Theory Online 7(6), 2001. Layering with "persistent repetition of rhythmic patterns over long spans of time" "encourages the listener to attend to the periodicities of individual layers". Metric ambiguity "often plays a crucial role in the creation of musical interest" in repetitive music such as EDM. In "Moaner" the patterns "repeat almost constantly throughout the length of the song" (about 7½ minutes). In "Cups" a new synthesiser pattern appears "after the first eight bars of the drumbeat". Source: https://www.mtosmt.org/issues/mto.01.7.6/mto.01.7.6.butler.html
- R3. Dub techno, Wikipedia (fetched): minimal structure with sparse chords and "subtle changes that build over time"; multiple versions or remixes of the same track are often released. Secondary source: https://en.wikipedia.org/wiki/Dub_techno

Search snippet only (weight accordingly):

- R4. Dancecult 13(1), pp. 2–21 (snippet): citing Butler 2014, EDM sidesteps the timing variation of performed music, so exact repetition is a deliberate choice, and it can be valued for its own sake. Author not verified. https://dj.dancecult.net/index.php/dancecult/article/download/1201/1013/
- R5. Ethan Hein's review of Björk's Medúlla (snippet): the loop is the fundamental unit of electronic popular music. https://ethanhein.substack.com/p/looping-and-stasis-in-medulla

Not read: Garcia's 2023 book on dancefloor affect, and Butler's 2006 book (see Still unread).

### 2.2 Production targets (measured, with the first column as the target)

Method: the change points come from the section script (`sections.py`): a 4-bar-window novelty over four bands. Only changes above 5 dB are counted as "big". Gaps are between consecutive big changes on the same track. Source tracks are the three in section 1.1.

| Target | Value | Basis |
|---|---|---|
| Bars before a main change | 16 or 32 (median about 24 in these tracks) | Measured gaps between big changes: 12, 15, 16, 23, 24, 24, 31, 32, 54, 54, 63 bars (11 gaps) |
| Bars before a small change (fills, variation) | 4 to 8 bars, 2 to 5 dB | Measured: small novelty peaks (2 to 5 dB) at bars 8, 13, 19, 23, 75, 128, 142, 161 |
| Longest held state | 54 to 63 bars with no big change | Measured: Celestial Dub bars 109–172; Lizard Lurker 31–85 is 54 bars |
| Which parameter moves | Element in and out is measurable (band steps of 3 to 7 dB). Filter cutoff and delay feedback are not measurable from the stereo mix | Measured: Lizard bar 88 low-mid −7 dB step; Celestial high band flat at −15 to −16.5 dB (no clear filter move at 8-bar resolution). Inference for the rest |
| Track length | 180–190 bars; 5.5–5.8 min | Measured, 3 tracks. Butler's "Moaner" about 7½ min (R2) |
| Tempo | 128–139 BPM measured | Measured, 3 tracks. The Wikipedia figure of 110–125 BPM (R3) disagrees and is unverified |
| Micro-variation | a polymeter or a long phase drift, not a new pattern | Inference from R1 [5.3] (the 16-beat frequency-profile shift) and the manual's track-length options (section 2.3) |

No big change falls at 4 or 8 bars in these tracks: the smallest big gap is 12 bars (Celestial Dub, bars 172 to 184). Fills at 4 and 8 bars appear only as small changes (2 to 5 dB).

### 2.3 Mapping to the Tonverk (what the spec can write, what needs the device)

Manual references are to `references/manual/tonverk-manual-os1.4.1.txt`, with the printed page number.

- Bars before a change (CHANGE): CHANGE is in steps (p. 44, lines 2431–2437). Base resolution is 16th notes (p. 44, line 2429), so CHANGE 32 is two bars, 64 is four, 128 is eight and 256 is sixteen (inference from the 16th base). The sequencer holds up to 256 steps (p. 43, line 2375). A 32-bar section is two chained 16-bar patterns (p. 38).
  - Spec: `change`, `steps`, `[[patterns]]`, `chain` (`docs/project-spec.md`).
- Slow change without new trigs: track length and speed differ from the pattern in PER TRACK mode (p. 43, lines 2372–2384; p. 44 lines 2405–2420). A track of 15 steps against a 16-step pattern drifts one step every bar. This is inference for the drift; the manual describes the setting, not the musical effect.
  - Spec: `length` on `[patterns.tracks.N]` (`docs/project-spec.md`), so this is expressible.
- Variation every second or third pass: trig conditions A:B (p. 45, line 2507): "1:2" plays on the first and third pass. Spec: not expressed. Device.
- Micro timing (p. 42, section 10.5). Spec: not expressed. Device.
- Filter cutoff over a section: FILTER FREQ (p. 29, line 1571), and FILTER page 1 knob A is an LFO destination (Appendix B, p. 115, line 6345). Spec: not expressed. Device: an LFO on MOD page 1 (p. 60; the manual suggests SPD 8, 16 or 32 "to sync the LFO to straight beats", line 3350), or p-locks (p. 44).
- Send levels per section: `snd1`–`snd3` per pattern (spec; send knob, p. 59 line 3302). Send amounts are LFO destinations (Appendix B, p. 116, line 6400). Spec: expressible per pattern; LFO: device.
- Delay feedback for the return: Daisy Delay FDBK (p. 104, line 5711) and Saturator Delay feedback (p. 112, line 6192). These are FX knobs, which are LFO destinations (p. 116, line 6382). Spec: not expressed. Device only.
- Element in and out: trigs per pattern (spec); MUTE mode (p. 32, lines 1697–1700); song row mute (p. 48, line 2684 onward). The AMP volume is an LFO destination (p. 116, lines 6372–6373).
- Song rows (ROW PLAY COUNT, ROW LENGTH, ROW MUTE): p. 47–48. Spec: not decoded (`docs/project-spec.md`).

What the spec can express now: pattern lengths, chains, element in and out per pattern, sends and levels per pattern, and polymetric track lengths (the drift). What needs the device: any change during a pattern (filter, feedback, pan), trig conditions, micro timing and song rows.

## Still unread

- Section 2 literature beyond the two MTO essays: Dancecult vol. 13(1) pp. 2–21 (search snippet quotes Butler 2014 on "exact repetition"; author not verified), Hein on the loop as the basic unit of electronic popular music (snippet only), and Butler 2006 (book, not read).
- Section 2 measurements: filter cutoff and delay feedback cannot be read from the stereo mix without stems or a p-lock readback. The 4–10 kHz band (the best proxy for a filter move) is flat at −15 to −16.5 dB across Celestial Dub (not decided whether that is a filter or just a steady hat level).
- Fisher and the Orpheus frame: sources snippet-only; the descent frame is my inference and needs the user's view.
- The 110–125 BPM figure from the Dub techno article: not checked against a primary source.
- Dub techno Chain Reaction founding date: not in the fetched text.
- Tonverk: the manual's LFO SPD sync note (p. 60) does not say what one LFO cycle is in bars; a device test is needed.
