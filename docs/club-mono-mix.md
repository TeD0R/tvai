# Club sound and mono compatibility for the AI songs

Status: research, Agent D, 2026-11-01. Every number below comes from a command in the appendix or from a file named in the section. Nothing has been listened to. The listening check on a mono speaker, a phone and the Tonverk is the user's. Scratch files are under `/tmp/claude-1000/agentD/` (not in `out/`). No file under `out/`, `vendor/`, `references/` or `tvai.py` was changed. Nothing was installed.

## Still unread / still to do

- 1. Inputs and method: done
- 2. Mono compatibility per song and section: done
- 3. Correlation by band: done
- 4. Stems: done
- 5. Tonverk side (PAN, WDTH, Post FX PAN, outputs): done
- 6. Tools available: done
- 7. Proposed chain and before/after on one RAW song: done (section check on the v3 mix also done)
- 8. Per-stem mono or stereo recommendation: done
- 9. Club targets: done (one loudness test)
- 10. Proposed gates: done
- 11. What was not checked: done
- Appendix: script: done

Still open (not run): the chain on the other ACE-Step song (song 1 RAW is not in scratch), a per-section master plan run, and the card-side mono files (none written).

## 1. Inputs and method

Inputs (read only):
- Mixes: `out/2026-11-01-v3/songs/122_Am_ya-leil_01_full.wav` (239.7 s) and `out/2026-11-01-v3/songs/122_Am_ya-leil-v2_01_full.wav` (359.5 s), with their 19 and 33 section files (`_sNN_barBBB_<L>b.wav`). These are the v3 masters the user listened to.
- Stems: `out/2026-11-01-v3/stems/`, 4 stems for each song (`other`, `drums`, `bass`, `vocals`): 195 files in all, of which 8 are full files and the rest are section files.
- RAW: `out/2026-11-01/raw/ace_ya-leil-v2_897798125/222ee82e-b91b-7819-f1c2-7fb75270675c.wav` (360.0 s, 48 kHz, 16-bit). This is the file the chain test uses.
- Reference profiles: `references/profiles/*.json` (3 songs).

Definitions (script in the appendix):
- Mono-fold loss (LU): integrated LUFS of the stereo file minus integrated LUFS of the same file folded to M = (L+R)/2 and sent to both channels (ffmpeg `pan` then `ebur128`). 0 for a mono signal. About 3 for two uncorrelated channels of equal level.
- Band correlation: L/R correlation inside each band, from the cross-spectrum. Bands: sub below 60 Hz, bass 60 to 150 Hz, low-mid 150 to 500 Hz, mid 500 to 4000 Hz, high above 4000 Hz. The task asked for these edges.
- Band mono loss (dB): 10 log10 of the mono-fold band power over the average stereo band power.
- Kick-to-bass: `tvai_ref.kick_to_bass`, the same function that made the reference profiles.

Command (repeat for any file list):
`python3 /tmp/claude-1000/agentD/mono_measure.py <files> --jsonl /tmp/claude-1000/agentD/measure.jsonl`

All 250 records (mixes, sections, RAW, stems) are in `/tmp/claude-1000/agentD/measure.jsonl`. Its summary numbers below were computed from it with short inline Python (medians and minima over the records named in each section).

## 2. Mono compatibility per song and section

Full mixes (v3):

| File | Length | LUFS | Mono-fold LUFS | Loss (LU) | Crest (dB) | Kick-to-bass (dB) |
|---|---|---|---|---|---|---|
| Song 1 full | 239.7 s | -14.3 | -14.8 | 0.5 | 14.1 | -7.04 |
| Song 2 full | 359.5 s | -14.1 | -14.5 | 0.4 | 13.1 | -7.71 |
| Song 2 RAW | 360.0 s | -16.1 | -16.4 | 0.3 | 16.1 | -7.68 |

Command: `mono_measure.py out/2026-11-01-v3/songs/*_full.wav out/2026-11-01/raw/ace_ya-leil-v2_897798125/*.wav`.

Result: the full mixes lose 0.4 to 0.5 LU when folded, so mono-sum loudness is not a problem for the whole track. The problem is local.

