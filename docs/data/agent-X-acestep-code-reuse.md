# ACE-Step 1.5: can a second run reproduce the same song? (agent X, draft)

Status: draft, read-only research on `vendor/ACE-Step-1.5`. Nothing was run (no GPU, no uv, no downloads).
Wrapper: `tvai.py` `cmd_song` at lines 744 to 801. Items marked UNCONFIRMED were not run.

## Still unread
- none of Q1 to Q5 (all answered from code); GPU and CPU-offload behaviour is UNCONFIRMED (needs a run)

## Short answer
- Two runs with the same seed differ because the LM (Phase 1 metadata and Phase 2 codes) samples with the global torch RNG and is not seeded when batch size is 1, which is our setting. The seed only drives the DiT noise.
- Yes, a second run can reuse run 1's codes: pass them as `audio_codes` (one string of `<|audio_code_N|>` tokens). cli.py then skips the codes step, and the DiT input is fixed by seed, codes, caption and metas. Both runs then take the same cover path, so a VAE-only A/B is fair in principle.
- Nothing the run writes keeps the codes. The Gradio UI does (JSON sidecar with `audio_codes`, and `.session.npz` with `pred_latents`). cli.py and our wrapper keep neither, so the capture step is the missing piece.
- Smallest wrapper change: capture `audio_codes` from the LM result in run 1 (a `python -c` launcher in `cmd_song` that wraps `LLMHandler.generate_with_stop_condition`), then run 2 passes `--ace audio_codes=...` plus `thinking=false` and the three `use_cot_*=false`. Details at the end.
- Side finding: with bpm, keyscale, timesignature and duration all given (our wrapper), ACE-Step skips LM Phase 1, so the caption is probably not rewritten. This contradicts the comment at `tvai.py:770-774` and CLAUDE.md. UNCONFIRMED against a real log.

## Q1. Why do the LM codes differ with the same seed?

Answer: the LM is not seeded in our configuration. Its sampler draws from the global RNG (`torch.multinomial`). The seed list reaches the LM only in batch mode, and our runs are batch size 1.

Evidence:
- Sampler: `acestep/llm_inference.py:438-448` (`_sample_tokens`): `torch.multinomial(probs, num_samples=1)` when temperature > 0, `argmax` when temperature is 0.
- Only batch mode seeds the LM: `acestep/llm_inference.py:1185-1191` calls `torch.manual_seed(seeds[i])` inside `if is_batch:`. The batch flag is `batch_size > 1` (`llm_inference.py:1345`). Our `batch_size` is 1 (`cli.py:1221-1224` sets `batch_size = len(seeds)`, and `inference.py:742` passes `batch_size=chunk_size`).
- Single mode gets no seed: `llm_inference.py:1221` (single prompt goes to `_run_pt_single`). `generate_from_formatted_prompt` has no `seeds` parameter (`llm_inference.py:2362-2365`).
- Phase 1 (metadata) never gets seeds, even in batch mode: its call at `llm_inference.py:1379` passes no `seeds`. Batch mode would therefore seed Phase 2 (codes) only, not Phase 1.
- The MLX backend seeds at `llm_inference.py:3298` and `4044`; not our backend (`backend = pt`).

Config keys: none makes the pt LM deterministic with a seed. The only deterministic setting is `lm_temperature = 0` (argmax, `llm_inference.py:444-448`; `do_sample=False` at `llm_inference.py:1108-1109` in the non-CFG path). The CFG path (`_generate_with_cfg_custom`, used for `lm_cfg_scale`) was not traced for argmax, so UNCONFIRMED for that path.

Effect on the music: greedy decoding takes the most likely code at every step. From the code alone, that removes variety and may repeat material. Not measured, not listened to; UNCONFIRMED.

Batch mode alternative: `batch_size >= 2` with `seeds` seeds Phase 2 only. Phase 1 stays unseeded, and it is the one that writes metadata, so this does not give a full reproduction. Not recommended.

## Q2. Does anything a run writes contain the codes?

Answer: no file that cli.py writes keeps them. They exist only in memory and in the Gradio UI's sidecar.

