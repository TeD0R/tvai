# Composition workflow: which route to use from here

Agent B research, 2026-11-01. Read-only: no audio generated, no installs, no changes to `out/` or `vendor/`. Measurement scripts are in `/tmp/claude-1000/agentB/` (not in the repo). Sections marked UNCONFIRMED were not checked by measurement.

Purpose (user answer, HANDOVER.md "User answers", item 4): all three. Songs, a library of building blocks, and live material on the Tonverk. Recommendations are given per purpose below.

## 0. Summary

- Best single route for all three purposes: route 3, short building blocks at project tempo and key, arranged on the Tonverk. It is the only route that matches the Tonverk's pattern and song model without time-stretch.
- Finished songs: route 4 (hybrid). Keep the best generated sections as blocks, and let the user's own drums and bass carry the groove. Route 1 stays as the sketch source.
- Live material: route 3, with the user's own drums on top.
- Route 2 (separate instrumental and vocal, then glue): not recommended now. ACE-Step's vocal-from-instrumental task (lego) failed on this card in four runs, and nothing else in route 2 has been tested.

## 1. Route 1: whole song, then sections and stems (current) - measured

Known costs, cited and not re-measured: artefacts and the quality drop at about 1:14 in song 2 (`docs/findings.md`, "User feedback on the 2026-11-01-v3 songs"); 2-bar phrase shifts and short intro and outro (CLAUDE.md, "ACE-Step (songs)"); stem residue about 11 dB under the mix (CLAUDE.md, "Stems").

New measurements on the v3 songs (`out/2026-11-01-v3/songs/`, `out/2026-11-01-v3/stems/`):

- Tempo, wide scan over 118 to 127 BPM in 0.01 steps, with phase fitted by folding the 30 to 150 Hz band envelope. Script: `/tmp/claude-1000/agentB/tempo_scan.py`.
  - Song 1 (`122_Am_ya-leil_01_full.wav`): 123.00 BPM (runner-up 123.01). CLAUDE.md says 123.04. Agrees within 0.04 BPM.
  - Song 2 (`122_Am_ya-leil-v2_01_full.wav`): 122.00 BPM (runner-up 121.99).
  - CORRECTION to my own first pass: the first grid fit (`/tmp/claude-1000/agentB/grid_key.py`) gave 122.00 for song 1. That fit searched only within 20 ms of a fixed 122 BPM guess, so it could not follow a track at 123.04. The 122.00 reading for song 1 is invalid. Use the wide scan.
  - Not measured: tempo drift within a song, using a method that holds lock. The tempo-scan method gives one value per file.
- Key, Krumhansl-Schmuckler on a 60 Hz to 2 kHz chroma (`grid_key.py`):
  - Song 1 full mix: A minor (r = 0.742). Instrumental (drums, bass, other summed): A minor (0.543). Vocal stem: A minor (0.832).
  - Song 2 full mix: A minor (0.781). Instrumental: A minor (0.668). Vocal stem: D major (0.786), which is wrong for this vocal (see next line).
  - Vocal pitch classes, autocorrelation pitch on voiced frames (`/tmp/claude-1000/agentB/vocal_pc.py`): song 2 has A 22%, D 19%, E 17%, G 13%, C 7%, B 6.5%, and no F or F#. That is A minor. Song 1 has E 29%, D 17%, A 14%, C 12%, G 9%. Both sit in A minor. The Krumhansl result on the song 2 vocal is an artefact of the profile, not a key change. Vocal pitch is about 19 cents mean deviation from equal temperament, so the vocal is not strictly tempered, which the key tool does not model.
  - Per-section key estimates (8 bars or fewer) scatter into C major, D minor and G major in song 2 (`grid_key.json`). Too short to use. Not used.
- Files on disk (`find out -name '*.wav'`, counted per folder):
  - `out/2026-11-01-v3/songs`: 54 wav, 344 MB. `out/2026-11-01-v3/stems`: 195 wav, 1.33 GB. Together 249 wav, 1.67 GB, for two songs.
  - All of `out/`: 641 wav, 5.16 GB in six dated folders (`2026-11-01` 2.7 GB, `-v2` 17 MB, `-v3` 1.6 GB, `-v4-remix` 297 MB, `sft-test` 264 MB).
- GPU time (CLAUDE.md): a 6-minute turbo song takes about 95 s with the 0.6B LM. Stem separation takes about 6 minutes for a 6-minute song.

## 2. ACE-Step 1.5 tasks (what the code offers) - checked from the vendor docs

