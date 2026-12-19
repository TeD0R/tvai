# ACE-Step acapella route (agent I)

Status: research only, read-only. No cli.py, uv, pip or model was run. Every claim below cites a file and line in vendor/ACE-Step-1.5 (abbreviated AS/) or tvai.py. Items marked UNCONFIRMED need a listening or measurement test on this machine.

## Answer

Recommended route: `lego` with `track = vocals` on the base DiT (`acestep-v15-base`), using our own 128 BPM instrumental as `src_audio`. Lego generates one named track in context of the source, and the output length is locked to the source length. This is the only task in the source that adds a vocal over a given backing. Nothing in the source proves that the output holds only the new vocal (no mixdown was found, but the docs contradict each other on it), so the first run must be checked by measurement.

What it needs:
- Base DiT: already present in `checkpoints/acestep-v15-base/` (model.safetensors, 4,787,825,604 bytes, the same size as the turbo file). CLAUDE.md says base is not installed; that is out of date. Not run, so integrity is not checked.
- LM: skipped for lego (DIRECT_CONDITIONING_TASKS). No LM download needed.
- A TOML with `task_type = "lego"`, `config_path = "acestep-v15-base"`, `src_audio`, `lego_track = "vocals"`, a caption, lyrics, `inference_steps = 50`, `guidance_scale` set explicitly. Nothing new needs downloading, so no approval for a download is needed. The run itself is for the user (CLAUDE.md: auto mode blocks uv sync).
- Cost: base uses 50 steps with CFG, against 8 steps without CFG for turbo (see section 6). Expect several times the time of the 95 s turbo song. UNCONFIRMED.

Exact BPM is not guaranteed by any route. The best available fix is the one tvai already uses for loops: generate on the 128 BPM backing (the vocal length matches the backing), then check the vocal with Beat This! and, if needed, stretch with Rubber Band to the exact bar count.

## 1. Task types

Source: `acestep/constants.py:102-111` (MODE_TO_TASK_TYPE: Simple and Custom map to text2music, Remix to cover, Repaint to repaint, Extract, Lego, Complete). `acestep/inference.py:36-38` (DIRECT_CONDITIONING_TASKS = cover, cover-nofsq, repaint, extract, complete, lego: no LM run). `acestep/inference.py:90` (task list). Model zoo table: `checkpoints/acestep-v15-base/README.md` (DiT table, "Extract", "Lego", "Complete" columns: base yes; sft and turbo no).

| task_type | Models | What the output is | Vocal only over a backing? |
|---|---|---|---|
| text2music | turbo, sft, base | Full mix from caption, lyrics, bpm, key (src_audio ignored, inference.py / generate_music_request.py:155) | No. Full mix. |
| cover | turbo, sft, base | Full mix re-rendered from source codes; strength via `audio_cover_strength` (INFERENCE.md:393; conditioning_text.py:164) | No. Re-renders the whole song. |
| repaint | turbo, sft, base | Whole source length; only the repainting_start to repainting_end span is regenerated (conditioning_masks.py:64) | No. Full mix kept outside the span. |
| lego | base only | New named track, duration locked to source (inference.py:840) | Yes, in principle. Output content UNCONFIRMED (see below). |
| extract | base only | One named track separated from a mix (INFERENCE.md:574-600) | Yes, a separator. Quality UNCONFIRMED. |
| complete | base only | Accompaniment added to a given track (Tutorial.md:820-828; README.md:73 "Vocal2BGM") | No. Opposite direction: vocal to backing. |

Base-only enforcement: `cli.py:1279-1282` (parser error if config_path lacks "base"), `cli.py:1402` (same check after auto-selection), and auto-selection prefers base for lego, extract and complete (`cli.py:1385-1395`).