Evidence:
- `instruction.txt` holds the formatted prompt, not codes. cli.py writes it at `cli.py:224-236` (`_edit_formatted_prompt_via_file`) from the hook at `cli.py:346-406`, which wraps `build_formatted_prompt_with_cot(caption, lyrics, cot_text)`. That call takes no codes argument. The file is read back as the Phase 2 prompt at `cli.py:238-243`. Format: plain text, the chat-template prompt with `# Caption`, `# Lyric` and the metadata. The wrapper deletes it after the run (`tvai.py:803`, `unlink(missing_ok=True)`).
- In memory: codes are stored in `result.audios[i]["params"]["audio_codes"]` (`acestep/inference.py:980-982`). The saved file name is the SHA-256 of all params, including `audio_codes` (`inference.py:1038`, `acestep/audio_utils.py:537-552`), so the name does not reveal the codes.
- Audio file: no metadata is embedded (`acestep/audio_utils.py` `save_audio`; grep found no tag or comment code).
- stdout: cli.py prints only path and seed (`cli.py:2019-2020`). Its loguru filter hides any line containing `<|audio_code_` by default (`cli.py:33-57`, env `ACE_STEP_SUPPRESS_AUDIO_TOKENS` default `"1"`, `cli.py:40-41`).
- Logs with the filter off: no line prints the codes. Only counts are logged (`llm_inference.py:1584`, `1650`). The debug text is cut at `</think>` (`llm_inference.py:2812-2813`), and codes come after it.
- Gradio writes `<key>.json` with the audio params, including `audio_codes` (`acestep/ui/gradio/events/results/generation_progress.py:284-315`). `get_audio_codes_from_sidecar` reads them back (`acestep/ui/gradio/events/results/session_artifacts.py:126-134`). Gradio also writes `<key>.session.npz` with `pred_latents`, `context_latents` and encoder states (`session_artifacts.py:17-24`, `27-57`).
- API: `acestep/api` references `audio_codes` only for input and analysis (`job_generation_setup.py:168`, `job_analysis_runtime.py`). The result example in `docs/en/API.md:395` has metas and `seed_value`, no codes. Not a capture route.

## Q3. Does passing codes as `audio_codes` skip the LM and reuse them verbatim?

Answer: yes for the codes. They are used as given, and the LM does not generate them. The LM still runs if thinking or any `use_cot_*` flag is on, but then only for Phase 1 metadata. The seed still drives the DiT noise.

Path and evidence:
- TOML key to params: `cli.py:1136` (default `""`) and `cli.py:1671` (`audio_codes=args.audio_codes`).
- cli.py skips its own LM pass when codes are present: `cli.py:1741-1744` (`manual_edit_pipeline` needs empty `audio_codes`). The run then goes straight to `generate_music` (the `else` branch, `cli.py:2014`).
- inference: `inference.py:547-548` sets `audio_code_string_to_use = params.audio_codes`. `inference.py:575` sets `user_provided_audio_codes`, and `inference.py:581` sets `need_audio_codes = False`.
- LM gate: `inference.py:648-660` (`use_lm = (thinking or use_cot_caption or use_cot_language or use_cot_metas) and llm ready and not skip`). With codes given, `infer_type` becomes `"dit"` (`inference.py:705`), so `generate_with_stop_condition` runs Phase 1 only and returns early at `llm_inference.py:1449`.
- Phase 1 is skipped when all four user metas are given: `llm_inference.py:1351` (`has_all_metas`: bpm, keyscale, timesignature, duration) and `1367` (`if not has_all_metas and use_cot_metas`). `generate_music` builds those four keys at `inference.py:678-696`. Our wrapper always gives them, except when keyscale is `N/A`.
- Hence, for our wrapper, a run with codes and all four metas does no LM sampling. Setting `thinking = false` and the three `use_cot_*` flags to false also keeps the LM out of the `use_lm` gate entirely (`inference.py:648-660`).
- Codes into the DiT: `inference.py:868` passes `audio_code_string_to_use` to `dit_handler.generate_music`. `generate_music_request.py:54-55` switches `text2music` to `cover` when codes are present. Run 1 takes the same route, because its LM codes go into the same argument (`inference.py:790-796`, then 868). Both runs are therefore in cover mode with the same inputs.
- Codes to latents: `conditioning_target.py:60-80` calls `_decode_audio_codes_to_latents` (`acestep/core/generation/handler/audio_codes.py:47-66`: `quantizer.get_output_from_indices` then `detokenizer`, no sampling).
- Format: one Python string of concatenated tokens, no separators: `llm_inference.py:2817-2819` (`"".join(code_matches)`), parsed by `audio_codes.py:28` with `<\|audio_code_(\d+)\|>`. TOML: `audio_codes = "<|audio_code_123|><|audio_code_456|>..."`. A list is accepted only for batch > 1 (`inference.py:790-791`).
- Via the wrapper's existing `--ace KEY=VALUE`, `json.loads` fails on a code string, so it is kept as a string (`tvai.py:784-786`). The codes can therefore be passed without changing the TOML writer, as long as argv stays under the kernel limit (a 6-minute song is roughly 1800 tokens, well under 128 KiB; estimate, not measured).