Source: `vendor/ACE-Step-1.5/docs/en/INFERENCE.md` lines 440 to 625, and the capability table in `vendor/ACE-Step-1.5/README.md` lines 258 to 272. The `cli.py` task menu is at lines 673 to 698.

| Task | What it does | Models that support it (README table) | Use here |
|---|---|---|---|
| text2music | Whole song from caption, lyrics, bpm, keyscale | turbo, sft, base | Current route |
| instrumental | `instrumental` flag, or lyrics `[Instrumental]` | all | Instrumental half of route 2 |
| cover | Re-styles a source, keeps structure (`audio_cover_strength` 0 to 1) | turbo, sft, base | Not tested |
| repaint | Regenerates a time span (`repainting_start`, `repainting_end`, `chunk_mask_mode="explicit"`) | turbo, sft, base | Could fix or extend a span (intro, outro, dropouts). Not tested |
| lego | Adds one track (vocals, drums, bass, ...) to a source | base only | Failed for vocals, see below |
| extract | Isolates one track from a mix | base only | Separation alternative. Not tested against the current separator |
| complete | Adds tracks to a partial track | base only | Not tested |

Notes:
- The musicians guide (`docs/en/ace_step_musicians_guide.md` line 566) says the planner step is skipped for cover, repaint and extract. Those tasks work only from the audio.
- `bpm` and `keyscale` are inputs (INFERENCE.md lines 346 to 347). Output tempo is not exact: 123.00 for 122 in song 1 (section 1). Key from the scan above: A minor for both songs.
- Lego for vocals failed on this card: four runs, drone-like output, active 95 to 100% of the time, strongest energy at 625 to 700 Hz, no held notes, median pitch 667 to 676 Hz (`docs/findings.md`, "ACE-Step base model, lego task for vocals"). Repaint and cover are untested on this card.
- Memory: the 8 GB card runs turbo and base (lego, 14.7 s for a 31.5 s source; `docs/findings.md`). The XL models need 12 GB (README line 140). SFT runs on 8 GB but is untested for lego and extract.

## 3. Stable Audio 3 (inpainting, continuation) - checked from the vendor docs

Source: `vendor/stable-audio-3/docs/workflows/inference.md` lines 84 to 155, `docs/guides/prompting.md` lines 14 to 22 and 152 to 175, `docs/guides/model-overview.md` lines 100 to 104, README lines 17 to 22.

- Inpainting: `--inpaint-audio`, with `--inpaint-start` and `--inpaint-end` (repeat for several regions) in `stable_audio_3/cli.py` lines 115 to 136. Only the masked span is regenerated.
- Continuation: mask start equals the current length, mask end is the target length.
- The vendor guide warns that the audio context matters more than the prompt. Short masks return almost the input.
- Model support (`prompting.md` lines 18 to 22): `small-music` does music and stems or solo parts, not one-shots. `small-sfx` does one-shots only. `medium` does all three.
- Max length (`model-overview.md` lines 100 to 104): small models about 2 minutes, medium about 4.75 minutes.
- Not run on this card: inpainting, continuation, and `medium` (not downloaded here, and its VRAM need is not stated in the repo).
- GPU time: CLAUDE.md gives about 9 s for a batch of four short clips on the 3060 Ti. No timing exists for 8 to 16 bar loops. UNCONFIRMED.

## 4. Route 2: separate instrumental and vocal, then glue - partly measured

Glue has three costs: tempo, key and processing. Measured:

- Processing cost (one stretch or pitch step, measured as a round trip: forward and back). Script: `/tmp/claude-1000/agentB/roundtrip.py` and `rt_metrics.py`. Source: 60 s of `122_Am_ya-leil-v2_01_full.wav` (60 to 120 s). LSD is the log-spectral distance over 40 Hz to 12 kHz, STFT 2048. Levels are the change in energy between the input and the round-trip output.

| Round trip | Envelope correlation | LSD (dB) | 20-150 Hz | 150-800 Hz | 0.8-4 kHz | 4-12 kHz |
|---|---|---|---|---|---|---|
| Stretch 1.0085 with Rubber Band R2, then back | 0.993 | 5.5 | -0.05 dB | -0.21 dB | -1.13 dB | -1.47 dB |
| Stretch 1.0085 with R3, then back | 0.924 | 7.1 | -0.38 dB | -0.78 dB | -2.37 dB | -2.38 dB |
| Pitch +1 st with R2, then -1 st | 0.968 | 6.3 | -0.87 dB | -1.05 dB | -2.23 dB | -2.05 dB |
| Pitch +1 st with R3, then -1 st | 0.924 | 7.1 | -0.39 dB | -0.94 dB | -2.32 dB | -2.47 dB |

  - Two passes each. A single pass is about half the level change, not measured one way. Alignment lag was 0 samples at 10 ms resolution. Waveform SNR was rejected: it was 0 to 8 dB after alignment because phase vocoders change phase, so it does not measure quality.
  - R3 costs more than R2 in both tests. This matches the earlier R3 finding (2.9 dB in 1 to 4 kHz, `docs/distortion-diagnosis.md`). R2 is the one to use.
  - LSD above 12 kHz is excluded: the mix is about -44 dB there, which swamps the metric.