Output content for lego, the open point:
- INFERENCE.md:542-547 says lego "Generate[s] a specific instrument track in context of existing audio" and suggests layering. This points to a stem-only output.
- `acestep/ui/gradio/i18n/en.json:112` says lego "Replace[s] a specific track ... while keeping everything else", which points to a mix output.
- No mixdown of the source into the output was found in `acestep/core/generation/handler/` or `acestep/inference.py` (grep for mix, add, overlay). The source is used as latent context only (conditioning_masks.py:84-93). So the stem-only reading is more likely. UNCONFIRMED until a run.

## 2. Caption or tags for a cappella

No documented "a cappella", "vocals only" or "dry vocal" tag. A search of docs/ and the English i18n file found only Tutorial.md:825 ("a cappella vocals" as input for Complete).

Documented vocal tags that do exist:
- Caption dimension "Vocal Characteristics": female vocal, male vocal, breathy, powerful, falsetto, raspy, choir (docs/en/Tutorial.md:369).
- Lyrics vocal tags: [raspy vocal], [whispered], [falsetto], [harmonies], [ad-lib] (Tutorial.md:483-494).
- `vocal_language = "instrumental"` means no vocals (`acestep/ui/gradio/i18n/en.json:142`). Do not use it.
- `instrumental = true` forces [Instrumental] lyrics (cli.py:1242-1245). Do not use it.

Genre vocabulary contains "Arabic a cappella" (acestep/genres_vocab.txt:3372) and "Islamic a cappella" (:26238). This file is read by `acestep/constrained_logits_processor.py` (LM constrained decoding), not the caption path. Whether these words steer the DiT is UNCONFIRMED.

Suggested caption for the lego run (untested): "solo female Arabic singing voice, dry close vocal, no reverb, no instruments, a cappella". Tutorial.md:460 and 477-479 say caption and lyrics must not contradict each other.

## 3. Lyrics for held notes and fewer words

Docs (docs/en/Tutorial.md, around lines 405-560):
- Structure tags: [Verse], [Chorus], [Bridge], [Outro], and combined forms such as [Chorus - anthemic] (Tutorial.md:414-446). Keep tags short; do not stack them (Tutorial.md:446-460).
- Syllables: 6 to 10 per line, similar counts for lines in the same position (Tutorial.md:511).
- Uppercase for stronger intensity; parentheses for background vocals (Tutorial.md:522-548, approximate).
- Extend vowels by repeating them, for example "Feeeling so aliiive", with a warning that it is unstable (Tutorial.md:550-558).
- Blank lines between sections (Tutorial.md:560-570).

No tag or setting for held notes or sustained vowels is documented. Our existing measurements (CLAUDE.md "ACE-Step (songs)") show only 5 held notes of 1.5 s or longer in 6 minutes. Options: fewer words per line, long vowels inside the lyric text, and the caption "slow legato vocal, long held notes" (untested). Each is UNCONFIRMED.

## 4. BPM and key lock; reference audio

- BPM and key are metadata only. They enter the DiT prompt through `dit_generate_kwargs` (AS/acestep/inference.py:849-851). No code path enforces tempo or key after generation. CLAUDE.md measured 123.04 for 122 and 122.0 for a second song, so the lock is approximate.
- reference_audio: `process_reference_audio` (AS/acestep/core/generation/handler/io_audio.py:117-135) samples three 10 s segments from the file, a 30 s stereo reference. It is encoded to reference latents (conditioning_embed.py:18-55). This is timbre and style conditioning. No tempo or key code uses it. It does not lock BPM.
- src_audio for lego: normalised to stereo 48 kHz (io_audio.py:179-200). The lego output length equals the source length (inference.py:840 sets audio_duration to None for lego, so the handler takes the length from the source). So an 8-bar backing at 128 BPM gives an 8-bar vocal, which keeps the bar grid. Whether the vocal is sung on the beat is UNCONFIRMED.
- Practical route: lego over the backing, then tvai-style checks (Beat This! downbeats, onsets). If the vocal drifts, stretch it with Rubber Band to the exact bar count, as `prep_loop` does (CLAUDE.md "How prep works").