Caveat, caption: the DiT caption is rewritten by the LM only when Phase 1 runs. `inference.py:824-826` replaces `dit_input_caption` with the LM's `caption` when `use_cot_caption` is on, and `_update_metadata_from_lm` (`inference.py:343-390`) only fills empty fields. With all four metas given, Phase 1 is skipped, so the caption is not rewritten. UNCONFIRMED: check a real log for the line `Phase 1: Using user-provided metadata (skipping generation)` (`llm_inference.py:1428`). If it is there, the comment at `tvai.py:770-774` and CLAUDE.md ("the LM rewrites the caption by default") are wrong for our standard runs. Either way, run 2 must use the same caption string as run 1.

## Q4. Is the DiT plus VAE decode deterministic for a fixed seed and codes?

Answer: the DiT input is fixed by seed, codes, caption and metas, and the default sampler is deterministic. Bit-identical output is not guaranteed, because nothing forces deterministic GPU kernels. Sizes of any difference are UNCONFIRMED (needs two runs).

Evidence:
- Noise is seeded per sample: `acestep/models/sft/modeling_acestep_v15_base.py:1800-1818` (`torch.Generator(device).manual_seed(int(s))` for each seed in the list). The same pattern is in the turbo, base and xl files (e.g. `turbo/modeling_acestep_v15_turbo.py:1808-1815`). Called at `sft/...:1960` with `prepare_noise(context_latents, seed)`. Seed list from `task_utils.py:19-49` (`prepare_seeds`).
- The sampler is ODE by default: `inference.py:152` (`infer_method = "ode"`), and `inference.py:153` (`sampler_mode = "euler"`). `docs/en/INFERENCE.md:378` says ODE is deterministic. SDE (`sft/...:2010`, `2098`) draws new noise and is not used.
- `renoise` draws `randn_like` only when called without noise (`sft/...:1830`). It is called only when `cover_noise_strength > 0` (`inference.py:200`, default 0), so it is unused here.
- `retake_variance` defaults to 0 (`inference.py:182`), so no second noise draw.
- Codes to latents: `audio_codes.py:47-66`, no sampling.
- Sources of randomness not in our path: `vae_encode.py:65` and `vae_encode_chunks.py` use `latent_dist.sample()`, but only for source or reference audio. `generate_music_request.py:185-187` ignores `src_audio` when codes are present, and we use no reference audio.
- VAE decode: `vae_decode.py:95` and `119` call `self.vae.decode(...)` with no sampling.
- Not forced deterministic: `torch.backends.cudnn.deterministic = True` appears only in the `test_forward` helper (`sft/...:2236-2237`, `base/...:2226-2227`). No `torch.use_deterministic_algorithms` call was found in `acestep` or `cli.py`. Bit-exact repeat on the GPU is therefore UNCONFIRMED. Expect near-identical latents, not guaranteed identical.
- CPU offload (`offload_to_cpu`, `offload_dit_to_cpu`): only moves tensors. No RNG use found; not tested.
- Verdict: for a fixed seed, codes, caption and metas, the only intended difference between an official-VAE and a scragvae run is the VAE decode, if the DiT latents are reused. Re-running the DiT is a second source of difference.

## Q5. Is there another built-in way to decode the same latents with two VAEs?

Answer: no CLI or API option saves latents or codes. Two built-in routes exist, both in the Gradio UI or in-process Python, and neither is used by `cli.py` or our wrapper.