- Tempo cost: a 0.85% mismatch (123.00 against 122, the song 1 case) is 0.13 s over 8 bars and 3.1 s over 6 minutes if it is not corrected. Glue therefore needs a bar-level lock. The kick-grid tool locks to 2.0 ms on both songs (`docs/findings.md` and `HANDOVER.md`), so the grid is not the limit.
- Key cost: not measured. Two separate generations would need the same keyscale, and nothing here checks that across runs. The one-generation check above shows ACE-Step holds A minor across its stems.
- Route 2 files: none exist. Each song would give a full instrumental, a full vocal and their sections. Estimated, not counted: about 2 times the section count of route 1.

Verdict on route 2: the vocal-from-instrumental path (lego) is not working. The instrumental-then-vocal path with repaint or cover is untested. The round-trip test puts the level loss at 1 to 2.5 dB in the 0.8 to 12 kHz range. A single glue pass is about half that (estimated from the two-pass test, not measured one way), plus a tempo lock every bar. Not recommended until a test shows that repaint or cover can give a vocal that sits in the same key and tempo.

## 5. Route 3: short building blocks on the Tonverk - measured in part

- Tonverk limits (`HANDOVER.md` "From a finished song to a Tonverk song", from manual p. 19, 34 to 35, 47 to 48): a pattern holds 256 steps, which is 16 bars at 16 steps per bar. A project holds 128 patterns and 16 songs. The sample pool holds 1023 slots and 4 GB.
- Manual fact found this session (`references/manual/tonverk-manual-os1.4.0.txt` lines 3958 to 4045): the Recorder can sample MAIN, which is the Tonverk's internal mix after the main FX. It records up to 6:06 and saves to USER/RECORDINGS. This is a bounce route for a finished song on the card, without a PC. Not tested. Sample quality of the Recorder output is UNCONFIRMED.
- R.LEN settings: 16/1 is 256 steps (manual line 3995 to 3999).
- Tempo accuracy of small-music loops: 132.97 to 133.08 for 133 (CLAUDE.md). Loop length is set by the tool after generation, so the bar count is exact (`prep_loop`, `lock`).
- Generation: `tvai loop` uses small-music. Batch of four takes about 9 s for short clips (CLAUDE.md). Long loops are not timed.
- Files: 8 wav in `out/2026-11-01/loops` (12.7 MB), from 16 log entries (`out/log.jsonl`). A set of five roles with four candidates each is 20 raw files per style, which is inside Agent C's budget idea.
- Quality risk: the model repeats hits within a clip and vague prompts give whole grooves (CLAUDE.md). A loop has the same risk, and no 8 to 16 bar loop has been checked for repeats yet.
- Dependencies: Agent E (project files) decides whether patterns can be built automatically. Without it, the user builds the 16-bar pattern by hand. Agent A decides which roles are worth generating. Agent C sets names and budget.

## 6. Route 4: hybrid sketch - a proposal, partly measured

- Use route 1 output as a sketch, keep 6 to 10 strong sections as blocks (route 3 files), and let the user's own Tonverk drums and bass play on top.
- Existing evidence: `tvai_remix.py` and `tvai_patch.py` (see `docs/findings.md`) show that section-level edits work on the sketch. Patch is not safe on breaks (bars 78 and 79 of song 2 are a deliberate break, `docs/findings.md`, CORRECTION).
- Files: one full song, its sections (already 33 in song 2), and the chosen blocks, a few dozen files. Compare route 1: 249 wav for two songs.
- GPU: same as route 1 (about 95 s generation and about 6 minutes separation per 6-minute song).
- Quality risk: the sketch's known artefacts still reach any block it contributes. Blocks should come from sections with no dropout (check the dropout rule in `docs/findings.md`).

## 7. Comparison table

