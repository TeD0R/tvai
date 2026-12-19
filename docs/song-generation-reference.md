# Song generation: reference settings, pros and cons, and how to improve (2026-11-06)

What this is: the settings `tvai song` should start from for a new song, why each one was chosen, what we know against what we only guess, and the ranked experiments that could make the songs better. The presets are files: `specs/song/reference-sft.toml` (final takes) and `specs/song/scout-turbo.toml` (quick tries). Use them with `tvai song --preset <file> ...`; flags on the command line win over the file.

Sources are cited inline: `vendor/ACE-Step-1.5` at ca1e85f (2026-08-29), our own measurements in `docs/`, and the web sources in section 8.

## 1. How to use it

1. Scout a caption, key and lyrics with turbo: `tvai song "<caption>" --preset specs/song/scout-turbo.toml --lyrics lyrics/<file>.txt --bpm 122 --key "D major" --min 4 -n 2 --eval`.
2. Final takes with sft: the same with `--preset specs/song/reference-sft.toml -n 1 --seed <s>` (one take per run, so the codes are kept).
3. VAE twin of each sft take: `tvai song ... --codes <raw>/codes.json --vae scragvae` (same song, other decoder; `docs/shams-plan.md`).
4. Measure every take with `tools/research/eval_gate.py` and `tools/research/clarity.py`. The numbers rank and explain; they never filter. The user's SHAMS pick (sft1-scr) failed the bass gate and was still the best take by ear (HANDOVER item 43).
5. The user listens; only an approved take goes on to `prep song`, the stem remix and `stems`.

A log row now holds `preset` (the file) and `settings` (the [ace] values actually applied), so a take can be repeated even after the preset file changes.

## 2. Reference settings and why

Confidence: **ear** = the user chose it by listening; **measured** = our measurement with a clear effect; **docs** = ACE-Step's own advice, not tested here; **default** = nobody has tested it.

| Setting | reference-sft | scout-turbo | Why | Confidence |
|---|---|---|---|---|
| DiT model | sft | turbo | Both takes the user picked by ear were sft (advox-sft_02, shams-sft1-scr). ACE-Step: sft for detail, turbo for speed (`docs/en/Tutorial.md`, model table) | ear (2 of 2) |
| VAE | official, scragvae twin by `--codes` | official | The favourite used official, the SHAMS pick scragvae. Scragvae is +1.2 to +1.8 dB brighter above 6 kHz on the same codes (`docs/shams-plan.md`) | undecided |
| LM | 0.6B | 0.6B | 1.7B ran out of memory on this 8 GB card (2026-11-01). ACE-Step calls 0.6B "basic" world knowledge and recommends 1.7B for 8 to 16 GB (`Tutorial.md:166-185`). Since the offload flags, 1.7B runs here: B5, 2026-11-06, codes in about 1 minute, no out-of-memory (section 8). Default stays 0.6B until the user hears the 1.7B take | measured (runs); ear pending |
| inference_steps | 50 | 8 | ACE-Step defaults: sft 32 to 64, turbo 8 (`docs/en/INFERENCE.md:366`). One tester found 8 to 50 made no audible difference on turbo (note.com). B3 here: 100 against 50 on sft, every band within 0.19 dB, residual -18.4 dB (section 8) | measured |
| guidance_scale | 7.0 | (forced to 1.0) | ACE-Step default, "typical 5.0 to 9.0" (`INFERENCE.md:367`). Turbo ignores it (log line "overriding guidance_scale 7.0 -> 1.0"). B1 here: 4.0 and 5.5 against 7.0 on sft, every band within 0.22 dB (section 8) | measured (small effect) |
| shift | 3.0 | 3.0 | cli.py writes 3.0 when unset (`cli.py:523`); ACE-Step recommends 3.0 for turbo and does not correct it for you (`INFERENCE.md:354-362`) | docs |
| infer_method | ode | ode | Deterministic: the same codes and seed gave a bit-identical take (2026-11-06) | measured |
| use_adg | false | n/a | ADG on sft gave the muddiest low-mid (-3.6 dB) and no clear gain (`docs/ai-sound-and-mix-research.md` section 8) | measured, uncontrolled |
| dcw_enabled | false | false | DCW on sft: 10 to 14 dB duller. Turbo without DCW: the user hears it as better (2026-11-05) | ear and measured |
| audio_format | wav32 | wav32 | ACE-Step's default `wav` is 16-bit | fact |
| lm_temperature, lm_cfg_scale, lm_top_p | 0.85, 2.0, 0.9 | the same | ACE-Step defaults, written out so a log row shows them. Its advice: 0.7 to 0.85 for consistency, 0.9 to 1.1 for variety (`INFERENCE.md:1030-1034`) | default |
| length, BPM, key | per song | per song | 4 minutes, 122 BPM; keyscale major or minor only (`acestep/constants.py`); common keys are stable, rare keys may be ignored (`Tutorial.md:675`) | docs |

