# SUFI MAWAL: sufi techno mawal with deep Arabic vocals and a spiritual beat (2026-12-11)

First project made with ElevenLabs Music (eleven_music_v2_5) through the ElevenLabs MCP server, account tier
Starter (checked with `account_get_usage` on 2026-12-11: 13,500 of 40,000 credits used before this project).
Eval first (memory `new-song-eval-first`): full takes for the user's ear; stems, sections and a Tonverk project only
after the user approves a take.

## Decisions

| id | decision | by | reason |
|---|---|---|---|
| M1 | Maqam Rast on C | user, 2026-12-11 | bright, major-like maqam of Sufi inshad; inside the no-sad rule. ElevenLabs takes it as prompt words only. |
| M2 | Poetic lyrics, no names of God | user | love, light, breath, the path; safer for club play |
| M3 | Mawal openers "ya leil, ya ain, aman" allowed | user | borderline list (memory `lyrics-banned-phrases`), approved for this song |
| M4 | First round: 2 takes of 4:00, 6,000 credits | user | eval-first; leaves 20,500 credits |
| M5 | 122 BPM | working decision | the tempo of the user's earlier Arabic deep house songs; reverse if the user wants faster techno (124 to 128) |
| M6 | Deep male voice | working decision | "deep Arabic vocals" in the brief; mawal singers are traditionally male baritones. Reverse: a female voice in round 2 |
| M7 | Prompt carries the eight keywords, the dry-mix words and the balance words | project rules | memories `generative-prompt-keywords`, `reverb-restraint`, `clean-vocal-first`, `mix-taste-low-end` |

## Prompt (round 1, word for word)

Hypnotic Sufi techno at 122 BPM in Maqam Rast on C: a deep, warm male Arabic voice sings a free, melismatic mawal
with long held notes over a steady four-on-the-floor kick, a balanced round bassline, daf and frame drum, ney flute
and a soft oud drone; uplifting, spiritual and euphoric, rising from a sparse ney and daf intro to a full hypnotic
groove, a ney break and a final lift. Dry close mix, short subtle room reverb, vocal clean, natural and upfront in
its own space, instruments full-bodied and clearly separated, warm mids, soft low end and gentle highs. love,
organic sound, orphic repetition, timbre, deep atmosphere, sonic field, integrated loudness, noise spectre.

Lyrics: `lyrics/sufi-mawal-ar.txt` (custom, `lyrics_type = custom`). Duration 240 s.

## Lyrics, English gloss

- Mawal: "O night, O eye, aman, O night / the candle stays awake until dawn / and the ney tells our story."
- Verse: "A step on the path of light / a breath returns to the soul (nafas / nafs) / we turn (and seek) like the
  stars / and passion (ishq) lives in us."
- Chorus: "We whirl, we whirl with the wind / and the light gathers us / passion, passion without limits / ah, we
  whirl towards the dawn."
- Mawal 2: "Aman, O night / the desert hears our voice / and the star opens our way / O night, O eye."
- Checked by script: none of the banned phrases, no names of God.

## Round 1 results (2026-12-11)

Two takes of 4:00, charged 1,800 credits each (3,600; the estimate said 6,000). Delivered as 48 kHz stereo MP3 at
192 kbps (not 44.1 kHz as the pricing page says), so `prep` needs no resampling. Files: `out/eval/122_C-rast_sufi-mawal_el01.mp3`
and `_el02.mp3`; raw copies, log (`log.jsonl`, kind `song-eval`) and the vocal stems used for measuring in
`out/raw/elevenlabs/2026-12-11/sufi-mawal/`. ElevenLabs flow `F22MKmDmZIGuOL9iD2ZK`, node `oWzGAyXqZNBoQQHUNKKw`.

| measure | el01 | el02 | references / target |
|---|---|---|---|
| tempo (Beat This!) | 121.99 | 121.99 | 122 asked |
| integrated loudness | -13.3 LUFS | -12.5 LUFS | refs -10.3 to -14.3 |
| true peak | -0.8 dBTP | -0.3 dBTP | at or below -1 (clean-vocal rule): both slightly over |
| crest | 14.3 dB | 13.2 dB | refs 10.6 to 14.0 |
| samples at full scale, flat tops | 0, 0 | 0, 0 | 0 |
| sub / bass / low-mid (dB of total) | -5.9 / -2.8 / -6.9 | -5.1 / -3.1 / -7.2 | refs -2.9 to -7.5 / -2.4 to -4.7 / -7.0 to -11.3 |
| mid / high | -22.4 / -24.4 | -22.3 / -26.5 | refs -18.4 to -20.2 / -15.2 to -21.9: both darker |
| kick-to-bass | -4.50 dB | -6.54 dB | -6 to -7 target: el02 on target, el01 kick-heavy (**Correction, round 2:** first written as bass-heavy; the measure is kick over bass, so above -6 means more kick) |
| loudness range, intro vs body | 10.1, -4.5 dB | 3.0, +0.2 dB | el01 has a quiet intro and a break; el02 is flat |
| low end per 8-bar block | missing in 1 early block and the last 3 | missing in 1 early block and the last 2 | |
| top-band flicker (shimmer) | 4.47 dB | 2.38 dB | refs 2.5 to 3.1: el01 shows the AI tell, el02 does not |
| vocal: voiced share, median f0 | 63 %, 216 Hz (167 to 284) | 52 %, 196 Hz (132 to 528) | |
| vocal pitch classes (top) | G 19, F# 18, A 17, B 17, C# 7 % | G 31, C 22, F 19, Bb 7, Ab 6, Eb 6 % | Rast on C: C D E-half-flat F G A B-half-flat |
| held notes 1.0 s / 1.5 s+, longest | 10 / 5, 3.0 s | 17 / 6, 3.9 s | |

