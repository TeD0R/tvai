# Agent Z: mix clarity (dirty, washed-out AI songs)

Purpose: find why the SHAMS mixes sound dirty and washed out, test the caption hypothesis, and give a per-stem filter plan for sft1-scr (the user's pick).

Status (2026-11-06): all six sections written and measured. Checked by the main session: see section 7. The Notre Dame and PAAX stem rows, UNCONFIRMED in section 3e, are filled in section 7b, and they overturn filter steps S3 and S5.

## 1. Causes of a dirty, washed-out mix (verified 2026-11-06, ranked by evidence)

Ranked by how strongly the measures and the sources support them. None of these is proved as the cause of the user's ear verdict; the A/B and the user's listening test decide that.

1. **Bass that is saturated and not mono at the low end (dirty low end).** Evidence: sft1-scr odd3 -18.3 dB (gate -20; references -22 to -36, `docs/ai-sound-and-mix-research.md` section 8 table); tur2-off bass side/mid at 40-120 Hz -12.0 dB in its bass stem and -15.2 dB in the mix, against -25 to -31 dB in the favourite and references (section 3a, 3d). Source for the odd-harmonic reading: `tools/research/bass_tells.py` docstring (a symmetric clip adds odd harmonics). The user's ear already flagged "clipping" on the 2026-11-05 bass (research doc section 8). Not clipping: no sample reaches full scale (`song_balance` clip 0 in all SHAMS takes).
2. **Low-mid collision between the bass harmonics and the 'other' stem (mud at 120-500 Hz).** Evidence: bin overlap of the bass with 'other' at 120-250 Hz is 0.38 (tur2) and 0.10 (sft1) and at 250-500 Hz 0.75 (tur2) and 0.36 (sft1); the favourite's is 0.02 to 0.06 (section 3c). 'Other' holds 15 % (sft1) to 25 % (tur2) of the mix's 250-500 Hz energy, against 5 % in the favourite (table 3b). Source for the mud band and its usual cut: the 200-500 Hz rules of thumb in the mixing guides listed in section 6 (web, not controlled studies). The mud ratio (250-500 Hz over 1-2 kHz) is 8.5 dB for sft1 and 8.4 for tur2, above Notre Dame (6.8) and PAAX (5.1), but below the favourite (9.6): this metric does not separate the favourite from the SHAMS takes, so it is not evidence on its own.
3. **Top-band collisions and brightness (harsh or fizzy top, not a wash).** Evidence: 'other' against drums at 8-16 kHz has overlap 0.52 (sft1), 0.29 (tur2), 0.39 (favourite); 'other' against vocals at 8-16 kHz has 0.35 in sft1 and 0.05 in tur2 (section 3c); the sft1 high band (4-16 kHz) is about 2 dB above the favourite (`song_balance` 'high' -15.3 against -17.2). Caveat: most of the 8-16 kHz overlap is 'other' being 40 to 50 dB down there, so the level is small; read it as a tendency.

Not supported by the measures (checked, so listed to close them):
- **Reverb wash.** The valley depth (5th minus 95th percentile of the 500 Hz to 8 kHz envelope) is -33.7 dB for sft1 and -33.2 for tur2, against -30.0 (favourite) and -25.9 to -29.6 (references): the SHAMS takes have the deeper gaps between hits. Per-stem 'other' valley -40 dB (sft1) to -41 (favourite). A wash would make the valley shallower, so this metric does not show one. It depends on mastering, so it is not a clean wash measure without an impulse response (UNCONFIRMED as a wash measure).
- **Transient smear.** The 10-90 % rise of the 2-8 kHz envelope is 3 to 4 ms for the drums of sft1, tur2 and the favourite (1 ms frames), and 3 to 6 ms for the mix of all five files. The drum attacks are as fast as the references.

Not a like-for-like cause, but it matters for the user's ear: the SHAMS takes are raw. Their crest factor is 17.7 dB (sft1) and 16.7 dB (tur2), against 12.3 dB for the mastered favourite and 10.6 to 12.8 dB for the references (`song_balance`). Much of "thin and washed out" on a raw take may be the missing `prep song` master, not the mix. The fix path is `prep song` after the user's pick (SHAMS plan, "Next"), then this filter plan.

Mid/side: the 'other' stem is wide at 2-4 kHz (side/mid -1.8 dB in sft1 against -6.5 in tur2 and -6.0 in the favourite, section 3d). Width on its own is not a mud cause, but it puts more 'other' energy beside the vocal in the mono check (`docs/club-mono-mix.md`, section 9; the mono sum is not measured here, UNCONFIRMED).

Decoder artefacts: the decoder comb line is 12 to 16 dB above the local median at 12.6 to 15.2 kHz in the SHAMS takes (`out/raw/shams/eval_gate.txt`). It is an inaudible detector cue (`ai_tells.py` docstring), not a level problem. Not a cause of the dirty sound by these numbers (UNCONFIRMED by ear).

Found in the repo while writing: `docs/findings.md` 2026-11-06 already records the favourite-vs-tur2 gap (about 3 dB more 60-250 Hz and 250 Hz to 2 kHz in tur2, not like for like). This section adds the stem-level reasons for it: bass harmonics and 'other' in 120 to 500 Hz (new: yes, the stem split was not measured before).

## 2. The caption hypothesis, tested three ways (verified 2026-11-06, verdict: not shown)

Hypothesis (user): the atmosphere words in the eight keywords ("deep atmosphere", "sonic field", "noise spectre") cause the washed-out, dirty mix.

### (a) ACE-Step docs and code: how the caption reaches the DiT

- The caption is tokenised together with the instruction and the metas into one prompt, cut at 256 tokens (`vendor/ACE-Step-1.5/acestep/core/generation/handler/conditioning_text.py:130-131`; `max_length=256`, `truncation=True`). The 776-character SHAMS caption (`out/raw/shams/captions.py`) fits: about 185 tokens by the count in `docs/shams-plan.md` (S5), not re-counted here.
- In the DiT the caption tokens go through `text_projector` (`vendor/ACE-Step-1.5/acestep/models/turbo/modeling_acestep_v15_turbo.py:1525`, `:1544`) and are packed after the lyric and timbre states (`:1557`). The DiT attends to them as cross-attention keys. No keyword is special-cased: "deep atmosphere" is an ordinary token sequence.
- The docs list "atmosphere" among caption dimensions (`vendor/ACE-Step-1.5/docs/en/Tutorial.md:323`, "Emotion/Atmosphere" in the table of caption dimensions at `:364`) and say `[Intro]` means "establish atmosphere" (`:416`). These are generic guidance. They do not say that atmosphere words change the mix balance, the reverb or the stereo width. So the mechanism is possible (the DiT maps "atmosphere" and "sonic field" to a reverberant, wide texture) but nothing in the repo says so.
- The LM does not rewrite the caption in `tvai song` (findings 2026-11-06, `vendor/ACE-Step-1.5/acestep/llm_inference.py:1424-1428`): the DiT gets the caption word for word. So the keywords reach the DiT exactly as written.
- Control that makes a caption A/B possible: decoding the same codes twice with the same VAE gives a bit-identical take (residual -inf dB, correlation 1.0000; research note in the SHAMS plan, "Checks on the codes route"). So any difference between two decodes of the same codes comes from the caption alone.

### (b) Text-to-music literature (web, 2026-11-06)

- Wu et al., "Text-to-music Generation via Structured Captions AND Interpretable Evaluation", arXiv:2611.00685 (https://arxiv.org/html/2611.00685, read 2026-11-06). Checked: full attribute coverage generally helps the text alignment (CLAP 0.344 for FG vs 0.338 for PG on Song Describer) and does not win on every audio metric (FAD 6.68 for FG against 6.59 for PG). Their structured captions have a mood field and a keywords field. The paper does not compare atmosphere, mood or timbre words, or keyword prefixes, against free-form captions: no evidence either way on the user's question.
- MusicCaps (MusicLM) aspects (genre, mood, tempo, vocals, instrumentation, rhythm) describe what is audible; the search summary (web, 2026-11-06) said so too, but I did not fetch the MusicLM paper (UNCONFIRMED beyond the search snippet, https://www.rivista.ai/wp-content/uploads/2024/11/2301.11325v1.pdf).
- Net: the literature supports attribute-complete captions and says nothing about atmosphere words hurting the mix. The claim "keywords wash the mix" has no source.

### (c) Measurement: keyword takes against the favourite

Only one song in the record has no keyword prefix: the favourite advox-sft_02 (`out/raw/advox-best/122_Gm_advox-sft_02_full.wav`, mastered). Every SHAMS and later take has the eight keywords. So the comparison is not controlled: the favourite also differs in model (sft, seed 3302), caption, lyrics, key (G minor against D major), mastering (`prep song`) and LM route. Table 3a shows the gaps; the valley and side numbers are the only ones that do not depend on the level, and they do not show a wash in the keyword takes.

Result of the uncontrolled comparison: the SHAMS keyword takes are not washier than the favourite by the measures in section 3. They are drier (valley -33 against -30) and have more 'other' in 250-500 Hz (15 to 25 % against 5 %). That is a difference in composition, not a sign of added reverb.

Verdict so far: the hypothesis is plausible in mechanism (section 2a) and not supported by the literature (2b); the one measurement that could show a wash (valley depth) points the other way (2c). The controlled test is the caption A/B in section 5. It is approved by the user for variant (a) only.

## 3. Measures (verified 2026-11-06)

Script: `out/raw/research-Z/clarity_measure.py` (scratch, git-ignored; the tool is not in `tools/`). Run as `python3 out/raw/research-Z/clarity_measure.py <mix> <name> --stems V D B O --json <out>`. The stems are refitted with `tvai.rebalance` (gains in the JSON, all between 0.84 and 1.13). Outputs: `out/raw/research-Z/clarity_shams-sft1-scr.json`, `clarity_shams-tur2-off.json`, `clarity_stems_favourite.json`, `clarity_mix_favourite.json`, `clarity_mix_notre-dame.json`, `clarity_mix_paax.json`. The level check: summed stem power matches the mix band by band (sft1 250-500 Hz: stems -7.8 dB, mix -7.6 dB).

Caveats, found while building it: (1) the first version normalised each stem to its own power, and the stem band levels were wrong; fixed (`band_db` now uses the mix total). (2) A late/early decay after drum onsets is contaminated by 16th-note hats every 123 ms at 122 BPM, so it was dropped. (3) A bin-level overlap is small for two sources that are tonal and sit on different bins, and it is large where one stem is almost silent (bass above 1 kHz), so read the overlap together with the level ratio. (4) Stems come from the separator (BS-RoFormer and htdemucs_ft), so bleed is included; the bass stem carries drum bleed above 2 kHz (its level there is -55 to -76 dB against the mix). (5) The favourite is mastered and the SHAMS takes are raw, so the valley and mud rows are not like for like, though the ratios are level-free.

### 3a. Mix-only rows (all five files)

| File | mud 250-500 vs 1-2k dB | 250-500 rel. total dB | 1-2k rel. dB | side/mid 40-120 dB | side/mid 250-500 | side/mid 8-16k | valley 2-8k dB | fast rise ms (2-8k) |
|---|---|---|---|---|---|---|---|---|
| SHAMS sft1-scr (raw) | 8.5 | -7.6 | -16.1 | -24.9 | -9.3 | -11.9 | -33.2 | 5 |
| SHAMS tur2-off (raw) | 8.4 | -7.4 | -15.8 | -15.2 | -5.9 | -6.6 | -32.3 | 4 |
| Favourite advox-sft_02 (mastered) | 9.6 | -10.2 | -19.7 | -30.6 | -5.2 | -14.3 | -30.2 | 4 |
| Notre Dame (MP3) | 6.8 | -9.4 | -16.3 | -25.1 | -5.4 | +5.3 | -28.5 | 3 |
| PAAX (FLAC) | 5.1 | -14.8 | -19.9 | -30.8 | -0.6 | -6.0 | -31.2 | 6 |

Source: JSON files above; `song_balance.py` (section 3b) gives the same band levels as the brief's table (checked: `out/raw/research-Z/song_balance_run.txt`, 5 of 5 rows, no clipping in the SHAMS or favourite files; Notre Dame has 566 samples at full scale and 18 flat runs, `song_balance` 'clip' column).

### 3b. Stem levels, dB relative to the mix total (SHAMS takes and favourite)

| Take | Stem | 40-120 | 120-250 | 250-500 | 500-1k | 1-2k | 2-4k | 4-8k | 8-16k | share of 250-500 % |
|---|---|---|---|---|---|---|---|---|---|---|
| sft1-scr | vocals | -44.4 | -17.6 | -9.2 | -14.1 | -20.5 | -22.3 | -19.8 | -19.6 | 73.7 |
| sft1-scr | drums | -6.3 | -14.7 | -17.3 | -19.3 | -21.4 | -21.4 | -20.3 | -19.9 | 11.2 |
| sft1-scr | bass | -7.1 | -19.9 | -36.5 | -52.3 | -61.3 | -70.3 | -74.4 | -76.0 | 0.1 |
| sft1-scr | other | -27.3 | -18.9 | -16.1 | -12.6 | -22.7 | -27.9 | -37.3 | -50.9 | 14.9 |
| tur2-off | vocals | -48.7 | -22.5 | -9.7 | -15.6 | -19.9 | -24.9 | -21.9 | -21.3 | 64.6 |
| tur2-off | drums | -4.0 | -14.2 | -18.0 | -21.2 | -22.4 | -22.3 | -22.5 | -22.1 | 9.6 |
| tur2-off | bass | -11.3 | -20.6 | -29.2 | -47.3 | -56.0 | -61.9 | -72.7 | -74.1 | 0.7 |
| tur2-off | other | -15.2 | -14.0 | -13.8 | -14.4 | -21.0 | -27.9 | -34.8 | -47.6 | 25.1 |
| favourite | vocals | -53.0 | -18.8 | -11.2 | -16.6 | -22.9 | -21.2 | -20.0 | -22.0 | 84.0 |
| favourite | drums | -2.8 | -14.4 | -21.3 | -22.3 | -26.8 | -24.1 | -20.7 | -22.9 | 8.2 |
| favourite | bass | -11.6 | -17.9 | -26.7 | -34.8 | -42.4 | -44.2 | -48.1 | -59.0 | 2.4 |
| favourite | other | -38.8 | -30.2 | -23.1 | -22.2 | -25.2 | -25.4 | -30.8 | -47.1 | 5.4 |

Source: `clarity_shams-*.json`, `clarity_stems_favourite.json` (key `stem_band_db_rel_mix`, `share_250_500_pct`).

### 3c. Masking matrix (energy-weighted bin overlap, target < masker, 0 to 1)

Overlap = sum over frames and bins of min(P_target, P_masker) over the target's energy in the band. Read it with the level ratio: a high value where the target is 40 dB down (bass above 1 kHz) only says the target is tiny there.

| Pair (target < masker) | Band | sft1-scr | tur2-off | favourite |
|---|---|---|---|---|
| other < drums | 4-8k | 0.28 | 0.14 | 0.18 |
| other < drums | 8-16k | 0.52 | 0.29 | 0.39 |
| other < vocals | 8-16k | 0.35 | 0.05 | 0.17 |
| other < drums | 2-4k | 0.14 | 0.12 | 0.05 |
| bass < other | 120-250 | 0.10 | 0.38 | 0.02 |
| bass < other | 250-500 | 0.36 | 0.75 | 0.06 |
| bass < other | 500-1k | 0.47 | 0.67 | 0.02 |
| vocals < bass | 40-120 | 0.50 | 0.34 | 0.38 |
| vocals < drums | 40-120 | 0.15 | 0.12 | 0.19 |
| other < bass | 40-120 | 0.62 | 0.34 | 0.53 |
| bass < vocals | 250-500 | 0.28 | 0.06 | 0.17 |
| vocals < other | 250-500 | 0.00 | 0.01 | 0.01 |

Full matrices (12 pairs x 8 bands, three takes): `clarity_*.json`, key `overlap_target_by_masker`. Level ratio (target minus masker, dB) for the pairs above is in `level_target_minus_masker_db` of the same files.

Reading:
- Real collisions with energy on both sides: `other` against `drums` in 4 to 16 kHz (hats and shakers in the drum stem share bins with the pad and shaker energy of `other`), and `other` against `vocals` at 8 to 16 kHz (sft1 0.35, tur2 0.05): sibilance and air.
- Bass harmonics against `other` in 120 to 500 Hz: tur2 0.38 to 0.75, sft1 0.10 to 0.36, favourite 0.02 to 0.06. The bass harmonics of tur2 sit in the same bins as the EP and strings. This is the mud path, and it is strongest in tur2, which the bass gate passed.
- The vocal stem takes 65 to 84 % of the whole mix's 250-500 Hz energy (table 3b). The low-mid of these songs is mostly the voice, not the instruments; `other` holds only 5 % in the favourite and 15 to 25 % in the SHAMS takes.
- Vocal leakage into the sub is small in level (vocals at 40-120 Hz are -44 to -53 dB) and comes from the separator, not the mix.

### 3d. Mud, wash, transient and stereo

- Mud: 250-500 Hz against 1-2 kHz, 8.5 dB (sft1), 8.4 dB (tur2), 9.6 dB (favourite), 6.8 (Notre Dame), 5.1 (PAAX). The favourite has the least low-mid share in its stems (other 5 %) but the most mud by this ratio, because its 1-2 kHz is low (-19.7 dB against -16 for SHAMS). So the mud ratio says "thin presence", not "muddy". Read both.
- Wash (valley depth, 5th minus 95th percentile of the 500 Hz to 8 kHz band envelope over active frames, dB; closer to 0 = the sound never falls between hits): sft1 -33.7 (500-8k), tur2 -33.2, favourite -30.0, Notre Dame -25.9, PAAX -29.6. The SHAMS raw takes have deeper gaps than the mastered references, so this metric does not show a reverb wash in SHAMS. Per stem: sft1 `other` -40.4, tur2 `other` -39.4, favourite `other` -41.4. Not a wash in these numbers. UNCONFIRMED as a wash measure without an impulse response (the valley depends on mastering).
- Transient: 10 to 90 % rise of the 2-8 kHz envelope, 1 ms frames: drums 4 ms (sft1), 3 ms (tur2), 3 ms (favourite stems); mix 3 to 6 ms in all five files. The drum attacks are as fast as the references: transient smear is not the cause here. Coarse: one frame is 1 ms, and the medians are over 480 onsets.
- Stereo: bass side/mid at 40-120 Hz, tur2 -12.0 dB in its bass stem and -15.2 dB in the mix; sft1 -26.3 and -24.9; favourite -25.4 (bass stem) and -30.6 (mix); references -25 to -31. So tur2's bass is not mono. The SHAMS top is different: sft1 mix 8-16k side/mid -11.9 dB (narrow), tur2 -6.6 (wide), favourite -14.3, PAAX -6.0, Notre Dame +5.3 (the MP3 is wider at the top than its mid, likely codec artefact, UNCONFIRMED).
- Decoder line (from `out/raw/shams/eval_gate.txt`, the `ai_tells.py` output of 2026-11-06, read not rerun): sft1-scr comb 15.0 dB at 12583 Hz (median ratio 1.12); sft1-off 14.8 dB at 13066 Hz; tur2-off 15.7 dB at 15250 Hz; tur2-scr 12.0 dB at 12583 Hz. The VAE moves the line only a little here, unlike the earlier echo-b and love takes. The decoder line is an inaudible detector cue (`ai_tells.py` docstring), so it is not a mix fix; it is listed for completeness.

### 3e. Rows not measured (UNCONFIRMED)

- Notre Dame and PAAX stems: `out/raw/ref-stems/Notre Dame - Inception/` has no DONE file at 2026-11-06 check; PAAX has no folder yet. Their masking rows and stem levels are missing. The mix-only rows (3a) are measured.
- The masking matrix for sft1 against the favourite is comparable only in ratio, since the favourite is mastered.

## 4. Filter plan per stem for sft1-scr (verified 2026-11-06: measured on the stems, one step at a time)

Test: `out/raw/research-Z/filter_test.py` (scratch) built eight variants from the sft1-scr stems (refitted to the mix with `tvai.rebalance`). Every filter runs zero-phase: the same ffmpeg filter forward and reversed, so the magnitude is squared and there is no phase shift (the method of `tools/research/stem_remix.py` `lowpass`). Outputs: `out/raw/research-Z/filter/<variant>_{mix,bass,drums,vocals,other}.wav`; measures: `bass_tells.py` (printed), `song_balance.py` (`out/raw/research-Z/filter_song_balance.txt`), `clarity_measure.py` (`out/raw/research-Z/filter_<variant>.json`).

Caveat: the variant mixes are sums of the stems after a refit, so v0 differs from the original take by 0.2 dB in bass-rest (-8.8 against -8.6) and the stem levels move by about 0.5 dB between variants (the refit gains change). Read differences under about 0.5 dB as noise.

### 4a. Variant results (sft1-scr)

| Variant | Steps | bass-rest dB (gate <= -9) | odd3 dB (gate <= -20) | gate | k/b dB | mix 250-500 dB | mud 250-500 vs 1-2k dB | vocal share 250-500 % | other share 250-500 % |
|---|---|---|---|---|---|---|---|---|---|
| v0 | none (refit only) | -8.8 | -18.3 | FAIL (hot, saturated) | -7.71 | -7.62 | 8.72 | 73.7 | 14.9 |
| v1 | bass -1.5 dB | -10.3 | -18.3 | FAIL (saturated) | -7.00 | -7.21 | 8.71 | 73.7 | 15.0 |
| v2a | v1 + bass LP 120 Hz | -11.0 | -26.1 | PASS | not run | -7.10 | 8.69 | 73.8 | 15.0 |
| v2b | v1 + bass LP 150 Hz | -10.7 | -22.7 | PASS | not run | -7.16 | 8.69 | 73.8 | 15.0 |
| v2c | v1 + bass LP 180 Hz | -10.6 | -20.8 | PASS (0.8 dB margin) | not run | -7.18 | 8.69 | 73.8 | 15.0 |
| v3 | v2b + other HPF 120 Hz + other -3 dB at 350 Hz | -10.0 | -22.7 | PASS | -6.92 | -7.37 | 8.32 | 82.1 | 5.4 |
| v4 | v3 + vocal HPF 100 Hz + other side -2 dB above 250 Hz | -10.0 | -22.7 | PASS | not run | -7.41 | 8.26 | 81.8 | 5.5 |
| v5 | v4 + bass duck 1.5 dB at kicks | -10.1 | -22.7 | PASS | -6.91 | -7.40 | 8.26 | 81.8 | 5.5 |

Gate verdicts are the printed `bass_tells.py` verdicts (the last column) for v0, v1, v2a, v2b and v2c, checked on 2026-11-06. v3, v4 and v5 use the same thresholds on their printed numbers (not re-run for the verdict text).

Bass band levels (dB rel. mix): original 120-250 Hz -19.9, v1 -21.0, v2a -30.5, v2b -26.6, v2c -24.4. So, against the original, the gain and low-pass together cost 4.5 dB (180 Hz), 6.7 dB (150 Hz) and 10.6 dB (120 Hz) of bass body at 120-250 Hz; the low-pass alone (against v1) costs 3.4, 5.6 and 9.5 dB. (Corrected by the main session on 2026-11-06: the first text said 4.6 dB for 150 Hz, which is the 180 Hz figure.)

Other stem band levels (dB rel. mix): original 40-120 Hz -27.3, 120-250 -18.8, 250-500 -16.0; v3 40-120 -38.4, 120-250 -22.1, 250-500 -20.1.

### 4b. The steps

| # | Stem | Filter | Settings | Why (evidence) | Measure it should move, and the result |
|---|---|---|---|---|---|
| S1 | bass | gain | -1.5 dB | bass 1 dB hot and k/b -7.7 against the -6 to -7 target; one gain fixes both (v1: k/b -7.00) | bass-rest <= -9: -8.8 to -10.3 (PASS) |
| S1b | bass | low-pass, zero-phase, 2 poles each way (4th order) | 150 Hz | the 3rd harmonic sits at 120-330 Hz for notes of 40-110 Hz; odd3 -18.3 is the saturation tell | odd3 <= -20: -18.3 to -22.7 (PASS). Cost: 120-250 Hz body -6.7 dB. Use 180 Hz if the body matters more (odd3 -20.8, margin 0.8 dB) |
| S2 | other | high-pass, zero-phase, 2 poles each way | 120 Hz | the 'other' stem holds sub-bass at -27 dB; the bass owns 40-120 Hz (overlap 'other<bass' 40-120 is 0.62 in sft1) | other 40-120: -27.3 to -38.4 dB (clears the bass region). The overlap change is not measured separately (UNCONFIRMED) |
| S3 | other | peaking EQ | 350 Hz, -3 dB, Q 1.0 | 'other' holds 15 % of the 250-500 Hz energy; the voice holds 74 % (cut 'other', never the voice) | other share 250-500: 14.9 to 5.4 %; mud ratio 8.72 to 8.32 dB; mix 250-500 -7.6 to -7.4 dB. The mud is then the voice, which is what the rule of clean vocal allows |
| S4 | vocals | high-pass, zero-phase, 2 poles each way | 100 Hz | sub leakage from the separator: vocals at 40-120 Hz -44 dB; no voice content is expected under 120 Hz at the female range (median 327 Hz) | vocal 40-120 Hz: -44.4 to -49.4 dB; vocal 120-250 Hz -17.6 to -17.1 (within the 0.5 dB noise): the voice is not made worse |
| S5 | other | mid/side: side high-passed at 250 Hz, side -2 dB | side -2 dB above 250 Hz | 'other' is wide at 2-4 kHz (side/mid -1.8 dB); narrowing it leaves the centre to the voice and the bass (optional, the user decides width) | other side/mid 2-4 kHz: -1.8 to -3.8 dB; 250-500 Hz side -5.3 to -7.1 dB |

Steps not recommended from these measures:
- No EQ on the vocal's 250-500 Hz body: the voice is 74 % of that band, and the clean-vocal rule comes first. The mud is handled by S3 on the other stem.
- No bass duck for the kick (v5 against v4): k/b -6.92 to -6.91 dB, no measurable effect (the k/b measure is over 30-150 Hz percussive over harmonic and a 60 ms duck barely moves it). Keep it as an option only if the kick and bass clash on the Tonverk.
- No EQ on 'other' at 8-16 kHz for the drum overlap (0.52): the 'other' stem is 50 dB down there, so the overlap is a tendency; no level gain is measured.
- No mid/side on the bass: side/mid at 40-120 Hz is -26.3 dB in sft1, already mono enough.

### 4c. The five most important steps (for the user's pick sft1-scr)

1. S1b with S1: bass -1.5 dB and zero-phase low-pass at 150 Hz. Fixes the failed gate (odd3 -18.3 to -22.7; bass-rest -8.8 to -10.7). Costs 6.7 dB of 120-250 Hz bass body against the original (5.6 dB from the low-pass alone): check by ear first.
2. S3: other cut -3 dB at 350 Hz, Q 1. Moves the other stem out of the voice's body (other 250-500 share 15 to 5 %).
3. S2: other high-pass 120 Hz. Clears the sub from the 'other' stem, so the bass owns 40-120 Hz.
4. S4: vocal high-pass 100 Hz. The only vocal step; safe, and measured not to change 120 Hz and above.
5. S5: other side -2 dB above 250 Hz (optional width step).

Check after each step (same script): bass gate, k/b, mud ratio, other share, vocal 120-250 Hz, and a listen on the Tonverk-ready prep (`prep song`, not yet done for sft1-scr).

Not done: stems of the mastered take. The steps are on raw stems; after the user's pick, re-measure on the `prep song` master (crest and the valley change with mastering).

## 5. Caption A/B (a) design (designed 2026-11-06, not written: the code change and the test are for the next step)

Approved by the user: variant (a) only, DiT-only, same LM codes, no fresh seeds. Variant (b) is not approved.

### 5a. Code change (proposal for `tvai.py`, not written)

Today `tvai song --codes` refuses any request key that differs from the one stored with the codes (`tvai.py:787-792`): the `diff` list includes `caption`. The caption A/B needs exactly one exception.

- New flag, next to `--codes` (`tvai.py:1688`): `--codes-caption` (store true). Help text: "with --codes, allow the caption to differ from the one stored with the codes: an A/B test of the caption only; the LM codes are kept and the DiT gets the new caption (logged as caption_from)."
- In `cmd_song` (`tvai.py:787-792`): build `diff` as now, but skip the key `caption` when `getattr(a, "codes_caption", False)` is set. Keep every other key strict (seed, n, key, bpm, min, model, lyrics, lang, instrumental). When the caption differs, add `caption_from` (the caption stored in codes.json) to the request row of `log.jsonl`.
- Nothing else changes: `codes.json` is not rewritten (already the case, `tvai.py:826-829`), and `cfg` already carries the new caption, so the DiT prompt is the new caption. The LM stays out (`thinking`, `use_cot_*` false, `tvai.py:793-794`).

Test (`tests/check_song_eval.py`, the `--codes` block, lines 87 to 146):
1. add `codes_caption=False` to the `song()` helper base dict (line 105 to 107);
2. new case: `song(name="ab-caption", codes=str(kept_path), caption=B, codes_caption=True)` does not raise; the written `config.toml` has `caption` equal to B and `audio_codes` equal to the kept codes; the log row has `caption_from` equal to A and `codes_from` equal to the kept path;
3. new case: the same call with `seed=12` still raises `SystemExit` (the flag frees the caption only);
4. keep the existing refusal "another caption" (line 137 to 143): without the flag it still refuses.
Expected result: 4 new checks pass, 1 existing check unchanged, the test count goes up by 4 (the file prints `total: N PASS`). Not run: the test is a design, and writing it is for the next step.

### 5b. The exact captions

Caption A (control: the caption already stored with the four codes files, 776 characters, `out/raw/research-Z/caption_A.txt`; equal to `out/raw/shams/captions.py` `C`):

```
love, organic sound, orphic repetition, timbre, deep atmosphere, sonic field, integrated loudness, noise spectre. Uplifting Arabic deep house in D major, warm, hypnotic and euphoric, a golden sunrise over the sea, joyful dancing. Bright qanun melody and oud riff, lush string section rising in the chorus, warm electric piano chords, darbuka groove, riq, hand claps and soft shakers. A soft round four-on-the-floor kick from the first bar, clean round sine sub bass on D, soft and deep, kick and bassline in balance, dry close mix, short subtle room reverb, instruments with little reverb, warm natural mids, smooth gentle highs. Clean, simple female Arabic vocal, soft, bright and natural, dry and upfront, clear words, chant-like, few words, medium held vowels, unprocessed.
```

Caption B (A/B test only, approved by the user for variant (a); the three atmosphere words removed, the other five keywords unchanged; 731 characters, `out/raw/research-Z/caption_B.txt`):

```
love, organic sound, orphic repetition, timbre, integrated loudness. Uplifting Arabic deep house in D major, warm, hypnotic and euphoric, a golden sunrise over the sea, joyful dancing. Bright qanun melody and oud riff, lush string section rising in the chorus, warm electric piano chords, darbuka groove, riq, hand claps and soft shakers. A soft round four-on-the-floor kick from the first bar, clean round sine sub bass on D, soft and deep, kick and bassline in balance, dry close mix, short subtle room reverb, instruments with little reverb, warm natural mids, smooth gentle highs. Clean, simple female Arabic vocal, soft, bright and natural, dry and upfront, clear words, chant-like, few words, medium held vowels, unprocessed.
```

Check: B contains none of "atmosphere", "sonic field", "noise spectre" (asserted in the build), and the rest of the caption is byte-identical to A.

### 5c. Procedure

- Four code sets: `out/raw/shams/raw/2026-11-06/ace_shams-{sft1-off_8101, sft2-off_8102, tur1-off_8201, tur2-off_8202}/codes.json` (each stores caption A, seed, key, lyrics, model, and was made with the official VAE).
- Eight decodes, `-n 1`, same seed, key, lyrics, bpm, min, model, VAE official: four with caption A (control; each must be bit-identical to its original take, as the repeat check already showed for sft 8101), four with caption B (`--codes ... --codes-caption`).
- Pairs: the same codes, A against B. Four pairs in all. Stems by `tools/research/eval_gate.py` (it separates the takes itself; that needs the GPU, so it runs when ACE-Step is idle).

### 5d. Measures

Primary (predeclared, one number per pair):
- P1: mix valley depth 500 Hz to 8 kHz (`clarity_measure.py`, `mix_valley_db`). The hypothesis predicts a wash, which is a shallower valley (closer to 0). So it predicts that B is deeper (more negative) than A.

Secondary:
- P2: other stem side/mid at 2 to 8 kHz (`stem_side_mid_db`): the hypothesis predicts that B is narrower.
- P3: mix 250-500 Hz share and mud ratio (`mud_250_500_vs_1_2k_db`).

Guards (must not move): bass gate (`bass_tells.py`: bass-rest, odd3, within 0.5 dB of the A decode), vocal valley and vocal 120-250 Hz (within 0.5 dB), `song_balance` LUFS within 0.5 LU.

Other clarity rows from section 3 (overlap, other share in 250-500 Hz) are reported but not used for the verdict.

### 5e. What would support or refute the hypothesis

- Supports (atmosphere words cause a wash): P1 deeper in B by at least 1 dB in at least 3 of 4 pairs, with no guard breach. Then the user's listening test on B against A.
- Refutes (not a wash from these words): |P1 difference| under 0.5 dB in all four pairs, or the sign is the other way in at least 3 of 4 pairs. Then the atmosphere words are not the cause by this measure, and the caption A/B is closed for the wash question.
- Inconclusive: any other pattern. Then go to the user's ear, which is the final judge for every caption decision.
- Limit: four pairs say whether an effect is large enough to see at all, not how big it is. A result with one pair is anecdote. Control: the bit-identical A-against-A decode (section 2a) shows the decode is deterministic, so a difference between A and B is the caption alone (VAE and seed fixed).

## 6. Unread sources and open questions (verified 2026-11-06)

Unread or only seen as search snippets (UNCONFIRMED):
- MusicLM paper (arXiv:2301.11325, only the search snippet on MusicCaps aspects) and the MusicCaps dataset description (not fetched).
- `vendor/stable-audio-3/docs/guides/prompting.md` (the prompting guide that `CLAUDE.md` cites for the TrackType prefix; not read here).
- Mixing guides (iZotope EQ cheat sheet, MixingGPT, streamingcalculator, cryo-mix): search snippets only. The 200-500 Hz figures are rules of thumb, not measured studies. Use them as labels, not as proof.
- `vendor/ACE-Step-1.5/docs/en/Tutorial.md` read only at lines 310-330, 355-370 and 410-420; the rest, including the caption and metas sections, not read.
- Repo docs named in the brief and not read in full: `docs/compression-guide.md`, `docs/distortion-diagnosis.md`, `docs/club-mono-mix.md` (section 9 only by reference in the findings), `docs/ref-notes.md`, `docs/ai-sound-and-mix-research.md` (section 8 read, the rest not). `docs/findings.md` read by grep and its 2026-11-06 entries.
- `tools/research/ai_tells.py` and `eval_gate.py`: read in the top of the file, not rerun on the SHAMS takes except the stems in section 3 (the `ai_tells` numbers are from `out/raw/shams/eval_gate.txt`).

Not measured:
- Notre Dame and PAAX stems: `out/raw/ref-stems/Notre Dame - Inception/` had no DONE file at the last check, and `out/raw/ref-stems/` has no PAAX folder yet. Their stem rows (masking, stem levels, other share) are UNCONFIRMED. Their mix-only rows are measured (3a).
- Mono sum (club-mono check) of any take: not measured.
- Mastering effect on the valley and the crest: not measured (the SHAMS takes are raw; the favourite is mastered).
- Bass body after the low-pass by ear: not checked.
- Caption A/B: not run (design only, approved for variant (a)).

Open questions for the user:
1. The S1 low-pass at 150 Hz costs 5.6 dB of 120-250 Hz bass body (4.5 dB in all at 180 Hz). Prefer 150 Hz (odd3 margin 2.7 dB) or 180 Hz (body kept, margin 0.8 dB)?
2. S5 narrows the 'other' stem's side above 250 Hz by 2 dB. Is that wanted, or does it fight the "each in its own space" goal?
3. Comparisons with the mastered favourite are not like for like. Should the SHAMS pick be run through `prep song` before any more mix judgement?
4. The A/B: four code sets (plan) or only two?

Found in the repo: the findings register (`docs/findings.md`) was not edited (out of scope). The 2026-11-06 entry about the tur2-favourite gap is consistent with the stem-level reasons in section 1; the wash and mud entries there are not updated by this report.

Files written by this agent: `docs/data/agent-Z-mix-clarity.md` (this report); scratch in `out/raw/research-Z/` (git-ignored; scripts `clarity_measure.py` and `filter_test.py`, JSON and logs, filter WAVs under `out/raw/research-Z/filter/`, caption files `caption_A.txt` and `caption_B.txt`).

## 7. Main-session check (2026-11-06)

- Rerun: `bass_tells.py` on `out/raw/research-Z/filter/v0_*` and `v2b_*` (`--bpm 122`) gives the report's numbers exactly: v0 bass-rest -8.8, odd3 -18.3, "bass hot, bass saturated"; v2b bass-rest -10.7, odd3 -22.7, PASS.
- Cited lines opened and correct: `tvai.py:787-792` (the `--codes` refusal, caption included), `conditioning_text.py:130-131` (`truncation=True`, `max_length=256`), `modeling_acestep_v15_turbo.py:1525`, `:1544`, `:1557` (`text_projector`, packing after the lyric and timbre states).
- Corrected: the body cost of the bass low-pass (section 4a, 4c, open question 1); see the note in 4a.
- Corrected in wave 2 (2026-11-06, agent C, checked): `filter_test.py` applies the peaking EQ gain twice (forward and reversed pass), so S3 in rows v3 to v5 of 4a is a -6 dB cut at 350 Hz, not -3 dB. `tools/research/stem_remix.py` applies half the gain per pass. Rows v0 to v2c have no peaking EQ and stand; set D (HANDOVER item 46) reproduces v2b and v2c within 0.1 dB.
- Weaker than ranked: cause 2's "bass harmonics collide with 'other'" rests on overlap values in bands where the bass is 15 to 30 dB under 'other' (table 3b: sft1 bass 250-500 Hz -36.5 dB against other -16.1). By the report's own caveat 3 that overlap is mostly a ratio artefact. The solid low-mid evidence is the level share: 'other' holds 15 % (sft1) and 25 % (tur2) of the mix's 250-500 Hz energy against 5 % in the favourite.
- Caution on the bass gate: odd3 compares the 3rd harmonic with the fundamental, so a low-pass under the 3rd harmonic lowers odd3 by construction (bass crest 12.1 to 9.4 dB, fizz -52.5 to -122.9 dB in the v2b rerun). The gate PASS after S1b means the saturation products are removed, not that the bass is clean at the source. The user's ear decides between 150 and 180 Hz.

### 7b. Reference stem rows (main session, 2026-11-06, filled after the separation finished)

Same script and chain: `clarity_measure.py` with BS-RoFormer ep317 and htdemucs_ft stems from `out/raw/ref-stems/`. Outputs: `out/raw/research-Z/clarity_stems_notre-dame.json`, `clarity_stems_paax.json`. This closes the UNCONFIRMED rows of section 3e.

| Measure | sft1-scr | favourite | Notre Dame | PAAX |
|---|---|---|---|---|
| share of 250-500 Hz: vocals / drums / bass / other % | 73.7 / 11.2 / 0.1 / 14.9 | 84.0 / 8.2 / 2.4 / 5.4 | 4.7 / 58.6 / 1.7 / 35.0 | 31.8 / 15.0 / 2.8 / 50.4 |
| other, dB rel. mix, 40-120 / 120-250 / 250-500 | -27.3 / -18.9 / -16.1 | -38.8 / -30.2 / -23.1 | -27.1 / -19.4 / -14.7 | -34.6 / -22.0 / -18.4 |
| bass < other overlap, 250-500 Hz | 0.36 | 0.06 | 0.28 | 0.22 |
| other side/mid, 250-500 / 2-4k dB | -5.3 / -1.8 | -2.3 / -3.2 | -3.7 / -3.0 | +1.0 / +2.4 |
| bass side/mid, 40-120 dB | -26.3 | -25.4 | -25.5 | -31.9 |

What this changes in section 4:
- **S3 (other -3 dB at 350 Hz) is not supported.** Both human references carry more 'other' in 250-500 Hz than sft1 (35 and 50 % against 15 %), at about the same level against the mix (-14.7 and -18.4 dB against -16.1). Only the favourite has 5 %. The bass-against-other overlap at 250-500 Hz is also similar (0.22 to 0.28 against 0.36). So 'other' in the low-mid is normal for this music, and cause 2 in section 1 does not hold against the references. Keep S3 only as an ear option.
- **What does stand out in sft1 is the vocal:** 74 % of the 250-500 Hz energy, against 5 % (Notre Dame, mostly instrumental) and 32 % (PAAX). This agrees with the earlier finding that ACE-Step mixes the vocal 6 to 18 dB louder against the music than the references (`docs/findings.md`, 2026-11-05). The user hears the vocal level as fine (memory note ai-mix-remix-from-stems) and the clean-vocal rule comes first, so no vocal cut is planned without the user's word.
- **S5 (narrow 'other' by 2 dB) is reversed by the references.** Their 'other' stems are as wide or wider (PAAX +2.4 dB at 2-4 kHz). Narrowing would put more of the music in the centre, next to the vocal. Drop S5. Widening 'other' a little is the candidate instead, to the user's ear.
- **S1 and S1b (bass) stand:** the references' bass is mono (-25 to -32 dB side at 40-120 Hz, sft1 -26.3, fine) and the gate fail is sft1's own. S2 (other high-pass 120 Hz) is harmless: Notre Dame's 'other' sits at the same -27 dB in 40-120 Hz. S4 (vocal high-pass 100 Hz) stands.

### 7c. Caption A/B (a) result (main session, 2026-11-06, wave 2 unit E)

Run as designed in section 5, with one change: the A side is the existing official -off take of each seed (the sft1 repeat had already shown a codes decode to be bit-identical), so only the four B decodes were made: `tvai song ... --codes <-off codes.json> --codes-caption` with caption B (`out/raw/shams/ab-caption/run.sh`; the logs show caption B in the DiT config and the LM skipped). Each B decode is the same song as its A (50 ms envelope correlation 0.994, 1.000, 0.987, 0.998). Measures: `tools/research/eval_gate.py` (stems, bass gate, LUFS) and `tools/research/clarity.py` on both sides; verdict script `out/raw/shams/ab-caption/verdict.py`, output `verdict.txt` (all git-ignored).

| Pair | P1 valley 500-8k A / B / B-A dB | P2 other side/mid 2-8k A / B dB | P3 mix 250-500 A / B; mud A / B dB | Guards B-A: bass-rest, odd3, vocal valley, vocal 120-250, LUFS | Breach |
|---|---|---|---|---|---|
| sft1 | -33.93 / -34.06 / -0.13 | -3.33 / -3.30 | -7.65 / -7.62; 8.89 / 8.88 | +0.50, +0.00, +0.05, -0.01, +0.10 | none |
| sft2 | -32.09 / -32.24 / -0.15 | -7.32 / -7.25 | -9.35 / -9.34; 6.59 / 6.60 | -0.10, +0.00, -0.09, +0.17, -0.70 | LUFS |
| tur1 | -36.94 / -36.08 / +0.86 | 1.57 / 0.71 | -7.46 / -7.48; 8.12 / 7.78 | -0.20, +0.50, +1.64, +0.00, -0.20 | vocal valley |
| tur2 | -33.17 / -32.98 / +0.19 | -6.47 / -6.20 | -7.36 / -7.37; 8.42 / 8.41 | -0.20, -0.60, -0.27, +0.07, -0.40 | odd3 |

Verdict by the 5e rule: **inconclusive**. Not "supports": no pair has B deeper by 1 dB. Not "refutes" by the letter: tur1 moves by 0.86 dB, and only two of four pairs are shallower in B. In substance, three pairs move by 0.2 dB or less on every primary and secondary measure, and the one larger move (tur1) goes against the hypothesis (B more washed, but narrower 'other'). The LUFS guard breach in sft2 is at the same -1 dBFS peak (ACE-Step peak-normalises each take), so B has 0.7 dB more crest there. Reading: with the LM codes held, removing "deep atmosphere, sonic field, noise spectre" does not measurably clean the decode. The words may still act through the LM (variant (b), not approved). The user's ear is the judge: loudness-matched pairs are on the Mac in `Music/SHAMS CAPTION AB 2026-11-06`.