Working decision (2026-11-06): the reference VAE is `official`, because it keeps the earlier behaviour and was the favourite's. Reverse it when the user picks scragvae for two songs in a row.

## 3. Caption and lyrics reference

Caption, in this order, under about 190 Qwen3 tokens (the DiT prompt is cut at 256 tokens, `conditioning_text.py`):

1. The eight keywords, unchanged: "love, organic sound, orphic repetition, timbre, deep atmosphere, sonic field, integrated loudness, noise spectre." (user rule; memory note generative-prompt-keywords. The A/B (a) of 2026-11-06 found no measurable effect of the three atmosphere words, `docs/data/agent-Z-mix-clarity.md` section 7c.)
2. Style: genre, key in words, mood in positive words only (uplifting, warm, euphoric, hypnotic; never sad words).
3. Instruments: 4 to 7, concrete, each with a playing word ("plucked qanun melody", "warm electric piano chords").
4. Mix block (SHAMS): "A soft round four-on-the-floor kick from the first bar, clean round sine sub bass on <tonic>, soft and deep, kick and bassline in balance, dry close mix, short subtle room reverb, instruments with little reverb, warm natural mids, smooth gentle highs."
5. Vocal block: "Clean, simple female <language> vocal, soft, bright and natural, dry and upfront, clear words, chant-like, few words, medium held vowels, unprocessed."

The caption always reaches the DiT word for word, because `tvai song` passes all four metas and the LM then skips the rewrite (`llm_inference.py:1424-1428`, `docs/findings.md` 2026-11-06). Write it as the final text.

Lyrics: chant-like, 4 to 8 syllables a line, few words, medium held vowels written with a hyphen (`lyrics/shams-ar.txt`), section tags with an arrangement hint (`[Intro - kick and hi-hats]`), no banned endearments (memory note lyrics-banned-phrases).

## 4. What ACE-Step's cli.py silently ignores

cli.py copies every TOML key onto its arguments, but passes only some of them to `GenerationParams` (`cli.py:1666-1710`). These keys exist in `acestep/inference.py:135-182` and do nothing through `tvai song`: `sampler_mode` (heun), `velocity_norm_threshold`, `velocity_ema_factor`, `latent_shift`, `latent_rescale`, `fade_in_duration`, `fade_out_duration`, `enable_normalization`, `normalization_db`, `retake_seed`, `retake_variance`, the repaint mode keys. Since 2026-11-06 `tvai song` refuses them in `--ace` and in presets, because an A/B on one of them compares two identical takes. Reaching them would need `tools/ace_cli_codes.py` to patch `GenerationParams` (brainstorm B6).

`--preset` and `--ace` may also not set the keys `tvai song` owns (seeds, save_dir, caption, bpm and the like), since the log row and `codes.json` would then describe another take.

## 5. Pros and cons of each lever

