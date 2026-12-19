# ANCIENT ECHO: new Arabic deep house song (2026-11-05)

Status: eight full takes for the user's listening test, nothing else built (rule: full song first, then the user's ear, then `prep song`, stems and the project; see the memory note new-song-eval-first).

## Brief (user, 2026-11-05)
"Generate new Arabic deep house song and project called Ancient Echo, based on the cover art": a veiled woman with a coin headdress, the Sphinx and a pyramid at dusk, a crescent moon and stars.

## Working decisions (2026-11-05)
- **A1. Setting from the cover:** Egyptian desert night under a crescent moon, mysterious and warm. Reverse on the user's word.
- **A2. Tempo and key:** 122 BPM, keyscale "G minor" for Maqam Hijaz on D, as in `docs/arabian-dreams-plan.md` D1 and D8. Reverse if the takes do not sing the Hijaz colour.
- **A3. Palettes:** A is ney flute and qanun with a stone-hall echo, riq, darbuka and hand claps. B is oud arpeggios, kawala flute and bendir frame drum over a low pad, with shakers and finger snaps. The echo sits on the instruments only; the vocal stays dry (clean-vocal rule). Ney and oud come back here; the version 2 ban on them was for ARABIAN DREAMS only.
- **A4. Lyrics:** `lyrics/ancient-echo-ar.txt`, Arabic, on the echo, stone, moon and love. 4 to 8 syllables a line, no stretched vowels, no parenthesised echoes, none of the banned stock phrases (`lyrics-banned-phrases` list, grep-checked).
- **A5. Captions** (`out/raw/ancient-echo/captions.py`, git-ignored): the eight keywords first and unchanged, then style, palette, mix words and a clean dry vocal. About 164 tokens, under the 256 limit. Given to the DiT word for word (`--own-caption`).
- **A6. Models:** each palette on sft (seed 7101 for A, 7201 for B) and turbo, same seeds, `-n 2`: eight 4-minute takes. Run: `out/raw/ancient-echo/run.sh` (git-ignored).

## Measures (`tools/research/song_balance.py`, 21:34)
Clipped samples 0 and flat tops 0 in all eight. True peak -0.8 to -1.0 dBTP, crest 15.1 to 16.9 dB, LUFS -15.5 to -16.7 (no loudness push). Bands in dB relative to the total.

| Take | LUFS | TP | Crest | sub | bass | low-mid | mid | high | kick/bass |
|---|---|---|---|---|---|---|---|---|---|
| echo-a-sft_01 | -16.0 | -0.9 | 16.7 | -5.4 | -4.4 | -5.0 | -17.8 | -20.1 | -8.30 |
| echo-a-sft_02 | -15.5 | -1.0 | 15.1 | -2.0 | -9.2 | -6.4 | -19.2 | -20.0 | -10.97 |
| echo-a-turbo_01 | -16.1 | -0.9 | 16.5 | -4.4 | -4.4 | -6.0 | -18.5 | -19.5 | -4.74 |
| echo-a-turbo_02 | -15.5 | -1.0 | 16.2 | -5.2 | -3.8 | -5.9 | -17.8 | -20.8 | -8.57 |
| echo-b-sft_01 | -15.7 | -1.0 | 16.0 | -3.8 | -4.7 | -6.9 | -16.4 | -19.6 | -5.97 |
| echo-b-sft_02 | -16.1 | -1.0 | 16.9 | -4.2 | -5.1 | -5.8 | -15.1 | -18.3 | -9.50 |
| echo-b-turbo_01 | -15.6 | -0.9 | 16.1 | -5.5 | -3.8 | -5.5 | -19.1 | -21.1 | -7.15 |
| echo-b-turbo_02 | -16.7 | -0.8 | 16.9 | -4.2 | -3.7 | -7.5 | -19.5 | -20.3 | -6.66 |

Reading: against the target kick/bass of -6 to -7 dB, echo-b-sft_01 (-5.97), echo-b-turbo_02 (-6.66) and echo-b-turbo_01 (-7.15) are closest; echo-a-sft_02 has the least balanced low end (-10.97, sub -2.0, bass -9.2). The high band is -18.3 to -21.1 dB, at or below the references (-15.2 to -21.9). The vocal, the Hijaz colour and the match to the cover are not measured: they need the vocal stem (after the user's pick) and the user's ear.

## Delivery
Mac copy: `Music/ANCIENT ECHO 2026-11-05`, eight files, md5 8 of 8 matched. Local takes: `out/raw/ancient-echo/eval/` (git-ignored).

## Next (after the user picks a take)
`tvai prep song <take> --bpm 122 --key "G minor"`, then `tvai stems`, then vocal and Hijaz checks on the stem, then the Tonverk project spec ("ANCIENT ECHO") with factory samples first (`factory-samples-first`).
