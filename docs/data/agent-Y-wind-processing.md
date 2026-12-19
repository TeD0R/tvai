# Agent Y: wind instruments in ACE-Step songs (2026-11-06)

Scope: what makes the wind parts (flute, ney, trumpet, brass, sax) sound dirty in our ACE-Step songs, how to clean them at each stage, and a wind gate we can compute. Read-only on the project; scratch and scripts in `out/raw/research-Y/` (git-ignored).

Files: gate script `out/raw/research-Y/wind_gate.py` (verdict line `GATE PASS/FAIL`), decoder line script `out/raw/research-Y/decoder_lines.py`, denoise variants `out/raw/research-Y/variants/`, measure logs in `out/raw/research-Y/logs/` (measure1.txt, measure2.txt, measure3_refs.txt, variants.txt, lines.txt, table_final.txt; copied there by the main session from the session scratchpad, which is wiped on reboot).

Important limit: none of our stems holds a wind alone. SHAMS has no winds on purpose (`docs/shams-plan.md` S3), and the ya-leil-v2 and advox "other" stems mix lead, keys and winds. So the gate measures how noise-like and breathy the whole "other" stem is, in the wind range. It does not isolate winds. The clean references are single factory notes, so the thresholds rest on a small clean set (n = 5 notes, 2 phrases).

## 1. Causes

Status: VERIFIED for the first two causes (measured below). Causes 3 and 4 are UNCONFIRMED (sourced, not measured).

1. Noise-like content in the "other" stem (hiss, breath, decoder and room noise). VERIFIED.
   - Measure: residual flatness 2 to 10 kHz (`f2`, tilt divided out) on active frames. Clean factory flute notes: 0.152 to 0.282 (5 notes). SHAMS and ya-leil-v2 "other" stems: 0.33 to 0.40. Advox favourite clip: 0.250. Sax loop (`Woodwind/sax_loop1...`, provenance unknown): 0.466. Numbers in the table, section 4.
   - Breath-frame flatness 2 to 8 kHz (`bflat`) on unvoiced frames above -40 dB: clean flute phrases 0.214 and 0.259; SHAMS and ya-leil stems 0.31 to 0.39; advox clip 0.334; sax loop 0.448.
   - Source for the earlier observation: `docs/findings.md:90` (ya-leil-v2 "other" at 92 to 98 s, flatness 0.59 in 2 to 10 kHz on the raw, tilt-included definition; the new `f2` removes tilt, so the two numbers are not comparable).
   - Caveat: the noise is not all breath. It mixes breath, decoder noise, reverb tails and the noise of the other instruments in the stem.

2. Decoder lines (fixed narrow peaks above 10 kHz). VERIFIED in full takes, weaker in stems.
   - Source: `docs/ai-sound-and-mix-research.md:24` and section 8 (`:217`: lines at 11.5, 13.1 and 15.3 kHz).
   - Measure (`decoder_lines.py`, median spectrum over active frames, peak at least 6 dB over the +-400 Hz median; full takes in `out/raw/shams/eval/`): sft1-scr 10594 Hz 8.4 dB and 11742 Hz 7.1 dB; sft1-off 13078 Hz 6.7 dB; tur2-scr 15000 Hz 7.6 dB, 10594 Hz 6.7 dB, 11859 Hz 6.5 dB; tur2-off 11812 Hz 7.9 dB and 13078 Hz 6.5 dB; advox favourite full 15703 Hz 6.7 dB and 13078 Hz 6.3 dB.
   - So the line position follows the decoder: the official VAE puts it near 13.08 kHz, scragvae near 11.74 to 11.86 kHz (matches `docs/ai-sound-and-mix-research.md:249`, 11750 Hz). The prominence here is 6 to 8 dB, lower than the 10 to 17 dB in the research table. The window and the mix differ, so I did not reconcile the two.
   - In the "other" stems the lines are weaker: 10 to 14 kHz prominence 0.2 to 5 dB within 70 Hz (`p11500`, `p13100`, `p15300` columns). Separation seems to reduce them, but this is not tested.