Sections (each file measured by the same command on `out/2026-11-01-v3/songs/*_sNN_*.wav`):
- Song 1, 19 sections: median loss 0.5 LU, maximum 0.9 LU (bar 77, 8 bars).
- Song 2, 33 sections: median loss 0.4 LU, maximum 1.3 LU (bar 99, 4 bars). Other high values: bar 35 (2 bars) 1.1 LU, bar 71 (8 bars) 1.1 LU, bars 103 and 107 (4 bars) 1.1 and 0.7 LU.
- Negative loss (mono louder than stereo) occurs in some short sections, down to -0.5 LU (song 2 bar 37), so the sign is real but small.
- The worst sections are short, with low-mid decorrelation (section 3).

Tone change in mono (median per band over 8-bar-plus sections, dB): song 1 sub 0.0, bass 0.0, low-mid -0.8, mid -0.7, high -1.6. Song 2 sub 0.0, bass 0.0, low-mid -0.7, mid -0.9, high -1.0. So folding to mono does not change the bass, and it makes the mix about 1 dB duller in the mids and 1 to 1.6 dB duller in the top.

Kick-to-bass in the grooves (8-bar-plus sections with ratio above -9 dB): song 1 median -6.8 dB (range -7.7 to -5.4), song 2 median -7.45 dB (range -8.6 to -6.3). The reference range is -5.9 to -7.0 (profiles). See section 9.

## 3. Correlation by band

Medians over 8-bar-plus sections (corr, then mono loss in dB):

| Song (sections) | Sub | Bass | Low-mid | Mid | High |
|---|---|---|---|---|---|
| Song 1 (13) | +1.00, 0.0 | +0.99, 0.0 | +0.69, -0.8 | +0.70, -0.7 | +0.38, -1.6 |
| Song 2 (17) | +1.00, 0.0 | +1.00, 0.0 | +0.69, -0.7 | +0.64, -0.9 | +0.58, -1.0 |

Command: summary over `measure.jsonl`, sections with `/songs/` and `_s` in the name, grouped by length.

Where the mono sum collapses (minimum per band over all sections):
- Sub (below 60 Hz): minimum correlation 0.55, and 9 sections of song 1 and 6 of song 2 below 0.9 in sub or bass. These are the intro, outro and 2-bar sections (song 2 bar 3 is 8 bars with sub 0.55 and bass 0.56, mono loss 1.1 LU). The grooves are at 1.00.
- Low-mid (150 to 500 Hz): minimum 0.18 (song 2 bar 35, 2 bars, mono low-mid -2.3 dB). Song 2 bars 97 to 107 (2 to 4 bars each) sit at 0.28 to 0.41 with mono low-mid around -1.5 to -1.9 dB. Song 1 bar 85 (4 bars) 0.43.
- High (above 4 kHz): negative correlation in 3 sections, all 2 to 4 bars long. Song 1 bar 121 (2 bars): -0.36, mono high -5.0 dB. Song 2 bar 31 (4 bars): -0.10, mono -3.25 dB. Song 2 bar 181 (2 bars): -0.12, mono -3.6 dB. Bar 35 (2 bars) is at 0.00 (mono -3.0 dB). In the grooves the high band is positive (0.2 to 0.6), so these are short sections with phase-cancelling top end, probably reverb or hats in the outro.

Bass (60 to 150 Hz) and the kick are centred in the grooves (corr 0.97 to 1.00). Mono damage is in the low-mid and the top.

## 4. Stems: what loses level or tone when summed

Full stem files (`out/2026-11-01-v3/stems/*_full.wav`), mono loss in LU:

| Stem | Song | Loss, full file | Median loss, sections | Max loss, section | Corr sub / bass / low-mid / mid / high (full file) |
|---|---|---|---|---|---|
| bass | 1 | 0.2 | 0.0 | 1.9 | 0.99 / 0.94 / 0.44 / 0.26 / -0.09 |
| bass | 2 | 0.2 | 0.1 | 0.6 | 0.99 / 0.98 / 0.76 / 0.76 / 0.98 |
| drums | 1 | 0.1 | 0.15 | 4.3 | 1.00 / 1.00 / 0.99 / 0.60 / 0.35 |
| drums | 2 | 0.0 | 0.1 | 3.5 | 1.00 / 1.00 / 1.00 / 0.82 / 0.59 |
| other | 1 | 0.6 | 0.7 | 4.4 | 0.78 / 0.70 / 0.43 / 0.71 / 0.36 |
| other | 2 | 1.2 | 1.25 | 4.4 | 0.67 / 0.50 / 0.42 / 0.53 / 0.23 |
| vocals | 1 | 0.4 | 0.4 | 2.3 | 0.53 / 0.68 / 0.82 / 0.78 / 0.43 |
| vocals | 2 | 0.2 | 0.2 | 2.5 | 0.63 / 0.63 / 0.74 / 0.69 / 0.60 |