| | Route 1: whole song, sections, stems | Route 2: instrumental + vocal glue | Route 3: building blocks on the Tonverk | Route 4: hybrid sketch |
|---|---|---|---|---|
| Effort for the agent | Done (tool exists) | High: new tasks, glue code, tests | Medium: loop generation exists, role prompts and checks to add | Medium: needs blocks from route 1 |
| GPU on 8 GB (CLAUDE.md, findings) | 95 s generation, 6 min separation per 6-min song | Lego 14.7 s, repaint or cover not timed | Batch of four about 9 s for short clips; long loops not timed | As route 1 |
| Files, measured | 249 wav for two songs (1.67 GB) | none yet | 8 wav of loops in `out/2026-11-01/loops` | not yet created |
| Files, expected | 250 per run | about 2 times route 1 | 20 raw per style (4 per role, 5 roles) | about 10 per song plus the sketch |
| Quality risk | High: artefacts, 2-bar shifts, short intro, stem residue | High: lego fails, glue tempo and key unknown | Medium: repeats, prompt sensitivity | Medium: inherits route 1 artefacts, limited to chosen blocks |
| Fit with Tonverk model | Partial: sections map to patterns, but stems need rebalance and clean-up | Poor: glue sits outside the Tonverk | Best: 16-bar patterns, no stretch, sample locks | Good: sections map to patterns, user drums on top |
| Manual work for user | Set OVER to 0 on stem tracks, build patterns and song rows | Same as route 1 plus glue checks | Build patterns, sample locks, mix | Build patterns; play drums and bass live |
| Purpose fit | Finished song | Finished song (not yet) | Library and live | Finished song and live |

## 8. Recommendation per purpose