3. The "other" stem is a mix, so the wind is not isolated. UNCONFIRMED as a sound cause; measured as a limit.
   - Evidence: `docs/shams-plan.md:11` (no ney, no wind palette), `docs/findings.md:90` (the ya-leil-v2 "other" stem holds the trumpet and lead; the vocal stem is silent there).
   - Effect on measures: flutter, breath and HNR on a mixed stem measure the whole stem. The flute phrases give 7.0 dB HNR and 1.3 to 1.8 cents flutter; the flute notes 9.8 to 12.5 dB and 0.25 to 0.36 cents. Mix stems: HNR 7.5 to 8.8 dB, flutter 0.9 to 1.5 cents (SHAMS sft1-off reads 0.04, which I did not explain; UNCONFIRMED).

4. Pitch flutter and held notes. UNCONFIRMED (not measured on wind notes).
   - `docs/arabian-dreams-plan.md:240-241`: the ACE-Step ney solos hold no note of 1.5 s (ney 01) or 0.36 held notes per 2 bars (ney 02), with breath of 3 to 5 percent (`inst_gate.py`). That is a solo-ney finding, not a measure of the SHAMS takes.

5. Reverb smear. UNCONFIRMED (sourced, not measured).
   - `docs/ai-sound-and-mix-research.md:98` and the caption rules in `docs/shams-plan.md`: reverb is in the decoder tail and cannot be removed cleanly (`docs/findings.md:90`). No decay measure was made.