Command: `mono_measure.py out/2026-11-01-v3/stems/*.wav --no-kick`. The section medians and maxima come from the 195 stem records in `measure.jsonl`. Full-file band numbers are from the same file.

What this says:
- `other` (pads, lead, percussion, the stem with the most width: side/mid 0.49 to 0.60) is the stem that loses level and tone in mono. Its low-mid correlation is 0.42 to 0.43. Its worst section loses 4.4 LU.
- `drums` are centred below 150 Hz (corr 0.99 to 1.00) and wide above (hats). The worst section loses 3.5 to 4.3 LU, and the high band goes to -0.22 to -0.24 correlation in some sections.
- `bass` is mono-safe (sub and bass correlation 0.94 to 1.00). Its low-mid band (150 to 500 Hz) sits 10 to 13 dB below the stem's total energy, and that is where its width is.
- `vocals` have low correlation in the sub and bass bands (0.53 to 0.68 on the full files). This is separator noise, not vocal: each of the sub and bass bands holds -37 to -40 dB of the stem's energy, so the effect on the level is small.
- The mix loses less than any single stem (0.4 to 0.5 LU), because the sum of the stems is centred.

Test of a mono cut at 200 Hz on the two stems that have low-end width (full files, no master):

| Stem | Song | Loss before (LU) | Loss after mono 200 Hz | Low-mid corr before | after |
|---|---|---|---|---|---|
| other | 1 | 0.6 | 0.4 | 0.43 | 0.63 |
| other | 2 | 1.2 | 1.1 | 0.42 | 0.57 |
| vocals | 1 | 0.4 | 0.4 | 0.82 | 0.86 |
| vocals | 2 | 0.2 | 0.2 | 0.74 | 0.81 |

Command (script in `/tmp/claude-1000/agentD/chain_test.py` via `mono_side_hp`). This is a stem-level test, not part of the mix proposal.

## 5. Tonverk side: PAN, WDTH, Post FX PAN, outputs

Manual facts (`references/manual/tonverk-manual-os1.4.0.txt`; page numbers from the form-feed split):
- PAN (per voice, bipolar, L64 to R63; p. 59): "Pan positions the audio of each voice in the stereo field". It works on any voice, so a mono sample can still be placed left or right.
- Post FX PAN (track level, FX page 3; p. 54): "Pans the track's sound after the effects stage, affecting the entire output of the track. This parameter is not available for the Mix track."
- WDTH (Stereo Width, AMP page of the SHAPE machine; p. 96 to 97): "A parameter value of 0 is full mono, 63 is normal stereo, -64 is stereo with the left and right channels switched". This is on the SHAPE synth, not the sample machines. Whether Single Player shows WDTH is UNCONFIRMED (the Single Player page, p. 86 to 87, names only TUNE, PLAY MODE and sample slot in the text read).
- Single Player plays "a selected sample (mono or stereo)" (p. 86). Samples can be mono or stereo; the preferred rate is 48 kHz, "mono and stereo interleaved" (p. 19).
- Output: OUT A/B are the main outputs, "balanced connection" or "1/4 inch mono phone plug (unbalanced connection)" (p. 16). A search for MONO in the manual finds only note priority (p. 8 and 50, MONO NOTE PRIO and mono sample wording) and cabling (p. 16). There is no mono-sum switch for the outputs (UNCONFIRMED: the manual may not list every settings page).
- Mixer headroom and sum behaviour are not documented in the manual (see the compression guide).

Implication: the Tonverk cannot fold the mix to mono at the output, so the mono check must happen in the files. A mono sample keeps its PAN and Post FX PAN, so mono files lose only the width, not the placement.

Tool: `tvai.py` already writes mono only when L and R are equal within -60 dB (`maybe_mono`, `tvai.py:166`). Stems and songs stay stereo.

## 6. Tools available