## 5. Repaint

Parameters: `task_type = "repaint"`, `src_audio`, `caption`, `repainting_start` and `repainting_end` in seconds, `repainting_end = -1` for the end (INFERENCE.md:509-535; cli.py:526-527, 746-751). Repaint is allowed on turbo, sft and base. It skips the LM (DIRECT_CONDITIONING_TASKS).

Output length is the source length (inference.py:840). Only the span changes; the rest of the song is kept (conditioning_masks.py:64, and src latent kept outside the span at :84-89).

Possible defect for the CLI path, found by reading (not run):
- Gradio sets `chunk_mask_mode = "explicit"` for repaint (`AS/acestep/ui/gradio/events/results/generation_task_type.py:20-31`).
- The default in `GenerationParams` is "auto" (`AS/acestep/inference.py:174`).
- `cli.py` builds GenerationParams (around cli.py:1660-1700) without passing chunk_mask_mode. A TOML key would be set on args by `setattr` (cli.py:1154-1155) but would not reach GenerationParams.
- In auto mode, conditioning_masks.py:74-77 sets every chunk mask row to 2.0, which overwrites the repaint span mask.
- So a CLI repaint may not honour its span. UNCONFIRMED. Test with a 2-bar span and check that the rest of the song is unchanged. The API route (`acestep/api/http/release_task_models.py:65`) accepts explicit.

## 6. Cost on this GPU

- Card: 8 GB, which gpu_config places in tier 4 (8 to 12 GB; `acestep/gpu_config.py:373-390`: DiT plus 0.6B LM on GPU, 8 min max with LM, batch 2). The tier recommends vllm (gpu_config.py:~384; GPU_COMPATIBILITY.md:12). tvai sets `backend = pt` with offload, as CLAUDE.md records, because the 1.7B LM ran out of memory.
- Base DiT defaults (AS/README.md model table, checkpoints/acestep-v15-base/README.md): 50 steps, CFG on. Turbo: 8 steps, no CFG (inference.py:145-147 gives the defaults 8 and 7.0; turbo ignores guidance).
- gpu_config.py:175 gives 0.6 GB per batch item for base (with CFG) against 0.3 GB for turbo.
- Work ratio: about 50 times 2 DiT forwards against 8 times 1, so roughly 12 times the DiT work per item. The 95 s for a 6-minute turbo song (CLAUDE.md) includes the LM. Estimate for base: several times slower; not measured.
- Pitfall: cli.py has no base-specific step default. A base TOML without `inference_steps = 50` runs 8 steps with CFG. tvai's sft branch (tvai.py cmd_song) sets 50 steps and guidance 7.0; a lego branch must do the same.
- The 8 GB fit for base is UNCONFIRMED. The DiT file is the same size as turbo's, so the memory plan should match turbo's, but CFG doubles the batch cost (gpu_config.py:175).

## What I could not confirm

- The content of a lego output (vocal alone or mix). Needs one run and a check of RMS against the backing.
- Whether a caption such as "a cappella" changes the DiT output. Needs an A/B run.
- Base generation time on this card. Needs one timed run.
- The CLI repaint span problem (section 5). Needs a run.
- Integrity of the base checkpoint (only file sizes checked, not hashes).

## Unread or not checked

- Not read: ACE-Step's acestep/core/generation/handler/diffusion.py beyond the signature; the lego SFT-stems path (conditioning_text.py:72-110, relevant only to is_lego_sft checkpoints, which the base config does not set: base config.json has no is_lego_sft key).
- Not read: docs/en/GRADIO_GUIDE.md, docs/en/API.md, docs/sidestep/*.
- Not read: tvai.py cmd_stems beyond the lines I read (741-900 read, rest not needed for this question).
- Not read: the full `acestep/constrained_logits_processor.py` (only the genres_vocab reference was checked).