- Finished songs: route 4. Use the existing route 1 sketch, keep only the sections that pass the gates and the listening sheet, and build the arrangement on the Tonverk (with the user's drums on top). A finished song as one file can be bounced with the Recorder (section 5), which avoids a second master.
- Library of building blocks: route 3. Loops per role, at project tempo and key, with 4 candidates per role and the keep rule from Agent C.
- Live material on the Tonverk: route 3, with the user's own drums and bass as the live layer.
- One route for all three: route 3. Blocks are the common unit. A song is a list of blocks in song mode, and live use plays the same blocks. The finished-song file is a bounce of the same arrangement.
- Dependencies: Agent E decides whether patterns can be written by the tool or only by hand. Agent D decides whether stems are mono at the source (affects file size and the club sound). Agent C sets the names and the budget. Agent A decides which roles are worth generating.

## 9. One-hour test plan (one song, one hour of the user's time)

Ordered. Each step names who runs it.

1. (Agent, about 10 min, GPU) Generate 8-bar and 16-bar `small-music` drum and bass loops at 122 BPM, A minor, with `tvai loop`. Gates: exact sample length, tempo within 0.1 BPM, no repeats of a single hit more than twice in 16 bars (measured with `onsets()`), and the low-band kick at a known position. Output: 4 files in a scratch folder with `TVAI_OUT`, not in `out/`.
2. (Agent, about 5 min) Push the four files as a dry run only. Check the paths are new. Do not push for real until the user agrees (CLAUDE.md "Before push").
3. (User, about 20 min, Tonverk) Load one loop on a Single Player track, place it in a 16-bar pattern, and play it in a song row. This is the end-to-end pipe test from HANDOVER.md item 5. Report pass or fail at each step.
4. (User, about 5 min) Record a 2-minute bounce of the pattern with the Recorder, SRC MAIN (manual lines 3958 to 4045). Check it is saved to USER/RECORDINGS. Report the file size and length.
5. (User, about 10 min) Listen to three versions at the same level: the v4 remix of song 2 (`out/2026-11-01-v4-remix/`), the 16-bar generated loop, and the Tonverk pattern. Score each on the listening sheet (`docs/listening-protocol.md`, if Agent D or the main thread has written it).
6. (User, about 5 min) Decide whether route 4 is worth a second song.

Limits: steps 1 and 2 use the GPU and the card. Step 2 needs the user's yes for any real push.

## 10. Open-source options worth a look (not installed, licence checked from primary repos where stated)

| Option | What it does | Licence of code and weights | Fit here |
|---|---|---|---|
| ACE-Step 1.5 (in use) | Songs, cover, repaint, lego, extract | Code MIT (`vendor/ACE-Step-1.5/LICENSE`); weights MIT per the checkpoint cards (`checkpoints/*/README.md` line 3) | Keep |
| Stable Audio 3 small (in use) | One-shots, loops, stems, inpaint | Code MIT (`vendor/stable-audio-3/LICENSE`); weights under the Stability AI Community License (section 11) | Keep for loops and one-shots |
| YuE 2 | Song generation with symbolic planning and covers | Code Apache 2.0; weights CC BY-NC 4.0 plus creator permission (GitHub repo, License section, fetched this session) | Untested. Weights are not for commercial use by companies; learning use is fine |
| DiffRhythm | Full-length song generation, lyrics in LRC form | Code and DiT weights Apache 2.0 (GitHub repo, fetched this session). VAE weights not stated | Untested. Vocal output not confirmed |
| MusicGen | Music from text | Code MIT, weights CC BY-NC 4.0 (secondary source only, not fetched) | Non-commercial only |
| Demucs (htdemucs_ft) and BS-RoFormer (in use via audio-separator) | Stem separation | Used already (CLAUDE.md) | Keep |

Not checked against a primary source: MiniMax Music 3 terms, LeVo 2 terms. Secondary sources conflict. Not used.

## 11. Licence and voice table (not legal advice)

| Item | Source | What it says | Learning-only use | If a song is released | Recorded or sampled vocal |
|---|---|---|---|---|---|
| ACE-Step code | `vendor/ACE-Step-1.5/LICENSE` | MIT | Allowed | MIT terms: keep the copyright notice | Not relevant |
| ACE-Step weights | `checkpoints/acestep-v15-*/README.md` lines 3, 31 to 34, 48 | MIT. The card says outputs may be used "for commercial purposes" and that training data is "licensed", "royalty-free" or "synthetic". I did not verify the data claims | Allowed | The card says commercial use is allowed. The data claims are the model's own statement, not checked | Not relevant |
| Stable Audio 3 code | `vendor/stable-audio-3/LICENSE` | MIT, copyright Stability AI | Allowed | MIT terms | Not relevant |
| Stable Audio 3 weights | `vendor/stable-audio-3/README.md` lines 293 to 295; HF model card `stabilityai/stable-audio-3-small-music` (fetched) | Stability AI Community License. Free for non-commercial use and for creators and businesses under USD 1M annual revenue. Above that, an Enterprise licence is needed (https://stability.ai/license, fetched). Output ownership: "you own outputs" (same page). Gated on Hugging Face, and the card includes Gemma terms for some components | Allowed (the user has accepted the licence) | Under the USD 1M threshold, commercial use is covered. The user is well below it. The page sets no attribution duty for outputs. Check again if the user ever earns above the threshold | Not relevant |
| Training data, Stable Audio 3 | HF card (fetched) | AudioSparx licensed recordings and Freesound recordings under CC0, CC BY or CCSampling+ | Not a licence on outputs; a source statement only | Not a legal opinion | Not relevant |
| YuE 2 weights | GitHub repo, License section (fetched) | CC BY-NC 4.0 plus creator permission. Individual creators may monetise outputs. Companies must contact the authors | Allowed | Individuals: allowed under the stated permission. Companies: contact needed | Not relevant |
| DiffRhythm | GitHub repo (fetched) | Apache 2.0 for code and DiT weights | Allowed | Apache 2.0 terms | Not relevant |

Voice note: the measured case for recorded vocals is quality, not licence. Generated vocals in song 2 had 5 held notes of 1.5 s or longer, the longest 2.5 s (CLAUDE.md, vocal checks). Lego vocals failed (section 2). A recorded vocal of the user's own gives held notes and a known source. A generated vocal carries whatever terms apply to its model's output (table above). Whether a sung recording or a sample is better than a generated voice for the user's songs is a taste decision for the user. The licence question for a released song needs a lawyer, not this report.

## 12. Not checked

- Listening: nobody has heard any of these routes. All quality statements are measurements or the user's earlier feedback.
- Long loops (8 to 16 bars) on small-music: generation time, repeats and tempo. Not run.
- Repaint, cover, extract and complete on this card: not run. Lego was run earlier and failed.
- Stable Audio 3 inpainting and continuation on 8 GB: not run.
- Key agreement between two separate generations: not run (would need two generations).
- Tempo drift within a song using a method that holds lock: not measured. The scan gives one value per file.
- Stems in the Tonverk's bus behaviour: UNCONFIRMED (`HANDOVER.md`).
- Tonverk Recorder output quality and format: the manual page was read, but the output has not been recorded.
- Agents A, C, D and E outputs: not read here. Their dependencies are marked above.
- Mono: not checked (Agent D).
- MiniMax and LeVo licence terms: not checked against primary sources.
- The "Still unread" list was closed when this file was completed.