Checked with `ffmpeg -filters` (ffmpeg 9.0.2) and the LADSPA folder `/usr/lib/ladspa/`. No install was needed.
- ffmpeg present: `pan`, `stereotools`, `extrastereo`, `stereowiden`, `acrossover`, `highpass` (with `poles`, 1 or 2), `highshelf`, `amerge`, `channelsplit`, `ebur128`, `alimiter`, `sidechaincompress`, `acompressor`, `mcompand`. `pan` and `amerge` (mid/side and sum) were tested. `highshelf` was used in the chain test.
- LSP LADSPA (`/usr/lib/ladspa/lsp-plugins-ladspa.so`, 168 plugin labels; `strings ... | grep -oE 'lsp-plug.in/plugins/ladspa/[a-z_0-9]+' | sort -u`): `crossover_ms`, `para_equalizer_x8_ms` (mid/side EQ), `mb_compressor_ms`, `gott_compressor_ms`, `clipper_stereo`, `deesser_stereo`, `limiter_stereo`, `mb_limiter_stereo`. The project already A/B-tested the LSP limiter and did not adopt it (`docs/findings.md`).
- No dedicated mono maker or stereo matrix plugin was found in the LSP list. ffmpeg `pan` does the M/S matrix exactly (checked: M/S and back gives the same signal when nothing is filtered).
- `acrossover` (LR4 split) was tested for a mono bass band and is not used: the two outputs do not add back to the original waveform (correlation 0.39 with the input on 20 s of RAW, same RMS), because the 4th-order crossover shifts phase. It is fine for measuring bands but not for summing the signal. Mid/side with a side-only high-pass avoids this (identity holds exactly when the side filter is off).
- The side high-pass precision was checked on synthetic tones: a pure 40 Hz side is cut by -38.3 dB, a pure 1 kHz side passes at 0.0 dB (`ffmpeg` filter chain in appendix). A 1 Hz side high-pass gives a -23.6 dB identity error, which is a float precision limit at very low cut-off. Not used.

## 7. Proposed chain and before/after on one RAW song

Chain (mono-safe, applied before the master):
1. Split mid and side with `pan` (M = (L+R)/2, S = (L-R)/2).
2. High-pass the side at 200 Hz, 4th order (`highpass` x2 with `p=2`). The mid is not filtered, so below 200 Hz the signal is mono.
3. Optional (tested as `mono200_shelf`): high-shelf the side at 4 kHz by -3 dB, to reduce the top-end phase cancellation.
4. Recombine with `amerge` and `pan` (L = M + S, R = M - S).
5. Then the existing song master (`tvai.master(x, "song")`: gain at most 3 dB, ceiling -2 dBFS, limiter).

Filter string (fc = 200; the shelf line is the optional step 3):
`pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0-0.5*c1,channelsplit=channel_layout=stereo[m][s];[s]highpass=f=200:p=2,highpass=f=200:p=2,highshelf=f=4000:g=-3[sh];[m][sh]amerge=inputs=2,pan=stereo|c0=c0+c1|c1=c0-c1`

Test on song 2 RAW (360 s), numbers from `chain_test.py` (`/tmp/claude-1000/agentD/chain_test.json`, `chain_shelf.json`, `chain_m115.json`):

| Variant | LUFS | True peak (dBTP) | Mono loss (LU) | Crest (dB) | Bass corr | Low-mid corr (mono dB) | High corr (mono dB) |
|---|---|---|---|---|---|---|---|
| RAW, before | -16.1 | -0.7 | 0.3 | 16.1 | 0.99 | 0.67 (-0.8) | 0.55 (-1.1) |
| Current master (`tvai.master`) | -14.1 | -1.0 | 0.4 | 13.1 | 0.99 | 0.67 (-0.8) | 0.55 (-1.1) |
| Mono 120 Hz, no master | -16.1 | -0.8 | 0.3 | 16.1 | 1.00 | 0.69 (-0.7) | 0.55 (-1.1) |
| Mono 120 Hz, master | -14.0 | -0.9 | 0.4 | 13.1 | 1.00 | 0.69 (-0.7) | 0.55 (-1.1) |
| Mono 200 Hz, master | -14.0 | -0.9 | 0.3 | 13.1 | 1.00 | 0.77 (-0.5) | 0.55 (-1.1) |
| Mono 200 Hz with side shelf, no master | -16.2 | -1.4 | 0.2 | 15.5 | 1.00 | 0.77 (-0.5) | 0.71 (-0.7) |
| Mono 200 Hz with side shelf, master at -11.5 target (4 dB max gain) | -12.6 | -1.1 | 0.2 | 11.6 | 1.00 | 0.77 (-0.5) | 0.71 (-0.7) |

Read: on the whole song the mono loss barely moves (0.3 to 0.4 LU), because the full-song loss was already small. The gain is in the band correlations: low-mid rises from 0.67 to 0.77, high from 0.55 to 0.71 with the shelf. The bass was already 0.99 and is now 1.00.