| Lever | Pros | Cons |
|---|---|---|
| sft model | Both ear picks; more detail; takes CFG | Slower (about 3.5 min per pair); a tester found its raw sound thin and harder to master (note.com); bass hot or saturated in 3 of 4 SHAMS-like takes |
| turbo model | Fast, good for scouting; ACE-Step says clarity may be better than sft | No CFG; the two disliked takes include a turbo one (adlove-b-turbo_01) |
| Lower guidance on sft | A tester heard high CFG make the sound "cheaper"; CFG 10 collapsed the song | Lower CFG weakens pronunciation (Japanese test); untested on Arabic |
| More steps (64 to 100) | ACE-Step: "higher = better quality"; a third-party review says 100 steps reduce metallic vocals | Slower; the turbo test showed no gain past 8 |
| scragvae | Brighter top, other decoder line (11.75 kHz instead of 11.5, 13.1, 15.3 kHz) | Narrower top in 3 of 4 pairs; the user has not chosen |
| reference_audio | ACE-Step: controls timbre, mix style, dynamic range and frequency balance globally (`Tutorial.md:712-735`); works in text2music (`generate_music_request.py:126-151`); a DiT-only input, so `--codes` pairs can test it | Picks three random 10 s segments with an unseeded `random` (`io_audio.py:155-163`), so a take is not repeatable unless the reference is exactly 30 s; may copy a reference's timbre too closely; only for the user's private learning use |
| 1.7B LM | Better world knowledge, structure and rare instruments (`Tutorial.md:166-185`) | Ran out of memory here; would need an LM-only pass first |
| LoRA (Side-Step) | The only lever that teaches the model the user's style; Side-Step has an 8 GB profile (`docs/sidestep/Preset Management.md:64`) | Needs an install (user approval); hours of GPU; dataset rights; no 8 GB quality reports found |
| Repaint | Fixes a span (intro without low end, dropouts) without a new song | ACE-Step issue #1151: vocals missing and unnatural transitions in repaint |
| Keyword prefix | The user's rule; no measured harm (A/B (a)) | The favourite had none; costs about 30 tokens of the 190 budget |
| Measurement gates | Explain the ear's verdicts (bass too hot, saturated) | The user's pick failed the bass gate; gates must rank, never filter |

## 6. How to improve: brainstorm, ranked

Ranked by expected gain against cost. "Controlled" means it uses `--codes`, so only the setting differs (envelope correlation 0.995 or more between twins).

| # | Idea | Cost | Controlled | Status |
|---|---|---|---|---|
| B1 | **CFG sweep on sft** (E1): one set of codes decoded at guidance 4, 5.5 and 7. Hypothesis: less "cheap" sound and less bass saturation at lower CFG | 3 decodes, about 6 min | yes, `--codes --ace guidance_scale=5.5` works today | done 2026-11-06: no measurable change |
| B2 | **Reference audio** (E2): decode the same codes with a 30 s clip of the favourite or of a reference track (Notre Dame, PAAX) as `reference_audio`. Hypothesis: cleaner, fuller mix and a cooler bass | 2 to 3 decodes | yes, if the clip is exactly 30 s | done 2026-11-06: strongest lever, section 8 |
| B3 | **Steps** (E3): sft at 50 against 100 on the same codes; measure the vocal fizz and the decoder lines | 2 decodes | yes | done 2026-11-06: no measurable change |
| B4 | **Turbo scout, sft final from the same codes**: the LM codes do not depend on the DiT model, so scout many songs with turbo and decode the chosen one with sft | small code change: `--codes` refuses another model today | yes | done 2026-11-06: `--codes-model`; codes keep the song, the DiT moves the tone (section 8) |
| B5 | **1.7B LM in its own pass**: write the codes with the 1.7B LM while no DiT is loaded, then decode with sft | a codes-only mode in `tools/ace_cli_codes.py` | no (new codes) | done 2026-11-06: runs in the normal pass (`--lm acestep-5Hz-lm-1.7B`), no out-of-memory |
| B6 | **Unlock the dropped keys** (heun sampler, velocity clamp) by patching `GenerationParams` defaults in `tools/ace_cli_codes.py` | small | yes | idea |
| B7 | **Repaint the intro** so it has low end, and the dropouts (song 2: 0.3 to 1.3 s) | per span | partly | ACE-Step issue #1151 warns about transitions |
| B8 | **More seeds, ranked by the gates**: generate 6 to 8 scouts and send the user the best 4 by gate rank, all files listed | GPU time only | no | possible today with a run script |
| B9 | **LoRA on the user's style** (Side-Step, 8 GB profile): 5-star dub and industrial roll tracks from the dee-jay labels | install, hours, approval | no | owner decision |
| B10 | **Caption without the keyword prefix**, full A/B with fresh seeds (b) | GPU time | no | needs the user's yes; (a) found nothing |

