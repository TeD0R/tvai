# Findings register

Open issues found and not yet fixed. Add the date, the finding and where it lives.

## Open

- 2026-12-11 (arrangement page session; **resolved later the same day, offline**): in device-made projects a
  Subtracks track's SRC index 7 did not hold the notes the track plays. Cause: the device keeps a Subtracks drum
  set link at SRC **index 168**; index 7 is the Multi Player link only (`docs/tonverk-project-format.md`, "Subtracks
  drum set link": 282 of 311 and 67 of 67 trigs on filled zones with 168, against 128 and 31 with 7). Fixed:
  `tools/tvproj.py` writes 168 (`MAPPING_INDEX`) and `compact_mappings` follows it (test `check_tvparams` check 10,
  device layout case, fails on the old code: it kept the unused set and dropped the real one); `tvai pattern`,
  `tvai review`, `tvproj_readback`, `tvproj_sync` and (premortem, same day) `tvproj_render` read 168; the render crashed with KeyError 0 on CHARGING GREATCOAT's empty zones before (`tests/check_tvproj_render_tracks.py`). `tvai review` now flags trigs on empty subtracks and
  on non-subtrack notes. Open: device confirmation, `docs/device-tests.md` part E (2 minutes, no SAVE).
- 2026-12-11: every project we built before this fix wrote the drum set link at index 7 only. They played because
  the drum set sat at mapping 0, the value index 168 defaults to. The projects on the card with a single drum set
  at mapping 0 (AI_TECHNO_DEMO, DUB TECHNO 01 V2, DUB TECHNO 01 SOUND V2 in `out-projects/`) are therefore fine;
  `DUB TECHNO 01` and `DUB TECHNO 01 SOUND` on the card (T2 at mapping 1) play the template's AI Dub Kit 2 on T2,
  not "AI DUB Perc". This answers the 2026-11-02 open question below. Not rebuilt: nothing on the card is changed
  without the device.
- 2026-12-11: `tools/arrangement.py analyse` missed the kick on 10 of 36 Techno roll references. **Fixed later the
  same day.** Cause (agent AB, measured; `docs/data/agent-AB-kick-detection.md`): not a half or double time grid,
  but the reference window 120 to 220 ms after the beat sat on long kick tails, and kicks sit up to 74 ms after
  the Beat This! beat. New rule: the kick's attack is found per track by folding the 30 to 120 Hz envelope over
  every beat (`kick_origin`, 20 ms smoothing, half-rise point), and each bar compares the 50 ms from the attack
  with the 60 ms before it. Flagged 10 -> 3 (Delicate Senses and Anthrax: no kick peak near the beat, the old rule
  is kept for them; Braindance 35 %); bar counts unchanged on all 36; `tests/check_arrangement.py` 3 of 3 (case 3,
  a late long-decay sub kick, fails on the old rule); the user's cues on Nacre and Swamp Spirit: 6 of 10 hits
  within 2 bars before and after (Nacre trades bar 88 for 76). Open: Your Echo drops from 84 % to 65 % kick bars
  (still reliable; not checked by ear); whether Delicate Senses, Anthrax and Braindance really lack a four-to-the
  -floor kick is not checked by ear. The 36 JSONs in `docs/data/ref-arrangements/` were rewritten with the rule
  and now hold `kick_origin_ms`.
- 2026-12-11 (premortem): on the user's own BREAK and DROP cues (dee-jay `data/scan.jsonl`, 13 cues on 5 Techno
  roll references) the new kick rule and the old one agree with the cue type equally often (7 of 13). The new rule
  finds the kick in two DROPs the old one missed (Dance of Tandava bar 120, Swamp Spirit bar 144) but also in
  the 8 bars after two BREAK cues (Dance of Tandava and Swamp Spirit, both bar 136), so those breaks lose their
  "break" label; break parts over all 36 fell from 168 to 111 (tracks with a break 33 to 34). Not fixed: the
  oracle is weak (Nacre's BREAK at 76 keeps a kick under both rules, so a user break is not always kickless, and
  the cues may predate map C). Needs the user's ear on those two breaks, or a bass-aware rule (agent AB, B).
- 2026-12-11: device sequences can hold orphan or empty `event_modifiers` entries (CHARGING GREATCOAT T5, event
  27: no event, empty node_plocks). A copy that drops every real-locked trig leaves only those, a shape no device
  sequence has, and tvproj_check failed. Fixed in `tools/tvproj_arrange_pattern.py` (`drop_orphan_modifiers`,
  test case 11). **Fixed in `merge_variant` too (later on 2026-12-11):** `drop_orphan_modifiers` moved to
  `tools/tvproj_arrange.py` and runs after a variant removes trigs; `tests/check_tvproj_arrange.py` case 13 (a
  device-style lock on a dropped trig plus an orphan entry) fails without it (tvproj_check, 4 problems) and
  passes with it.
- 2026-12-11: open-source Tonverk tools checked. Only `romainguerif/tonverk-merger` (MIT, Python, last push
  2026-08-05, made against OS 1.3.3) reads projects: it merges patterns between projects with their kits and
  samples, and runs as a local web page. Its `SCHEMA_SPEC.md` marks `songs` unknown too, and its velocity and
  trig-condition notes are behind ours, so nothing to take over now; its RocksDB 8.1.1 `ldb` route for writes
  identical to the firmware is worth a look if a device ever refuses a rocksdict write. Sample-side tools
  (elmconv, tv7, Tonverk-Kit-Creator) add nothing `tvai kit` lacks, except `.elmulti` (next step 6).

- 2026-11-06 (House LoRA): labelling with the 1.7B LM (`tools/lora/label_dataset.py`) holds about 5.2 GB of the 8 GB card; when the user's Android emulator took 0.9 GB, clips 26 to 29 failed with CUDA out of memory. Mitigated: the labeller resumes from `labels.jsonl` and refuses to write the dataset while a clip is unlabelled (`tests/check_lora_label.py`), so the chain stops instead of training on empty captions. Not fixed: nothing checks for other GPU users before a run; close GPU programs first.
- 2026-11-06 (song reference session): ACE-Step's `cli.py` copies every TOML key onto its args but passes only some to `GenerationParams` (`vendor/ACE-Step-1.5/cli.py:1666-1710`): `sampler_mode`, `velocity_norm_threshold`, `velocity_ema_factor`, `latent_shift`, `latent_rescale`, `fade_in_duration`, `fade_out_duration`, `enable_normalization`, `normalization_db`, `retake_seed`, `retake_variance` and the repaint modes do nothing through `tvai song`. Mitigated: `tvai song` refuses them in `--ace` and `--preset` (`tests/check_song_preset.py`). Not fixed: reaching them needs `tools/ace_cli_codes.py` to patch `GenerationParams` (`docs/song-generation-reference.md` B6).
- 2026-11-06 (song reference session): `reference_audio` picks three 10 s segments with the unseeded global `random` (`acestep/core/generation/handler/io_audio.py:148-163`), so a take with a reference longer than 30 s cannot be repeated and an A/B pair differs by segment too. Work-around for the B2 experiment: cut the reference to exactly 30.0 s (then every `randint` is `randint(0, 0)`). Not fixed in code: `tvai song` has no reference option yet.
- 2026-11-06 (wave 2, agent C, checked by the main session): agent Z's scratch `out/raw/research-Z/filter_test.py` runs `equalizer=...:g=G` forward and reversed, which applies the gain twice, so its S3 'other -3 dB at 350 Hz' was a -6 dB cut and the v3 to v5 rows of `docs/data/agent-Z-mix-clarity.md` section 4a measure a -6 dB cut. S3 is dropped already (section 7b); if it comes back, re-measure with `tools/research/stem_remix.py`, whose peak `db` is the total after both passes (test: `tests/check_stem_remix.py`, -6.00 dB at 1 kHz).
- 2026-11-06 (wave 2, agent B): `tools/research/clarity.py` `wash_and_rise` prints a numpy RuntimeWarning (mean of an empty slice) for onsets near the end of a clip. The medians skip those values, so the output is unchanged; not fixed.
- 2026-11-06 (wave 1, agent Y, checked by the main session): wind gate v1 (`out/raw/research-Y/wind_gate.py`: tilt-removed flatness 2-10 kHz <= 0.30 and breath-frame flatness 2-8 kHz <= 0.30) fails the human references by more than the AI takes (full "other" stems: Notre Dame f2 0.435, PAAX 0.471, SHAMS sft1-scr 0.397). It was calibrated on solo factory flute notes only, so it measures stem type, not AI dirt. Do not use it or promote it to `tools/` until it is recalibrated on solo wind passages after the same separation (`docs/data/agent-Y-wind-processing.md` section 6). Which wind parts: the user answered on 2026-11-06 (HANDOVER item 45): the earlier songs' winds, the ya-leil-v2 trumpet ('other' stem, 92 to 98 s) and the ARABIAN DREAMS ney solos; SHAMS stays without winds.
- 2026-11-06 (agent Y): the `afftdn=nr=10:nf=-45` denoise in `tvai_remix.py:58` takes about 10 dB off the 4-16 kHz air band of an "other" stem (SHAMS sft1-scr 92-98 s: air -35.8 to -45.5 dB). Nobody has checked it by ear; it works against the user's "not thin" goal.
- 2026-11-06 (agent Z, checked by the main session): the clarity bin-overlap measure is a ratio artefact where the target stem is 15 dB or more under the masker (bass against 'other' above 250 Hz). Read level shares instead. With the reference stems filled in, 'other' holds 35 % (Notre Dame) and 50 % (PAAX) of the 250-500 Hz energy against 15 % in sft1-scr, and the references' 'other' is as wide or wider. So Z's filter steps S3 (other -3 dB at 350 Hz) and S5 (narrow other) are not supported. What stands out in sft1-scr is the vocal at 74 % of the low-mid (`docs/data/agent-Z-mix-clarity.md` section 7b).
- 2026-11-06 (agent Z): the caption hypothesis (the atmosphere words wash out the mix) has no support yet. ACE-Step treats them as ordinary caption tokens. No paper found compares them. The one wash measure (valley depth 500 Hz-8 kHz) is deeper in the keyword takes (-33.7 dB sft1-scr) than in the favourite (-30.0). The controlled test is the DiT-only caption A/B (a), approved by the user; design in section 5 of Z's report. Update 2026-11-06 (wave 2, A/B (a) run on four pairs, `docs/data/agent-Z-mix-clarity.md` section 7c): INCONCLUSIVE by the 5e rule, and no pair shows the predicted effect: valley B minus A -0.13, -0.15, +0.86, +0.19 dB (the one change over 0.5 dB goes against the hypothesis). With the LM codes held, the three words do not measurably wash out the decode. Open until the user has listened to the pairs (Mac `Music/SHAMS CAPTION AB 2026-11-06`); the keyword rule stays. Not tested: the LM's share (variant (b), not approved).
- 2026-11-06 (main session): `bass_tells.py` odd3 compares the 3rd harmonic with the fundamental, so a low-pass under the 3rd harmonic lowers odd3 by construction (SHAMS sft1-scr, bass low-pass 150 Hz: odd3 -18.3 to -22.7, bass crest 12.1 to 9.4 dB). A gate PASS after a low-pass means the saturation products were removed, not that the source bass is clean.
- 2026-11-06 (user, after the SHAMS takes): the mix sounds dirty and washed out; instruments must not sound thin, and each must own its space; wind instruments (flutes, trumpets) should sound cleaner. The user suspects the atmosphere words of the eight caption keywords. Measured hint, not a cause: SHAMS tur2-off has about 3 dB more 60 to 250 Hz and 250 Hz to 2 kHz than the favourite advox-sft_02 (which had no keywords), not like for like (raw against mastered). Research plan: HANDOVER item 42 (agents Y and Z).
- 2026-11-06: `tests/check_song_eval.py` calls the real `cmd_song`, which refuses to start while `vendor/ACE-Step-1.5/instruction.txt` exists, so the test fails with "Remove ... instruction.txt first" when it runs during a real ACE-Step generation (seen once on 2026-11-06; it passed 19 of 19 before and after). The test should point `tvai.ACE` at a temporary folder.
- 2026-11-06 (agent X, checked by the main thread in `out/raw/ancient-echo-v3/log_echo3-*-official.txt`): ACE-Step's LM does not rewrite the caption in `tvai song` runs. `tvai song` always passes bpm, keyscale, timesignature and duration, so Phase 1 is skipped (`vendor/ACE-Step-1.5/acestep/llm_inference.py:1424-1428`, log line "Phase 1: Using user-provided metadata (skipping generation)"), and the Final DiT Prompt holds our caption word for word with and without `--own-caption`. So `--own-caption` changes nothing in practice (the `tvai.py` comment is corrected, 2026-11-06), the CLAUDE.md ACE-Step lines that say the LM rewrites the caption by default are wrong, and the research doc section 8 reason "the LM rewrote it" for advox-sft_02 most likely does not hold (its logs are deleted, so UNCONFIRMED for that take). CLAUDE.md was held by another session on 2026-11-06 and is not corrected yet.
- 2026-11-06: `lyrics/arabian-dreams-love.txt` (2026-11-05, before the ban) holds the banned vocatives "يا حبيبي" (ya habibi) and "يا روحي" (ya rouhi) in its verses, chorus and bridge. The file is superseded (ARABIAN DREAMS v2); do not reuse it without rewriting those lines.
- 2026-11-05 (bass and settings test, `docs/ai-sound-and-mix-research.md` section 8): the AI bass the user hears as clipped has a strong 3rd harmonic (odd3 -13 to -17 dB, references -22 to -36) and sits 1 to 3 dB hot; `dcw_enabled=true` on sft makes the take 10 to 14 dB duller; nothing stops `--ace` passing it. Update 2026-11-06: the bass gate is in `tools/research/eval_gate.py` (calibrated on echo-b-sft_01 within 0.5 dB of the section 8 table). The same seed does not reproduce a take because ACE-Step's LM is not seeded for one take (`docs/data/agent-X-acestep-code-reuse.md`, Q1); `tvai song` now keeps the LM codes and `--codes` reuses them, so a VAE pair is one song (`1a21688`). Still open: a fresh run with the same seed is still a new song.