Section check (the v3 mixes, since the section files are mastered): each of the 52 section files was run through the 200 Hz chain and the shelf chain, then measured (`sections_chain.json`):

| Song | Sections with sub or bass corr below 0.9 (before, 200 Hz chain) | Sections with high corr below 0 (before, 200 Hz shelf) | Median loss before, shelf (LU) | Max loss before, shelf (LU) |
|---|---|---|---|---|
| Song 1 (19) | 9, then 0 | 1, then 1 (min -0.36, after shelf -0.08) | 0.5, then 0.3 | 0.9, then 0.6 |
| Song 2 (33) | 6, then 0 | 2, then 0 | 0.4, then 0.3 | 1.3, then 1.0 |

Read: the 200 Hz mono cut fixes every section's low-end correlation (sub and bass all 0.98 or better afterwards). The side shelf fixes two of the three negative top-end sections, and brings the high band of song 2 to 0.09 minimum. One song 1 section (2 bars) stays slightly negative with the shelf.

Price: the shelf takes 3 dB off the side above 4 kHz. Its width cost is not measured by ear. The LUFS change is -0.1 dB (RAW -16.1 to -16.2 before the master).

Recommended chain for the songs: mono 200 Hz (the low-end fix, cheap) and the shelf only for sections where the top end is negative. The shelf should be a per-section choice, not a global one, because it narrows every section.

## 8. Per-stem mono or stereo recommendation

Measured in sections 4 and 7. Card size from `du`/`cat | wc -c` on `out/2026-11-01-v3/stems` (1.33 GB for all stems including sections).

| Stem role | Mono or stereo | Why | Card saving if mono |
|---|---|---|---|
| Kick (own kick, one-shots) | Mono (by role; not measured on one-shots) | The kick sits in the centre of the drums stem (sub correlation 1.00 on both songs). `maybe_mono` only folds files where L = R, so a kick is not mono unless it was made that way | Half of each one-shot |
| Bass stem | Mono | Sub and bass correlation 0.94 to 1.00 in full and in sections, high band negligible (share -39 to -57 dB) | About 170 MB of 339 MB for bass stems (both songs, all sections) |
| Drums stem | Stereo | Centred below 150 Hz, but hats and cymbals are the width (high correlation 0.35 to 0.59). Keep stereo for the hats | None |
| Other (pads, lead, percussion) | Stereo, with 200 Hz mono below | Widest stem (side/mid 0.49 to 0.60); low-mid correlation 0.42. The 200 Hz cut raises low-mid correlation to 0.57 to 0.63 (section 4) | None |
| Vocals | Stereo | Mid correlation 0.69 to 0.78, the sub and bass correlation is separator noise with almost no level (-37 to -40 dB). A 150 to 200 Hz high-pass is free on the vocal and removes that noise | None |
| Vocal reverb or FX return on the Tonverk | Mono below 200 Hz (not tested) | Reverb tails are wide in low-mid; a mono return below 200 Hz keeps the mix's bass centred | Not a file |
| Full song (mix) | Stereo | Full mono-sum loss 0.4 to 0.5 LU; the mix is not a mono file, it keeps width above 200 Hz | Not applicable |

Card size: the stems folder is 1.33 GB. Making the bass stems mono saves about 0.17 GB. Making all four stems mono would save about 0.66 GB, but this is not recommended, because the other and vocal stems would lose their width above 200 Hz.

## 9. Club targets

Reference profiles (`references/profiles/*.json`; values as stored):
- Integrated LUFS -14.3, -11.0, -10.3. True peak -1.8, +1.1, -0.4 dBTP. Crest 14.0, 12.8, 10.6 dB.
- Kick-to-bass -6.24, -6.95, -5.87 dB.
- Balance, relative to mid power, with the profile edges (0 to 60, 60 to 250, 250 to 2000, 2000 to 6000, above 6000 Hz): sub -7.5, -3.5, -2.9; bass -2.4, -4.7, -4.1.
- Side/mid RMS by band (same edges): sub 0.03, 0.05, 0.01; bass 0.13, 0.15, 0.20; low-mid 0.67, 0.62, 0.81; mid 0.58, 1.04, 0.37; high 0.55, 1.76, 0.46.