Recommended order: B1, B2 and B3 together on one SHAMS codes file (about 15 minutes of GPU, all controlled), then B4, then B5. B9 only if B1 to B5 leave the mix "dirty".

## 7. Premortem (2026-11-06)

**The changes:** the squashed commit "Song generation reference" (of b676200, `tvai song --preset` with the two presets and `tests/check_song_preset.py`, and 1e10bbe, owned keys refused), on base 8b755ec; plus the plan in section 6. Blast radius: `cmd_song` and its argparse defaults (`--model` and `--lm` now default to None and are resolved in `cmd_song`), `tests/check_song_eval.py`, `tests/check_song_log.py`, the run scripts in `out/raw/*/run.sh` that call `tvai song`.

**The premise:** these settings became the reference, and a month later a song round went wrong because of them.

| # | Failure story | Check that would catch it | Result |
|---|---|---|---|
| 1 | An A/B of `sampler_mode=heun` gave two identical takes and we concluded heun does nothing, because cli.py drops the key | `ace_cli_keys()` against the known dropped keys; test refuses `sampler_mode` and `velocity_norm_threshold` | Ran, holds (`tests/check_song_preset.py` 19 of 19) |
| 2 | The key detector let through a key cli.py names only in a string, so a dropped key still passed | Listed keys found only as dict strings in cli.py: task names and timing labels, no generation key | Ran, holds |
| 3 | A preset set `save_dir` or `caption`, so the log row and `codes.json` described another take | New test: preset `save_dir`, preset `caption`, `--ace seeds` refused | Found, fixed (1e10bbe, squashed; the test failed 3 of 19 before the fix) |
| 4 | An old run script with `--ace use_adg=true` broke under the new refusal | Every `ace` entry in `out/**/log.jsonl`: audio_format, dcw_enabled, use_adg; none refused | Ran, holds |
| 5 | Making `--model` default to None changed which model a run without a preset used | Test "no preset keeps the defaults" (turbo, 0.6B LM, no VAE variable); `check_song_eval.py` 23 PASS | Ran, holds |
| 6 | A `--codes` run with a preset that changes the model mixed two songs | `request["model"]` is set after the preset is resolved, and `--codes` compares it (`tvai.py` cmd_song) | Read only, holds |
| 7 | The preset never ran on the real ACE-Step, and a key name in it was wrong on the device | One 1-minute sft take with the preset on the GPU, in a scratch `TVAI_OUT` | Ran, holds (section 7a) |
| 8 | "Reference" was read as "tested best", although guidance 7, 50 steps and the LM values are ACE-Step defaults nobody here compared | Section 2 marks each row's confidence; B1 and B3 test them | Not checked: needs the B1 and B3 decodes and the user's ear |
| 9 | The gates filtered out the take the user would have liked | Section 1 step 4 and the SHAMS pick (failed the bass gate, chosen by ear) | Read only, holds (a rule in this doc, not code) |
| 10 | A reference_audio A/B differed because ACE-Step picked other random segments, not because of the setting | `io_audio.py:148-163`: with exactly 30 s the three `randint` calls are `randint(0, 0)` | Read only, holds when the clip is cut to 30 s; recorded in section 5 |
| 11 | Turbo-scout then sft-decode (B4) gave a different song, because codes are not model-independent | A turbo and an sft decode of one codes file, envelope correlation | Not checked: needs the B4 flag; plan item |
| 12 | The 1.7B LM pass (B5) ran out of memory again and killed a long batch | A codes-only 1.7B run on a short song | Not checked: plan item |
| 13 | LoRA (B9) was installed without approval, or trained on tracks the user may not use | CLAUDE.md install rule; owner decision | Not checked: owner decision |
| 14 | ACE-Step was updated and cli.py began passing a key the tool still refuses (or stopped passing one it allows) | `ace_cli_keys()` reads cli.py at run time, so it follows the installed version | Read only, holds |
| 15 | A preset file edited later made an old log row impossible to repeat | Log row keeps `settings` with the applied values; test "log row has the preset and its settings" | Ran, holds |
| 16 | The scout preset gave the user a turbo take as final, because `-n 2` takes keep no codes | Section 1: finals are sft with `-n 1`; `--codes` refuses `-n 2` (`check_song_eval.py`) | Ran, holds |