Reading: ElevenLabs did not sing Rast on C (as ACE-Step did not sing Hijaz in 2026-11). el01's voice sits in a
D major colour (F# and C#), el02's in a C minor colour (Eb, Ab, Bb), which may read as sad under the user's rule.
No quarter tones: every pitch class sits within 13 cents of 12-TET. The voice is a tenor-baritone around G3 to A3
rather than a deep bass. Both sing for more than half the song, which is more than the "few words" of the
clean-vocal rule. Not measured: vocal cleanliness (artefacts, sibilance) and the Arabic pronunciation; both need
the user's ear.

Next: the user listens to both takes and says which is closer, and what to change. Round 2 options (about 3,600
credits for two more 4:00 takes): name the notes of Rast in the prompt instead of the maqam name; ask for fewer
sung lines and longer instrumental parts; ask for a lower voice ("bass-baritone"); ask for brighter highs.

## Round 2 (2026-12-11): the beat first, minimal words

User after round 1: take 2 (el02) is the one; for round 2 "lyrics should be absolute minimum and the song lyrics
should not be the focus but the beat instead".

| id | decision | by | reason |
|---|---|---|---|
| M8 | Start from el02's character by prompt: even groove, kick throughout, one short break | working decision | inpainting (editing a stored song) is enterprise-only (plugin music skill), and the node's audio input is undocumented; reverse if ElevenLabs documents an audio reference for Starter |
| M9 | Keep "Maqam Rast on C" and the tone words as in round 1 | working decision | the user chose el02 as it came out (C minor colour); change only what the user asked |
| M10 | Lyrics: three short phrases, 7 words (`lyrics/sufi-mawal-r2-ar.txt`); the voice "like an instrument in the background" | user | beat focus |
| M11 | 2 takes of 4:00 | working decision | same size as round 1 (charged 3,600 credits); 22,900 credits left before the round |

Prompt (round 2, word for word):

Driving, hypnotic Sufi techno at 122 BPM, built on the beat: a deep steady four-on-the-floor kick, a balanced round
rolling bassline, daf and frame drum grooves, crisp shakers and rimshots, with a ney flute and a soft oud drone in
Maqam Rast on C; uplifting, spiritual and euphoric, the groove carries the whole track with an even energy from start
to end and one short ney break. Mostly instrumental: a deep, warm male Arabic voice appears only three times with a
few short mawal words, used like an instrument in the background. Dry close mix, short subtle room reverb, vocal
clean and natural, instruments full-bodied and clearly separated, warm mids, soft low end and gentle highs. love,
organic sound, orphic repetition, timbre, deep atmosphere, sonic field, integrated loudness, noise spectre.

### Round 2 results (2026-12-11)

Two takes, 1,800 credits each (3,600). `out/eval/122_C-rast_sufi-mawal_el03.mp3` (generation `YDABgLKKF24y3ZQ8FPDN`)
and `_el04.mp3` (`OVhVAY9TxaVMOMRlSYqi`), node `RLVE0W6lhCKshQu3kSPp`. el02 repeated for comparison.

| measure | el02 (round 1 pick) | el03 | el04 |
|---|---|---|---|
| loudness, true peak, crest | -12.5 LUFS, -0.3 dBTP, 13.2 dB | -13.3, -0.4, 13.5 | -10.7, -0.4, 10.5 (louder, more compressed) |
| samples at full scale | 0 | 0 | 0 |
| sub / bass / low-mid | -5.1 / -3.1 / -7.2 | -4.4 / -2.4 / -12.8 | -2.5 / -4.7 / -10.5 |
| mid / high | -22.3 / -26.5 | -25.7 / -28.6 | -28.0 / -29.0 (darkest) |
| kick-to-bass (target -6 to -7) | -6.54 | -5.24 (a little more kick) | -11.67 (**Correction, after the stems:** a measuring artefact, not the bassline; see below) |
| loudness range; low end per 8-bar block | 3.0; gaps in 1 early block and the end | 3.0; in every block but the last | 1.9; in every block |
| top-band flicker (refs 2.5 to 3.1) | 2.38 | 2.54 | 1.51 |
| seconds with the vocal within 12 dB of the mix | 111 of 240, 8 passages of 16 to 18 s | 41, eight 5 s phrases every 16 s from 1:03 to 3:29 | 21, five short phrases (1:02, 1:57, 2:42, 2:50, 3:44) |
| voice pitch classes (stem) | G 31, C 22, F 19, Bb 7, Ab 6 % | G 40, Eb 23, E 20 (-15 c), Ab 4 % | G 51, C 22, Ab 19 % (stem holds ney too: median 393 Hz) |

Reading: both takes put the beat first, as asked. el04 is closest to "absolute minimum" (five short phrases) and
the steadiest groove, but its bass sits far over the kick (-11.7 dB, the user's "bass too much" pattern; **Correction:** a measuring artefact of its long kick, see "Pipeline results"; the real issue is a hot, saturated bassline above 150 Hz) and it is
the darkest and most compressed take. el03 repeats its short phrase like a loop (eight times), keeps a balanced
kick and bass and el02's crest; its voice splits between Eb and E (E 15 cents flat), the nearest to a Rast
half-flat third so far, which is weak evidence only. el04's vocal-stem pitch figures include the ney (held notes
there are mostly ney). Not measured: vocal cleanliness and pronunciation (the user's ear).

## Approved takes and the Tonverk pipeline (2026-12-11)

The user likes both el03 and el04 ("i like both 3 and 4"). Both go through the pipeline: `prep song` (tempo lock,
master, cut at phrase starts), then `tvai stems`, in `TVAI_OUT=out/raw/sufi-mawal` (copies named
`out/raw/sufi-mawal/eval/122_Gm_sufi-mawal-el03.mp3` and `-el04.mp3`).

| id | decision | by | reason |
|---|---|---|---|
| M12 | Key label "G minor" (Camelot 6A) for both | working decision | measured: bass note G in 89 % (el03) and 60 % (el04, F# 37 %) of frames; upper notes add Ab and F#, a Hijaz-like colour on G, neither major nor minor. `prep song` needs a major or minor label; the saved Hijaz hook used "G minor" too. Reverse: another label at the user's word |
| M13 | `prep song` masters as before (-12 LUFS, limiter at most 3 to 4 dB) | existing behaviour | the open finding of 2026-11-05 (club master against the clean-vocal rule) stays the user's call |
| M14 | el04's bass (kick-to-bass -11.7 dB) is turned down from the stems, as the remix rule says (memory `ai-mix-remix-from-stems`: bass 2 to 3 dB down) | project rule | after `tvai stems`, measured with `tools/research/bass_tells.py` |

### Pipeline results (2026-12-11)

- `prep song`: both held 122.0 BPM (no stretch), mastered to -12.8 (el03) and -12.0 LUFS (el04), true peak -1.80 and
  -1.90 dBTP, downbeat at the start. el03 cut into 15 parts, el04 into 20 (`out/raw/sufi-mawal/songs/<take>/`).
- `tvai stems`: four stems per take plus their sections (60 and 88 files) in `.../stems/`. The run crashed after
  writing everything, at its last print, because `TVAI_OUT` was relative; fixed in `24e4f24`.
- Low end: the drums stem holds all the 30 to 150 Hz energy in both takes (el03: drums +0.1 dB of the mix, bass
  -19.2; el04: drums 0.0, bass -6.7). The kick is long and booming, and the kick-to-bass measure (percussive over
  harmonic) counts its sustained tail as bass. So el04's -11.7 dB is not a bassline over the kick.
- Bass gate (`bass_tells.py`; bass-rest at or below -9 dB, odd3 at or below -20 dB): el03 PASS (-14.9, -21.0).
  el04 fails: bass-rest -3.4 dB (hot), odd3 -11.3 dB (saturated). Its bass stem is a loud, gritty line above 150 Hz.
- el04 remix candidates (`tools/research/stem_remix.py`, `out/raw/sufi-mawal/remix/`), for the user's ear:
  - `122_Gm_sufi-mawal-el04_bass-3dB.wav`: bass -3 dB (the memory's 2 to 3 dB), character kept; gate: bass-rest
    -6.8 (still hot), odd3 -11.3 (saturation is the line's own sound). -12.6 LUFS, -2.2 dBTP.
  - `122_Gm_sufi-mawal-el04_bass-6dB-lp150.wav`: bass -6 dB and low-passed at 150 Hz; gate PASS (-12.5, -33.0), but
    the low-pass removes the grit by construction (findings 2026-11-06), so it changes the line's character.
- Sections and stems are not re-cut from a remix until the user picks one.