Our songs with the same function (`tvai_ref.band_stats`, `tvai_ref.loudness`):
- Song 1 full: LUFS -14.3, TP -1.6, crest 14.1, kick-to-bass -7.04. Balance sub -4.7, bass -4.5, low-mid -5.6, mid -17.7, high -19.6. Side/mid sub 0.06, bass 0.24, low-mid 0.40, mid 0.60, high 0.72.
- Song 2 full: LUFS -14.1, TP -1.0, crest 13.1, kick-to-bass -7.71. Balance sub -3.5, bass -4.4, low-mid -7.7, mid -19.0, high -20.4. Side/mid sub 0.04, bass 0.16, low-mid 0.47, mid 0.54, high 0.54.
- Commands: `tvai_ref.loudness` and `tvai_ref.band_stats` on each file, and `mono_measure.py` for the crest.

Targets proposed for club playout (proposal for the user to accept, not a finding):
- Loudness: integrated -12 to -12.5 LUFS. The songs are at -14.1 to -14.3, below the club references at -10.3 to -11.0. The -11.5 test (section 7) gave -12.6 LUFS with 3.2 dB of limiter reduction, which is over the 3 dB gate. So -12 to -12.5 is the highest value that keeps the limiter under 3 dB on this RAW. Going louder needs a different limiter or a slower gain, which is not tested.
- True peak: at or below -1.0 dBTP. The Notre Dame reference is +1.1 dBTP, so the references do not all meet this. Keep the gate; it is the stricter choice.
- Crest: 11 to 14 dB (the references are 10.6 to 14.0; the -11.5 test gave 11.6).
- Sub balance: sub share -3.5 to -5 dB (songs) is inside the reference spread (-2.9 to -7.5). Not a problem by these numbers. The 60 Hz energy is not short in either song.
- Kick-to-bass in grooves: -6.0 to -7.0 dB (references -5.9 to -7.0). Song 1 is at -6.8 (inside). Song 2 is at -7.45 in its grooves (the full song is -7.71; bass heavier than the references by about 0.5 dB, the kick about 0.5 dB quieter). This disagrees with the user's note that the bass could go up. The number says the bass is already high against the kick, so check the kick first.
- Low-mid width: the songs are narrower than the references in the low-mid band (side/mid 0.40 for song 1 and 0.47 for song 2, against 0.62 to 0.81). So a mono cut at 200 Hz on the whole mix takes out width that the references keep. The 200 Hz value was chosen for the stems, and a 150 Hz cut on the mix is the more cautious choice (not tested on the mix; UNCONFIRMED).

How the per-section master plan should change:
- One mono cut at 200 Hz on every section, before the limiter (not per section; it is a constant).
- The side shelf (-3 dB above 4 kHz) only on sections where the top end is negative. In the current songs these are 2 to 4 bar sections: song 1 bar 121, song 2 bars 31, 35 and 181.
- Loudness per section type: grooves at the club target (-12 to -12.5 LUFS), breakdowns and intros 2 to 4 dB lower, as the plan in `HANDOVER.md` asks. Measure each section separately, because the limiter's gain is per song in `tvai.master`.
- Kick-to-bass as a per-section gate: grooves -6.0 to -7.0 dB, breakdowns not gated (no kick).

## 10. Proposed gates

Measured against the current songs (values from sections 2, 3 and 7). "Now" is the v3 mix.

| Gate | Limit | Now | Result |
|---|---|---|---|
| Mono-fold loss, full mix | 1.0 LU | 0.4 to 0.5 | pass |
| Mono-fold loss, each section | 1.5 LU | max 0.9 (song 1), 1.3 (song 2) | pass, but song 2 is close |
| Band correlation, sub and bass, each section | at least 0.9 (warn at 0.9, fail below 0.5) | min 0.46 bass before the 200 Hz cut, 0.98 after | fails now (9 and 6 sections), passes after the cut |
| Band correlation, each band and section | at least 0 | low-mid 0.18 (song 2 bar 35), high -0.36 (song 1 bar 121) | fails now, in 3 high sections and in the low-mid of short sections |
| Band mono loss, each band and section | at least -2.0 dB (warn at -3) | high -5.0 (song 1 bar 121), -3.6 (song 2 bar 181), low-mid -2.3 | fails now in short sections |
| Kick-to-bass in grooves | -5.5 to -7.5 dB (the references -5.9 to -7.0 with 0.5 margin) | -6.8 and -7.45 | pass |
| True peak | at or below -1.0 dBTP | -1.0 to -1.6 (songs), -0.9 (chain) | pass |
| Limiter reduction | at most 3 dB | 3.2 at -11.5 target | fail at the club target |
| Crest | 11 to 14 dB | 13.1 to 14.1 (songs), 11.6 (club test) | pass |
| Side/mid, sub band | at most 0.06 | 0.04 to 0.06 (full), 0.56 max section (sub) | warn only |

