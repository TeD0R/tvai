# SHAMS: new Arabic deep house song (2026-11-06)

Status: eight eval takes made, measured and copied to the Mac (2026-11-06). The user picked **sft1-scr** (sft seed 8101, scragvae) by ear on 2026-11-06, although its bass fails the gate (hot, saturated); the remix from stems must fix the bass (HANDOVER item 43). Eval takes for the user's listening test only (rule: full song first, then the user's ear, then `prep song`, stems and the project; memory note new-song-eval-first). Nothing is on the card.

## Brief (user, 2026-11-06)
Asked before planning (HANDOVER items 38 to 40): mood "warm and hypnotic" plus "uplifting and euphoric"; key D major; both VAEs, in pairs; Arabic vocal with new lyrics. Rules in force: no sad music (CLAUDE.md, ACE-Step section), DCW off and wav32 by default, little reverb, the eight keywords in every caption, clean vocal first, bass gate on every take.

## Working decisions (2026-11-06)
- **S1. Title and setting:** SHAMS ("sun"), a golden sunrise over the sea, joyful dancing. A working title; reverse on the user's word.
- **S2. Tempo and key:** 122 BPM, as every Arabic deep house take so far (the favourite advox-sft_02 included); keyscale "D major" (the user's pick). D keeps the root of the favourite, so a D bass on the Tonverk still fits. ACE-Step accepts only major or minor keyscales (`vendor/ACE-Step-1.5/acestep/constants.py:28-42`). Reverse: the user names another tempo.
- **S3. Palette:** bright qanun melody and oud riff, a string section that rises in the chorus, warm electric piano chords, darbuka, riq, hand claps and soft shakers. No ney and no drone: both carried the dark colour of ANCIENT ECHO (my judgement, not measured). Reverse on the user's word.
- **S4. Lyrics:** `lyrics/shams-ar.txt`, Egyptian colloquial Arabic, female voice, chant-like and few words (as the favourite), 5 to 9 syllables a line, medium held vowels in the hyphen form of memory note lyrics-held-vowels (السما-ا, نو-ور, آ-آه, هو-و), no parenthesised echoes. Intro and outro tags `[Intro - kick and hi-hats]` and `[Outro - kick and hi-hats]` test prevention item 3 of `docs/ai-sound-and-mix-research.md` (a DJ intro; the caption words alone did not give one in ANCIENT ECHO v3). Grep-checked against the banned list (lyrics-banned-phrases) and against sad words (sad, tears, alone, parting, far, long ago, longing): no hits. Borderline words used: the vowel chants آه and هو (the user kept "Hu" in ARABIAN DREAMS). Reverse: the user asks for other words.
- **S5. Caption:** `out/raw/shams/captions.py` (git-ignored), the eight keywords first and unchanged, then style, palette, the ANCIENT ECHO v3 mix block (soft round kick from the first bar, clean round sine sub bass on D, kick and bassline in balance, dry close mix, short subtle room) and a clean dry female vocal. 185 tokens with the Qwen3 tokenizer, under the 256-token DiT prompt cut (`acestep/core/generation/handler/conditioning_text.py:130-131`). No `--own-caption`: it changes nothing, because `tvai song` passes all four metas and the LM then never rewrites the caption (`docs/findings.md`, 2026-11-06); the log shows the DiT caption word for word.
- **S6. Takes:** four songs, sft seeds 8101 and 8102 and turbo seeds 8201 and 8202, 4 minutes each. Each song is decoded twice from the same LM codes: run 1 with the official VAE keeps the codes (`raw/.../codes.json`), run 2 decodes them with scragvae (`tvai song --codes`, `1a21688`), so each pair is one song and only the decoder differs. Run: `out/raw/shams/run.sh` (git-ignored). Reverse: the user asks for more seeds or one model.
- **S7. Gate:** `tools/research/eval_gate.py` on every take: BS-RoFormer and htdemucs_ft stems (`out/raw/shams/stems/`, git-ignored), `song_balance.py`, `ai_tells.py` with stems, `vocal_tells.py`, `bass_tells.py` with the bass gate (bass-rest <= -9 dB, odd3 <= -20 dB). Calibrated on echo-b-sft_01 within 0.5 dB of the research table.

## Lyrics in English (gloss for the user)
- Verse 1: The sun is rising over the sea / gold dances on the waves / open your hands to the light / and the wind sings with us.
- Pre-chorus: Step by step we fly / and the whole world dances.
- Chorus: We dance, we dance for the sun / our hands up to the sky / love is light, here with us / aah, we dance for the sun.
- Verse 2: The drum calls the dawn / the sand is warm beneath us / a laugh flies off with the birds / and the morning comes singing.
- Bridge: Hu, hu / the light is coming, the light is coming / aah, aah.

## Checks on the codes route (2026-11-06)
- The LM ran only in each run 1 (log: "Phase 2: Generating audio codes" in run 1, absent in the --codes runs); the Final DiT Prompt is identical in run 1, run 2 and the repeat (md5 of the first 30 lines).
- Repeat of sft 8101 with the official VAE from its codes (`out/raw/shams/check/`, not delivered): bit-identical to run 1 (residual -inf dB, sample correlation 1.0000).
- Official against scragvae, same codes: sample correlation 0.962 to 0.984, envelope correlation 0.995 to 0.998, residual -10.9 to -13.2 dB. Two different seeds: envelope correlation 0.196. So each pair is one song.

## Measures (`out/raw/shams/eval_gate.txt`, 2026-11-06)
None clips (0 samples at full scale, 0 flat tops); true peak -0.4 to -1.0 dBTP; crest 16.1 to 18.1 dB. Bands in dB relative to the total. low1 = low share of the first 8-bar block (`ai_tells.py --blocks`; target above -6, the kick from bar 1). D major = share of voiced vocal frames on D E F# G A B C# (`pitch_profile.py` on the vocal stem; the pair shares the song, so measured on the official take).

| Take | LUFS | sub | bass | low-mid | mid | high | k/b | low1 | bass-rest | odd3 | bass gate | vocal-inst | sib5-8k | D major |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sft1-off | -17.4 | -4.2 | -5.8 | -5.0 | -15.0 | -17.1 | -7.43 | -20.8 | -8.2 | -18.3 | hot, saturated | +2.4 | -17.2 | 88 % (Bb 7 %) |
| sft1-scr | -16.8 | -4.2 | -6.0 | -5.1 | -14.6 | -15.3 | -7.68 | -22.3 | -8.6 | -18.3 | hot, saturated | +2.8 | -16.7 | same song |
| sft2-off | -16.8 | -2.9 | -6.8 | -7.1 | -12.2 | -15.8 | -9.28 | -9.0 | -10.9 | -19.0 | saturated | +1.1 | -13.2 | 86 % (C 6 %) |
| sft2-scr | -16.8 | -3.2 | -6.8 | -6.7 | -11.8 | -14.6 | -8.92 | -9.4 | -11.4 | -17.1 | saturated | +2.2 | -13.0 | same song |
| tur1-off | -15.2 | -6.8 | -3.0 | -5.7 | -19.6 | -19.7 | -5.06 | -43.5 | -6.2 | -21.5 | hot | -2.2 | -18.7 | 93 % |
| tur1-scr | -15.9 | -6.8 | -3.1 | -5.5 | -18.7 | -18.3 | -5.01 | -39.7 | -6.4 | -21.8 | hot | -2.0 | -18.5 | same song |
| **tur2-off** | -15.6 | -7.5 | -3.1 | -5.3 | -17.1 | -16.8 | -4.58 | **-4.9** | **-11.0** | **-21.3** | **PASS** | -0.6 | -17.2 | 93 % |
| **tur2-scr** | -16.3 | -7.4 | -3.2 | -5.4 | -16.5 | -15.3 | -4.72 | **-5.2** | **-11.9** | **-21.6** | **PASS** | +0.1 | -16.9 | same song |
| echo-b-sft_01 (disliked bass) | -15.7 | -3.8 | -4.7 | -6.9 | -16.4 | -19.6 | -5.97 | | -8.7 | -16.8 | hot, saturated | -2.4 | -16.6 | |

Reading:
- Best by numbers: **tur2** (both VAEs). It is the only song that passes the bass gate, has low end from the first block (the `[Intro - kick and hi-hats]` tag worked here, and partly in sft2), and sings 93 % in D major. Its kick sits 1.5 to 2 dB louder against the bass than the -6 to -7 target (k/b -4.6).
- tur1: clean bass (odd3 -21.5) but 3 dB too hot (bass-rest -6.2), the same complaint the user had about echo-b-sft_01; no low end in the first block.
- Both sft songs fail odd3 (-17 to -19 dB), the sign of the saturated, clipped-sounding bass; sft1 is also hot. sft2 has a C natural share of 6 % (a Mixolydian touch) and the brightest vocal (sib5-8k -13).
- VAE, now a clean A/B: scragvae is brighter in the high band in all four pairs (+1.2 to +1.8 dB), with a narrower top (side8-16k 1.3 to 3.6 dB lower) and a weaker decoder comb line in three of four. The bass gate verdict does not change with the VAE. Given the user's "bass and treble are too much", the official VAE is the safer guess; the ear decides.
- The vocal is not checked for cleanliness by ear; vocal_tells shows 72 to 98 s of held notes per take, flutter 3.2 to 5.8 cents.

## Delivery
Mac copy: `Music/SHAMS 2026-11-06`, the eight takes, copied one at a time with `kioclient`, md5 8 of 8 matched. Local takes: `out/raw/shams/eval/` (git-ignored); stems in `out/raw/shams/stems/`.

## Next (after the user picks a take)
`TVAI_OUT=out/raw/shams tvai prep song out/raw/shams/eval/<take> --bpm 122 --key "D major"`, then `tvai stems`, then the remix from stems where needed (`tools/research/stem_remix.py` for a hot bass), then the Tonverk project spec with factory samples first.