6. Saturation and clipping. UNCONFIRMED (sourced, not measured).
   - Web: an ACE-Step 1.5 issue reports clipping and distortion in most songs, worse for electronic genres (https://github.com/ace-step/ACE-Step-1.5/issues/298). Not checked against our takes, which measure at -1 dBFS peak after `prep song`.

Top three causes, with numbers: (1) noise-like content in the stem, `f2` 0.33 to 0.40 against 0.15 to 0.28 on clean flute notes; (2) breath-frame flatness `bflat` 0.31 to 0.39 against 0.21 to 0.26 on clean phrases; (3) decoder lines at 13.08 kHz (official VAE) or 11.74 to 11.86 kHz (scragvae), 6 to 8 dB on full takes.

## 2. Fixes per stage

Status: denoise and high-pass rows VERIFIED by measure (variants below). Caption, separation, EQ, dynamic EQ, reverb and Tonverk rows are sourced; those marked UNCONFIRMED were not tested.

Every caption proposal starts with the eight keywords, as the user asks. No proposal uses a sad mood word (user rule, memory "No sad music"). None has been generated: UNCONFIRMED until a `tvai song --eval` take is measured and the user has listened.

### 2a. Caption words (UNCONFIRMED, no generation run)
- Keyword prefix (fixed): "love, organic sound, orphic repetition, timbre, deep atmosphere, sonic field, integrated loudness, noise spectre".
- Proposed wind words, after the prefix: "solo ney flute, clean sustained tone, close dry microphone, few breath, short subtle room reverb". Reason: the ney ignored "slow long notes" (`docs/arabian-dreams-plan.md`), so the new words name the instrument and the close mic, not the playing style.
- Risk: "deep atmosphere" and "noise spectre" may add the same hiss the gate measures. Agent Z (`docs/data/agent-Z-mix-clarity.md`) tests atmosphere words; this proposal depends on that result. Reverse: drop the proposed words if Z finds the atmosphere words wash out the mix.
- "Without breath noise" style negatives are not verified to work in ACE-Step; not used.

### 2b. Separation (local models verified; download candidates need approval)
- Local: only BS-RoFormer ep317 and htdemucs_ft (`vendor/analysis/models`). Neither isolates winds. The current "other" stem is what they leave.
- Download candidates (NEEDS THE USER'S APPROVAL, NOT DOWNLOADED): MelBand RoFormer instrumental and InstVoc checkpoints by unwa (`melband_roformer_inst_v1.ckpt`, `melband_roformer_instvoc_duality_v1.ckpt`), listed in python-audio-separator's model list (https://github.com/nomadkaraoke/python-audio-separator/issues/145 and https://huggingface.co/spaces/Politrees/audio-separator_UVR). They split vocal from instrumental, not winds. Expected gain for winds: none verified; I did not find a wind or brass checkpoint in the search.
- Limit: separation bleeds the vocal into "other"; not measured here (UNCONFIRMED).

### 2c. Denoise (VERIFIED by measure, `out/raw/research-Y/variants/`)
- `afftdn=nr=10:nf=-45` (the setting in `tvai_remix.py:58`; noise reduction 10 dB, noise floor -45 dB). ffmpeg documents `nr` (0.01 to 97, default 12) and `nf` (-80 to -20, default -50) (https://ffmpeg.org/ffmpeg-filters.html). The filter delays the signal by 1200 samples (`docs/findings.md:91`), so re-align after it.
  - SHAMS sft1-scr other, 92 to 98 s: f2 0.331 to 0.242, bflat 0.312 to 0.217, air -35.8 to -45.5 dB.
  - Advox favourite clip: f2 0.250 to 0.166, bflat 0.334 to 0.247, air -30.7 to -40.5 dB, voiced 0.66 to 0.70.
- `afftdn=nr=20:nf=-40`: f2 0.182 (SHAMS) and 0.111 (advox), bflat 0.150 and 0.174, air -54.4 and -50.1 dB. Gate passes, but the top end is about 20 dB lower than the raw. That is a dull result; I do not recommend it.
- Limit: the gate falls because noise is removed. It does not show musical noise (warbling from the FFT denoise), lost breath or lost attack. Those need a listen or a new measure (UNCONFIRMED).

### 2d. EQ (partly verified)
- High-pass from the lowest note of the instrument (verified inputs): the clean flute notes start at C4 262 Hz (`Euro Flute 01 C4`); ACE-Step ney and oud medians sit at 220 to 330 Hz (`docs/arabian-dreams-plan.md:243`, ya-leil-v2 other 220 Hz at 92 to 98 s). So a high-pass at 180 Hz keeps the notes and removes rumble below them.
  - Measured: `highpass=f=180` changes no gate value (SHAMS 92-98 s: f2 0.331 both; advox f2 0.250 to 0.249). The gate is blind to the low band; the high-pass is for clean low end, not for the gate.
  - Limit: below 200 Hz a ney or oud fundamental can be cut; check the lowest note of each part.
- Harsh 2 to 5 kHz band on brass: UNCONFIRMED (no brass in the set, no measure written).
- Breath band: use the denoise in 2c, not an EQ cut. A cut at 2 to 8 kHz removes the flute's own partials as well.
- Measured tilt (2-4 kHz minus 8-10 kHz, `tilt`): flute notes 38 to 47 dB, stems 16 to 34 dB. The stems are brighter, not darker, in that band.

### 2e. Dynamic EQ (UNCONFIRMED)
- Not tested. The Tonverk has no dynamic EQ; the Compressor with a bipolar SCS filter is the nearest device tool (manual p.103, see 2g). In ffmpeg, no dynamic EQ was checked. Leave UNCONFIRMED.

### 2f. Reverb removal (UNCONFIRMED)
- No tool tested. `docs/findings.md:90`: reverb cannot be removed cleanly. The fix is upstream: dry captions (2a) and the Tonverk reverbs with their own filters (2g). The decay of the stems was not measured.

### 2g. Tonverk filters and factory winds (manual page numbers checked)
- Multimode filter, FLTR page 1: low-pass, band-pass, high-pass morph via Type (`references/manual/tonverk-manual-os1.4.1.txt` lines 3136-3170, p.56-57; Type also p.92 and p.106 for the Filter Folder). Use a high-pass Type to take low rumble off a wind sample.
- Base-width filter, FLTR: a high-pass and low-pass in series; with WDTH at 127 it acts as a high-pass (lines 3184-3207, p.57-58).
- Shelf EQ gains (Low-Shelf and High-Shelf Gain) on the Grainer and Shape machines (lines 5010-5035 p.92, 5243-5267 p.96). Not used for the winds here (not tested; I did not read the Shape machine text, A.2.6, p.95-96).
- Compressor, high-pass control: bipolar, the sidechain filter (line 5680-5682, p.103).
- Dirtshaper high-pass, bipolar (line 5784, p.105): it puts the high-pass before a distortion. Not a cleaner; do not use it on winds.
- Degrader: bit reduction 16 to 1 bit and sample-rate reduction (lines 5732-5744, p.104). Lo-fi by design; do not use it on clean winds.
- Rumsklang Reverb has Lowcut and HPF for the reverb path (lines 6107-6110, p.111); Supervoid Reverb has HPF on its input (line 6247, p.113). Use these to keep the reverb tail out of the low band.
- Samples: WAV or AIFF of any bit depth and rate, 48 kHz preferred (p.19 and p.74, lines 1021 and 4124).
- Factory winds (catalogue `docs/data/factory-catalogue.csv`, paths on the card; local copies: only the EuroKlang set under `/mnt/Storage/Downloaded Samples/EuroKlang-aehfmu/EuroKlang/Melodisch/`): `Euro Flute 01 C4` to `12 B4` are single notes, 9.3 to 9.4 s, measured clean (section 4). `Flute Melody 01/02` are phrases. `LoFi Flute` is lo-fi by name and by the catalogue (multi-sample, 26.8 s) and is not a clean reference. `The Wind` is a wind texture (7 to 12 s), not a melodic part. Not measured: `LoFi Flute`, `The Wind`.

## 3. Ranked processing chain for the "other" stem

Status: VERIFIED for steps 1 and 2 by measure (segment 92 to 98 s of SHAMS sft1-scr and the advox clip). Step 3 is gate-neutral (measured). Steps 4 and 5 are UNCONFIRMED.

1. Separation as now: BS-RoFormer ep317 for the vocal, then htdemucs_ft for the other stem (`tvai stems`). No new model (needs approval, section 2b).
2. Denoise: `afftdn=nr=10:nf=-45`, then undo the 1200-sample delay (`tvai_remix.py:58-59`). Reason: the breath and hiss floor is cause 1 and the largest gate term. Expected change: f2 down 0.09 to 0.16 and bflat down 0.07 to 0.10 (measured); air down about 10 dB (measured). Gate: both SHAMS 92-98 s (f2 0.242, bflat 0.217) and the advox clip (f2 0.166, bflat 0.247) pass after this step, where they failed or sat near the limit before. Limit: air loss and unknown musical noise; keep nr at 10 or below until a listen.
3. High-pass 180 Hz (`highpass=f=180`, after step 2). Reason: removes rumble below the lowest note of the winds; the flute notes start at 262 Hz and the ACE-Step melodic medians at 220 to 330 Hz. Expected gate change: none (measured). Limit: check the lowest note of each part first.
4. Decoder line cut, UNCONFIRMED: a narrow notch at the measured line (13078 Hz for the official VAE, 11742 to 11859 Hz for scragvae, `section 1`). Not tested. The 12 kHz low-pass tested instead changes the lines by 0.1 to 0.4 dB, so it is not a fix.
5. Reverb and tail control, UNCONFIRMED: the Tonverk reverb high-pass (Rumsklang Lowcut p.111, Supervoid HPF p.113) applies to our sends, not to the stem. Do it on the device, not on the stem.

Order reason: the denoise comes first so every later measure sees the cleaned floor; the high-pass after it, so it does not change the denoise's noise estimate.

## 5. Unread sources and open questions

Read in this pass: the files named in the brief (`docs/ai-sound-and-mix-research.md` sections 1, 2, 8; `docs/findings.md` lines 7, 22-36, 82-91; `docs/arabian-dreams-plan.md` lines 63, 82-94, 234-243; `docs/shams-plan.md` S3 and S6; `tvai_remix.py:17-60`; the manual headings, lines 1021, 3136-3207, 4124, 4715, 5010-5035, 5243-5267, 5577-5681, 5732-5794, 6079-6113, 6247; `tools/research/inst_gate.py`, `vocal_gate.py` signatures).

Not read: `vendor/ACE-Step-1.5/docs/en/Tutorial.md` (caption fields; not opened in this pass, UNCONFIRMED); `docs/data/factory-catalogue.csv` beyond the grep for flute, brass and sax names; the full manual text for SHAPE (A.2.6) and GRAINER (A.2.4); `docs/findings.md` beyond the lines above; `docs/ai-sound-and-mix-research.md` sections 3, 4, 6, 7 (sources list not checked).

Web (WebSearch, loaded with ToolSearch): ACE-Step 1.5 quality and clipping reports (https://github.com/Comfy-Org/ComfyUI/issues/12375, https://github.com/ace-step/ACE-Step-1.5/issues/298); python-audio-separator model list (https://github.com/nomadkaraoke/python-audio-separator/issues/145); ffmpeg afftdn options (https://ffmpeg.org/ffmpeg-filters.html, mirrors at mankier and Debian); spectral flatness definition (https://en.wikipedia.org/wiki/Spectral_flatness). The search gave no wind or brass separation model. WebFetch was not used; the search snippets were the source, so the afftdn `rf` option in one old mirror could not be confirmed against the current source.

Open questions:
- Which wind parts does the user want from ACE-Step at all? SHAMS has none (S3). The ya-leil-v2 other stem holds a trumpet (`docs/findings.md:90`), the advox favourite a lead.
- Approval needed: a wind or brass separator (none found), the MelBand inst and InstVoc checkpoints (vocal and instrumental only). Nothing downloaded.
- Musical noise from afftdn and the lost top end: needs a listen by the user on a clean flute, and a new measure (for example a fixed-frequency tone test) before the denoise is used on a song.
- The gate has n = 5 clean notes and 2 clean phrases. More clean references (other factory winds, a real recorded flute) would tighten the thresholds.
- Scragvae and the official VAE put the decoder line at different frequencies (section 1, cause 2). A per-song notch needs a measure of where the line sits in each take.

## 4. The wind gate

Status: VERIFIED. Script `out/raw/research-Y/wind_gate.py` (prints `GATE PASS/FAIL`); run on 18 files, counts: 10 PASS, 8 FAIL. Log: `out/raw/research-Y/logs/table_final.txt`.

Definition (wind gate v1):
- Signal: mono, 48 kHz, numpy only (ffmpeg decode). Frames 2048 samples (42.7 ms), Hann, hop 480 (10 ms). Active = within 30 dB of the loudest frame.
- Voiced = autocorrelation peak at least 0.8 in the 120 to 900 Hz lag range, with parabolic sub-sample lag.
- `f2` = flatness (geometric over arithmetic mean) of the power spectrum, 2 to 10 kHz, after dividing out a 41-bin (about 1 kHz) moving average, median over active frames. White noise is about 0.5 here; a peaky harmonic spectrum is low.
- `bflat` = the same flatness on 2 to 8 kHz, over unvoiced frames above -40 dB (breath and hiss frames). A file with no such frames counts as passing on this half.
- Thresholds: `f2` at most 0.30 and `bflat` at most 0.30. Both are in the script as `F2_MAX` and `BFLAT_MAX`.
- Where the thresholds come from: clean factory flute notes give `f2` 0.152 to 0.282; the mixed stems 0.33 to 0.40. The clean flute phrases give `bflat` 0.214 and 0.259; the mixed stems 0.31 to 0.39. The 0.30 line sits between the clean maximum and the dirty minimum on `bflat` (0.259 against 0.312, a margin of 0.05). On `f2` the margin is smaller: 0.286 (Flute Melody 02) against 0.332.
- Limit: the clean set is 5 single notes and 2 phrases, all from one factory library. Clean notes have no breath frames, so they pass `bflat` by default. The thresholds are a first guess to be tested on more clean winds.

Table (all values from the final run; `f0` medians in Hz):

| # | File | Span | f2 | bflat | hnr dB (diag.) | voiced | air dB | Gate |
|---|---|---|---|---|---|---|---|---|
| 1 | SHAMS sft1-scr "other" (the pick) | full | 0.397 | 0.384 | 7.7 | 0.24 | -30.5 | FAIL |
| 2 | SHAMS sft1-scr "other" | 92-98 s | 0.332 | 0.312 | 8.3 | 0.21 | -35.8 | FAIL |
| 3 | SHAMS sft1-off "other" (official VAE) | full | 0.392 | 0.393 | 8.0 | 0.28 | -31.6 | FAIL |
| 4 | SHAMS tur2-scr "other" | full | 0.402 | 0.394 | 7.5 | 0.20 | -22.3 | FAIL |
| 5 | ya-leil-v2 "other" | 92-98 s | 0.388 | 0.380 | 7.8 | 0.09 | -22.6 | FAIL |
| 6 | ya-leil-v2 "other" | full | 0.357 | 0.370 | 8.8 | 0.21 | -28.1 | FAIL |
| 7 | Advox favourite lead-other clip | 14.7 s | 0.250 | 0.334 | 8.3 | 0.66 | -30.7 | FAIL (bflat) |
| 8 | Euro Flute 03 D4 (clean, the reference) | 9.4 s | 0.221 | n/a | 10.3 | 1.00 | -54.6 | PASS |
| 9 | Euro Flute 01 C4 (clean) | 9.3 s | 0.282 | n/a | 9.8 | 1.00 | -47.3 | PASS |
| 10 | Euro Flute 05 E4 (clean) | 9.4 s | 0.258 | n/a | 10.7 | 1.00 | -54.9 | PASS |
| 11 | Euro Flute 08 G4 (clean) | 9.4 s | 0.277 | n/a | 11.7 | 1.00 | -43.4 | PASS |
| 12 | Euro Flute 12 B4 (clean) | 9.4 s | 0.152 | n/a | 12.5 | 1.00 | -49.2 | PASS |
| 13 | Flute Melody 01 (phrase, factory) | 7.7 s | 0.259 | 0.214 | 7.1 | 0.40 | -44.4 | PASS |
| 14 | Flute Melody 02 (phrase, factory) | 7.5 s | 0.286 | 0.259 | 7.0 | 0.44 | -43.2 | PASS |
| 15 | sax loop (provenance unknown) | 6.9 s | 0.466 | 0.448 | nan | 0.00 | -30.0 | FAIL |
| 16 | SHAMS sft1-scr "other", afftdn nr=10 | 92-98 s | 0.242 | 0.217 | 8.3 | 0.21 | -45.5 | PASS |
| 17 | Advox clip, afftdn nr=10 | 14.5 s | 0.166 | 0.247 | 8.5 | 0.70 | -40.5 | PASS |
| 18 | Advox clip, afftdn nr=20 | 14.5 s | 0.111 | 0.174 | 8.7 | 0.76 | -50.1 | PASS (too dark) |

Other columns the script prints (`tilt`, `breath`, `lines`, `p11500/p13100/p15300`, `flutter`, `f0_med`) are in `out/raw/research-Y/logs/table_final.txt`. Rows 16 to 18 are from `out/raw/research-Y/variants/` (the denoise was run on the full stem or clip, then cut). Row 1 and 2 are the same file.

What the table says:
- The raw "other" stems fail the gate, all of them, on `bflat` (0.31 to 0.39) and on `f2` (0.33 to 0.40). The favourite's clip passes `f2` (0.250) but fails `bflat` (0.334). So both halves are needed; `f2` alone would pass the favourite.
- The clean flutes pass both halves. The flute phrases pass, so the gate does not punish a breathy but clean phrase.
- Denoise at nr=10 moves all three dirty cases to PASS, but it takes 10 dB off the top end (`air`). Nothing here shows that the result sounds right; that is a listen.
- The official and the scragvae takes measure the same on the gate (rows 1 and 3: f2 0.397 and 0.392). The VAE does not change the gate.
- Caveat on `hnr`: not in the gate. Clean notes 9.8 to 12.5 dB, phrases 7.0 to 7.1, stems 7.5 to 8.8. It separates notes from phrases, so it is not used.
- Caveat on `flutter`: on a single note it reads 0.25 to 0.36 cents; on phrases 1.3 to 1.8 cents (vibrato likely, not tested); on mixed stems 0.04 to 1.5 cents, which I do not trust (f0 tracking on a mix). Not in the gate.

Commands run (counts):
- `python3 out/raw/research-Y/wind_gate.py <clean flute>`: 1 file, GATE PASS.
- Measures 1 and 2 (earlier script versions, before the verdict line; same measures): 4 files at 92-98 s plus 4 full or clip files, the first run stopped on a bug in the segment handling and was re-run per file.
- Final table run: 18 files, 18 GATE lines (10 PASS, 8 FAIL), no errors.
- `decoder_lines.py` on 5 full takes (section 1, cause 2): 5 files, peaks printed.
- ffmpeg variants: 12 files made (raw, afftdn nr=10 and 20, highpass 180, lowpass 12000, highpass plus lowpass plus afftdn for two sources), measured on 3 of them in full for section 2 and in the table (rows 16 to 18).

## 6. Main-session check (2026-11-06): gate v1 does not separate AI winds from real mixes

- Rerun: `wind_gate.py` on the full SHAMS sft1-scr "other" stem gives the report's row 1 exactly (f2 0.397, bflat 0.384, FAIL). Log: `out/raw/research-Y/logs/main_control.txt`.
- Control the report did not run: the same gate on the "other" stems of two human-made references and of the favourite's full song (same separation chain, BS-RoFormer ep317 then htdemucs_ft, stems in `out/raw/ref-stems/`):

  | File | f2 | bflat | air dB | Gate |
  |---|---|---|---|---|
  | Notre Dame "other", full (MP3 source) | 0.435 | 0.428 | -28.4 | FAIL |
  | PAAX "other", full (FLAC source) | 0.471 | 0.471 | -27.2 | FAIL |
  | Favourite advox-sft_02 "other", full | 0.338 | 0.475 | -28.8 | FAIL |
  | SHAMS sft1-scr "other", full (row 1) | 0.397 | 0.384 | -30.5 | FAIL |

- Reading: the two references fail by more than the AI take. So gate v1 measures the kind of signal (a full, polyphonic "other" stem with shakers, pads and separator residue against a solo clean note), not AI dirt. Its thresholds came from solo factory notes only, which is why. Gate v1 must not be used to judge winds or to justify a denoise until it is recalibrated on like-for-like material: solo wind passages, in AI takes and in human recordings, after the same separation.
- Consequence for section 3: the afftdn nr=10 step "passes the gate" by removing noise-like energy that the references also have, at a cost of about 10 dB of air. That cost works against the user's "not thin" goal. Keep the denoise as an option for the user's ear only, not as a default step.
- Kept from the report: the decoder line positions per VAE (official near 13.08 kHz, scragvae near 11.74 to 11.86 kHz), the 180 Hz high-pass as a rumble cut that changes no measure, the Tonverk filter pages, and the open question of which wind parts the user means (SHAMS has none by design).