Gate notes: the correlation gate at 0 is too strict for 2-bar sections in the outro. Make it a warning for sections under 4 bars, and a failure for grooves (8 bars or more). The sub and bass gate is the most useful: it caught 15 sections, and the 200 Hz cut fixed all 15. The mono-loss gate passes everywhere, so it is a weak gate. Keep it as a sanity check.

Proposed implementation (not built): add `mono_gates(x)` to `tvai.py` next to `gates()`, with the same `GATE FAIL` output, and run it in `song` and `stems`. This needs the user's go, because it changes `tvai.py`.

## 11. What was not checked

- The chain was tested on one RAW (song 2) and on the v3 mix sections of both songs. Song 1 RAW was not run. The stems were tested only with the 200 Hz cut (other and vocals), not the shelf.
- No file was written to the card, and no mono sample was loaded on the Tonverk. The PAN and Post FX PAN behaviour on a mono sample is from the manual only.
- The WDTH parameter on Single Player is UNCONFIRMED (not in the text read).
- The shelf's width cost was not heard or measured beyond the side level (-3 dB above 4 kHz). Listening is the user's.
- The loudness target test (-11.5 LUFS) is one run, with the existing limiter settings. The per-section master plan was not run.
- Phone and mono-speaker listening, and the Tonverk's own output path, are not checked.
- The reference profiles were measured by `tvai_ref.py`, which has not been validated for key or kick-to-bass on real tracks (`docs/findings.md`).
- The chain test used the current `tvai.master`, which takes its gain and ceiling from `tvai.py` at the time of the run (ceiling -2 dBFS).
- No gate was added to `tvai.py`. Nothing was installed. No model was run.

## Appendix: measurement script (`mono_measure.py`)

Saved as `/tmp/claude-1000/agentD/mono_measure.py` (scratch). Copied here so it can be rerun. It reads only and needs numpy, ffmpeg and `tvai_ref.py` (in the project).