Second look: row 2 first said the detector was exact. **Correction:** it is a superset (it also admits harmless strings such as "prompt"), which is safe in the direction that matters only because none of those strings is a `GenerationParams` field; the check was the listing, so the row stays "holds". Row 7 was first marked as covered by the unit tests. **Correction:** the tests stub ACE-Step, so they cannot show that the device run accepts the keys; it needed the real run.

Gates on the final HEAD: `tests/check_song_preset.py` 19 of 19, `tests/check_song_eval.py` 23 PASS, `tests/check_song_log.py` 1 PASS, `tests/check_prep.py` ok.

### 7a. Real run of the reference preset

`TVAI_OUT=<scratch> python3 tvai.py song "<short instrumental caption>" --instrumental --bpm 122 --key "D major" --min 1 --seed 9101 --name presetcheck --eval --preset specs/song/reference-sft.toml` (2026-11-06, 14:06): exit 0; the ACE-Step log shows `dit_model: acestep-v15-sft`, the LM skipping Phase 1, and the DiT running 50 of 50 steps (about 12 s); the take is 60.0 s, stereo, peak -1.0 dBFS, -15.6 LUFS; the log row holds `preset` and all ten `settings`. Not listened to and not kept: it was a plumbing check, and its caption did not carry the eight keywords.

## 8. Results of B1 to B5 (2026-11-06, SHAMS, measured, not yet heard)

Run scripts: `out/raw/shams/settings-ab/run.sh` (B1 to B3), `run2.sh` (B4, B5); numbers from `tools/research/pair_compare.py`, JSON next to them (`pair_compare.json`, `pair_b4_tur2.json`, `pair_b4_sft1.json`). A is the take the B takes are compared with. Band columns are dB relative to the total, B minus A. Envelope correlation: 0.99 or more is the same song (VAE twins 0.995 to 0.998); two different songs measure 0.035.

B1 to B3 and B2: the codes of `shams-sft1-off` (seed 8101) decoded again by `--preset reference-sft` with one key changed. A = `out/raw/shams/eval/122_D_shams-sft1-off_01.wav`.

| Take | Change | Env | Sample | Residual dB | sub | bass | lowmid | mid | high |
|---|---|---|---|---|---|---|---|---|---|
| cfg4 | guidance 4.0 | 0.991 | 0.970 | -12.2 | +0.06 | -0.22 | +0.09 | +0.18 | +0.11 |
| cfg55 | guidance 5.5 | 0.996 | 0.989 | -16.5 | +0.04 | -0.14 | +0.06 | +0.08 | +0.05 |
| steps100 | 100 steps | 0.998 | 0.993 | -18.4 | +0.10 | -0.01 | -0.09 | -0.19 | -0.15 |
| ref-fav | `reference_audio` = favourite (advox-sft_02, 119 to 149 s) | 0.938 | 0.897 | -7.1 | +0.10 | -0.21 | -0.38 | +2.21 | +1.60 |
| ref-notredame | Notre Dame, 176 to 206 s | 0.967 | 0.925 | -8.4 | -0.01 | -0.13 | +0.18 | -1.28 | +0.78 |
| ref-paax | PAAX, 267 to 297 s | 0.981 | 0.925 | -8.4 | +0.44 | -0.54 | -0.03 | -1.00 | +0.32 |

B4: the codes of one model decoded by the other with `--codes-model`.