Evidence:
- `docs/en/CLI.md` has no save-latents or save-codes option. Its only prompt-file mention is `CLI.md:83` (the `instruction.txt` edit).
- Gradio, route A (codes): the "Details" accordion shows "LM Codes" for each sample (`docs/en/GRADIO_GUIDE.md:341-342`). "Save" writes the JSON sidecar with `audio_codes` (`generation_progress.py:314-315`). "Apply These Settings" restores parameters (`GRADIO_GUIDE.md:500-502`).
- Gradio, route B (latents): the same sidecar step writes `<key>.session.npz` with `pred_latents` (DiT output before VAE decode), `context_latents` and encoder states (`session_artifacts.py:17-57`). Decoding `pred_latents` with a second VAE is the clean A/B: same latents, two decoders. The decode code is `generate_music_decode.py:43` (`outputs["target_latents"]`) and `vae_decode.py:95`, `119`.
- In-process Python: `generate_music` returns `extra_outputs` built from the DiT outputs (`inference.py:~1047`), and the Gradio code reads `extra_outputs["pred_latents"]` (`session_artifacts.py:45-46`). Whether the cli.py path returns the same key was not traced end to end. UNCONFIRMED.
- `docs/en/INFERENCE.md:1177` says `latents` are in the result "if available". The name in code is `pred_latents`, so the doc may be stale. Not verified further.
- Repaint cache: `inference.py:452` (`_load_cached_repaint_source`) reloads cached latents from a Gradio sidecar, for repaint only. Not a reuse route for a full text2music song.
- API: `/release_task` accepts `audio_code_string` (`docs/en/API.md:195`, `release_task_param_parser.py:31`), but results carry no codes (`API.md:395`). Not a capture route.
- "Convert to Codes" (`GRADIO_GUIDE.md:213`, `audio_codes.py:68` `convert_src_audio_to_codes`) encodes existing audio to codes. These are not the LM codes and are not an exact copy of run 1; not a route.
- VAE choice: explicit parameter, then env `ACESTEP_VAE_CHECKPOINT`, then `official` (`docs/en/ALT_VAE.md:26-27`; `acestep/core/generation/handler/init_service_orchestrator.py:134`). It is read at service init, so the two VAEs need two processes (or two inits) unless the decode is done offline from saved latents.

## Wrapper change (tvai.py), smallest route

Answer: none exists today. Nothing in our run keeps the codes, so run 1 must be captured. Proposed, not written:

1. Capture (run 1). In `cmd_song` (`tvai.py:744-801`), replace the `["uv", "run", "--project", ACE, "python", "cli.py", "--config", conf]` call with a `python -c` launcher that:
   - imports `acestep.llm_inference.LLMHandler`, wraps `generate_with_stop_condition`, and writes `result["audio_codes"]` (a string for batch 1) plus the seeds and caption to `raw/codes.json`;
   - sets `sys.argv = ["cli.py", "--config", conf]` and runs `runpy.run_path("cli.py", run_name="__main__")` with cwd = ACE.
   The patch works because cli.py imports the same class (`cli.py:66` imports `LLMHandler` at module level). Keep `input="\n" * 8` (cli still waits for Enter when `thinking` is on, `cli.py:224-243`).
2. Reuse (run 2). Read `codes.json` and pass `--ace audio_codes=<codes>`, `--ace thinking=false`, `--ace use_cot_metas=false`, `--ace use_cot_caption=false`, `--ace use_cot_language=false`, and the same `--seed`, caption, lyrics, bpm, key and duration. `--ace` already exists (`tvai.py:777-786`). Only `--vae` should differ.
3. Before a pair is trusted: check that the run 1 and run 2 DiT prompts are equal (`_print_dit_prompt` at `cli.py:650-652` prints the final caption and lyrics at INFO), and that the two WAVs match in length. Then compare the decoded audio of each VAE.

Limits: this does not fix the existing favourite (ARABIAN DREAMS `advox-sft_02`) or older takes, because no codes were captured for them. Those pairs need a new run 1.

## Not checked
- No run, so every claim about GPU behaviour, bit-exact repeats, the greedy-decoding music effect and the CFG path is UNCONFIRMED.
- The caption rewrite claim for our standard runs (Q3 caveat) needs a real log.
- Whether the cli.py path returns `pred_latents` in `extra_outputs` (Q5).
- Turbo and base noise code was read only where it matches sft; the three other model files were grepped, not traced line by line.
- `vae_encode.py` sampling was only checked for reference and source audio.

## Files changed
- `docs/data/agent-X-acestep-code-reuse.md` (this file) only. Nothing in `vendor/`, `tvai.py` or any other file was edited. No git add or commit.