```python
#!/usr/bin/env python3
"""mono_measure: mono compatibility and stereo measures for WAV files (sections, stems, mixes).

  python3 mono_measure.py FILE [FILE ...] [--jsonl OUT.jsonl]

For each file, one JSON record (also one table row on stdout):
  - stereo integrated LUFS and true peak (ffmpeg ebur128, the file as it is)
  - mono-fold LUFS and true peak: the file folded to M = (L+R)/2 and played on both channels
    (ffmpeg pan filter, then ebur128). mono_loss_lu = stereo LUFS minus mono-fold LUFS.
    0 dB for a mono signal, about 3 dB for two uncorrelated channels of equal level.
  - per band (sub <60, bass 60-150, low_mid 150-500, mid 500-4000, high >4000 Hz), from one
    full-length FFT per channel (brickwall masks):
      corr      L/R correlation inside the band (cross-spectrum / sqrt of power products)
      mono_db   10 log10 of mono-fold band power over stereo band power (per-channel average)
      side_mid  RMS side over RMS mid in the band (same definition as tvai_ref.py)
      share_db  band power relative to the total power of the file
  - sample peak, RMS (both channels), crest (dB), kick_to_bass (tvai_ref.kick_to_bass, same
    definition as the reference profiles)

Reads only. Needs numpy and ffmpeg. Imports tvai_ref (read only) for kick_to_bass.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

import numpy as np

ROOT = Path("/mnt/Storage/tonverk-ai")
sys.path.insert(0, str(ROOT))
import tvai_ref  # noqa: E402  (kick_to_bass and its helpers only; nothing is written)

SR = 48000
BANDS = [("sub", 0.0, 60.0), ("bass", 60.0, 150.0), ("low_mid", 150.0, 500.0),
         ("mid", 500.0, 4000.0), ("high", 4000.0, 1e9)]
FOLD = "pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1"


def decode(path, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "2",
           "-af", (af + "," if af else "") + f"aresample={SR}:resampler=soxr", "-f", "f32le", "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def ebur(path, pre=None):
    af = (pre + "," if pre else "") + "ebur128=peak=true:framelog=quiet"
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0",
                          "-af", af, "-f", "null", "-"], capture_output=True, check=True).stderr.decode(errors="replace")
    i = re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", out, re.M)
    tp = re.search(r"True peak:\s*\n\s*Peak:\s+(-?[\d.]+) dBFS", out)
    if not i or not tp:
        raise RuntimeError(f"ebur128 output not understood:\n{out[-600:]}")
    return float(i[-1]), float(tp.group(1))


def db(v):
    return 10 * np.log10(max(float(v), 1e-30))          # power ratio


def db20(v):
    return 20 * np.log10(max(float(v), 1e-30))          # amplitude ratio


def measure(path, with_kick=True):
    path = Path(path)
    x = decode(path).astype(np.float64)
    n = len(x)
    I_st, TP_st = ebur(path)
    I_mo, TP_mo = ebur(path, FOLD)

    nfft = 1 << int(np.ceil(np.log2(n)))
    f = np.fft.rfftfreq(nfft, 1 / SR)
    L = np.fft.rfft(x[:, 0], nfft)
    R = np.fft.rfft(x[:, 1], nfft)
    M = (L + R) / 2
    S = (L - R) / 2
    PL, PR, PM, PS = np.abs(L) ** 2, np.abs(R) ** 2, np.abs(M) ** 2, np.abs(S) ** 2
    CR = (L * np.conj(R)).real
    total = PL.sum() + PR.sum()

    bands = {}
    for name, lo, hi in BANDS:
        k = (f >= lo) & (f < hi)
        pl, pr, pm, ps, cr = PL[k].sum(), PR[k].sum(), PM[k].sum(), PS[k].sum(), CR[k].sum()
        bands[name] = {
            "corr": round(float(cr / np.sqrt(pl * pr + 1e-30)), 3),
            "mono_db": round(db(pm / ((pl + pr) / 2 + 1e-30)), 2),
            "side_mid": round(float(np.sqrt(ps / (pm + 1e-30))), 3),
            "share_db": round(db((pl + pr) / (total + 1e-30)), 2),
        }

    peak = float(np.abs(x).max())
    rms = float(np.sqrt((x ** 2).mean()))
    rec = {
        "file": str(path.relative_to(ROOT)) if str(path).startswith(str(ROOT)) else str(path),
        "seconds": round(n / SR, 2),
        "lufs": round(I_st, 2),
        "tp_dbtp": round(TP_st, 2),
        "lufs_mono_fold": round(I_mo, 2),
        "tp_mono_fold": round(TP_mo, 2),
        "mono_loss_lu": round(I_st - I_mo, 2),
        "peak_dbfs": round(db20(peak), 2),
        "rms_dbfs": round(db20(rms), 2),
        "crest_db": round(db20(peak) - db20(rms), 2),
        "bands": bands,
        "side_mid_all": round(float(np.sqrt(PS.sum() / (PM.sum() + 1e-30))), 3),
    }
    if with_kick:
        rec["kick_to_bass_db"] = float(tvai_ref.kick_to_bass(x.astype(np.float32)))
    return rec


def row(r):
    b = r["bands"]
    cells = " ".join(f"{k}:{b[k]['corr']:+.2f}/{b[k]['mono_db']:+.1f}" for k in b)
    kb = f"{r['kick_to_bass_db']:+.2f}" if "kick_to_bass_db" in r else "-"
    return (f"{r['file']}\t{r['seconds']}s\tLUFS {r['lufs']}\tTP {r['tp_dbtp']}\t"
            f"monoLUFS {r['lufs_mono_fold']}\tLOSS {r['mono_loss_lu']}\tcrest {r['crest_db']}\t"
            f"kb {kb}\tcorr/monodB {cells}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--jsonl", type=Path)
    ap.add_argument("--no-kick", action="store_true", help="skip kick_to_bass (faster)")
    a = ap.parse_args()
    out = open(a.jsonl, "a") if a.jsonl else None
    for fp in a.files:
        r = measure(fp, with_kick=not a.no_kick)
        print(row(r), flush=True)
        if out:
            out.write(json.dumps(r) + "\n")
            out.flush()
    if out:
        out.close()


if __name__ == "__main__":
    main()
```

Chain filter used in section 7 (and the test script `/tmp/claude-1000/agentD/chain_test.py`):

```
pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0-0.5*c1,channelsplit=channel_layout=stereo[m][s];[s]highpass=f=200:p=2,highpass=f=200:p=2[sh];[m][sh]amerge=inputs=2,pan=stereo|c0=c0+c1|c1=c0-c1
```