| Take | A | Env | Sample | Residual dB | sub | bass | lowmid | mid | high |
|---|---|---|---|---|---|---|---|---|---|
| tur2-as-sft (turbo codes, sft DiT) | tur2-off | 0.818 | 0.483 | -1.2 | +0.35 | -2.46 | +1.53 | +4.86 | +4.83 |
| sft1-as-turbo (sft codes, turbo DiT) | sft1-off | 0.654 | 0.477 | -1.1 | -1.07 | +2.46 | -1.70 | -3.97 | -2.57 |

What this says:
- **B1, B3: guidance and steps barely move the decode** (residual 12 to 18 dB under the mix, every band within 0.22 dB). The hypothesis "lower CFG, less bass saturation" is not borne out in the bands; the bass gate on these takes is still to run. Keep 7.0 and 50 steps; 100 steps doubles the time for nothing measurable.
- **B2: `reference_audio` is the strongest DiT lever that keeps the song** (envelope 0.94 to 0.98). It pulls the tone towards the clip: the favourite's clip makes SHAMS brighter, Notre Dame and PAAX make it darker in the mid. It is the candidate lever for "clean, full-bodied" (`mix-taste-clarity`), and the user's ear must choose which clip.
- **B4: the premise holds, the codes carry the song across models** (envelope 0.65 to 0.82, against 0.035 for another song), but the DiT sets much of the tone: sft decodes are about 4 to 5 dB brighter in mid and high and 2.5 dB lighter in bass than turbo on the same codes. So a turbo scout predicts the arrangement of the sft final, not its tone. Workflow: scout with turbo, choose by arrangement, decode the pick with sft, then judge the tone on the sft take.
- **B5** (1.7B LM codes, seed 8301, sft decode, `out/raw/shams/settings-ab/eval/122_D_shams-lm17-sft_01.wav`): the 1.7B LM ran in the normal single pass, with no codes-only mode needed, and without running out of memory (GPU at 6.7 GB during the DiT). The log names `lm_model: acestep-5Hz-lm-1.7B` (its "Available LM Models" line lists only 0.6B, which is the tier's advice, not what loaded). The whole run took 2 minutes; the take is 240.0 s, peak -1.0 dBFS, -16.7 LUFS. It is a new song, so it cannot be paired; only the user's ear can say whether the 1.7B writes better songs.

Bass gate (`tools/research/eval_gate.py`, gate bass-rest <= -9 dB and odd3 <= -20 dB; output `out/raw/shams/settings-ab/eval_gate.out`, 2026-11-06):

| Take | Codes | DiT, change | bass-rest dB | odd3 dB | Gate |
|---|---|---|---|---|---|
| sft1-off (A) | sft1 | sft | -8.2 | -18.3 | bass hot, saturated |
| cfg4 | sft1 | sft, guidance 4 | -7.4 | -18.5 | hot, saturated |
| cfg55 | sft1 | sft, guidance 5.5 | -7.5 | -18.3 | hot, saturated |
| steps100 | sft1 | sft, 100 steps | -7.5 | -18.4 | hot, saturated |
| ref-fav | sft1 | sft, favourite clip | -7.5 | -18.8 | hot, saturated |
| ref-notredame | sft1 | sft, Notre Dame clip | -8.3 | -18.9 | hot, saturated |
| ref-paax | sft1 | sft, PAAX clip | -8.4 | **-20.6** | hot only |
| sft1-as-turbo | sft1 | turbo | **-9.5** | -15.5 | saturated |
| tur2-off (A) | tur2 | turbo | -11.0 | -21.3 | PASS |
| tur2-as-sft | tur2 | sft | -9.4 | **-27.0** | PASS |
| lm17-sft | new (1.7B LM) | sft | -8.0 | -17.4 | hot, saturated |

What the gate adds:
- **The codes decide most of the bass.** sft1's codes fail in every sft decode and with turbo too; tur2's codes pass with both models, and the sft decode of them has the cleanest bass of the whole set (odd3 -27.0). So the hot, saturated bass is mostly written by the LM into the song, not added by the DiT. Choosing the take by the gate before any DiT work (B8: more seeds, ranked by the gate) is the cheapest fix.
- **B1 refuted:** lower guidance makes the bass hotter, not cooler (-7.4 at 4.0 against -8.2 at 7.0).
- **B2: the PAAX clip is the only DiT change that clears the saturation** (odd3 -20.6); the bass stays 0.6 dB too hot. The favourite's clip changes nothing in the bass.
- **B5:** the 1.7B LM's first song fails the gate like sft1; one seed says nothing about the LM as a whole.
- Suggested workflow from these numbers (UNCONFIRMED by ear): scout with turbo, keep only takes that pass the gate, decode the pick with sft (tur2-as-sft passed with a cleaner bass than its turbo original), and try the PAAX clip as `reference_audio` on top.

## 9. B9: House LoRA (2026-11-06, measured, not yet heard)

Training set: the 65 tracks of `/mnt/Storage/Music/Music/House` (2 excluded: a duplicate and a banned phrase), one 240 s window per track from 20 % in (`tools/lora/make_house_set.py`, `out/lora/house/manifest.csv`). Labels from ACE-Step's own LM, 1.7B (`tools/lora/label_dataset.py`): 65 captions, 23 tracks with vocals, BPM from dee-jay for 54. Side-Step on sft, LoRA rank 16 alpha 32, 100 epochs of 9 steps, 29 s per epoch, 48 minutes in all (`tools/lora/run_house.sh`). Loss fell from 1.42 to about 0.75 by epoch 30 and stayed there; best MA5 0.711 at epoch 56. Adapters: `out/lora/house/train/final` (epoch 100), `best` (epoch 56), `checkpoints/epoch_NN`. They load with `tvai song --lora DIR [--lora-scale S]`.

A/B: the tur2 codes decoded by sft (`--codes --codes-model --codes-caption`), caption with `tvhouse, ` prepended, only the LoRA changes (`out/raw/shams/lora-ab/`, run script `run.sh`). Pair measures against the no-LoRA take with the trigger word (A):

| Take | env corr | residual dB | sub | bass | lowmid | mid | high | bass-rest | odd3 | gate |
|---|---|---|---|---|---|---|---|---|---|---|
| no LoRA, original caption | 0.999 | -18.8 | -0.06 | -0.04 | +0.06 | +0.01 | -0.05 | -9.4 | -27.0 | PASS |
| no LoRA, tvhouse (A) | | | | | | | | -9.4 | -26.6 | PASS |
| final, scale 1.0 | 0.972 | -7.6 | +0.31 | +0.03 | -0.19 | -0.53 | +0.58 | -8.9 | -26.7 | hot |
| final, scale 0.5 | 0.994 | -11.3 | +0.43 | +0.11 | -0.27 | -0.52 | +0.31 | -8.6 | -27.3 | hot |
| best (ep 56), scale 1.0 | 0.968 | -7.5 | +0.35 | +0.04 | -0.19 | -0.56 | +0.38 | -8.6 | -27.4 | hot |

- The trigger word alone changes nothing (residual -18.8 dB, the same as two decodes of one song).
- The LoRA keeps the song (envelope correlation 0.97 to 0.99) and changes its detail: its residual of -7.5 dB is as large as a reference clip's (B2: -7.1 to -8.4 dB) and much larger than guidance or steps (B1, B3: -12.2 to -18.4 dB), but the reference clips moved the mid by 1 to 2 dB. The tone moves little: more sub, less mid, a little more high.
- The bass moves 0.5 to 0.8 dB hotter against the rest and just fails the gate (-8.6 to -8.9 against -9.0); no saturation (odd3 stays near -27).
- Epoch 56 and epoch 100 measure nearly the same: the loss plateau after epoch 30 shows in the takes too.
- On the Mac: `Music/SHAMS HOUSE LORA 2026-11-06` (5 files matched to -17.4 LUFS and a README with three questions, 6 of 6 md5-checked).
- Side-Step is CC BY-NC-SA 4.0; whether that binds the LoRA is unchecked, so keep it for learning and drafts.