- 2026-11-05 (AI sound and mix research, `docs/ai-sound-and-mix-research.md`): ACE-Step mixes the vocal 6 to 18 dB louder against the music than the house references (vocal minus instrumental -2.5 to +1.3 dB against -8.9 to -17.2), with 5 to 13 dB more 5 to 8 kHz energy, and 17 of 20 takes open with no kick or bass for 8 or more bars. No step in `tvai` remixes stems or builds a DJ intro yet; prevention list in the research doc, section 4.
- 2026-11-05 (same research): the 8 to 16 kHz band flickers beat to beat (std 3.1 to 6.7 dB, references 2.5 to 3.1), and sft takes have an almost mono top (side over mid median -15.6 dB, turbo -4.4). `tvai song` writes 16-bit WAV (`audio_format = "wav"`; `wav32` exists) and does not set `use_adg` on sft. Untested: wav32, ADG, DCW, the `scragvae` VAE (download, needs approval).
- 2026-11-05 (version 2): the caption words "smooth gentle highs" and "restrained sub bass" did not move the high band (above 6 kHz: -16.1 to -22.9 dB against -15.4 to -22.4 in version 1) and lowered the 0 to 250 Hz share in only two of eight takes (`docs/arabian-dreams-plan.md` section 14). A tonal fix for the user's "bass and treble too much" would have to be an EQ in `prep song`, which does not exist yet.
- 2026-11-05 (version 2): `tvai_ref.kick_to_bass` counts every harmonic sound from 30 to 250 Hz as bass, so a cello or a low pad lowers the figure as a louder bassline would (palette A takes: -8.8 to -10.6 dB). A bass-stem measure (after `tvai stems`) would separate them.
- 2026-11-05: `kioclient copy <folder> <smb Music/>` to the MacBook failed part-way on 2026-11-05 ("Could not write to file", a 37.8 MB `.part` left behind) at about 1.2 MB/s; copying one file at a time with an md5 check and a retry worked. The 2026-11-05 version 1 folder copy had worked.
- 2026-11-05 (ARABIAN DREAMS version 2): ACE-Step's LM rewrites the caption by default (`use_cot_caption`, `vendor/ACE-Step-1.5/docs/en/INFERENCE.md`; `cli.py` puts the LM's caption into `params.caption`), so the DiT gets a paraphrase. Every `tvai song` run before 2026-11-05 most likely did; that may be why ya-leil-v2 ignored "Hijaz". `tvai song --own-caption` (`dc90d6d`) turns it off, but it is off only when asked. Not yet compared by ear: whether takes with the rewrite or without it sound better.
- 2026-11-05 (version 2): ACE-Step cuts the DiT prompt (instruction, caption, metas) at 256 tokens, with the metas (BPM, key, duration) last (`acestep/core/generation/handler/conditioning_text.py`). `tvai song` neither counts nor warns, so a caption over about 190 tokens would silently lose them. The version 2 prompts are 205 and 209 tokens.
- 2026-11-05 (version 2): `prep_song` masters every song to -12 LUFS: about +2 dB of gain and up to 3 dB of limiting on the version 1 songs (crest 15.1 to 16.8 dB raw, 12.1 to 13.9 after). The user's clean-vocal rule (2026-11-05) excludes a loudness push. `tvai song --eval` skips it for listening files, but `prep song` still applies it to the approved take for the Tonverk. Whether the card files keep the club master is the user's call.
- 2026-11-05 (version 2): `tools/research/song_balance.py` (loudness, true peak, crest, full-scale samples, band balance, kick-to-bass against the reference profiles) is a standalone script, not a gate in `tvai song`; see the 2026-11-01 entry on song gates.
- 2026-11-05 (ARABIAN DREAMS wave 1, agent U, `docs/data/agent-U-arabian-candidates.md`): the plan's held-ney path is wrong: the file is `User/Elektron Site/EuroKlang/Melodisch/Euro Flute 03 D4.wav` (checked on the card). Plan section 4 corrected.
- 2026-11-05 (agent U): `docs/data/factory-catalogue.csv` roots are wrong for `Moonlit` (C2-rooted, catalogue says C1), `Dream Melt` and `Tunnelvision` (C3-rooted, catalogue says C2), and its f0 for `CHORD Ken` (54.7 Hz) is a low partial, not the chord root. Measure before pitching any catalogue sample; `tools/factory_catalogue.py` not fixed.
- 2026-11-05 (agent U, confirmed in the main session: 0.01 % of Moza Winds' energy lies in 8 to 16 kHz): no wind file on the card reaches the M1 air band (8 to 16 kHz). Working decision: Moza Winds stays on T3 key 71 as the low desert wind; the air band is left to the hats and the reverb. Reverse: layer `Blöta Dagar` (56.6 % above 8 kHz, peaks at 0 dBFS, maybe rain) or keep the record crackle.
- 2026-11-05 (agent U): `Soft Hum 5th` at note 62 lasts 12.47 s, longer than the 4-bar retrigger (7.869 s), so each retrigger cuts it mid-cycle; it also holds a major third about 20 dB down (F# on D, which is inside Hijaz on D). Fallback `Wet Amp` (8.02 s at D). Check the retrigger in `tools/tvproj_render.py`.
- 2026-11-05 (agent U): no bass candidate decays to -30 dB within one 8th note (246 ms) at 122 BPM; all ring 1 to 3 s and overlap the next offbeat. Shorten with AMP DEC or `trim = "auto"` (END) on T4 when the spec is written.
- 2026-11-05 (agent U): `CHORD Ken`, `PC Short Shaker` and `PC Ride Bell Nat` are 44.1 kHz 16-bit and `Moonlit` is 32-bit float WAV; the device load of these formats in a project is not tested.
- 2026-11-05 (ARABIAN DREAMS wave 1, agent V, `docs/data/agent-V-arabic-instruments.md`): plan section 8's darbuka doum gate (centroid under 400 Hz, decay 200 to 400 ms without a level) is stricter than the factory conga measures (centroid 1527 Hz, t30 101 ms, f0 165.8 Hz; reproduced in the main session). Agent V uses 150 to 900 Hz and t30; the frame drum ("under 200 Hz") and riq gates have no sourced numbers; zills ring 1 to 2 s only for the one-hole sagat, Western zills ring 3 s or more. Gates are first guesses until the first Stable Audio batch is measured.
- 2026-11-05 (agent V): plan section 4 gives no key list for T6; agent V assumed the T2 layout (60 62 64 65 67 69 71 72). ACE-Step takes the tempo from `bpm`, so "122 BPM" in the oud caption (plan section 8) is redundant.
- 2026-11-05 (sibling check with dee-jay, D39 there): the tags in `/mnt/Storage/Music/Music/` are an older flash-drive copy; 113 comments differ from the Serato library (dee-jay `docs/FINDINGS.md` item 3). Reference work here may read the audio, never the tags. Current labels: dee-jay `data/tagger/predictions.jsonl` and its Serato copy.
- 2026-11-05: the user's style word for warehouse (and raw) techno is `industrial` (dee-jay D34, the user: "they are the same for me"). This project, `docs/handbook-notes-dj.md` and the DJ handbook still say warehouse. Map the word when picking references from dee-jay labels. **Settled 2026-11-05 (user): `industrial` for all warehouse and raw techno**, in every project. Done here: CLAUDE.md, `STYLE_WORDS` in `tvai.py` (warehouse and raw techno now tag `ind`; no manifest row had `wrh`), notes at the top of both handbook-notes files. The handbooks themselves still say warehouse (see the 2026-11-05 handbook entry).
- 2026-11-05: the DJ handbook's cue map (`/mnt/Storage/tonverk/techno-dj-handbook.html`, `p-cues`, 6 pads, copied in `docs/handbook-notes-dj.md` section 2) differs from the map the user chose in dee-jay (D28, 8 slots). Registered there as R59. **Settled 2026-11-05 (user): the cue map always follows dee-jay.** `docs/handbook-notes-dj.md` is marked; the handbook's `p-cues` and `p-tags` sections still teach the old map and `#warehouse` tags. That rewrite belongs to the handbook project (`/mnt/Storage/tonverk/CLAUDE.md` now records both rulings) and has not been done.
- 2026-11-05 (ARABIAN DREAMS plan): ya-leil-v2's vocal stem is A natural minor (A 22, E 18, D 18, G 12 % of voiced frames; Bb 1.5, C# 4.5 %), although its caption asked for "Hijaz melodies". ACE-Step accepts only major or minor keyscales (`vendor/ACE-Step-1.5/acestep/constants.py`, `KEYSCALE_MODES`) and did not follow the maqam in the caption. Plan: keyscale test with a pitch-class gate (`docs/arabian-dreams-plan.md`, section 7). **Run 2026-11-05:** no keyscale makes ACE-Step sing the flat 2nd: Eb stays at 0.5 to 3.0 % of voiced frames in all six clips (gate: at least 5 %). G minor seed 1102 is closest (6 of 9 checks, D 48 %); D major sings E about 21 %. Table and working decision D8 in the plan. Still open: Eb, held notes and voiced share; wave 2 tries more seeds and `--model sft`. **Wave 2 (2026-11-05):** the four 4-minute turbo songs repeat the pattern (Eb 0.7 to 2.2 %); both `--model sft` songs sing Eb 13 % and pass 7 of 9, but drop the F# (0 to 0.9 %), so the voice is closer to Maqam Kurd than Hijaz. Working decision D10 in the plan. Open: no clip yet sings both Eb and F#.
- 2026-11-05 (wave 2): `prep_song` locks the tempo of beatless material too. The ACE-Step ney take 2 (no percussion) measured 133.88 BPM and was stretched 9.7 % slower to 122 (`out/raw/arabian-dreams/log.jsonl`, `stretch` 1.0974). Its raw file is unstretched in `out/raw/arabian-dreams/raw/2026-11-05/ace_adney_3501/`. Not fixed: `prep_song` has no beat-strength check before the stretch.
- 2026-11-05 (wave 2): `tvai.load(mono=True)` downmixes with ffmpeg's default matrix, 0.707 per channel, so a stereo file with equal channels loads 3 dB louder (measured: 0.5 in both channels loads as 0.707). `tvai.py` itself uses it only where level does not matter (onset flux) or on mono files; `tools/research/audition.py` now lowers the whole file when the sum passes -1 dBFS. Any new code that loads mono and saves without levelling can clip.
- 2026-11-05 (wave 2): Stable Audio small-sfx gave no darbuka ka bright enough for agent V's gate in 16 candidates (centroid 0.7 to 1.9 kHz, gate 2 to 5 kHz), and the ACE-Step ney ignores "slow long notes, breath" (no held note of 1.5 s, breath 3 to 5 % of frames). Fallbacks in the plan, section 8: a tek played quieter for ka; the factory flute for the held ney note.
- 2026-11-05 (fixed, `617d2ba`): `onsets()` raised "min() iterable argument is empty" when a short clip's flux peaked on its last frame (75 ms ka hits). It now returns one onset; `tests/check_onsets.py` fails on the old code.
- 2026-11-05 (fixed, `359a06b`): `tvai song` logged `"sections"` before `**info`, and `prep_song`'s info holds `sections` as a count, so the log row lost the section list and `tvai stems` failed with "'int' object is not iterable" on every song made by `tvai song`. Fixed by putting the list last; `tests/check_song_log.py` fails on the old order. The six keytest rows in `out/raw/arabian-keytest/log.jsonl` were repaired by hand (copy of the old file next to it). The two song rows in `out/log.jsonl` (2026-11-01) still hold lists, checked. Still open: `tvai stems` cannot reuse separator output from an earlier failed run; it separates again.
- 2026-11-05: the card is mounted at `/run/media/USER/Tonverk` through a USB card reader (Genesys Logic 05e3:0764, `/dev/sdb1`, exFAT, label Tonverk), not through the Tonverk's USB DISK MODE. `find_card()` in `tvai.py` matches the Elektron vendor id 1935 only, so `push` and spec `trim = "auto"` stop with "card not found" while the card sits in the reader. Options: card back in the Tonverk (disk mode), or `find_card()` also accepts an exFAT volume labelled Tonverk with `User/` and `Elektron/` folders (the user's call; the vendor check is a safety check). **Settled 2026-11-05 (user): accept the reader.** `find_card()` now takes either route (`card_candidates`, `tests/check_find_card.py`, 9 PASS); on this card it returns `/dev/sdb1` at `/run/media/USER/Tonverk`. Correction: `trim = "auto"` never needed `find_card()`; `tools/hit_envelope.py` reads `/run/media/USER/Tonverk` directly.
- 2026-11-05: the spec format cannot write a bus compressor keyed by BUS IN 1 to 4 (manual p. 103; only MAIN and TRK1 to 8 are written), nor send machines. ARABIAN DREAMS needs BUS 3 keyed by BUS IN 4 (vocal ducks the music): a device step (plan section 10).
- 2026-11-05: `tools/research/pitch_profile.py` and `tools/research/vocal_blocks.py` (pitch classes, held notes, per-8-bar vocal blocks) are standalone scripts, not wired into `tvai stems` or a gate. The vocal gate of the ARABIAN DREAMS plan uses them by hand.
- 2026-11-05: `beat_this_downbeat` and `phrase_starts` are tested only on AI songs and a synthetic song. The user's 466 hand-set cues in dee-jay (`data/scan.jsonl`, on Serato grids) are the first real test set. Not run yet.
- 2026-11-01: `song` and `stems` have no gates yet (true peak, samples at full scale, stem sum, limiter reduction, crest). See HANDOVER.md, fix plan item 6.
- 2026-11-01 (fixed before 2026-11-05: `tvai song --model sft`): `cmd_song` has no option to pick the ACE-Step SFT model (50 steps, guidance about 7, shift 3.0). The model is downloaded in `vendor/ACE-Step-1.5/checkpoints/acestep-v15-sft` but untested on 8 GB.
- 2026-11-01: `cmd_stems` separates from the mastered song, not from RAW or the stretched-only audio.
- 2026-11-01: neither song has been re-run with the new `master()` (ceiling -2 dBFS, release 200 ms, gain at most 1 dB) and `lock()` (no stretch within 1%, R2, float). The card still holds the old versions.
- 2026-11-01: the R2 float output of `lock()` is untested on a real stretch (only the synthetic 138 to 133 BPM loop ran).
- 2026-11-01: `tests/check_prep.py` does not check the -2 dBFS ceiling.
- 2026-11-01: loops and one-shots already on the card were made with the -0.8 dBFS ceiling, so they sit slightly louder than new ones.
- 2026-11-01: `tvai_ref.py` (reference profiler) is a standalone script, not wired into `tvai ref`, `song` or `stems`.
- 2026-11-01 (profiler agent): `tvai.beat_this_downbeat` votes over Beat This! downbeats whose 4-beat gap share is only 0.48 to 0.72 on the three reference songs. Its reliability on real tracks is unchecked.
- 2026-11-01 (profiler agent): `tvai_ref.py` does not yet report phrase starts and part lengths, or stem metrics (vocal active %, held notes). Key (C# minor 12A for all three) is unvalidated and may be biased. Kick-to-bass was only checked on synthetic audio. Notre Dame - Inception has side/mid above 1 in the mid and high bands, cause not checked.

## LSP plugins A/B (2026-11-01), song 2 RAW at +1.0 dBFS pre-limit, ceiling -2 dBFS

Run through ffmpeg `ladspa` (file `lsp-plugins-ladspa`, plugin label `http\\://lsp-plug.in/plugins/ladspa/limiter_stereo`, controls c0..c32 by order; list them with `controls=help`).

| Limiter | True peak | Reduction | LUFS | 3rd harmonic of a clipped 50 Hz tone |
|---|---|---|---|---|
| ffmpeg `alimiter`, release 200 ms (current) | -1.00 dBTP | 2.4 dB | -14.1 | -42 dB |
| LSP limiter, release 6.7 ms, oversampling 8 | -2.00 dBTP | 0.5 dB (aligned) | -14.1 | -17.8 dB |
| LSP limiter with ALR, release 100 ms | -2.00 dBTP | 5.5 dB | -16.4 | -38 dB |
| LSP limiter with ALR, release 500 ms | -2.10 dBTP | 6.0 dB | -17.1 | -51 dB |

Result: not adopted. The LSP limiter release is capped at 20 ms, which is one cycle of a 50 Hz wave, so it distorts bass more. Its slow ALR stage fixes that but costs 2 to 3 dB of loudness. Its one advantage is true-peak-safe oversampling, and `alimiter` already passes the -1 dBTP gate. The 50 Hz test is a worst case with a sustained, clipped tone, not music. Not tested: `mb_limiter_stereo` on the low band only, `compressor_stereo` glue, `deesser_stereo`. Nobody here has listened to any of these.
- 2026-11-01: master settings are one fixed preset for every song. The user wants per-song and per-section decisions (for example lower bass and different compressor settings in a deep house intro, changing in the breakdown). Plan and rules are in HANDOVER.md, "Compression: research and rules". Not built.

## ACE-Step base model, lego task for vocals (2026-11-01), one test

- Setup: `acestep-v15-base` downloaded (4.5 GB). Source: 31.5 s (bars 113 to 128) of song 2's own drums + bass + other stems, normalised to -3 dBFS. `task_type = "lego"`, `lego_track = "vocals"`, Arabic chorus lyrics, `config_path = "acestep-v15-base"`, 50 steps, guidance 7, shift 3, 0.6B LM. Files in the session scratchpad `.../scratchpad/lego/`.
- It runs on the 8 GB card: 14.7 s total, no memory errors. The CLI skips the LM for lego and uses the DiT directly.
- Result looks wrong: the output has no correlation with the instrumental (-0.002), so it is a separate track, but it is active 100% of the time (original vocal 44%), voiced 44%, median pitch 667 Hz (original 294 Hz), strongest energy in one band at 625 to 700 Hz, almost nothing above 6 kHz, no held notes. That looks like a drone, not a sung vocal. Nobody has listened.
- Not tried: other seeds, a shorter lyric, a caption without style words, `complete` task, the `xl-base` model (needs 12 GB), lego on a drums-only source. One seed is not proof the task fails.
- Conclusion so far: generating a vocal for an instrumental with lego is not shown to work. Keep separation for now.
- Three more lego runs (same setup): A = seed 21; B = caption "female vocal" and a 2-line lyric; C = drums-only source. All three look like the first: active 95 to 99% of the time, strongest energy at 625 to 700 Hz, no held notes (longest 0.4 to 0.5 s), median pitch 667 to 676 Hz (A, B) and 348 Hz (C, voiced 56%, still peaks at 700 Hz). Seed, lyric and source did not change the pattern, so it points to a setup problem (for example offload or precision on 8 GB, or the lego input format) more than bad luck. Not tested: the same task on a larger GPU, a different precision, or the Gradio UI. Decision: keep stem separation; do not use lego for vocals on this setup. Nobody has listened.

## User feedback on the 2026-11-01-v3 songs (usage 76%)

- Heard on the Tonverk: "fire", but vocal and treble too forward, bass could go up, many artefacts, and the sound quality drops at the chorus around 1:14.
- Measured at 1:14 (song 2, `122_Am_ya-leil-v2_01_full.wav`): 60 to 73 s is a breakdown (drums stem -46 dBFS RMS, loudness -18.1 LUFS). At about 74 s the drums return and loudness jumps to -13.6 LUFS (+4.5 dB). Sub band (below 150 Hz) takes most of the power (-0.8 dB relative to total) while the 150 to 500 Hz band is weak; vocals -23 dBFS RMS. No limiter flat tops (0.000%), so the artefacts do not come from the limiter. Song 1 has a similar step at 76 s (vocal stem silent there, bass up 6 dB), less marked.
- Not yet known whether the artefacts are in the ACE-Step RAW, in the stems (separator) or from the master. Next check: compare RAW, full mix and stems around 74 s.
- 2026-11-01 (user headphones, song 2 `_full.wav`): artefacts and the quality drop at the chorus (about 1:14) are in the ACE-Step RAW. The full file equals the RAW times 1.255 (+1.97 dB) after a 0.457 s trim, with a constant residual of -50.8 dB in every window (20 to 40 s, 60 to 73 s, 76 to 90 s, 100 to 120 s, 200 to 220 s). So the master adds nothing audible, and the separator is not involved (the full file is not separated). RAW spectra: the breakdown (60 to 73 s) has a 99% rolloff of 1.7 kHz; the chorus (76 to 90 s) has a centroid of 3.7 kHz with more energy above 12 kHz than the groove before it. Next test: SFT model on the same caption, lyrics and seed, running into `out/sft-test` (not `out/`).
- 2026-11-01 remix tool `tvai_remix.py` (CPU only): adds small deltas of the vocal stem and the 70 to 300 Hz bass stem to the finished mix, plus a per-bar 5 kHz shelf cut, from an editable JSON plan (default: vocal -2 dB and treble -1.5 dB, each 1 dB more on bars louder than the median by 2 dB, bass +2 dB). Result on song 2 (`out/2026-11-01-v4-remix/`): 2 to 6 kHz down 1.8 to 2.4 dB, above 6 kHz down 1.7 to 3 dB, 70 to 300 Hz up 0.5 to 1.0 dB relative, loudness within 0.4 dB, true peak -1.90 dBTP. Not listened to. It is not wired into `tvai`, and the default plan is a guess.
- 2026-11-01 SFT test (`out/sft-test/`, same caption, lyrics and seed, no stems made): the arrangement is a different song, not the same one with better detail. HF flatness at 6 to 16 kHz: turbo rises from 0.66 (groove) to 0.75 to 0.78 in the chorus; SFT stays at 0.61 to 0.69 all song. SFT loudness is flat (-13.2 to -13.7 LUFS in all four windows), so it has no chorus lift; at 100 to 120 s it has almost no energy above 6 kHz (-33 dB). Whether it sounds cleaner is for the user's headphones to say. Measured with the same BPM trick: 123.04 BPM again.
- 2026-11-01 user listening: the remix of song 2 is much better than the v3 mix. SFT is "overall better" but stutters more and has too much midbass (user guessed 180 to 250 Hz). User found a stutter at 2:36 (about 156 s).
  - Stutter, measured on the turbo RAW-derived mix (the remix is identical there): bars 78 and 79 (151.5 s and 153.4 s) break the bar pattern (envelope correlation with neighbouring bars -0.19 and 0.24, up to 30 dB off), with dropouts at 152.4, 153.1, 154.69 (180 ms, 21 dB), 155.69 and 156.06 s. So it is in the ACE-Step output (the known 0.3 to 1.3 s dropouts), not from the master or remix. In the SFT song bars 72 to 77 (138 to 148 s) break the pattern even more (corr -0.12 to 0.15).
  - Midbass in SFT vs turbo: 180 to 250 Hz is the same or lower (-18.1 vs -17.2 dB; -22.3 vs -22.1 dB). The excess is at 250 to 400 Hz: +2.8 dB at 250 to 320 Hz (100 to 120 s) and +4.7 dB at 320 to 400 Hz (200 to 220 s). SFT is lower at 100 to 150 Hz in the first window.
- 2026-11-01 stutter patch: `tvai_patch.py` (CPU, not wired into `tvai`) replaces bars that break the bar pattern with the same-position bar from 8 or more bars away that is itself good, with 15 ms crossfades. Song 2 remix, bars 78 and 79 (151.5 to 155.4 s) patched with bars 86 and 63: envelope correlation with neighbours -0.24 and 0.27 became 0.91 and 0.85, max deviation 33.5 and 27.5 dB became 6.4 and 9.1 dB, join steps 0.04 to 0.07 (typical 0.09), true peak -1.90 dBTP. File: `out/2026-11-01-v4-remix/122_Am_ya-leil-v2_01_remix_patched_full.wav`. The copied bars repeat the vocal from bars 86 and 63. First version had a click at the end join (step 0.96); fixed. Whole-range scan (140 to 175 s) flags 7 bars, but bars 73, 75, 84, 87 and 88 look like normal fills and were left alone. The dip at 156.06 s (bar 80) was not patched; bar 80 now correlates 0.90. Not listened to. Auto-patching the whole song is not done.
- 2026-11-01 CORRECTION: the bar patch above was wrong. Bars 78 and 79 (151.5 to 155.4 s) are a deliberate vocal-only break: drums, bass and other stems at -56 to -59 dBFS, vocal at -20 to -22 dBFS. The detector read the break as dropouts, and the patch pasted groove bars into it, which made the transition after 2:31 weird (user report). `..._remix_patched_full.wav` should not be used. The break is not a dropout; the stutter the user heard at 2:36 is inside the vocal in that break (vocal dips at 152.44, 153.12 and 154.69 s). `tvai_patch.py` cannot tell breaks from dropouts and must not be run on a whole song: it needs a check of the stems (all stems silent except one means a break).
- 2026-11-01 chorus noise at 1:33 and 5:27: the RAW has it too (peaks 0.4 to 0.5, no clipping), so it comes from ACE-Step's decoding. The ACE-Step "other" stem (trumpet and lead) at 92 to 98 s has spectral flatness 0.59 in 2 to 10 kHz (noise-like); the vocal stem is silent there (-52 dBFS), so the chorus noise is not the vocal. Reverb cannot be removed cleanly.
- 2026-11-01 `tvai_remix.py` now also takes `other_db` and `denoise_other` in the plan: FFT denoise (`afftdn nr=10`, delay of 1200 samples measured and removed) of the other stem as a delta, plus a level lift on loud bars (+1.5 dB). First attempt without the delay fix lost 2.5 dB of loudness across the whole song. File: `out/2026-11-01-v4-remix/122_Am_ya-leil-v2_01_remix2_full.wav`; loudness within 0.1 dB of the remix, true peak -1.90 dBTP, crest 15.4 dB (gate range 9 to 15, a warning). Not listened to. Note: the remix plan JSON of the first remix was overwritten by this run's plan.
- 2026-11-01 Agent E (Tonverk project files, `docs/tonverk-project-files.md`, card not connected): projects are RocksDB, not LevelDB (HANDOVER step 4 corrected). Writing patterns or songs into a project is not feasible for `tvai` yet (layout unknown publicly, high risk). Track presets (`.tvpst`, extension from the Elektronauts Overlook thread, not the manual; manual 9.1.4 p.34 covers preset load/save) are the lowest-risk first experiment. Sample paths in projects are card-relative, no hash; a missing sample stays missing. Open: Overlook's licence; tonverk-merger SCHEMA_SPEC.md URLs returned 404 for the agent.
- 2026-11-01 Agent A (`docs/tonverk-file-matrix.md`, card not connected): checked in the manual text: SFZ appendix starts on p.125 (not p.124); the move/delete warning is on p.26, p.74 and p.75 (the agent said 74 only; CLAUDE.md's p.75 is also right). Wavetable `_wt` naming on p.20, sizes up to 4096 on p.19. No MIDI file import in the manual. Factory library inventory and gap analysis are UNKNOWN until the card is readable; `.eldrum` loading on the device is still unconfirmed.
- 2026-11-01 Agent C (`docs/library-system.md`, dry run only, card not connected). Checked: 654 files in `out/`, `log.jsonl` 60 lines, `gates()` true-peak limit -1 dBTP at `tvai.py:146`. Found, not fixed:
  - `gates()` warns at true peak above -1 dBTP, but `master` limits sample peaks to -0.8 dBFS, so mastered files fail the gate; the agent measured all 20 v2 one-shots and loops above -1 dBTP, 4 above 0 dBTP (not re-measured by the main thread).
  - One-shot slugs are cut mid-word (`a-deep-electronic-ki`).
  - `log.jsonl` has no lines for v3, v4-remix and sft-test output, and misses 8 full stems.
  - `cmd_push` (`tvai.py:935`) cannot write the proposed `AI/Songs/` and `AI/Library/` layout.
  - The migration table marks v2 and v3 as "keep candidate"; the user's answer (keep everything except today's AI output) makes all 2026-11-01 batches archive or removal candidates, apart from `raw/` and `log.jsonl`. The user picks.
- 2026-11-01 Agent B (`docs/composition-workflow.md`). Recommendation: route 3 (4 to 16 bar building blocks per role at project tempo and key, arranged on the Tonverk) as the one route for all three purposes; route 4 (hybrid) for finished songs; route 2 (separate vocal and glue) not now, ACE-Step lego for vocals failed in four runs. Checked by the main thread: Recorder can sample MAIN after the main FX into USER/RECORDINGS (manual lines 3958 to 4045, a bounce route, untested); ACE-Step LICENSE is MIT. Not checked: Rubber Band round-trip numbers (R2 LSD 5.5 dB), Stable Audio 3 licence summary. Found, not fixed: the agent's scratch `grid_key.py` gave an invalid 122.00 BPM for song 1 (true 123.0) and must not be reused for tempo.
- 2026-11-01 Agent D (`docs/club-mono-mix.md`; scripts and JSON results copied to `docs/data/club-mono/`, scratch WAVs in `/tmp/claude-1000/agentD/` not kept). Full-mix mono-sum loss is small (0.4 to 0.5 LU); the problems are short sections and the wide `other` stem (worst section -4.4 LU) and drum highs (correlation down to -0.24). Worst band losses: high -5.0 dB (song 1 bar 121), -3.6 dB (song 2 bar 181). Proposed chain: side-only high-pass at 200 Hz, optional -3 dB side shelf above 4 kHz per section; proposed club target -12 to -12.5 LUFS (conflicts with the current -10 LUFS loop and song target; user decides). Found, not fixed: no mono gate in `tvai.py`; at -11.5 LUFS the limiter takes 3.2 dB, over the 3 dB gate; song 2 kick-to-bass -7.45 to -7.71 dB is already below the reference range (-5.9 to -7.0), so "bass up" needs a kick check first; song 1 RAW not run through the chain.
- 2026-11-01 CORRECTION 2 (user confirmed): bars 78 and 79 (151.5 to 155.4 s) ARE a real dropout/stutter, not a deliberate break. The wording "not a dropout" in the correction above is wrong; what was right is that pasting groove bars made a weird transition. Repair route tried: ACE-Step repaint of RAW 150 to 158.5 s (turbo, seed 11, 80 s crop, batch 1). Outside the span the audio is preserved (residual -74 dB). Inside, the arrangement changed (kick present, vocal weaker). Spliced into the remix2 song at +3.12 dB (fitted on 6 s of context each side), 5 kHz high-shelf -2 dB, 30 ms crossfades, limiter over a 1 s margin each side only: `out/2026-11-01-v4-remix/122_Am_ya-leil-v2_01_remix2_repaint_full.wav`. Bar RMS in the span went from -24.7/-22.2 dB to -16.4/-16.1 dB (neighbours -16.9 to -18.6). Gates ok, true peak -1.70 dBTP, rest of the file bit-identical to remix2. Not listened to. The repainted bars carry no vocal/stem-level remix deltas.
- 2026-11-01 card read (Tonverk connected, read-only; inventory of 7751 files in `docs/data/card/inventory-2026-11-01.tsv`):
  - Factory library: 4305 multi-sample files (synths, bass, acoustic hybrid incl. choirs and flutes, waveforms), 1003 drum-set files (754 synthetic, 112 acoustic hybrid, 56 utility), 1030 single samples (705 drum hits, 214 tonal: basses, chords, 6 drones, leads, 6 pads, phrases; 62 textures; 49 FX), 175 presets (`.tvpst`), 75 wavetables (no `_wt` suffix, so 2048 default), 8 project files.
  - Gaps for AI: tempo loops (only 3 factory phrases carry a BPM, all 120), vocal phrases (only choir instruments and 3 vox presets), Arabic or maqam melodic material (none by name). Drums, basses, chords and textures are well covered; do not generate kicks or basic drum hits.
  - CORRECTION to Agent E: sample paths in presets (`User/Presets/AIO.tvpst`) and in project `.sst` files are absolute, `/mnt/sdcard/Elektron/...` and presumably `/mnt/sdcard/User/...`, not card-relative. `.eldrum` files use paths relative to the file. Projects confirmed RocksDB 8.1.1 (`User/Projects/Factory/LOG`).
  - `.tvpst` is plain TOML (709 lines for a Subtracks preset: `gen_machine = '2'`, 8 key zones with `sample = '/mnt/sdcard/...'`). Writing one is feasible; it touches no project.
  - `User/Drum Sets/AI/AI Dub Kit 1/AIDubKit1.eldrum` has the same structure as factory `Sludge.eldrum` (only the name differs). Loading on the device is still the user's check.
  - User folders: Downloaded Samples 43 files, Elektron Site 324, Projects 11 folders (323 files), Presets 1, Recordings 4, Single Samples 271 (all under `AI/`), Multi-sampled Instruments empty.
  - CORRECTION to Agent C's true-peak finding: `CEILING_DB` is already -2.0 in `tvai.py` (was -0.8 when the v2 batch was made), so the failures apply to the old v2 files, not to new output.
- 2026-11-01 `tvai.py` changed: loop and song loudness target -10 -> -12 LUFS (user choice); `push` no longer unmounts the card (user rule). `tests/check_prep.py`: 4 of 4 ok. Backup of the previous file: `docs/data/tvai.py.bak-2026-11-01`.
- 2026-11-01 user test on the Tonverk: Single Player loop from `AI/Pipe Test/loops/` PASS. `AI Dub Kit 1` on Subtracks FAIL ("fail to load instruments"). Its 8 samples are stereo 48 kHz 24-bit, with side 55 to 63 dB under mid (`maybe_mono` threshold -60 dB left most stereo); factory drum sets are mono. Hypothesis, not confirmed: Subtracks needs mono samples. Change: `kit` now forces mono (`prep_oneshot(force_mono=True)`); `tests/check_prep.py` 4 of 4 ok. Test kit `out-pipe-test/2026-11-01/kits/AI Dub Mono/` (mono, made from the v2 kit samples) waits for the next disk-mode session to push. Next check if it also fails: compare with a factory kit folder byte by byte (WAV header chunks, file names, `.eldrum` sample lines).
- 2026-11-01 morluto/rea (MIT): a general reverse-engineering MCP toolkit for agents (binaries, JS apps, APKs, firmware); Node 22+, native analysis needs Ghidra or similar. It knows nothing about Elektron or RocksDB. Not installed.
- 2026-11-01 second disk-mode session: factory kit `Sludge` is mono 48 kHz 24-bit with plain PCM headers (format tag 1, fmt 16 bytes, data only). Our first kit was stereo with WAVE_FORMAT_EXTENSIBLE (tag 65534) and a LIST chunk. `save()` now writes plain PCM itself (round trip exact to 24-bit, max error 6e-8); `kit` forces mono. Pushed for the user's test: `User/Drum Sets/AI/AI Dub Mono/` (9 files byte-identical) and `User/Presets/AI DUB MONO.tvpst` (copy of the user's `AIO.tvpst` with the name and 8 sample paths changed to `/mnt/sdcard/User/Drum Sets/AI/AI Dub Mono/...`; the `User` spelling inside the Tonverk is a guess, as no user path was readable in the compressed project files).
- 2026-11-01 RocksDB reader (`rocksdict`) install approved by the user but blocked by auto mode; the user runs it. The factory project is copied to `out-pipe-test/project-copies/Factory` for reading.
- 2026-11-01 library: `out/library.csv` built, 611 rows (402 stem, 144 section, 24 oneshot, 16 loop, 16 kit, 9 song), all `candidate`. Found, not fixed: 4 rows with no role and 56 with no Camelot key (one-shots and kits mostly, where a key does not apply); role guesses come from prompt words and need a user check before `push --keep`.
- 2026-11-01 user test: `AI Dub Mono` kit on Subtracks PASS for 6 slots, preset `AI DUB MONO` PASS. Open hat and cymbal ("wash") too loud, noisy, washed out. So mono plus plain PCM fixed the loading. Kit change: OpenHat and Cymbal prompts now ask for dry close-mic sounds (cymbal is a ride), tails -34 and -36 dB, and -6 and -8 dB after mastering. New kit `out-pipe-test/2026-11-01/kits/AI Dub Kit 2`: open hat 0.88 s, flatness 0.61 (was 1.94 s, 0.69), rms -18.3 (was -12.3); cymbal 1.16 s, flatness 0.30 (was 1.75 s, 0.58), rms -25.7 (was -12.0, may now be too quiet). Not yet on the card.
- 2026-11-01 migration of `out/` done (user said "ok, move"): 654 files moved, 0 deleted, `out/moves.csv`; library rows all resolve (611 of 611 files and raw paths exist). Found and fixed on the way: role guess read "no drums" as a drum loop; 8 chord loops re-tagged.
- 2026-11-01 project format readable with rocksdict (`docs/tonverk-project-format.md`): path-like keys; the sample pool stores card-relative paths (presets store absolute `/mnt/sdcard/...`). Factory project has no songs. Writing not tried. Found, not fixed: new generations still write `out/<date>/`, not the new layout.

## 2026-11-01: trigs in the user's project INTEGRAL AREOSOL

- Backup of the card's `User/Projects` in `backups/card/User-Projects-2026-11-01` (diff identical, 27 MB). Copy read from `out-pipe-test/project-copies/INTEGRAL AREOSOL`.
- Three note events in sequence 0 (ticks 120, 360, 1080; group 1, 3, 9; pitch 60), not the one trig reported. 120 ticks per step, 16 steps, pattern BPM stored as BPM x 240. Pitch 60 selects subtrack 1. Details and the open question: `docs/tonverk-project-format.md`.
- Storage options: format_version 5, XXH3 checksum, Snappy compression. A writer must match them.
- AI Dub Kit 2 (dry open hat and cymbal, -6 and -8 dB) pushed to `User/Drum Sets/AI/AI Dub Kit 2/`, 9 files byte-checked. Not yet heard.

## 2026-11-01: step mapping confirmed, first project write

- DELICATE PLAIN (one trig, step 1) confirms tick = (step - 1) x 120 and group = step - 1. INTEGRAL AREOSOL had trigs on steps 2, 4, 10.
- `AI WRITE TEST`: DELICATE PLAIN plus kick trigs on steps 5, 9, 13, written with rocksdict (RocksDB 9.8.4, format_version 5, XXH3, Snappy). Copied to `User/Projects/AI WRITE TEST`, diff identical. Not yet loaded on the Tonverk. Risk: the MANIFEST is written by 9.8.4.

## 2026-11-01: AI WRITE TEST plays; factory-first direction; factory catalogue

- The user loaded `AI WRITE TEST` and it plays (four kicks). Projects written with rocksdict (RocksDB 9.8.4) load on OS 1.4.1.
- New direction from the user: no more AI samples; songs and arrangements use the factory samples on the card. Vocals are generated on request only.
- Machine choice is not a named key. Kits hold `NodePresetV1` presets for numbered nodes; track N uses nodes N x 100 + x (track 1: 100 to 115). A Subtracks drum set on track 1 uses nodes 104, 108, 110, 114. Parameters are float32 values. Which node is which machine is UNCONFIRMED.
- No project on the card has a song row yet, so the song format is unknown.
- `tools/factory_catalogue.py` writes `docs/data/factory-catalogue.csv` (6413 rows: 81 drum sets, 110 multi-sampled instruments, 117 kicks, 116 snares, 110 hats, 52 basses, 87 leads, 22 chords, 6 pads, 6 drones, 41 phrases, 62 textures, 49 FX, plus 5117 multi-sample zone files). 139 of 167 pitched tonal one-shots estimate to C, so factory tonal samples are rooted on C; pitch per trig moves them to the song key. The f0 is an estimate.

## 2026-11-01: machines, sample references and the arrangement plan

- From the user's backed-up projects: node X04 parameter 0 is the machine (0 Single Player, 2 Subtracks), parameter 7 is the sample pool id (Single Player) or the sample mapping id (Subtracks). Details in `docs/tonverk-project-format.md`. No project holds a song.
- The catalogue now covers every sample source on the card: factory library 6413, `User/Elektron Site` 312, the user's own downloads 29 (AI folders left out). 27 Elektron Site and download files keep the role `unknown`.
- Plan for arrangement (song mode, patterns played live, mutes): `docs/arrangement-plan.md`. Recommendation: section patterns in bank A that work alone, plus song 1 on top once the song rows are decoded.

## 2026-11-01: agent A (out layout) and the first arranged project

- Agent A (haiku, medium) moved every generate and prep command in `tvai.py` to the migrated `out/` layout (helpers at `tvai.py` 617 to 650; report `docs/data/agent-A-out-layout.md`, backup `docs/data/tvai.py.bak-2026-11-01-layout`). Checked here: `tests/check_prep.py` 4 of 4 ok with a scratch `TVAI_OUT`; the diff (71 changed lines) only changes path expressions; no `today()` callers remain.
- Found, not fixed (agent A): `cmd_push` date mode (`tvai.py` about line 1192) still reads `out/<date>/`, so plain `push` finds nothing for new generations; `push --keep` is unaffected. `lib_sync` fallback (about line 1103) sets kind `kit` only for paths containing `kits`, so drum-set WAVs with no log row miss it.
- `tools/make_techno_simple.py` builds `AI TECHNO 01` (8 Single Player tracks, patterns A01 to A08, 128 BPM) on a local copy of DELICATE PLAIN. Read back: every pattern has the planned trigs, machine 0 and the right sample id on tracks 1 to 8, the riser on T8 in A05 only.
- Templates store sequences only when they hold trigs: DELICATE PLAIN's pattern 0 points at 16 sequence ids but only sequence 0 exists. The writer follows the same rule.
- The sequence id for patterns 1 to 7 (`pattern x 16 + track - 1`) is confirmed below (agent C).
- Agent C (haiku, medium): `sequence_id = pattern x 16 + track` (zero-based). Checked here on all 12 backed-up projects: 1,664 links, 0 mismatches. Kit N goes with pattern N (70 of 70). Report `docs/data/agent-C-sequencer-fields.md`, written by the main session because the agent did not write the file.
- Found, not fixed: `ensure_sequence` writes the pattern BPM into `sequences/<n>/data/bpm`; every user project keeps 28800 (120 BPM) there. No effect seen so far.
- Agent B (haiku, medium): `.eldrum` fields map one to one onto `sample_mappings` keys (105 of 105 values match). Checked here on DELICATE PLAIN mapping 0. Correction: Kick is pool id 8191 and Cymbal 8184. Report `docs/data/agent-B-eldrum-mapping.md`. Open: the velocity formula for other values; pool sizes of 2278 and 2340 against the manual's 1023.
- `AI TECHNO 01` copied to `User/Projects/AI TECHNO 01` on the card (new folder, diff identical) after a fresh backup of `User/Projects`. Not yet loaded by the user.

## 2026-11-01: AI TECHNO 01 on the device

- The user loaded `AI TECHNO 01`: it plays and sounds fine, but only the kick, the closed hat and "a chord" were heard. Pattern A01 holds exactly the kick, the closed hat and the `Empty Factory` texture (tonal), so most likely only A01 was played. Patterns A02 to A08 have the same 538 key shapes as the device-made pattern 1 of USABLE ADDITION (0 differences). Waiting for the user to confirm whether A02 to A08 were selected.
- The device save (copy in `out-pipe-test/project-copies/AI TECHNO 01 (device saved)`) removed the unused drum-set mapping 0 and created empty sequences for visited tracks; kits 0 to 7 are unchanged.
- From the user's own edits: pattern 0 `change_quantization` 1920 to 3840 (pattern change 32 steps) and `page_mode` Pattern to Track; track 16 MIX FX1 compressor = node 1604 parameter 0 = 3.0. Where track length, speed and reset INF live is agent F's question.
- New: OS 1.4.1 manual in `docs/device/`, text in `references/manual/tonverk-manual-os1.4.1.txt`; handbook copy in `docs/handbook/`. Bus tracks are tracks 9 to 12 (manual 5.3.3).
- Agent E (haiku, medium), `docs/data/agent-E-manual-params.md`, checked here against the manual text: tracks 9 to 12 bus, 13 to 15 send FX, 16 mix with ONE FX slot (lines 1077 to 1092, 5526); SCS sidechain only on the compressor on bus and mix tracks, sources MAIN, TRK1 to 8, BUS1 to 4 (mix only), BUS IN 1 to 4 (bus only), inputs (5661 to 5676); CHANGE and RESET are pattern-wide, LENGTH and SPEED per track in PER TRACK mode (2413 to 2437). The manual gives no defaults for them. FX machine numbers appear to be the position in the manual's list: Compressor is 4th in the mix list and the device stored 3 (UNCONFIRMED beyond this one value).
- Agent D (haiku, medium), `docs/data/agent-D-handbook-pages.md`, spot-checked: per-role TRIG, SRC, FLTR, AMP, MOD values with handbook citations (kick VEL 118, PROB 100, no swing). The handbook keeps the kick alone on T1 because SCS listens to a whole track; buses: BUS 1 rumble, BUS 2 glue, BUS 3 music. Unread by the agent: loop and chop, the warehouse, acid and funk chapters, µTime and swing, LFO and mod envelope, most machine chapters.
- Agent I (haiku, medium), `docs/data/agent-I-acestep-acapella.md`, checked here: the base DiT is on disk (`checkpoints/acestep-v15-base/model.safetensors`, 4,787,825,604 bytes) and `cli.py` 1279 to 1282 limits lego, extract and complete to it; lego takes its length from the source audio (`inference.py` 840). Candidate route for a dry a cappella: `lego` track `vocals` over our 128 BPM backing. Open: whether lego returns the vocal alone or a mix (docs disagree); base timing on 8 GB; no BPM lock in any route. Possible CLI defect in repaint (`chunk_mask_mode` never passed), UNCONFIRMED. CLAUDE.md corrected (it said base was not installed).
- Agent G (haiku, medium), `docs/data/agent-G-vocal-stems.md`: both vocal stems are usable at 128 BPM after a Rubber Band stretch per phrase (ratios 1.04031 and 1.04918). Checked here: `song1_p06` stretched from 4.370 s to 4.2007 s, as expected; pitch moved under 2 cents (agent's measurement). Song 1: 20 phrases, 8 held notes of 1.5 s or more; song 2: 28 phrases, 4 held notes. About 88% of voiced time is on A minor notes, with a weak tonic. Ten best one-shot phrases in its section 5 (score weights are the agent's own, not heard).
- Found, not fixed: CLAUDE.md says song 2 has 5 held notes, the longest 2.5 s, and silence from bar 153; agent G measured 4 held notes, the longest 3.67 s, and silence from about bar 148. The thresholds of the two measurements may differ; CLAUDE.md is left as is until one is rerun.
- Agent F (haiku, medium), `docs/data/agent-F-param-index-map.md`: Subtracks voice parameters sit in blocks of 54 per subtrack (index = voice-0 index + 54 x k; 608 equal, 49 differ over 184 names), voice 0 with tune 139, filter frequency 148, resonance 149, amp hold 160, decay 161, volume 165, pan 166. Pattern `reset_length` is tagged Infinite or Finite; track speed is `bpm_mode` numerator and denominator. Single Player, Multi Player and FX parameter indices are not decoded.
- Open conflict: agent F infers insert compressor = 2 from presets, but the device stored 3 for the mix compressor, and the manual lists Compressor 4th (A.3.4) in every FX slot list (lines 5465 to 5547). Settle with one device-made project (compressor on an insert, a bus and the mix track).
- Agent H (haiku, medium), `docs/data/agent-H-vocal-device.md`, checked here: FORWARD plays once per trig (4714 to 4725); AHD with a fixed HOLD ignores trig length (3249 to 3268); SAMPLE SLOT can be locked per trig (4745 to 4749); Recorder samples go only to Single Player tracks (4061 to 4066). Vocal plan written: `docs/vocal-plan.md`.
- 2026-11-01 user: AI TECHNO 01 plays on all patterns ("everything works now"); the earlier three sounds were from playing A01 only. A04 (break) sounds like one chord only: by design it is a 1-bar pattern with pad, chord stab and texture all on step 1, retriggered every bar.
- Manual 2684 to 2687: a song row's length defaults to the pattern's CHANGE setting (range 2 to 1024 steps). CHANGE is "how long the active pattern plays before it changes to a cued or chained pattern" (2431), so CHANGE set to the section length lets a chain play each section for its full length. Largest CHANGE seen in user projects: 30720 ticks (256 steps).
- 2026-11-01 (night), AI TECHNO 01 v2 written and put on the card (user approved all proposals). Built by `tools/update_techno01.py` from the device-saved copy (`backups/card/AI TECHNO 01-20261101-2236`), so the user's own edits stayed. Local build `out-projects/AI TECHNO 01 v2`; the card folder was replaced and all 10 files byte-checked (`cmp`, 0 differences).
- Encodings used, each copied from a device-made project: a drum-set mapping without a source file has `loaded_from/none`, always 8 key zones and `nominal_velocity` 0xff (USABLE ADDITION mapping 1, named "New"); per-trig velocity is `velocity/some` with one byte (0x50 and 0x86 seen; 0x86 = 134 suggests a 0 to 255 scale, UNCONFIRMED); the Subtracks node is DELICATE PLAIN kit 0 node 104, copied whole to node 204 with parameter 7 = mapping 0.
- Not written, encoding unknown: bus routing, send levels (so no SND2 delay throw on the break chord), bus compressors with SCS. Needs the decode project.

## 2026-11-01 (night): device read-back, decode, AI TECHNO 01 V3 and the offline render

- User report on v2: T2 claps and hats sound; the A04 pad plays through; the hats smear "a bit, OH delay may be a bit shorter". The user tuned the mix compressor, saved, and built the decode project FITTING SILICA. Backups: `backups/card/AI TECHNO 01-device-20261101-2255`, `backups/card/FITTING SILICA-device-20261101-2255` (both diff identical with the card).
- The device copy of AI TECHNO 01 was v1 plus the user's edits, not v2: the device saved the project it held in memory over the v2 folder. Rule since then: write updates as a new project folder.
- Encodings decoded (routing, sends, bus compressor, SCS, insert and mix compressor ids, velocity scale): `docs/tonverk-project-format.md`, last section. The FX-number conflict above is settled: the numbers are internal per slot.
- Found and fixed in V3: long samples (Tendril Am 18.5 s, Empty Factory 17.0 s, FX Cinematic 8.0 s) were retriggered every bar outside A04. V3 gives them their own track length (`tools/update_techno01_v3.py`, `long_samples`). The v2 shaker velocity 0x50 was VEL 40, not 80; V3 uses 161 (VEL 80).
- `AI TECHNO 01 V3` is on the card as a new folder (12 files, `diff -r` identical). Built from the device copy by `tools/update_techno01_v3.py`: the v2 changes, the user's kit-5 mix compressor in every kit, T5 bass to BUS 2, BUS 2 compressor with SCS TRK1 (default settings), SND2 40 on the A04 chord, long samples on their own lengths.
- Offline render (`python3 tools/tvproj_render.py <copy> <out dir> [--choke 62,64]`): the chain A01 A02 A03 A03 A04 A05 A06 A06 A07 A08, 305 s, from trigs and card samples; linear velocity and LEV, no AMP, filters, FX or compressors. Measured on V3:
  - Open hat tail 0 to 60 ms after the next closed hat: median -10.4 dB under the closed hat (n = 320). That is the smear the user heard. With choke group A on the closed and open hat the tail is gone (-184 dB) and the open hat loses 0.3 dB overall, so only its tail is cut, at exactly one step (117 ms).
  - Chord stabs over the pad (A04 and A06, n = 80, 300 ms after each stab): 0% of the chord energy masked (pad within 6 dB); the chord is 12.6 dB above the pad from 250 Hz to 2 kHz.
  - Kick against bass, 30 to 120 Hz, first 100 ms of each kick, before any sidechain: bass median 7.7 dB under the kick (n = 544).
  - A04 break: the texture `Empty Factory` is 15 to 18 dB above the pad from 30 to 500 Hz and 7 to 8 dB above it from 500 Hz to 2 kHz, so the pad is buried; the chord sits 7 to 9 dB under the texture below 500 Hz and above it from 500 Hz up.
- Found, not fixed: the A04 pad is masked by the texture (proposal: A04 T8 LEV 100 to 64, about -4 dB, after the user hears it); the BUS 2 compressor runs at device defaults, so the ducking amount is unknown; the choke-group index is unknown (the user sets choke group A on T2 subtracks 2 and 3, saves, and the index is read back); the send machines are not decoded, so SND2 on the A04 chord may not be a delay; the orphan AI Dub Kit 2 samples (pool ids 8184 to 8191) remain in the project's pool.

## 2026-11-01 (night): V3 refused as corrupt; fixed as V4

- The user: "01v3 data is corrupted, could not open project". The failed load did not change the card folder (diff identical with the local build).
- Correction to the entry above: v2 never ran on the device (its SAVE wrote v1 back first), so every v2 change was untested when V3 went out.
- Cause, found by a structure check against 14 device-made projects: the 8 key zones of our drum-set mapping "AI T01 Perc" lacked seven sample-slot options. Every device-made key zone (7,243 of 7,243) holds `trim_start`, `trim_end`, `loop_mode`, `loop_start`, `loop_end`, `loop_crossfade` and `keep_looping_on_release`, each as `none` or `some`; device-made drum sets (474 zones with velocity 0xff) hold all seven as `none`. Nothing else in V3 differed in shape from device-made objects. The fault is the most likely cause, not yet confirmed by a load.
- Fix: `add_mapping` in `tools/update_techno01.py` writes the seven `none` keys. `tools/tvproj_check.py` (new) compares every object's key set and every key shape and value length with device-made projects and must PASS before a copy to the card: V3 FAIL (8 zones), V4 PASS (0 problems).
- `AI TECHNO 01 V4` (V3 plus those 56 keys, nothing else) is on the card as a new folder, 12 files, `diff -r` identical. The broken V3 was backed up to `backups/card/AI TECHNO 01 V3-broken-20261101` and removed from the card. The card's AI TECHNO 01 still matched the 22:55 base, so no user edit is lost.

## 2026-11-01 (night): V4 works; AI_TECHNO_DEMO

- User report on V4: it loads and plays. Send 2 shows the Saturator Delay. The BUS 2 compressor was at FX defaults with MIX (wet) 0 %, so it did nothing. The user tuned only the mix compressor (T16) and wants those settings as the default for other projects. A04 "sounds a lot better, like a dub techno breakdown". CHANGE 256 is too long for a sequential change; it should be 64.
- Compressor block decoded (`docs/tonverk-project-format.md`, last section). **Correction (premortem, 2026-11-02):** the V4 save holds two retuned mix compressors, not one. A06 (kit 5): SCF 50, THR 91, RAT 1.50, ATK 28, REL 31, MUP 5, MIX 127. A04 (kit 3): THR 75, the rest as V3 wrote it (SCF 50, RAT 1.50, ATK 26, MUP 3, MIX 127). The other six kits keep the V3 values (THR 84). Working decision (2026-11-02): the A06 settings are the default for other projects, because A06 is the main section and the only kit where the user changed more than THR. Reverse it if the user says A04 was meant.
- `AI_TECHNO_DEMO` built by `tools/ai_techno_demo.py` from the user's V4 save: CHANGE 64 on all 8 patterns, transition Sequential (the save had DirectJump), the A05 FX Cinematic on step 1 of a 64-step track (it is a swell, loudest at 1.6 s, -35 dB at 8.0 s), and the BUS 2 compressor with the user's own bus settings from another project (SCF 58, THR 46, RAT 1.50, ATK 5, REL 11, MUP 9, MIX 60) keyed by TRK1. `tvproj_check.py` PASS (0 problems, 14 device-made projects). On the card as a new folder, `diff -r` identical; V3 and V4 removed from the card (backups in `backups/card/`).
- The user gave the project over: "from now on use it as you like". Sheet: `docs/ai-techno-demo.md`.
- Found, not fixed: whether RELOAD reads a folder replaced on the card (first update round will tell); the choke-group index (the user has not set one yet); Sends 1 and 3 machines; the BUS 2 ducking depth with MIX 60 is not measured, because the render does not model compressors; the A04 pad under the texture (user now likes A04, so the LEV change proposal is dropped unless asked); the orphan AI Dub Kit 2 samples in the pool; the HANDOVER has two items numbered 17.
- `tvproj_check.py` against only the 12 projects in `backups/card/User-Projects-2026-11-01` flags one key, `ui_settings/data/parameter_page/data/tag` = `Effects`: the device wrote it in the V4 save (the page open at save time), and FITTING SILICA holds the same value. Always pass the newer device saves too (`backups/card/*-device-*`); with them it is PASS (0 problems, 14 projects).

## 2026-11-02: premortem of the AI_TECHNO_DEMO round

Changes: `aa9d539..531b295` (readback compressor names, goals and demo docs) and the `AI_TECHNO_DEMO` build on the card from `tools/ai_techno_demo.py`. Premise: a month later something had gone wrong because of this change.

| # | Failure story | Check that would catch it | Result |
|---|---|---|---|
| P1 | A read-back labelled a send's FX as "compressor" with values from the wrong indices. | Readback over all 17 copies, grep T13 to T15 "compressor". | Found, fixed (`dc6f720`): THEORETICAL TRANQUILLITY T15 (machine 3 on a send) was named a compressor; now 0 lines. |
| P2 | A session ran the README check command and got FAIL on a good project. | Ran that exact command on AI_TECHNO_DEMO. | Found, fixed (`ec734e4`): FAIL on `ui_settings/data/parameter_page`, a device-written key; with `backups/card/*-device-*` PASS (16 projects). |
| P3 | The reference set held our own writes, so the check whitelisted our bad keys. | Check against only device-original projects (12 backups plus FITTING SILICA). | Ran, holds: PASS (0 problems, 13 projects). |
| P4 | A05 T8 was edited by `pattern x 16 + track` while the save had remapped `sequence_id`. | Compare all 128 `sequence_id` keys in V4 save and DEMO. | Ran, holds: 128 of 128 present, none remapped; A05 T8 = 71. |
| P5 | The device spells the transition tag differently and ignores ours. | Read the tag in 13 device projects. | Ran, holds: `Sequential` in 11, `DirectJump` in 2, byte-equal to ours. |
| P6 | The insert compressor indices 10 to 16 in the format notes were wrong. | Index statistics over 79 insert compressor nodes. | Read only, holds for presence; order unproven. **Correction on the second look:** marked UNCONFIRMED (`1e04f0f`). |
| P7 | The docs claim the V4 save reads back one mix compressor (THR 91). | Readback of the V4 save per pattern. | Found, fixed (`50b831f`): two retuned kits (A04 THR 75, A06 THR 91); A06 chosen as default, recorded as a working decision. |
| P8 | Findings say the save had DirectJump, which is untrue. | Read the tag in the V4 save. | Ran, holds: `DirectJump`. |
| P9 | The card copy differs from the checked build. | `diff -r` build against card. | Ran, holds: identical. |
| P10 | The CLAUDE.md "Next steps" rewrite dropped open work. | `git diff` removed lines. | Ran, holds: vocal and wavetable items kept as items 4 and 5; the old "Start here" pointers are in the new one. |
| P11 | The readback crashed on some projects, so a read-back was skipped. | Readback over all 17 copies, base version too. | Found, fixed (`4e73763`): Edewuuy, Factory, USABLE ADDITION crashed (TypeError sorting trigs with no pitch) since the first version; now 17 of 17 run. |
| P12 | The commits were lost with this machine. | `git status -sb`. | Not checked (push is the user's call): `main` is ahead of `origin/main` by 8 commits, local only. |
| P13 | RELOAD did not read the replaced folder, so an update round reloaded stale data. | First update round on the device. | Not checked (needs the user's device test; open in `docs/ai-techno-demo.md`). |
| P14 | The underscore name showed badly or broke LOAD. | The user loads AI_TECHNO_DEMO. | Not checked (device test by the user). |
| P15 | BUS 2 at MIX 60, THR 46 pumped the bass too hard. | Listening on the device; the render has no compressor. | Not checked (the user listens; how to back it off is in the reply). |

Gates on the final HEAD: `tvproj_check.py` PASS (13 and 16 device projects), readback 17 of 17 copies without error, card `diff -r` identical. `tests/check_prep.py` not run (no change to `tvai.py`).

## 2026-11-02: premortem against the manual (OS 1.4.1)

Changes: `aa9d539..HEAD` and the `AI_TECHNO_DEMO` card build. Every device claim was checked against `docs/device/Tonverk-User-Manual_ENG_OS1.4.1_260923.pdf` through its text copy `references/manual/tonverk-manual-os1.4.1.txt`. Premise: a month later something had gone wrong because of this change. User note that started it: compressors can also be set as track FX.

| # | Failure story | Check that would catch it | Result |
|---|---|---|---|
| M1 | A read-back never showed a compressor set as track FX on T1 to T8. | Readback of Edewuuy A14 T1 (factory insert compressor on node 105) before and after. | Found, fixed (`80eda67`): before, not shown; after, `FX1 compressor ... MIX 127`; 78 track compressors named over the device copies. |
| M2 | The insert compressor indices 10 to 16 were wrong. | Search the device projects for the seven values of each of the 28 factory insert compressors. | Ran, holds: 3 exact matches, all starting at index 10 (CHARGING GREATCOAT, Edewuuy, Factory). Doc marked confirmed in `e64c744`. |
| M3 | SCF was given as 0 to 127, but the device shows it bipolar. | Manual A.3.4 (p. 103) and the factory centre value. | Found, fixed (`80eda67`, `e64c744`): p. 103 says negative is low-pass and positive high-pass, and factory presets store 64 / 127. The readback and docs now give the mix compressor as SCF -14 and BUS 2 as SCF -6 (were 50 and 58). |
| M4 | The SCF and MUP numbers in the docs do not match the device screen. | The user reads T16 SCF and MUP in AI_TECHNO_DEMO A06 (expected SCF -14). | Not checked: the centre-64 mapping is inferred, and MUP is shown in dB with an unknown scale (p. 103). Held by the user. |
| M5 | The RAT list was wrong. | Manual p. 103. | Read only, holds: the same eight ratios, 1.50 to 20.00. |
| M6 | SCS was written to a compressor that cannot have it. | Manual p. 103. | Read only, holds: SCS exists only on bus and mix tracks; we write it only to BUS 2 (node 1011). |
| M7 | A send compressor was hidden or misnamed. | Manual FX lists (p. 99 to 100). | Found, fixed (`80eda67`, `e64c744`): sends can hold a compressor, so the commit message of `dc6f720` ("sends reuse id 3 for another machine") overstated it. Send FX now print as raw machine ids, and the docs say the id is not decoded. **Correction** of row P1 of the earlier premortem. |
| M8 | Chains did not play because the transition mode was wrong. | Manual 10.1.3 and 10.1.4 (p. 38 to 39). | Read only, holds: chains can only be made in SEQUENTIAL, which is the default; chains are lost at power-off. |
| M9 | Each chain entry played the wrong length. | Manual CHANGE and RESET (manual text line 2431). | Read only, holds: CHANGE sets how long a pattern plays before a chained one; RESET INF never cuts it short, so CHANGE 64 = 4 bars. |
| M10 | RELOAD did something other than the docs say. | Manual p. 33 to 34. | Read only, holds: RELOAD reloads the current project from its last saved state; LOAD needs a slot other than the current one. Whether it reads a folder replaced on the card is still a device check. |
| M11 | The choke-group step given to the user was wrong. | Manual 11.1.4 (p. 50 to 51). | Read only, holds: two groups (A, B) per Subtracks track, [FUNC] + [TRIG] > TRACK SETUP > CHOKE GROUPS. |
| M12 | "FX1" on the mix track hid a second slot. | Manual p. 100. | Read only, holds: the mix track has one FX slot. |
| M13 | Bus FX2 compressors were missed. | Manual p. 99 (two slots on T9 to T12). | Found, not fixed (F-2026-11-02-1 below): bus FX2 (node `X05`) is not decoded and not read back. |
| M14 | The underscore in AI_TECHNO_DEMO did not display or load. | Manual 6.7 lists no character set. | Not checked: device test by the user. |
| M15 | The manual text used for all checks was not the OS on the device. | `pdftotext` of the PDF in `docs/device/` against the text copy. | Ran, holds: 0 differing lines after whitespace folding; 7 of 7 quoted passages found in both. |
| M16 | A device fact came from the handbook unchecked. | User rule, 2026-11-02. | Found, fixed (`5e08297`, memory `consult-tonverk-docs`): the manual file is the reference; the handbook is not trusted alone. |
| M17 | The readback read the wrong kit for a pattern. | Search 16 device projects for a pattern-to-kit key. | Read only, holds (weak): no such key exists, so `kits/<n>` pairs with `patterns/<n>` by number only; not device-proven. |
| M18 | The bus compressor default MIX 0 % is wrong. | Manual p. 103. | Read only, holds: the manual gives the range (0 dry to 127 fully compressed) but no default; 0 % is the user's report. |
| M19 | The commits were lost with this machine. | `git rev-list --count origin/main..HEAD`. | Not checked: push is the user's call; 12 local commits ahead after this one. |

Second look: M2 could not pass by chance (seven exact floats); M15's folding only squeezes spaces and newlines. Earlier rows corrected: P1 (by M7) and P6 (now confirmed, M2).

Open finding F-2026-11-02-1: bus FX2 (node `X05` on T9 to T12) is not decoded, so a compressor there is not read back. Needs one device-made project with a compressor on a bus FX2 slot.

Gates on the final HEAD: readback 17 of 17 copies without error; `tvproj_check.py` on AI_TECHNO_DEMO PASS (16 device projects); card `diff -r` identical.

## 2026-11-02: `tvai project` (spec writer)

Built: `docs/project-spec.md` (format v1), `tools/tvproj_build.py`, `tvai project`, helpers in `tools/tvproj.py`, `specs/ai_techno_demo.toml`, `tests/check_tvproj.py`. Device tests (HANDOVER step 1) were skipped by the user for now, so nothing here has been loaded on the Tonverk.

- Parity: `specs/ai_techno_demo.toml` built on DELICATE PLAIN reads back like `out-projects/AI_TECHNO_DEMO` in every machine, sample, LEV, ROUT, send, compressor, length and trig (72 readback lines). The only differences are 6 lines in A01 and A06 where the golden holds an empty 16-step sequence on a track without trigs (T6, T7, T8, T10, T16) and the build holds none. The device makes these when a track is viewed; they hold no trigs.
- F-2026-11-02-2 (fixed in `tvai project`, not in the documented command): `tvproj_check` with the README reference set (`User-Projects-2026-11-01/*`, `*-device-*`) FAILs any project built on DELICATE PLAIN, on the template's own key `sample_mappings/0000000000/data/loaded_from/some`. DELICATE PLAIN is device-made but sits only in `User-Projects-2026-11-01-before-techno01`, a backup that also holds our `AI WRITE TEST`, so that folder must not be globbed whole. `PROJ_REFERENCE` in `tvai.py` adds DELICATE PLAIN alone: PASS, 17 device projects. The README command stays right for AI_TECHNO_DEMO builds.
- Assumed, not seen on the device: SCS `TRKn` is stored as n (only TRK1 = 1 is seen); a project built from a spec loads on the Tonverk (the structure check passes, but no tvproj_build output has been loaded yet).
- By design, recorded here: kit 0 is the base kit and is rewritten even when the spec has no A01; each spec pattern's kit is replaced by a copy of kit 0, so the template's own settings in those kits (sends, buses) are lost for those patterns.

## 2026-11-02: the user's changes in AI TECHNO 01 (device save 02:34)

Backups: `backups/card/AI TECHNO 01-device-20261102-0234` and `backups/card/AI_TECHNO_DEMO-card-ourwrite-20261102` (not named -device-, so it stays out of the reference set) (AI_TECHNO_DEMO unchanged on the card since our write at 23:55). Readback diff against `AI TECHNO 01-device-20261101-2347`: only A06 (P05, kit 5) changed.

| Track | Change | Use for new specs |
|---|---|---|
| T1 kick | FX1 machine 13 (Dirtshaper, id from 52 factory presets with `fx1_dirtshaper_*` keys), FX2 compressor SCF 15 THR 29 RAT 8 ATK 50 REL 53 MUP raw 38 MIX 45; LEV 105 | parallel kick compression with drive; format v1 has no insert FX keys |
| T2 clap | LEV 101 | level |
| T5 bass | LEV 79; note 57 -> 56 | the user tuned the bass a semitone down |
| T6 chord | LEV 127, ROUT BUS 4, SND2 0, one trig on step 16 at note 51 | chord and pad grouped on one bus |
| T7 pad | SRC machine 4 (Grainer or Wavefinder: manual A.2 order is Single, Multi, Subtracks, Grainer, Wavefinder, Shape, MIDI and the ids 0 to 2 match the first three, so 3 or 4 is Grainer; UNCONFIRMED), LEV 126, ROUT BUS 4, SND1 to 3 at 0, trig 1 at note 51 | a granular pad from a Single Player sample |
| T12 BUS 4 | FX1 machine 13 (Dirtshaper if bus ids match insert ids; UNCONFIRMED), FX2 (node 1205) machine 10, indices 58 to 64; SND3 34 | first bus FX2 seen (F-2026-11-02-1): machine 10 not mapped |
| T15 Send 3 | FX machine 11 | not mapped |

Insert FX ids from factory `.tvpst` keys: 1 Degrader, 2 Compressor, 3 Comb filter, 4 Panoramic chorus, 5 Saturator Delay, 6 Filterbank, 7 Infinite Flanger, 8 Stege Fyra, 9 Fazer, 13 Dirtshaper; 0 and 12 carry no parameters (one is Bypass). Send and bus slots may number differently (bus compressor is id 3, insert compressor id 2).

Open: which machine is T7's id 4, bus FX2 id 10 and send id 11. One look at the device screen (A06, T7 SRC, BUS 4 FX page 2, Send 3) answers all three.

## 2026-11-02: dub techno musicology wave and DUB TECHNO 01

Wave 1: 4 haiku/medium agents wrote `docs/data/musicology-A..D-*.md`; merged into `docs/dub-techno-musicology.md` with the main-session checks listed there.

- Agent D was wrong about send FX (corrected in its report and in Hindsight): the manual's send list continues on p. 101, so Steel Box, Supervoid, Rumsklang and Saturator Delay are allowed on sends.
- `DUB TECHNO 01` (`specs/dub_techno_01.toml`, 125 BPM, A minor, 176 bars, 9 patterns, chain of 44 entries at CHANGE 64): built, `tvproj_check` PASS (18 device-made projects), read back equal to the spec, offline render measured (break -5.2 dB full, -6.0 dB below 120 Hz; target -2 to -4 and -3 to -6; sends not rendered). Copied to the card as a new folder `User/Projects/DUB TECHNO 01`, `diff -r` identical; backup `backups/card/User-Projects-2026-11-02`. Not yet loaded on the device: this is the first `tvproj_build` project on the card.
- Found, not fixed: `tools/tvproj_render.py` prints "Open hat under the next closed hat ... +170.5 dB" for DUB TECHNO 01 (n = 64), which is not a real level; the metric probably divides by a near-zero closed-hat window. Ignore it for this project until fixed.
- Found, not fixed (agent C): `BD Hauntology.wav` decodes to +2.7 dBFS and may clip. Not used.
- Found, not fixed (agent C): no kick level could be measured on Dax J "Celestial Dub" because the low-band onsets catch the bassline; needs percussive separation on 30 to 120 Hz.
- Found, not fixed (agent A): the handbook's "drive on a hat turns into hiss" is plausible under the manual's OVER definition (p. 59) but not stated by the manual.
- Open: send machine defaults for Send 1 and Send 3 are not decoded, so the spec cannot say what SND1 and SND3 reach; the spec header asks the user to set Send 3 to a reverb.

## 2026-11-02: premortem of `ec5dc5a` and `d26fb98` (DUB TECHNO 01, musicology, AI TECHNO 01 findings)

Changes: `582cd75..d26fb98` (spec, local build, card folder `User/Projects/DUB TECHNO 01`, docs; no tool code). Premise: a month later something had gone wrong because of these commits.

| # | Failure story | Check that would catch it | Result |
|---|---|---|---|
| 1 | Blöta Dagar is not found: the project's `ö` is a different Unicode form from the card's file name. | Project sample path bytes against `os.listdir` on the card. | Ran, holds: both `Bl\xc3\xb6ta` (NFC). |
| 2 | A spec sample is not on the card, so a track is silent. | Every `/project/data/samples/*/data/data` path checked with `os.path.exists` on the card. | Ran, holds: 21 of 21 exist. **Correction:** the first query matched 0 paths (wrong key filter) and so checked nothing; rerun on the right keys. |
| 3 | `tvproj_check` passed against one of our own writes in the reference set. | List `PROJ_REFERENCE` matches. | Read only, holds: 18 names, all device saves or the user's projects; the new AI_TECHNO_DEMO backup is named `-card-ourwrite-` and the full 2026-11-02 backup is not globbed. |
| 4 | The plan file's chain differs from the spec, so the user enters the wrong order. | Compare `DUB TECHNO 01.plan.json` chain to the spec. | Ran, holds: 44 entries, equal. |
| 5 | The squash lost the send FX correction. | `git show HEAD:` agent D report, count the correction and the old "NO (not in list)" rows. | Ran, holds: 1 and 0. |
| 6 | Bass, chord and pad are in different keys. | Catalogue f0: Polaroid Pulse C2 at note 57 = A1; Washed Away Am9 A1; CHORD Ken A-rooted (agent C peaks). | Ran, holds (chord root from spectral peaks only). |
| 7 | Pad (15 s) and rain (12 s) restart audibly every 4 bars, because each chain entry restarts the pattern at 7.68 s. | Device audition. | Not checked: the renderer assumes a restart, the device behaviour with RESET INF across repeated chain entries is unknown; the user listens. |
| 8 | The mix is much hotter than AI_TECHNO_DEMO and pumps or clips. | Same renderer on both projects. | Ran, holds: DUB groove RMS -7.6 dBFS, peak +5.0; DEMO -4.8 to -7.8, peaks +4.9 to +9.5 (plain sum, no compressors). |
| 9 | The findings claim T1 FX1 is Dirtshaper without evidence. | Dump node 00105 index 0 in the device save. | Ran, holds: `00005041` = 13.0. |
| 10 | The golden tests were not run on the final HEAD. | `tests/check_tvproj.py`, `tests/check_prep.py`. | Ran, holds: PASS (17 device copies, 0 problems); prep PASS. |
| 11 | The card copy differs from the build. | `diff -r` local against card. | Ran, holds: identical right after the copy. Later the only difference is `rocksdict-config.json`, made locally when the read-back opened the build (not tracked by git). |
| 12 | A `tvproj_build` project has never loaded on the device, so DUB TECHNO 01 may be refused. | User LOADs it. | Not checked: the user holds it. |
| 13 | The work is lost with this machine. | `git rev-list --count origin/main..HEAD`. | Not checked: 3 commits ahead; push is the user's call. |

Second look: row 2 was vacuous on the first pass (corrected above); row 11's first `diff -r` ran before the read-back made the config file, so it was right then; row 8 compares two renders with the same linear model, so device curves cancel only in part.

Gates on the final HEAD: `tests/check_tvproj.py` PASS, `tests/check_prep.py` PASS, `tvproj_check` on DUB TECHNO 01 PASS (18 device-made projects).

## 2026-11-02: premortem of `tvai sync-track` and the two-stage plan

**Changes:** `4eb9f1e..e022f77` (`2103a7e` sync-track, `0585d09` REPLACE docs, `1576423` `--only`, `e022f77` plan). Blast radius: `tvai.py` (`proj_check`, now shared by `cmd_project` and `cmd_sync_track`), `tools/tvproj_sync.py` (uses `tvproj.Project`, `clone_project`, `D`), `tests/check_tvproj_sync.py`, README, CLAUDE.md, HANDOVER, `docs/ai-techno-demo.md`, `docs/tonverk-project-format.md`, `docs/arrangement-plan.md`.
**Premise:** this was merged and used; a month later something had gone wrong because of it.

| # | Failure story | Check that would catch it | Result |
|---|---|---|---|
| 1 | The pattern active at SAVE kept its old kick after a sync, because the live preset is stored outside `kits/`. | List every key family in the user's device save of AI TECHNO 01 (02:34) and look for parameter values outside `kits/`. | Ran, holds: `tracks/` holds TRIG page defaults (note, velocity, mute), `global_parameters/data/nodes` is empty; no other parameter store. One save checked. |
| 2 | The sync test stayed green while the deletion of stale values was broken. | Mutation: replace `del p.db[base + k]` with `pass`, run `tests/check_tvproj_sync.py`. | Found, fixed (`3249295`): 7/7 PASS on the mutant (vacuous). New check 8 (reset A06 FX1 from A01) FAILs on the mutant and PASSes on the real code. |
| 3 | The Tonverk refused a synced project as corrupt although `tvproj_check` passed. | The user LOADs a synced project. | Not checked: no synced project has gone to the card; the user holds it. |
| 4 | A target left with a node shell and no values was misread by the device. | Count shell-only nodes in pure device saves. | Ran, holds: 197 in the V4 save (kit 5, the active pattern), 217 in CHARGING GREATCOAT; the device writes them itself. **Correction:** the first probe matched `/data/parameters/` against a suffix without the leading slash and counted every node as a shell; rerun with the fixed match. |
| 5 | FLTR or AMP sat in the mix node X07, which the default sync skips, so the README's "whole preset" was wrong. | Survey of X07 parameter indices on T1 to T8 in all device saves. | Ran, holds: only 0, 1, 3, 4, 6, 8 (LEV, ROUT, the constant -6, SND1 to SND3). **Correction:** the first regex missed the zero-padded node id and returned an empty list, which proved nothing. |
| 6 | The default output name of a long project ("THEORETICAL TRANQUILLITY SYNC T1", 32 characters) is longer than the device accepts. | Manual naming rules; longest device-made name on the card. | Not checked: the manual gives no project name limit; the longest device name is 24 characters. `--out` sets a shorter name; the user would see it on LOAD. |
| 7 | "Every other pattern" wrote into dozens of unused kits on a big project. | Count patterns in every device save of 2026-11-02. | Ran, holds: at most 37 (Edewuuy); only existing patterns are targets. |
| 8 | Moving the check code into `proj_check` broke the failure path of `tvai project`. | Call `tvai.proj_check` on an empty folder. | Ran, holds: SystemExit "Check failed: do not copy this project to the card." |
| 9 | `tvai sync-track` accepted `--only` with `--with-mix` and wrote something unexpected. | Run both flags through `tvai`. | Ran, holds: the tool refuses before cloning; no folder made. |
| 10 | On buses the mix node is not X06, so bus sends were overwritten by a sync. | Format notes. | Read only, holds: `docs/tonverk-project-format.md:109`, decoded from FITTING SILICA. |
| 11 | A missing source left a half-made folder. | Run with `backups/card/NOPE`. | Ran, holds: raw FileNotFoundError, no folder made. |
| 12 | The tests fail on another machine. | Run elsewhere. | Not checked: they need the gitignored `backups/`, as `tests/check_tvproj.py` does. |
| 13 | The work was lost with this machine. | `git rev-list --count origin/main..HEAD`. | Not checked: 9 commits ahead; push is the user's call. |
| 14 | The REPLACE docs claim more than the user saw. | Compare doc wording with the user's report. | Read only, holds: the docs say every pattern whose preset points at that pool id; the user saw the kick change in every pattern. Other tracks using the same file were not tested. |
| 15 | Song rows cannot mute single subtracks, so the plan's section-only subtracks do not work. | Manual 10.11.1. | Read only, holds: manual line 2690 to 2692, "Use the [TRIG]/[SUBTRACKS] keys to mute and unmute the tracks" in ROW MUTE. Device behaviour is checked by the test song. |
| 16 | The "noop" check passed although the second run failed. | Read the assertion. | Read only, holds: `tests/check_tvproj_sync.py:91` requires exit 0. |

Second look: rows 4 and 5 were wrong on the first pass (probe bugs, corrected above). Row 1 rests on one device save. Row 8 failed through an exception in `tvproj_check` rather than a reported problem; both give a non-zero exit, which is what `proj_check` tests.

Gates on the final HEAD (`3249295`): `tests/check_tvproj_sync.py` 8/8 PASS, `tests/check_tvproj.py` PASS.

## 2026-11-02: trig conditions decoded (agent J), two-stage workflow built

Source: `docs/data/agent-J-trig-conditions.md` (one long-context agent, haiku, medium effort, read-only). Main-session check: a recount over the backups `User-Projects-20261102-1642/Edewuuy` and `/Factory` found 1,627 condition records in each, with the same four variants (`First`, `Previous`, `ModesEnabled`, `Ab`), the `negate` byte and A:B bytes `a` and `b` as the report says. The A:B pairs all sit in the manual range.

| # | Finding | Status |
|---|---|---|
| 1 | The polarity of `negate` on `First` is unknown. Per copy, 1,204 of 1,229 `First` records carry `negate` = 01, so either factory patterns use NOT 1ST almost everywhere or 01 means plain 1ST. A writer that guesses writes the opposite condition. | Open. One device trig with 1ST and one with NOT 1ST settle it (HANDOVER item 25, test song). Do not write conditions before. |
| 2 | `ModesEnabled` with u32 1 is FILL by inference only; NEI and NOT PRE were not found in any form. | Open; same device test. |
| 3 | A condition sits on the event (`event_modifiers/<id>`) or on the step (`group_modifiers/<group>`); both occur on one-note steps, and which one the device writes for a new trig is unknown. | Open; same device test. |
| 4 | 24 orphan condition records (12 event-level, 12 step-level) have no matching event. | Not checked further; harmless for reading, a writer should not create them. |
| 5 | Edewuuy and Factory have identical condition counts but differ in 363 values and 13,340 keys. | Not explained; Edewuuy looks like a modified copy of Factory. |
| 6 | `tvai arrange` copies A01's pattern tree to every section, so a track the user muted on the sound sheet (PATTERN mute mode) is muted in every section. | Not checked: whether pattern mutes live in the pattern tree is not decoded. The user unmutes before SAVE, or after LOAD. |
| 7 | The sound sheet and `tvai arrange` are tested on our own sheet build plus a simulated tweak, not on a device save of the sheet. | Open until the user saves DUB TECHNO 01 SOUND; `tvai arrange` refuses a folder without all 128 kits. |

## 2026-11-02: decode waves 1 and 2 (agents K to T) and the hit envelope calculator

Ten read-only agents (haiku, medium effort). The merged map is in `docs/tonverk-project-format.md`, last section. The main session reran or recounted every result it kept: L's block share, N's sequencer script, M's lock count, Q's voice vote, P's enum table, R's pool count (643 of 643), S's manual-order test.

| # | Finding | Status |
|---|---|---|
| 1 | The Subtracks voice block depends on `signal_flow_version`: 139 + 54 k in version 33 (Factory, Edewuuy, THEORETICAL), 171 + 62 k in version 40 (all OS 1.4.x saves, ours included). Agent Q's indices and agent F's section 5.1 are for version 33 only. Agent T saw the version 40 block and took it for a conflict. | Main-session count, 2026-11-02. Version 40 offsets 5 to 61 are aligned on defaults only: one device check (set one voice's DEC and LEN, save, diff) before any writer uses them. |
| 2 | Single Player index 7 is a sample pool id (643 of 643), not a mapping id. Agent K's "380 hits, 101 misses" tested the wrong table. | Corrected here; `agent-K-src-machines.md` section 4 left as written. |
| 3 | LFO waveform is not k/6 in the manual order: Random is stored as 1.0 (agent P), against agent K's guess. | Corrected here. |
| 4 | `auto_channels` tag is `ChannelRoutingV1`, not `AutoChannelV1` as agent O wrote. | Corrected here. |
| 5 | The manual's insert FX list order is not the id order (0 of 10 known ids). Stege Fyra (8) and Fazer (9) are in presets but not in the OS 1.4.1 manual list. | Names of ids 10, 11, 12, 14, 15 and of most bus, send and mix ids need one device look (`docs/device-tests.md`). |
| 6 | Send ids 1, 3, 6, 7 share insert blocks, but those insert names are not in the manual's send list. | Open; device test. |
| 7 | STRT, END, loop points and the Subtracks length sit on a 1/12000 grid of the sample length (67 and 18 distinct preset values, 0 off the grid). | Measured on presets. Screen scale not read. |
| 8 | The sample pool in the factory copy holds 2,278 entries, Edewuuy 2,340, against the manual's 1,023 per project (p. 20). | Open. Perhaps drum-set and multi-sample runs (counting down from 8191) do not count against the limit. |
| 9 | `tools/hit_envelope.py` computes STRT, END (Single Player) or LEN (Subtracks) per voice from the sample's measured tail and the groove gap in a spec. On DUB TECHNO 01 A04 the shaker's 16th cap falls at -14 dB, so END alone would click; it needs AMP DEC, which has no ms scale (manual p. 58). | Tested on synthetic hits (`tests/check_hit_envelope.py`, 6 of 6). Nothing written to a project yet. |

Found, not fixed (from the agent reports, all open):
- The project writer copies the template pattern's name, mutes and chord settings into every new pattern (agent N, code read only).
- Multi Player `filter_routing` index unknown (index 70 holds the mapping id). Subtracks index 7 has 4 unexplained misses as a mapping id.
- Subtracks non-voice parameters (choke group, filter routing, velocity curve): no index; choke has no preset key.
- Carma Kick: card `.elmulti` pitch 45 against project pitch 44; Smear Wave loop `Off` in the file against `Forward` in the project (agent O, device tests D2, D3).
- `node_to_kit` "kit of the active pattern" is UNCONFIRMED (Edewuuy holds 172 and 173).
- FITTING SILICA holds a Single Player index 7 = 1.0 with no pool; Factory node 904 holds 0.2047 there. Not explained.
- FX LFO destination float ids, filter type values in k/127 steps, Multi Player 29 UNCONFIRMED names, X00, X03 and X08 to X16 node meanings, Wavefinder SLOT index: not decoded.
- Agent F says 34 Subtracks presets; 23 carry `gen_drum_*` keys (8 more have machine 2 with only `gen_multi_*` keys).
- `ui_settings/data/subtracks/N` against Subtracks tracks: 28 agree, 30 disagree; meaning unknown.
- The render's open-hat metric (+170.5 dB) from earlier is still unfixed.

## 2026-11-02: named parameter keys, DECODE TEST readback, kick feedback

- User, device test A1 on DUB TECHNO 01: "song is fire"; the kick is loud and should play at VEL 116 with a lower overall level. Spec now: `vel = 116` (byte 233), LEV 105 to 76, -1.5 dB net on the linear render model (commit ae4e77a). Working decision: LEV 76 is a guess from that model, because the device velocity and LEV curves are unknown; the user sets the final value on the device.
- Stored scales inferred from the stored defaults of 18 device projects (main session, `tools/tvparams.py` docstring): bipolar knobs (LFO SPD, FADE, DEP, filter env depth) are (v + 64) / 128, so SPD 32 is 0.75; TUNE is (semitones + 60) / 120 (manual p. 86, +/- 5 octaves); play mode n / 3; LFO waveform n / 6 (7 waveforms, manual p. 60); LFO trig mode n / 4 (5 modes). Pan shows both 64/127 (presets) and k/128 (device edits): UNCONFIRMED. None of these is screen-checked; DECODE TEST B1 to B3 settles them.
- Correction: mute masks are 32 bytes, not 128 bits or 16 bytes (`docs/data/agent-N-sequencer.md` lines 18, 62, 63, 107; `docs/data/agent-F-param-index-map.md` line 146). Counted in AI_TECHNO_DEMO: 128 pattern masks and 16 project masks, all 32 bytes (main session recount of the readback agent's claim).

Found, not fixed:
- Choke group storage: no key holds "choke" in AI_TECHNO_DEMO or DELICATE PLAIN (readback agent). Needs DECODE TEST B5.
- `tools/decode_test_readback.py` prints B9 to B13 and B14 to B15 as one group each, and its p-lock path is untested by a run of the script (checked only by calling its functions on CHARGING GREATCOAT).
- The agent reports still say 16 bytes for mute masks; only the format doc is corrected.
- `out-projects/DUB TECHNO 01/rocksdict-config.json` is an untracked leftover from an earlier session (rocksdict writes it when a project is opened in place); left alone.

## 2026-11-02: DECODE TEST read back (GEOLOGIC SOUFFLE)

- Results per row: `docs/device-tests.md`, "Results of part B". `tools/tvparams.py` CHECKED now holds AMP ATK, HOLD, DEC, VOL, SRC STRT, END, LFO 1 WAVE and DEST, and seven insert FX machine ids; the preset families `stege_fyra` and `fazer` are the screen's Low-pass Filter and Phase 98 (renamed in the table). Test `tests/check_tvparams.py` check 9 decodes the save by name.
- Velocity: the device stores trig VEL edits as `plock_velocity` locks, but also writes the event `velocity/some` byte in 13 of 18 device projects (4,118 in Factory), so the writer's event byte stays (the DUB TECHNO 01 kick at VEL 116 uses it).

Found, not fixed (open until the user answers):
- B3 trig mode stored 0.25 (TRIG in agent P's map) where ONE was asked.
- B4 Subtracks AMP DEC 30 and HOLD 10 are stored nowhere.
- B5 choke group B value and Subtracks indices 1 to 3 (2, 1, 0) unexplained; index 168 is 0 in kit 0 and 1 in kit 1.
- B6 Saturator Delay TIME 24 asked, 23/127 stored (also the preset default value).
- B7 MIDI on T7 left no node.
- B11 LEN 1 bar stored as 8.
- B15 lock families not seen; step 5 of T3 holds a full sound lock.
- Nodes X10 on T2, T5, T6 hold index 9 large floats (692428, 2793976, 3682908) and index 10 = 1/60: meaning unknown.

## 2026-11-02: DECODE TEST second save (GEOLOGIC SOUFFLE 19:49) and choke groups

- The user answered the open rows and saved again (backup `backups/card/GEOLOGIC SOUFFLE-device-20261102-1949`, byte-checked). Closed: B1 envelope mode AHD = 1; B3 trig mode TRIG = 0.25 (TRIG was set, not ONE); B4 subtrack 1 HOLD 10 and DEC 30 at node 204 indices 192 and 193 (Single Player index + 160, END at 174); B5 group B = 2 (subtrack 6), so choke is 0 none, 1 A, 2 B; B6 Saturator Delay TIME 24 (screen 1/8 dotted) stored 23/127, scale (v - 1) / 127; B7 MIDI = machine 3.
- Added: `tvparams` scale `time128`, enum `amp_mode` (ahd only), `SRC_MACHINES`, `CHOKE_INDEX`, `CHOKE_GROUP`; CHECKED adds `amp.mode`, `lfo1.mode`, `fx:saturator delay.time`. `Project.set_choke` and `read_choke` in `tools/tvproj.py`; spec key `choke` on Subtracks tracks (`docs/project-spec.md`). Tests: `tests/check_tvparams.py` checks 9 (second save) and 10 (choke through the builder).
- A first press of the earlier "try again" found the card's folder byte-identical to the 18:43 save although its files were dated 19:30; the 19:49 save carried the edits. A save made while the card is in USB DISK MODE cannot happen, so check the folder date before reading.

Found, not fixed (open):
- B8: the user reported the send machines set before the 19:49 save, but nodes 1304, 1404 and 1504 are absent in both saves. Send machine ids unknown; ask which machines T13 to T15 show now.
- B11: step 9 `plock_duration` 8, unchanged; the user's note reads "1/16", while step 7's 1/16 is 0.25. If the unit is quarter notes, 8 is 2 bars. Ask for LEN while holding step 9.
- ADSR's stored envelope mode is unknown (25 factory presets store 2 at index 30, which the device save never showed); the spec writes AHD only.
- T8 also became MIDI (node 804 = 3) and nodes 709 and 809 appeared (index 0 = 1, index 2 = 7 and 8): MIDI channel is a guess.
- The 19:49 save added `BD Arvegods.wav` in sample mapping 0 (no row asked for it); subtrack 1's END moved from 1 to 4206/12000, which matches B4's "lower END".
- Subtracks voices 2 to 8: stride not seen; named Subtracks pages not written.
- Still open from the first save: B15 lock families, Subtracks indices 1 to 3, node X10 large floats.

## 2026-11-02: a device SAVE dropped DUB TECHNO 01's drum set; DUB TECHNO 01 V2

- The card's `DUB TECHNO 01` was saved on the device at 18:34 (backup `backups/card/DUB TECHNO 01-device-20261102-1834`, byte-checked). Against our build, no kit parameter or trig changed, but sample mapping 1 ("AI DUB Perc", the T2 drum set) is gone, while T2 in all 9 kits still points at mapping 1. Mapping 0 ("AI Dub Kit 2", left over from the DELICATE PLAIN template, unused) was kept. All 16 slot samples exist on the card, so a missing file is not the cause.
- In every other save we hold, the Subtracks track points at mapping 0 (AI TECHNO 01 V4 kept our drum set through a SAVE; GEOLOGIC SOUFFLE keeps an unused mapping 1 "New"). Cause not proven; the builder now keeps only referenced mappings, numbered from 0 (`Project.compact_mappings`, test `check_tvparams` check 10).
- `DUB TECHNO 01 V2` (spec `specs/dub_techno_01.toml`: kick VEL 116 and LEV 76, hat choke A on subtracks 2 and 3, drum set at mapping 0) went to the card as a new folder, byte-checked; backup first `backups/card/User-Projects-20261102-1911` (host clock; the device clock on the card files runs about 38 minutes ahead).

Found, not fixed (open):
- **Answered 2026-12-11 (index 168, see the Subtracks drum set link entry at the top): the AI kit.** Which drum set did the device play on DUB TECHNO 01 T2 before the SAVE: "AI DUB Perc" (clap, hats, rim, shaker, ride, crackle, crash) or "AI Dub Kit 2" (the AI kit: kick, snare, tom, clap, rim, hats, cymbal)? If the latter, the device resolved our mapping 1 wrongly, and the user's "perfect" T2 was the AI kit; V2 will sound different. Ask the user.
- `DUB TECHNO 01` on the card now points T2 at a missing mapping: after its next LOAD, T2 may be silent. Left as it is (never replace a project the device may hold).
- `DUB TECHNO 01 SOUND` has the same two-mapping layout; if the user SAVEs it, T2's drum set may be dropped the same way before `tvai arrange` reads it. Rebuild SOUND with the new builder before the sound round, or check the backup's mappings first.
- The AI Dub Kit 2 samples (ids 8184 to 8191) stay in V2's sample pool, unreferenced.

## 2026-11-03: sound sheet by default; arrange carries A01 pattern edits

- User, 2026-11-03: new projects are sound design first. `tvai project <spec>` now writes the one-pattern sound sheet (`--stage sound` is the default; `--stage song` writes every section). Decision and reversal condition: `docs/arrangement-plan.md`, "Working decision".
- `tvai arrange --trigs sheet` (default): a section track whose spec trigs and length equal the sheet's (`tvproj_build.sound_spec`) takes the user's saved A01 sequence wholesale (trigs, velocities, p-locks, conditions, length). Sequence keys hold no self-reference, so the copy only changes the id in the key. Test `tests/check_tvproj_arrange.py` case 11 (T6: A03 and A07 take the edit, five variants keep the spec); mutations "never copy" and "always copy" both fail it.
- `tvai arrange` writes named pages and insert FX per section with `override` (case 8 to 10).

Found, not fixed (open):
- FIXED 2026-11-03 (later, see the next section): A pattern edit in A01 reached only sections that play exactly the sheet's part. In DUB TECHNO 01 the hats (T2) match only A07 and the chord (T6) only A03 and A07; edits to those tracks did not reach the variants.
- Spec key `trim = "auto"` (2026-11-03): `tvai project` runs `hit_envelope.trim_values` with the system Python (the rocksdb venv has no numpy; installing it needs approval) and passes STRT and END to `tvproj_build.py --trim <json>`. One value per track, into kit 0. Tests: `tests/check_hit_envelope.py` cases 4 and 5, `tests/check_tvparams.py` "trim". Not run on a real sample yet: the factory samples exist only on the card, which was not connected.

Found, not fixed (open, trim):
- Subtracks LEN per voice is not written (voice offsets known, start +2 and length +3, but not device-checked as named keys).
- Where a cut is louder than about -29 dB, END alone may click; AMP DEC would fix it, but its ms scale is unknown (AMP CAL, device tests part D).

## 2026-11-03 (later): section variants as differences from the sheet's part

- Design: `tvai arrange` (default `--trigs sheet`) reads each section variant as the spec's difference from the sheet's part and applies it to the user's saved A01 track, a three-way merge keyed by (step, note): `tools/tvproj_arrange.py`, `merge_variant`. Drops delete, additions write, velocity changes move the user's velocity by the spec's difference; the user's added trigs, deletions, locks, conditions and micro timing stay. A note changed on a step pairs with the sheet's trig on that step. Rules for the user: `docs/project-spec.md`, "Two stages". Working decision (user additions reach variants too) and its reversal: `docs/arrangement-plan.md`, "Working decision".
- Device fact used (GEOLOGIC SOUFFLE, save 19:49, read 2026-11-03): a VEL edit made on the device is a step lock, `group_modifiers/<step - 1>/data/plock_velocity` (float byte / 255), and the event byte stays `velocity/none`. The merge reads and writes the velocity there when it exists. The device keeps no `group_modifiers` for a step without trigs in that save, so the merge deletes a step's modifiers with its last trig.
- On DUB TECHNO 01 SOUND V2 (scratch copy, no user edits) the arrange gives 26 section tracks as the saved A01, 12 merged variants, 0 from the spec; tvproj_check PASS against 20 device-made projects.
- Tests: `tests/check_tvproj_arrange.py` case 11 (an A01 trig reaches every section; `sheet = false` on A02 T6 keeps the spec) and case 12 (hats: step lock, micro timing, note change, deletion, addition; A03, A06 and A07 checked against values worked out by hand). Mutations that fail case 12: velocity without the difference, no note-change pairing, no clean-up of the deleted trig's step lock, velocity written to the event instead of the lock (4 of 4).

Found, not fixed (open, variant merge):
- Not tried on the device: no device save of a sound sheet with pattern edits exists yet. The first `tvai arrange` on the user's saved sheet is the real test; check its plan file (`trigs_merged`) and listen to the variant sections.
- When a trig has both an event lock and a step lock for velocity, the merge reads and writes the event lock first; which one the device plays is not tested.
- A step velocity lock covers every note on that step. On a step with a chord (several notes), a velocity difference on one note moves the lock, and so every note of the step.
- Other step locks (length, chance, parameter locks) follow the step: when a variant deletes the user's trig and adds another note on the same step, the new trig gets no step lock if the old trig was the step's last, but keeps it if another trig still sits on that step.
- `--stage song` in `tvai project` still writes variants straight from the spec (no A01 exists there), as before.

## 2026-11-05: BULGARIAN DREAMS, first four takes (eval, not mastered)

Lyrics `lyrics/bulgarian-dreams-bg.txt` (commit `5be3e49`). Takes `out/raw/bulgarian-dreams/eval/` (git-ignored), 3 minutes, 122 BPM, G minor keyscale, sft, `--own-caption`, `--lang bg`. Copies on the Mac share, `Music/BULGARIAN DREAMS 2026-11-05`, md5-checked.

Measured with `tools/research/song_balance.py` (dB relative to total):

| Take | LUFS | True peak | Crest | clip | sub | bass | high | kick/bass |
|---|---|---|---|---|---|---|---|---|
| bgdream-a-sft_01 | -16.6 | -0.9 | 18.1 | 0 | -10.6 | -3.8 | -16.1 | -4.03 |
| bgdream-a-sft_02 | -16.9 | -1.0 | 18.5 | 0 | -7.4 | -5.5 | -17.9 | -10.30 |
| bgdream-b-sft_01 | -15.7 | -0.9 | 17.2 | 0 | -12.4 | -3.1 | -14.5 | -11.32 |
| bgdream-b-sft_02 | -17.1 | -1.0 | 18.7 | 0 | -9.4 | -4.5 | -18.2 | -8.29 |

Found, not fixed (open):
- Kick-to-bass is off the -6 to -7 dB target in three of four takes (bass over the kick by 1 to 5 dB). The caption words "in balance" did not move it. The remedy, if the user confirms it, is a level step in `prep song` after the pick, not more caption words.
- The high band (-14.5 to -18.2 dB) is no lower than ARABIAN DREAMS v2 (-16.1 to -22.9 dB), so the "less treble" brief is not met in this round.
- The sub band (-7.4 to -12.4 dB) is lower than v2 (-2.6 to -6.0 dB). The 30 to 250 Hz "bass" measure counts harmonic instruments too (qanun, cello), so the kick-to-bass figure is approximate.
- The vocal is not measured: no vocal stem before the user's pick. Pronunciation of the Bulgarian and the chorus hook are for the user's ear.
- `lyrics/madara-bg.txt` is deleted in the working tree but still in HEAD (`9de022e`). Not committed either way; the user decides.

## 2026-12-11: premortem of 8f11a66..c04468e (no device connected)

The changes: `merge_variant` drops orphan event modifiers (8f11a66); the Subtracks drum set link at SRC index 168
in the writer, compaction and every reader, plus review checks for empty subtracks (5816b6f, b905e96, c04468e);
`tvai backup` (a416cc7); agent AA's reference selection (3c8cb6b); the attack-based reference kick rule and the
36 re-analysed references (2383cfd). Blast radius: `tools/tvproj.py` (`set_machine`, `set_subtracks`,
`mapping_refs`, `compact_mappings`; callers `tvproj_build`, `make_techno_simple`, `tvproj_arrange`),
`tvproj_pattern` (used by `review`, `ui`, `arrange-pattern`), `tvproj_readback`, `tvproj_sync`,
`tvproj_render`, `tools/arrangement.py` (`analyse`; `reliability` used by `tvai ui`).
The premise: this was used on the next disk-mode round and a month later something had gone wrong because of it.
Usage gate: the user gave 3 % at the start of the work; the status line said unknown.

| # | Failure story | Check that would catch it | Result |
|---|---|---|---|
| 1 | The render of the user's pattern used drum set 0 for every Subtracks track and crashed on an empty zone | `tests/check_tvproj_render_tracks.py` on CHARGING GREATCOAT (KeyError 0 before) | Found, fixed (c04468e) |
| 2 | Compaction renumbered only index 168; a new build's index 7 pointed at a mapping that no longer exists | `check_tvparams` check 10 asserts 7 == 168 (failed before: (1.0, 0.0) on kits 0 and 1) | Found, fixed (b905e96) |
| 3 | A device Subtracks node without key 168 read as drum set 0 | probe over 39 Subtracks nodes in 5 device saves: 0 missing, 0 non-integer | Ran, holds |
| 4 | 168 is a per-subtrack parameter, so the writer overwrote a sound setting | probe of CHARGING GREATCOAT node 104: 160 to 167 (choke) absent, 168 alone, voice block from 171; ids match zones on 14 tracks | Ran, holds |
| 5 | `tvproj_sync describe` looked up 168 before converting the machine id | read `tools/tvproj_sync.py:108-110` | Read only, holds |
| 6 | A saved A01 track with orphan entries but no removed trig kept a shape tvproj_check refuses | read `merge_variant` (`tools/tvproj_arrange.py:251`): no removal means a copy of a device-made sequence, which the check accepts | Read only, holds |
| 7 | The amplitude-dB kick rule found kicks in breaks and Suggest stopped placing breaks | break parts 168 -> 111, tracks with a break 33 -> 34; user cues 7 of 13 agree for both rules | Found, not fixed (register, 2026-12-11 premortem row) |
| 8 | At fast tempos the offbeat bass fell inside the kick search window | arithmetic: half a beat exceeds 130 ms below 230 BPM; fastest reference 163 BPM | Read only, holds |
| 9 | The backup byte check passed vacuously | `tests/check_card_backup.py` case 5 flips one byte and deletes one file: both reported | Ran, holds |
| 10 | The song-row scan rewrote the backup's RocksDB log | `card_backup.backup` on a temp copy, then `byte_check` again after the scan: 0 problems | Ran, holds |
| 11 | The 168 decode is offline only and the device reads something else | `docs/device-tests.md` part E, 2 minutes with the device | Not checked (needs the device; user) |
| 12 | AI_TECHNO_DEMO and DUB TECHNO 01 V2 / SOUND V2 lose their drum set | probe: all three hold 7 = 168 = 0 with one mapping (0) | Ran, holds |
| 13 | A newly "reliable" reference gives a bad Suggest nobody notices | Suggest on Queen of Demons gives grooves, breaks and drops (was all break); by ear not checked | Not checked (needs the user's ear) |

Second look: row 4 was reconsidered against HANDOVER item 29's "subtrack 1 = Single Player index + 160": that
note's own values (END 174, HOLD 192, DEC 193) sit in the voice block from 171, so 168 is not a voice parameter;
the row stands. No row was corrected.
Gates on the final HEAD: all 26 `tests/check_*.py` files (25 in the full run before b905e96, then
`check_tvparams`, `check_tvproj`, `check_tvproj_stage`, `check_tvproj_arrange` after it, and the new
`check_tvproj_render_tracks`).


## 2026-12-11, late: OS 1.5.0 saves use a new project layout (signal_flow_version 59)

Found while running `tvai review` on CONFIDENT TRANSITION (backup `backups/card/User-Projects-20261211-2157`).
The card holds `Tonverk-OS-1.5.0.swu`; the manual here is still OS 1.4.1.

- Three projects in that backup were saved by RocksDB 10.4.2 (OPTIONS file) with `signal_flow_version` 0x3b (59):
  CONFIDENT TRANSITION, GRAINY GLORIFICATION, INHOSPITABLE HINT. Every other project is 8.1.1 with 40 (33 in
  Factory, Edewuuy, THEORETICAL TRANQUILLITY). CONFIDENT TRANSITION has 2,322 keys; CHARGING GREATCOAT 38,568.
- Events are one packed value per event, `sequences/<sid>/data/events/<id>`, no `data/schedule` subkeys. Read from
  the six sequences of CONFIDENT TRANSITION: `02 02 00 01 | pitch | 00, or 01 + velocity byte | 01 | step - 1 |
  tick as a varint` (120 ticks a step; 5 extra ticks = microtiming; length 0x780 = 16 steps). UNCONFIRMED beyond
  that project: the fixed bytes and the `01` before the step are not decoded.
- Kit parameters: `kits/<k>/data/presets/<node>/data/parameters/<n>` holds the float itself (was
  `.../<n>/data/data`); the preset tag is `NodePresetV3` (was V1). Index 0 = machine and 168 = Subtracks drum set
  still read sensibly (T1 to T5 and T8 Subtracks, T7 Wavefinder).
- Sample paths: `samples/<id>` holds a length byte then the path (was `.../data/data`). Sample mappings are one
  packed value each: `02 | zone count | per zone: nominal pitch, float pitch, flags, sample id as a varint (0 =
  empty) ...`, then the `.eldrum` path and the name. Zone layout UNCONFIRMED past the first fields.
- Effect: `tvproj_pattern.summarise` (`tvai pattern`, `tvai review`, `tvai ui`) reads every track of a v59 project
  as empty ("machine none", no trigs) without an error; `track_events`, `delete_event`, `mapping_zones`,
  `Project.samples` and `Project.node_params` all assume the v40 layout. `tvai arrange-pattern` and
  `tvproj_check` have not been tried on v59; do not write into a v59 project until the writer knows the layout.
  Fixed the same evening (d5112e0, 1507598): readers and `arrange-pattern` handle both layouts, writers that build
  OS 1.4.x keys refuse a packed project, `tests/check_tvproj_packed.py`; `docs/tonverk-project-format.md`, "OS 1.5.0
  layout". Still open: parameter positions other than machine and drum set, event modifiers, the pattern track
  blob, and whether the device LOADs a packed project with new patterns (CONFIDENT TRANSITION ARR).
- `tools/tvproj_dump.py` opened folders in place, and rocksdict wrote `rocksdict-config.json` into four folders of
  the byte-checked backup (found when comparing it with the card; removed, backup equals the card again). Fixed
  (61e24cc): it reads a temporary copy. The untracked `out-projects/DUB TECHNO 01/rocksdict-config.json` is the
  same kind of leftover from an earlier session.
- OS 1.5.0 parameter positions, from statistics alone (no device test; 2026-12-11, backup 20261211-2320, 26 OS
  1.4.x and 3 OS 1.5.0 saves): node X07 (LEV, ROUT, sends) has the same 6 indices in both layouts, with the same
  commonest value on 5, so those readings very likely hold. Subtracks SRC (X04, machine 2) gains indices 216 to
  263 (per-subtrack routing, new in OS 1.5.0) and keeps 164 of its old ones; the mix node 1604 gains 155 to 168;
  machine 6 (new in OS 1.5.0) appears. Choke, Subtracks voice and compressor positions stay UNCONFIRMED.
  INHOSPITABLE HINT is not a re-save of CHARGING GREATCOAT (38 of 177 shared values are defaults), so it gives no
  free index map.
- The pattern-copy arrangement (CONFIDENT TRANSITION ARR) is rejected by the user: the sections sounded alike,
  and a later sound change has to be redone in every copy. Direction: song rows over one pattern
  (`docs/dawless-workflow.md`). Whether OS 1.5.0 played our new patterns correctly is unknown (the user did not
  say which patterns they compared). No backup holds a song to decode.

## 2026-12-12: our CONFIDENT TRANSITION ARR copied the user's GLOBAL mutes

- The source pattern project had T3 to T8 globally muted (`tracks/<t>/data/muted/data/direct` = 01), and `arrange-pattern` copied that into the ARR build. In the user's save of ARR today only T7 and T8 are still muted.
- If 01 means muted (the field name says so; not yet checked on the screen), T3 to T8 were silent in every section the user heard on 2026-12-11. That would explain "the sections sound the same": the sections differ mostly in T3, T4, T7 and T8.
- Fix needed: `arrange-pattern`, `tvai review` and the song writer must report global mutes on tracks that a plan plays. Not done yet.
- Later the same day: the user says T7 and T8 do not sound good, and their save shows exactly T7 and T8 at `01`. This supports 01 = muted.

## 2026-12-12: `tvai review` misses a rumble track

- In CONFIDENT TRANSITION, T2 is the rumble (user). `tvai pattern` reads it as a syncopated kick in "drums" and the review says "no track reads as a bass", so its sidechain and bus checks look at the wrong thing. A second Subtracks track that plays the kick sample off the grid should read as rumble (bass). Not fixed.
- PLAY COUNT has no documented range (manual 10.11.1 p. 48). CONFIDENT SONG uses up to 32; unchecked on the device.

## Premortem 2026-12-12: tvai Studio (32c7c9b, 719bb4e, 88e4714)

Premise: the three commits were in use and a month later something had gone wrong because of them.

| # | Failure story | Check | Result |
|---|---|---|---|
| 1 | A push cancelled from the Jobs panel left half a sample on the card; every later push skipped it | `tests/check_interrupted_copy.py` (failed first) | Found, fixed: push copies to a hidden name and renames; the page never cancels a push |
| 2 | A cancelled or interrupted backup was listed as a project and arranged from | same test (failed first) | Found, fixed: `<name>.partial` until the byte check passes |
| 3 | A relative path to the card passed the job guard | same test (failed first) | Found, fixed |
| 4 | A cancelled song left ACE-Step's `instruction.txt`; every later song refused to start | same test, with a stand-in job; no real ACE-Step run | Found, fixed: SIGINT first |
| 5 | Stopping the page left a GPU job running unseen, and a second one then ran out of memory | same test; `kill` of a real server | Found, fixed: Ctrl+C and SIGTERM cancel the jobs |
| 5b | `kill -9` of the server left a GPU job running | read `jobs.py`: nothing can run at `kill -9` | Found, not fixed |
| 6 | `sync-track` on an OS 1.5.0 project wrote a wrong copy | `tests/check_tvproj_sync.py`, step packed | Found, fixed (719bb4e) |
| 7 | `tvai ui --plan` disappeared in the rewrite | ran `tvai ui ... --plan`, state returned that plan | Found, fixed |
| 8 | A job from the page wrote to the real `out/` although Scratch was ticked | real `prep oneshot` through the page in a throwaway folder: the file is under `out-scratch/` | Ran, holds |
| 9 | Another web page drove the server | `tests/check_studio_guards.py` (Host, X-Tvai, card paths) | Ran, holds |
| 10 | Push ran without a matching dry run | `tests/check_studio_card.py` (fake tvai) | Ran, holds; the real push from the page: not checked, no card |
| 11 | Song rows built from the page would not LOAD | built in a throwaway folder, `tvproj_check` PASS | Not checked on the device: the user's LOAD of CONFIDENT SONG (HANDOVER 57) |
| 12 | A generation started from the page failed (environment, `uv`, GPU) | none | Not checked: no GPU job was run; one Sound job from Make would close it |
| 13 | Sounds made with Scratch ticked (the default) could not be listed or pushed | read `library.py`, `card.js`, `make.py` | Found, not fixed: the Library and Card panels do not see `out-scratch/`; make with Scratch unticked, or prep the file again |
| 14 | A file made between the dry run and the copy went to the card without being listed | read `tools/studio/card.py` | Found, not fixed: the copy runs `push` again, up to 10 minutes later |
| 15 | A build that failed `tvproj_check` stayed in `out-projects/`, was listed as a project, and the retry said the folder exists | read `cmd_song_rows`, `proj_check`, `context.projects` | Found, not fixed (same on the command line) |

Also open: Build's Check reads only the TOML syntax and the name; Library cannot clear a role, style or status (a
blank field means no change); the Make forms' Generate button has not been clicked in a browser.

Also open, from the panel agents' reports (not reproduced in the main session): `arrange.load_pattern` has no
timeout, so a stuck reader hangs the Pattern and Arrange requests; Library reads an audio file whole and serves no
ranges, so seeking in a long song may fail; `context.Context.out` ignores `TVAI_OUT`, so with it set Library reads
`out/` while a job with Scratch unticked writes to the set folder; Make does not check for an existing kit folder
before the job starts (`tvai kit` refuses); on a project change the Copy source list can show the old patterns for
a moment; the two tempo labels of Vocal Chops wrap unevenly on a phone.

## 2026-12-15: subtrack mutes ignored after a reload (`note_mutes_enabled` = 0)

- User: in most new projects, after SAVE and a restart, GLOBAL mute of a single subtrack does nothing (T4 hats:
  cannot mute the open hat). Elektronauts bug thread reports the same; workarounds there: save the track as a preset
  and load it again, or switch the machine away and back.
- Measured on all 41 projects of `backups/card/User-Projects-20261215-1409`: the factory has the pattern-track flag
  `note_mutes_enabled` = 1 on every Subtracks track; 17 user projects have it 0 on Subtracks tracks other than T1
  (`tools/tvproj_fix_mutes.py check`). Details: `docs/tonverk-project-format.md`, "Subtrack mutes flag".
- Repair: `tools/tvproj_fix_mutes.py fix <copy> <new folder>` sets the one byte; test `tests/check_tvproj_fix_mutes.py`.
  SMASHING PINE MFIX and MUTTERING GIGGLE MFIX copied to the card as new folders (byte-checked; tvproj_check PASS
  with the source save as reference). Waiting on the user: LOAD, GLOBAL mute subtrack 6 on T4, SAVE, power off and
  on, LOAD, check that the mute still works.
- Our own fault too: `set_subtracks` never set the flag (AI_TECHNO_DEMO, DUB TECHNO 01, DUB TECHNO 01 V2, SOUND T2).
  Fixed for new OS 1.4.x builds; existing builds not repaired.
- Found, not fixed: the packed pattern-track value ends with a varint that equals pattern x 16 + track - 1 in
  device-made patterns (probably the sequence id). `arrange-pattern` copies A01's value to every section pattern, so
  A02 to A13 of CONFIDENT TRANSITION ARR and CONFIDENT SONG may all play A01's sequences. That would explain "no
  audible difference between the ARR patterns" (HANDOVER item 53). Unconfirmed; check before more arrange builds.

## 2026-12-15, later: repair confirmed; an undecoded event shape

- The user confirmed the subtrack-mute repair on the device (MFIX test projects). All 19 affected projects now have MFIX copies on the card.
- `unpack_event` refuses an OS 1.5.0 event of shape `02010106d005` (six bytes) in USABLE ADDITION (4 events, saved 2026-12-15); `tools/tvproj_inventory.py` counts event ids instead. Not decoded; `tvai review` and `tvai pattern` may stop on that project.

## 2026-12-15, later: OS 1.4.x-format builds on OS 1.5.0 (user report)

- The user reports that an OS 1.4.x-format build (RocksDB 8.1.1, signal_flow_version 40, our builders' output) did not work when LOADed on OS 1.5.0 in a test a few days earlier; no record of that test was in this repository. The build that worked on OS 1.5.0 was made from a device save in the packed layout (CONFIDENT TRANSITION ARR). Device-made OS 1.4.x saves (11 projects on the card, RocksDB 8.1.1) do load on OS 1.5.0.
- Consequence: `tvai project`, `tvai arrange` and the other OS 1.4.x builders cannot make projects for this device until a packed writer exists. New projects start from a device-made OS 1.5.0 save (HANDOVER item 62).

## 2026-12-15, HEATED WIGGLE BEAT: open items

- Found, not fixed: `tools/tvproj_render.py` does not read OS 1.5.0 projects (`TypeError` on the pattern BPM in
  `render`, line 120), so packed builds get no offline render; measure the samples instead until it is fixed.
- Found, not fixed: the user's open hat trig on T4 step 32 (save of 2026-12-15 15:33) came with
  `pitch_modifiers/060` and an event modifier; neither is decoded. Our writers never write them.
- Confirmed: choke on OS 1.5.0 sits at SRC index 160 + subtrack - 1, 1.0 for group A, as on OS 1.4.x
  (`set_choke` now writes it on packed projects, only for subtracks in a group, as the device does).
- Confirmed by the user: GLOBAL mutes (keys green in GLOBAL MUTE mode) on T2, T3 and the T4 closed hat are stored
  as `tracks/<t>/data/muted/data/direct` = 01 and `notes` bit 60; they were intended.

## 2026-12-20: `unpack_mapping` refuses a multi-sample mapping (AQUATIC SUBSPACE)

- Found, not fixed: `tvai review`, `tvai pattern` and `tools/tvproj_inventory.py` stop on AQUATIC SUBSPACE (backup
  `User-Projects-20261220-1507`) with "packed mapping zone 24: more than one layer or slot, or undecoded options".
  Mapping 3 is the factory multi-sample Limbo (`Limbo.elmulti`, 16 zones).
- The message misleads: each zone has one layer and one slot. The five zero bytes we expect before the sample id are
  five options, and here the fourth is set: `00 00 00 | 01 01 | 00` (all 16 zones, velocity byte 126). Its meaning is
  not decoded; in the order of `tvproj.SLOT_OPTIONS` the fourth is `loop_mode`, which would fit a sustained instrument. After the zones the one-byte flag is
  `01 01`, then the `.elmulti` path.
- With that read in a scratch script A01 summarises completely. `repack_mapping_samples` assumes the same fixed offset
  (id at zone + 13), so it needs the same fix. The project's other mappings read without it.
- Fixed the same day: the five bytes are the slot options in alphabetical order and the fourth is `loop_mode`, 1 = Off
  (`Limbo.elmulti` says `loop-mode = 'Off'`); the flag after the zones is the mapping kind (0 DrumSet, 1 MultiSample).
  `unpack_mapping` and `repack_mapping_samples` share one zone reader; test `tests/check_tvproj_mapping.py`. A
  multi-sample with loop points (for example Glass) still stops, now with the name of the option.

## 2026-12-20: trig conditions and locks on OS 1.5.0 were invisible to our tools

- Found while building the guitar jam (`docs/guitar-jam-plan.md`, section 9): the packed modifiers hold FILL and A:B
  conditions, PROB, velocity, length and parameter locks. Decoded; `unpack_modifiers` and `pack_modifiers` in
  `tools/tvproj.py`.
- Found, not fixed: `tvai review`, `tvai pattern` and the arrangement page still count a FILL trig as a normal trig and
  show only the velocity of the event byte on OS 1.5.0 projects (AQUATIC SUBSPACE T1 reads "syncopated" instead of four
  on the floor). Fix: use `unpack_modifiers` in `tvproj_arrange.track_events` and `tvproj_pattern.summarise`.
- Found, not fixed: the review's kick check also counts T2 (the same kick sample filtered down as a rumble) as a kick.
- Not confirmed on the device: the FILL polarity (negate byte 0 read as "plays on FILL"), and that a step's velocity
  wins over the track default.

## Premortem 2026-12-20: guitar jam option 1 (370826c and the built project 124 TECHNO GUITAR)

Changes: `d8ca5b5..370826c` (packed mappings and trig modifiers in `tools/tvproj.py`, `tools/build_guitar_jam.py`, tests,
the two guides), the built project and its copy on the card, not yet loaded. Premise: we used it on the jam day, and
something had gone wrong because of it. No independent reviewer agents were run.

| # | Failure story | Check that would catch it | Result |
|---|---|---|---|
| 1 | The Tonverk refused the project as corrupt | `tvproj_check` on a folder copied back from the card: PASS, 12 device saves | Not checked on the device: the user's LOAD closes it |
| 2 | The card copy was damaged although "0 mismatches" was reported | read back with O_DIRECT: 63 files, 0 differ | Ran, holds. **Correction:** the first sha256 run could read the computer's cache instead of the card |
| 3 | The tests stayed green on a broken builder | 13 deliberate breakages (conditions, velocities, steps, ticks, mutes, tempo, notes) | Ran, holds: 13 of 13 turn a test red |
| 4 | `tvproj_check` let a corrupt trig modifier or tick list through to the card | one wrong byte in a copy of the build | Found, fixed (a2529aa); it compared only the length |
| 5 | A corrupt loop mode or mapping kind was read as "id N" and passed the check, against the docstring | `tests/check_tvproj_mapping.py`, failed first | Found, fixed (f72509a). **Correction:** the first probe changed the option byte, not its value, and looked fine |
| 6 | Stray kicks on steps 3 and 4 blurred beat 1 of every round | T1 has retrig on at 1/4 with LEN 1/4; test failed first | Found, fixed (7fd1fe4): retrig off on the two kicks of bar 4. Whether the device repeats at the very end of LEN is not known |
| 7 | [FILL] worked the wrong way round and the extra kicks came in every bar | none offline: the negate byte is inferred (agent J) | Not checked: the setup page asks the user to listen for it |
| 8 | The guitar went silent, because the page said "mute everything except track 1" and it comes in through T9 and T16 | read the page against the routing | Found, fixed (b2e6bd5): mute tracks 2 to 8 |
| 9 | The guitarist changed chord at the wrong bar, because the page allowed [FILL] anywhere and its kicks are the cue for beat 1 | read the page against the trigs | Found, fixed (b2e6bd5): [FILL] only in the fourth bar |
| 10 | The user relied on "you already have this in A02" for the guitar input | node 1613 ROUT = 3: BUS 1 in one order, OUT EF in the manual's | Found, fixed (b2e6bd5): claim removed; the next save decides it |
| 11 | The recorded chord jumped out, or a four-bar loop restarted every bar | T7 LEV 127; manual p. 43: longer lengths copy trigs | Found, fixed (b2e6bd5) |
| 12 | LOAD threw away unsaved work | manual p. 33 | Found, fixed (b2e6bd5): save first |
| 13 | The bass was out of tune with the guitar, or too loud (the user had it muted) | none offline: the Wavefinder's pitch is not decoded | Not checked: open A string and ears, on the setup page |
| 14 | BUS 1 was not on MIDI, or the compressor numbers meant something else | none offline: indexes carried over from OS 1.4.x | Not checked: the user's screen, then the next save |
| 15 | A device SAVE dropped or renumbered the drum sets, as in DUB TECHNO 01 | device saves keep their numbers (111 KICK HATS holds only mapping 7); our links 1 and 6 exist | Read only, holds |
| 16 | Another caller of `unpack_mapping` broke (its "flag" became "kind") | grep of all callers; inventory, pattern, review and arrange tests | Ran, holds |
| 17 | The tests crashed for someone who cloned the repository | fresh clone: 15 and 17 checks pass, the third skips | Ran, holds |
| 18 | An interrupted backup crashed the modifier test for good | a `.partial` folder in a clone, failed first | Found, fixed (8486cf5) |
| 19 | A push published the user's project | `git log origin/main..HEAD` | Found, not fixed (G1) |
| 20 | Option 2 lost the hand settings, or stopped on a missing trig | read `build()`: kit and trigs come from one project | Found, not fixed (G2) |

Open:
- G1: the built project sits in its own last local commit, "wip: built project 124 TECHNO GUITAR". Drop it before a push
  unless the user wants it public. Two of its files hold this computer's host name (a default one); 36 files already
  published in `out-projects/` do as well.
- G2: `tools/build_guitar_jam.py` reads trigs and kit from the same folder. Option 2 needs the kit from the user's save of
  option 1 and the trigs from AQUATIC SUBSPACE A01; give `build()` a second source first.
- G3: `tests/check_studio_guards.py` waits a fixed 0.5 s after cancelling a job and failed once ("cancelled status",
  "history reloaded") with the whole suite running beside it; alone it passed 4 of 4. Nothing in `tools/studio/` changed.
  Wait for the status instead, as the other Studio tests do.

Final state: all 43 test files pass, `check_studio_guards` on its own (G3); `tvproj_check` PASS for the build; the card
folder, read back from the card, equals it.

## 2026-12-24: subtrack mutes off again in a new project (HOT TRAVELLER), repaired in place

- HOT TRAVELLER, made on the device on 2026-12-22 and saved on 2026-12-24 (packed OS 1.5.0 layout), had
  `note_mutes_enabled` = 0 on A01 T2 to T5, the four Subtracks tracks other than T1, so its GLOBAL mutes on T4
  subtracks 6, 7 and 8 were ignored. The device fault still happens in new projects. Every other project on the card
  checks OK (`tvproj_fix_mutes.py check`, backup `User-Projects-20261224-1413`).
- Repaired in the card folder itself at the user's request, not as an MFIX copy: `tvproj_fix_mutes.py fix` on the
  backup into a local folder (4 of 1725 keys changed, byte 61 from 0 to 1 in each, nothing else), `tvproj_check` PASS
  against the 11 packed saves of the backup, then the local folder written over the card folder with `rsync --delete`,
  byte-checked (20 files) and read back from the card.
- Risk: if the Tonverk still holds HOT TRAVELLER in memory, its next SAVE writes the old flags back. LOAD or RELOAD
  the project before any SAVE (manual p. 33).

## 2026-12-24: improvement research round (report `reports/Tonverk AI project improvements.md`)

Found by five research agents (haiku, notes in `research_notes/Tonverk AI project improvements/`), not fixed. "Checked"
means the main session reran or read it; the rest are agent claims.

- Public repo: `origin/main` publishes 219 files under `out-projects/`, 101 of them RocksDB `LOG` files, and
  `.gitignore` did not cover `out-projects/` (checked). The agent reports 36 of them hold this computer's host name and
  5 `LOG` files hold 32 local paths. **Partly fixed the same day** (user: "stop"): `out-projects/`, `research_notes/`
  and `reports/` are ignored and `out-projects/` is removed from the index, so the next push stops publishing them;
  the unpushed `124 TECHNO GUITAR` commit is dropped. The files stay in the published history (commit `def6d7f`
  and earlier): the user chose to leave that history as it is, no rewrite (2026-12-24, "leave").
- `tests/check_studio_jobs.py` failed when `TVAI_OUT` was set, because the fake `tvai` inherited it; `make test`
  stopped at the first red suite; no workflow ran tests. **Fixed the same day**: the test gives its runner an
  environment without `TVAI_OUT` (passes both ways); `make test` runs every suite and ends with a totals line
  (43 ok, 0 skipped, 0 failed here with `TVAI_OUT` set; 20 ok, 23 skipped, 0 failed on a clean export of HEAD);
  `.github/workflows/tests.yml` runs it on GitHub. Open: the workflow has not run on GitHub yet (nothing pushed).
- Song-row subtrack mutes: an earlier entry here says rows cannot mute single subtracks, but the OS 1.4.1 manual's ROW
  MUTE text says "Use the [TRIG]/[SUBTRACKS] keys to mute and unmute the tracks"
  (`references/manual/tonverk-manual-os1.4.1.txt` lines 2690 to 2693, checked). Unresolved; settle it in the song-row
  LOAD test on the device.
- `tools/tvsong.py` checks neither the 256-row nor the 16-song limit (checked: no such check). The agent read both
  limits in the OS 1.5.0 manual (10.11) and release notes saying more than 256 rows hung OS 1.4.x.
- The subtrack-mute check exists only in `tools/tvproj_fix_mutes.py`; `tvai backup`, `tools/card_backup.py` and the
  Studio Card panel do not run it, so HOT TRAVELLER was found by ear (`learning_workflow.md` section 2).
- Card guards (`device_automation.md` section 5, line refs not checked): `push` skips existing files silently even when
  their content differs; a project copy has no refusal for an existing `User/Projects` folder; the in-place
  `rsync --delete` used for HOT TRAVELLER has no code guard.
- Stale layout claims: CLAUDE.md line 33 says new generations still write `out/<date>/` (checked; the code writes
  `out/raw/<date>` and the role folders, `tvai.py` around line 623); the agent also names CLAUDE.md lines 98 and 133 and
  README line 105.
- Hard-coded music paths (agent): `tools/studio/library.py:13`, `tools/lora/make_house_set.py:26`,
  `tools/lora/run_house.sh`. `tests/check_prep.py` does not assert the -2 dBFS ceiling (agent).
- About nine entries under Open are resolved but still listed (`code_health.md` section 3).
- Hindsight refused every connection (127.0.0.1:8890) during the round; no draft documents were stored.
- Elektronauts handbook thread 260582 returned 404 for JSON and HTML on 2026-12-24 (agent); status unknown, the user
  checks in a browser.
- Source conflicts for the user: ElevenLabs Starter credits 30,000 on the live pricing page against 40,000 in CLAUDE.md;
  music cost 450 (measured), 750 (estimate) or 900 (pricing FAQ) credits a minute; Stable Audio 3 medium 1.4B (README)
  against 2B (model card). An OS 1.5.0 manual exists (the agent read a fetched copy); the repo holds only OS 1.4.1.
