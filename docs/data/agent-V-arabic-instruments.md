# ARABIAN DREAMS: instrument prompts and measurement gates (agent V, 2026-11-05)

Status: DRAFT, static. No generation was run (GPU not approved). Prompts and gates are targets until a generated file is measured and the user auditions it. Plan: `docs/arabian-dreams-plan.md` section 8. Musicology targets M1 to M7: `docs/dub-techno-musicology.md`.

Calibration on the card (measured 2026-11-05 by `tools/research/agent_V_calibrate.py`): see section "Calibration".

## Still to research

Done in this pass (web search and fetch, 2026-11-05). Not found, so the numbers are inference: darbuka Hz and decay figures (no spectral source fetched; the Krzyzaniak 2015 NIME paper is a PDF the fetch could not read), riq frequency range, bendir and daf frequencies, zill ring time from a measured source, ney breath numbers, Hijaz phrase shape for ney and oud. A later pass with a spectral source (a darbuka acoustics paper, a riq or bendir measurement) would replace the inference rows.

## Calibration

Measured 2026-11-05 with `python3 tools/research/agent_V_calibrate.py --pitched <conga>` and `... <tambourine>` (read-only, files on the card at `/run/media/USER/Tonverk/Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/8-Percussion/1-Acoustic/`). Definitions are those of `tools/hit_envelope.py` (t20 to t60) and `tvai.onsets()` (tvai.py:183).

| Measure | PC Conga Old Head (0.21 s) | PC Tambourine Alu (0.82 s) |
|---|---|---|
| onsets (`tvai.onsets`) | 1 | 1 |
| centroid, attack start to +300 ms | 1527 Hz | 9985 Hz |
| lead before attack | 0.02 ms | 0.19 ms |
| t20 / t30 / t40 / t60 | 71 / 101 / 122 / 158 ms | 671 / 678 / 733 / 776 ms |
| f0, autocorrelation 120 to 900 Hz | 165.8 Hz (100 % of frames voiced) | not pitched |

Cross-check of the conga pitch by FFT peak (80 to 1000 Hz): 172.5 Hz (0 to 50 ms), 165.5 Hz (50 to 150 ms), 174.0 Hz (150 to 210 ms). So the conga's open tone is about 166 to 174 Hz (F3 region; inference on the note name).

What this calibrates:
- A factory hand drum decays to -30 dB in about 100 ms. The tek gate (under 150 ms) passes that class; the doum range of 200 to 400 ms in the plan is longer than any hand drum measured here (see Found, not fixed).
- The tambourine's jingle ring is about 0.7 s to -30 dB. The riq gate uses it as its upper anchor.
- Both one-shots pass `tvai.onsets` with one hit, so the one-hit gate is achievable on real files.

Script: `tools/research/agent_V_calibrate.py` (new, the only file written besides the doc).

## Darbuka doum

Role: T2 key 60, slot 1. Centre stroke, the low bass tone. Plan use: doum on steps 1 and 9 of bar 1 (maqsum), and 17, 19 and 25 of bar 2 (`docs/arabian-dreams-plan.md` section 6).

Prompts (`tvai sfx`, Stable Audio small-sfx; no `TrackType` tag and no "single hit" sentence, `tvai sfx` adds those):
1. Goblet drum doum, single low centre stroke of a bare hand on a ceramic darbuka head, open round bass tone, dry close microphone, short natural decay.
2. Darbuka bass stroke in the centre of the head with the open palm, deep resonant boom, dry studio recording, natural decay.
3. Ceramic darbuka struck in the middle with a curved hand, low round bass tone, close microphone, dry room, decays softly.
4. Hand drum doum on a goblet drum, bass hit, wooden room, dry, short resonant tail.

Negative: music, melody, multiple hits, drum roll, rhythm, reverb, echo, speech, distortion, clipping, metallic jingle, background noise.

Duration: 3 s (the minimum; `tvai sfx` raises anything shorter, tvai.py:684-689).

Command (scratch folder outside the repo, so nothing lands in `out/`):
`TVAI_OUT=$HOME/.cache/tvai-arabian python3 tvai.py sfx "<prompt 1>" -n 8 --dur 3 --tail -30 --neg "<negative>"`, then the same with prompts 2 to 4 at `-n 4`. Use `-n 4` first; move to 8 only if the batch fits the 8 GB card (not tested here).

Gate:

| Check | Target | Source |
|---|---|---|
| hits | `onsets()` returns 1 | tvai.py:183 (one-shot rule, CLAUDE.md) |
| lead before attack | under 5 ms | inference; the calibration conga is 0.02 ms |
| centroid, attack to +300 ms | 150 to 900 Hz | inference. The plan's "under 400 Hz" is stricter than the calibration; see Found, not fixed |
| t30 (to -30 dB) | 150 to 400 ms | plan section 8 (200 to 400 ms, unit not stated; t30 assumed); lower bound inference. Conga t30 measured 101 ms |
| pitch | none (unpitched) | organology.net: "a low, resonant bass tone" |

Key and use: T2 key 60 (slot 1). Plays on the maqsum D positions; the bass anchor of the phrase, so keep it dry and let the echo carry the tail.

Sources: organology.net/instrument/darbouka (doum: low resonant bass tone from the centre of the head, slightly curved hand); artdrum.com/doumbek_tones.htm (doum: bass tone with the right hand in the middle). Pitch and decay numbers: none in any source found; the gate numbers are inference.

## Darbuka tek

Role: T2 key 62, slot 2. Bright stroke with the fingertips at the edge of the head. Plan use: tek on steps 3, 7 and 13, then 23 and 29 (section 6).

Prompts (`tvai sfx`, small-sfx):
1. Darbuka tek stroke, fingertips hitting the rim edge of a goblet drum head, bright short click with a little ring, close microphone, dry.
2. Bright high darbuka slap near the edge of the skin, sharp attack, small short ring, dry close recording.
3. Darbuka high stroke with the fingers at the edge of the head, crisp tone, short decay, dry room.
4. Single crisp darbuka rim stroke with fingertips, bright and dry, no sustain, close recording.

Negative: music, melody, multiple hits, drum roll, rhythm, reverb, echo, speech, distortion, clipping, metallic jingle, background noise.

Duration: 3 s. Command: `TVAI_OUT=$HOME/.cache/tvai-arabian python3 tvai.py sfx "<prompt>" -n 4 --dur 3 --tail -30 --neg "<negative>"`, one run per prompt.

Gate:

| Check | Target | Source |
|---|---|---|
| hits | `onsets()` returns 1 | tvai.py:183 |
| centroid, attack to +300 ms | 2000 to 5000 Hz | plan section 8 target; the 2 to 5 kHz range is the plan's, not sourced. The conga (1527 Hz) is a lower-bound check: a tek must be brighter |
| t30 | under 150 ms | plan section 8 (under 150 ms); conga t30 101 ms measured, so the class is achievable |
| pitch | none | organology.net: "a higher-pitched sound produced by hitting the drumhead near the edge with the fingertips" |

Key and use: T2 key 62 (slot 2), the bright voice of the maqsum. Velocity sits below the doum (M3 gives 16 to 40 for ghosts, inference).

Sources: organology.net/instrument/darbouka (tek: fingertips near the edge); artdrum.com/doumbek_tones.htm (tek: "a high ringing sound played with your right hand", struck at the edge where skin meets rim). Gate numbers are plan targets (inference); no measured tek spectrum was found.

## Darbuka ka

Role: T2 key 64, slot 3. The other hand's accent: the same edge sound as tek, quieter. Plan use: ghosts on steps 5, 6, 11, 12, 15, 16 and 21, 22, 27, 28, 31, 32, 16 to 40 below the main hits (section 6, M3).

Prompts (`tvai sfx`, small-sfx):
1. Darbuka ka, accent stroke with the left hand near the edge of the head, soft and crisp, close microphone, dry room, short decay.
2. Darbuka left-hand edge tap, quiet and bright, small short tone, dry studio recording.
3. Goblet drum ornament stroke with the non-dominant hand at the rim, light tap, crisp, dry, short.
4. Soft darbuka edge stroke, one light hit, close and dry, no sustain.

Negative: music, melody, multiple hits, drum roll, rhythm, reverb, echo, speech, distortion, clipping, metallic jingle, background noise, loud slap.

Duration: 3 s. Command: `TVAI_OUT=$HOME/.cache/tvai-arabian python3 tvai.py sfx "<prompt>" -n 4 --dur 3 --tail -30 --neg "<negative>"`.

Gate:

| Check | Target | Source |
|---|---|---|
| hits | `onsets()` returns 1 | tvai.py:183 |
| centroid, attack to +300 ms | same band as tek, 2000 to 5000 Hz | artdrum.com: ka "is the same sound as tek"; band inference |
| t30 | under 150 ms | same as tek; inference |
| level | no sample gate; set by velocity, 16 to 40 below the main hits | plan section 8 and M3 (inference) |
| pitch | none | organology.net: "an accent stroke, often used to add ornamentation, produced with the non-dominant hand" |

Key and use: T2 key 64 (slot 3). Ghost notes in the maqsum. Because the sample is almost the tek, a ka that does not differ from the tek in centroid is acceptable; the difference is the velocity.

Sources: organology.net/instrument/darbouka (ka: non-dominant hand, ornament); artdrum.com/doumbek_tones.htm (ka: "the same sound as tek, but played with your left hand"). Numbers are inference.

## Frame drum (bendir or daf)

Role: T2 key 65, slot 4. Low boom with a soft snare buzz. Plan use: frame drum on step 1 of bar 1 (section 6). Choose bendir for the buzz; daf is the variant with the jingle-rattle and a bigger low body.

Prompts (`tvai sfx`, small-sfx):
1. Bendir frame drum, single low stroke on the skin, low boom with a soft snare buzz from the gut strings under the head, close microphone, dry room, decays.
2. Bendir, one stroke with the bare hand, round low body and a light snare buzz, dry studio recording, natural decay.
3. Daf frame drum, one low struck boom in the centre, deep resonance with a faint rattle, dry close recording.
4. Frame drum with internal snares, one deep stroke, buzzing low tone, no jingles, dry room.

Negative: music, melody, multiple hits, drum roll, rhythm, jingles, cymbals, reverb, echo, speech, distortion, clipping, background noise.

Duration: 3 s. Command: `TVAI_OUT=$HOME/.cache/tvai-arabian python3 tvai.py sfx "<prompt>" -n 4 --dur 3 --tail -30 --neg "<negative>"`.

Gate:

| Check | Target | Source |
|---|---|---|
| hits | `onsets()` returns 1 | tvai.py:183 |
| centroid, attack to +300 ms | 200 to 1200 Hz | inference. The plan's "low boom under 200 Hz" is read as a fundamental, not a centroid (see Found, not fixed) |
| low body | at least 40 % of the energy 60 to 200 Hz in the first 100 ms | inference |
| buzz | energy 1 to 4 kHz present in 20 to 200 ms after the attack (not zero) | inference; tapadum.com describes the snare buzz as a "soft buzzing layer" (search snippet, not fetched) |
| t30 | 300 to 900 ms | inference; no source gives a bendir decay; calibration has no frame drum |
| pitch | none | tapadum: bendir "a low bass tone, with a good sustain" (search snippet) |

Key and use: T2 key 65 (slot 4), on the first beat of the phrase, and the frame drum once per 2 bars in the break (plan section 5).

Sources: tapadum.com/frame-drums-of-the-world-daf-bendir-riq-mazhar (search snippets only, not fetched): the bendir's gut or nylon snares give a soft buzz; the daf's sound is internal rings and a low body. framedrums.org/regions/nafrica-and-near-east/morocco/bendir (search result only). No frequency figures were found; all gate numbers are inference.

## Riq jingles

Role: T2 key 67, slot 5. A single jingle shimmer or a brief shake. Plan use: riq 3 7 11 15 19 23 27 31 with velocity variation; riq sixteenths in the build and a roll in the last 4 bars of the break (sections 5 and 6).

Prompts (`tvai sfx`, small-sfx):
1. Riq tambourine, one brief shake of a frame with pairs of small metal jingles, bright shimmer, dry close microphone, short decay.
2. Riq jingles, single bright stroke of the skin with the fingertips and the jingles ringing, dry studio, short decay.
3. Frame tambourine with paired jingles, one quick shake, bright and metallic, close recording, dry.
4. Small Arabic frame tambourine, one jingle hit, crisp and bright, no sustained ring, dry room.

Negative: music, melody, multiple hits, shaking pattern, roll, rhythm, reverb, echo, speech, distortion, clipping, cymbals, background noise.

Duration: 3 s. Command: `TVAI_OUT=$HOME/.cache/tvai-arabian python3 tvai.py sfx "<prompt>" -n 4 --dur 3 --tail -30 --neg "<negative>"`.

Gate:

| Check | Target | Source |
|---|---|---|
| hits | `onsets()` returns 1 (the model repeats hits; a shake that gives 2 or more onsets is rejected) | tvai.py:183; CLAUDE.md "the model often repeats a hit" |
| centroid, attack to +300 ms | 5000 to 10000 Hz | plan section 8 says above 6 kHz; upper limit from the calibration tambourine (9985 Hz, measured) |
| t30 | 300 to 800 ms | inference; tambourine t30 678 ms measured |
| pitch | none | not applicable |

Key and use: T2 key 67 (slot 5). Sixteenths in the build need short, dry hits; the roll is several samples, so keep the t30 short.

Sources: salamuzik.com/blogs/news/riq-tambourine-complete-guide-history-technique-and-buying (playing: jingles played with the ring fingers, and a louder "cabaret" position against a quieter "soft" one; tilt the drum to keep the jingles quiet). No frequency range was found in any search (searched 2026-11-05); the 6 kHz floor is the plan's target and the upper limit is the calibration. Numbers are inference except the calibration.

## Finger cymbals (zills)

Role: T2 key 69, slot 6. A bright clack and ring. Plan use: zills on step 29 of bar 2 (section 6).

Prompts (`tvai sfx`, small-sfx):
1. Finger cymbals, a single pair struck together, bright bell-like ring, close microphone, dry room, the ring fades naturally.
2. Egyptian finger cymbals, one clack of two small brass zills, bright ring that decays, dry close recording.
3. Zills, a single strike of two small finger cymbals, shimmering ring, close and dry, no reverb.
4. Small brass finger cymbals, one clack, a short bright ring, studio recording.

Negative: music, melody, multiple hits, roll, castanets, wood block, reverb, echo, speech, distortion, clipping, background noise.

Duration: 3 s (the ring must fit inside the clip; `--tail -45` keeps a longer ring than the default). Command: `TVAI_OUT=$HOME/.cache/tvai-arabian python3 tvai.py sfx "<prompt>" -n 4 --dur 3 --tail -45 --neg "<negative>"`.

Gate:

| Check | Target | Source |
|---|---|---|
| hits | `onsets()` returns 1 | tvai.py:183 |
| ring t30 | 1000 to 2500 ms | sourced in part: a blog says Egyptian sagat "ring clearly for a second, maximum two"; a Western zill "three seconds or longer" (gildedserpent.com, one practitioner post). Plan says 1 to 2 s |
| centroid, attack to +300 ms | 3000 to 8000 Hz | inference; no source gives a centroid. The tambourine (9985 Hz, measured) is a loose upper check |
| pitch | no target | Wikipedia Zill: finger cymbals show "a small range of pitch change"; a pitch gate would reject correct output |
| diameter (for the user's choice of sound) | about 5 cm | Wikipedia Zill: "the most common having a diameter of about 5 cm" |

Key and use: T2 key 69 (slot 6), a single accent on the offbeat of the hook. Its ring must stop by the next hit; the Subtracks voice has no LEN per voice in the writer (plan section 12).

Sources: en.wikipedia.org/wiki/Zill (diameter 5 cm, four cymbals, pitch change small); gildedserpent.com/cms/2011/04/25/yasmini-zills-sagat-difference/ (sagat ring; practitioner opinion, one author); babayagamusic.com/Music/zills.htm and desertveils.com.au/Zills.htm were search results only. Ring times are not measured.

## Oud riff

Role: T6 "AD Oud Ney", slots 1 to 4 (plan section 4). Keys: the plan gives no key list for T6; this doc assumes the T2 layout (slot 1 key 60, 2 key 62, 3 key 64, 4 key 65). Check on the device. Plan use: oud riff A on step 1, a 2-bar phrase (section 6).

Caption variants (ACE-Step `caption`; no BPM in the caption, the tempo goes in the `bpm` parameter, see below):
1. Solo Arabic oud, plucked melodic riff, Maqam Hijaz, dry close recording, no percussion, no vocals, warm wooden tone.
2. Instrumental oud solo, short plucked phrases, Arabic maqam, intimate and dry, no drums, no bass.
3. Arabic oud solo in the taqsim manner, Hijaz melody, plucked, close microphone, no background.
4. Clean plucked oud phrase only, Middle Eastern, dry studio, no percussion, no vocals.

Keyscale tests (ACE-Step takes major or minor only, `vendor/ACE-Step-1.5/acestep/constants.py:28-42`): `--key "D minor"`, `--key "G minor"`, `--key "D major"`, two seeds each, as the plan's step 1. A D minor render will contain E and F naturals, which are outside the Hijaz set; the gate below tests that.

Song command (ACE-Step instrumental, 1 minute, 122 BPM in the parameter):
`TVAI_OUT=$HOME/.cache/tvai-arabian python3 tvai.py song "<caption 1>" --bpm 122 --key "D minor" --min 1 --instrumental -n 2 --name oud-dminor`

Fallback (small-music, `tvai loop`): `TVAI_OUT=$HOME/.cache/tvai-arabian python3 tvai.py loop "solo oud riff, Maqam Hijaz, plucked, dry close recording, no percussion" --bpm 122 --bars 2 -n 4 --neg "drums, vocals, percussion, reverb, multiple instruments"`. `cmd_loop` appends ", 122 BPM" itself (tvai.py:699-702), so the prompt must not repeat it.

Negative (for the loop fallback): drums, percussion, vocals, singing, bass, reverb, multiple instruments, clipping.

Gate (on the vocal-free riff; use `tools/research/pitch_profile.py <wav> mono` for the pitch classes):

| Check | Target | Source |
|---|---|---|
| tonic | D in the two most common pitch classes | plan section 7 gate |
| scale | at least 85 % of voiced frames in D Eb F# G A Bb C | plan D1 and section 7; the Hijaz step pattern (half, augmented second, half, whole, half, whole, whole) from en.wikipedia.org/wiki/Hijaz_(maqam) gives this set on D |
| pitch range | median f0 130 to 400 Hz | inference. Oud tuning C2 F2 A2 D3 G3 C4 (en.wikipedia.org/wiki/Oud), so the open D3 is 146.8 Hz (equal temperament, my calculation) |
| voiced share | at least 60 % of frames within 30 dB of the loudest | inference |
| tempo | within 0.5 BPM of 122; otherwise Rubber Band | plan section 8; `tvai.py` `measure_bpm` (line 271) and `prep_loop` (line 502) |
| length | exactly 94426 samples (1 bar) or 188852 (2 bars) | plan section 8; round(bars x 4 x 60 / 122 x 48000) |
| tuning | no sample-rate or pitch drift over the clip | inference: the held pitch class is constant across the clip (mean deviation under 15 cents) |

Key and use: T6 slot 1 (the oud phrase). Oud riff on the Hijaz cell over the D pedal (D2 harmony); the phrase is 1 to 2 bars and sits under the vocal's answer.

Sources: en.wikipedia.org/wiki/Oud (tuning C2 F2 A2 D3 G3 C4 "many current Arab players"; 11 strings in 6 courses; no octave range given); en.wikipedia.org/wiki/Hijaz_(maqam) (scale steps); vendor/ACE-Step-1.5/docs/en/Tutorial.md:700 ("Don't write tempo, BPM, key ... in Caption"). The oud's playing technique (plucked with a plectrum, frets absent) was found only in search snippets; "no frets" is from en.wikipedia.org/wiki/Oud search result.

Most likely to fail: see the section "Most likely to fail".

## Ney phrase

Role: T6 "AD Oud Ney", slots 5 to 7 (phrases) and 8 (held D4; a factory `Euro Flute 03 D4` or an AI take). Keys as the oud section (assumed T2 layout: slots 5, 6, 7 on keys 67, 69, 71; slot 8 on key 72). Plan use: held ney D4 at bar 25; ney phrases in the break, bars 89 to 104 (sections 5 and 6).

Caption variants (ACE-Step, no BPM in the caption):
1. Solo breathy ney flute, Arabic reed flute, Maqam Hijaz, slow long notes, soft breath, dry close recording, no percussion, no vocals.
2. Solo ney, Sufi reed flute, Hijaz melody, sustained notes on the tonic, intimate and dry, no drums.
3. Ney flute alone, slow Arabic phrase, breath and reed tone, close microphone, no reverb, no background.
4. Breathy ney solo over nothing, Middle Eastern, Hijaz, dry studio, no percussion.

Keyscale tests as the oud: `"D minor"`, `"G minor"`, `"D major"`, two seeds each.

Song command: `TVAI_OUT=$HOME/.cache/tvai-arabian python3 tvai.py song "<caption 1>" --bpm 122 --key "D minor" --min 1 --instrumental -n 2 --name ney-dminor`

Fallback (small-music): `TVAI_OUT=$HOME/.cache/tvai-arabian python3 tvai.py loop "solo ney flute, breathy reed flute, Maqam Hijaz, dry close recording, no drums" --bpm 122 --bars 2 -n 4 --neg "drums, percussion, vocals, singing, bass, reverb, multiple instruments"`

Negative: drums, percussion, vocals, singing, bass, reverb, echo, multiple instruments, clipping.

Gate (`tools/research/pitch_profile.py <wav> mono`, then `poly` for the chroma):

| Check | Target | Source |
|---|---|---|
| tonic | D in the two most common pitch classes | plan section 7 gate |
| scale | at least 85 % of voiced frames in D Eb F# G A Bb C | plan D1; Hijaz steps from en.wikipedia.org/wiki/Hijaz_(maqam) |
| pitch | median f0 220 to 600 Hz (about A3 to D5) | inference. en.wikipedia.org/wiki/Ney: Dukah "is in D and is the most common one"; D4 is 293.7 Hz (equal temperament) |
| held notes | at least one voiced run of 1.5 s or longer within 60 cents per 2 bars | inference; plan section 8 ("long notes on D, G and A") |
| breath | 10 to 40 % of the phrase's frames unvoiced but above -40 dB (the breath between notes) | inference; no source gives breath numbers |
| tempo | within 0.5 BPM of 122; otherwise Rubber Band | plan section 8; tvai.py `measure_bpm` (line 271) |
| length | exactly 94426 or 188852 samples | plan section 8 |

Key and use: T6 slots 5 to 7 (phrases in the break and the call) and slot 8 (held D4 at bar 25, an octave above the vocal's tonic chant, as the plan says). Breath is the part to listen for; the numbers do not replace the user's ear.

Sources: en.wikipedia.org/wiki/Ney (range "more than three octaves" for a skilled player; the seven named fundamentals with Dukah on D; no breath description found); salamuzik.com (search snippet, not fetched) and organology.net/instrument/arabic-ney-nay (search result only; not read). The breath numbers are inference because no source gives any.

Most likely to fail: see the section "Most likely to fail".

## Most likely to fail

Ranked by my estimate (inference; nothing generated yet):

1. **Oud and ney (ACE-Step).** The keyscale is major or minor only, and ya-leil-v2 ignored "Hijaz" (plan section 2). The instrumental may still add drums or a vocal. Gate catches it. Fallback: the small-music `tvai loop` prompt (its BPM is appended by `cmd_loop`). If both fail, a factory held flute (`Cloud Flute hi` or `low`, `3-Single Samples/2-Tonal/Leads/1-Stable`, both in the catalogue; not measured) for the ney, and no oud fallback in the card library (the catalogue has no oud).
2. **Riq.** The model repeats hits, so a shake gives several onsets. Fallback: `PC Tambourine Hit` (factory, in the catalogue; not measured) for the sixteenths, which is the same family and already measured as the tambourine on key 72.
3. **Zills.** Ring length against a 3 s clip and the pitch change of finger cymbals: a clack may come out as castanets or wood block. Fallback: none in the catalogue by keyword; use the factory tambourine (`PC Tambourine Alu`) as the key 72 slot instead, or drop the slot.
4. **Frame drum.** The buzz may read as noise (the 3 s floor avoids the noise-below-3 s failure, CLAUDE.md, but not a noise-like buzz). Fallback: the factory conga `PC Conga Old Head` (already slot 7) as a low boom; no frame drum in the catalogue by keyword.
5. **Doum.** The plan's centroid and decay targets may be unreachable for a real doum; the calibration conga is brighter (1527 Hz). Fallback: `PC Bongo Latin low` (catalogue) or the conga already on slot 7.
6. **Tek and ka.** Probably the easiest; the risk is that ka and tek come out the same sample. The velocity, not the sample, separates them.

## Sources

Web (all read on 2026-11-05; "search" means search snippet only, not fetched):
- organology.net/instrument/darbouka (fetched): doum "a low, resonant bass tone made by striking the center of the drumhead with a slightly curved hand"; tek "a higher-pitched sound produced by hitting the drumhead near the edge with the fingertips"; ka "an accent stroke ... produced with the non-dominant hand". No Hz, no ms.
- artdrum.com/doumbek_tones.htm (fetched): tek "a high ringing sound played with your right hand", ka "the same sound as tek, but played with your left hand", doum "the bass tone played with your right hand in the middle of the drum". No Hz, no ms.
- nime.org/proceedings/2015/nime2015_147.pdf (Krzyzaniak 2015; search snippet): 30 strokes each of doum, tek and pa, classified from 50 ms of contact-mic audio, about 95 % accuracy. The PDF fetch returned binary; no spectral numbers read.
- salamuzik.com/blogs/news/riq-tambourine-complete-guide-history-technique-and-buying (search snippet, not fetched; playing: ring-finger jingles, "cabaret" and "soft" positions, tilt to keep jingles quiet). No frequency range found.
- tapadum.com/frame-drums-of-the-world-daf-bendir-riq-mazhar (search): bendir snares give a soft buzz; daf sound from internal rings.
- en.wikipedia.org/wiki/Zill (fetched): diameter "about 5 cm"; four cymbals; "a small range of pitch change"; no ring time.
- gildedserpent.com/cms/2011/04/25/yasmini-zills-sagat-difference/ (search; practitioner post): sagat ring "a second, maximum two"; zills "three seconds or longer". One author; opinion.
- en.wikipedia.org/wiki/Oud (fetched): Arabic tuning "C2 F2 A2 D3 G3 C4"; 11 strings in six courses; no octave range stated.
- en.wikipedia.org/wiki/Ney (fetched): "can reach more than three octaves" for a skilled player; Dukah "in D and is the most common one"; no breath description.
- en.wikipedia.org/wiki/Hijaz_(maqam) (fetched): step pattern half, augmented second, half, whole, half, whole, whole; the fetch built it on C (degrees 1 b2 3 4 5 b6 b7 1). Transposed to D this is D Eb F# G A Bb C, as the plan says.

Repo:
- `tvai.py` lines 183 (onsets), 271 (measure_bpm), 502 (prep_loop), 684 to 689 (cmd_sfx), 699 to 702 (cmd_loop).
- `vendor/stable-audio-3/docs/guides/prompting.md` (read): SFX prompts name the source, the action and the room; "Set a short duration"; the tag is `TrackType: SFX` (not added here, `tvai sfx` adds it).
- `vendor/ACE-Step-1.5/docs/en/Tutorial.md` (read): caption as style and timbre (tutorial section "About Caption"); line 700 BPM and key belong in parameters, not the caption.
- `vendor/ACE-Step-1.5/acestep/constants.py` lines 28 to 42: keyscale is major or minor only.
- `vendor/ACE-Step-1.5/acestep/genres_vocab.txt`: 2750 lines contain "arabic" (case-insensitive), including "Arabic deep house" (line 3463), "Arabic Maqam" (3316) and "Arabic maqam" (3627); 0 lines contain "hijaz".
- `docs/data/factory-catalogue.csv`: percussion and flute candidates named above (keyword search, not measured).
- Card measurements: `tools/research/agent_V_calibrate.py` on `PC Conga Old Head.wav` and `PC Tambourine Alu.wav`.

## Not checked

- No generation (`tvai sfx`, `tvai loop`, `tvai song`), no Stable Audio or ACE-Step run: the GPU is not approved for this agent. Every prompt and gate is static.
- No generated file was measured against any gate. The gates were not run on a real generated sound; only the two factory files were measured.
- The Krzyzaniak 2015 PDF could not be read (binary); no spectral figures for darbuka strokes were obtained.
- No measured source for riq, bendir, daf, zill or ney breath numbers. Those gate numbers are labelled inference.
- Spectral numbers for darbuka: none found in any fetched source. Doum and tek gates rest on the plan (section 8) and the conga calibration.
- The T6 key list is not in the plan (section 4); the keys above assume the T2 layout.
- `Euro Flute 03 D4` (plan slot 8) was not checked in the catalogue; `Cloud Flute` was seen in the catalogue, not measured.
- The pitch-profile tool was not run on any oud or ney file (none exists). The `poly` mode was not run.
- The Subtracks voice LEN per voice (the zill ring) is not checked against the writer (plan section 12).
- Hindsight ingestion (one document per sound) was attempted after this doc was written; its result is in the final report.

## Found, not fixed

1. **Doum centroid.** Plan section 8 says doum centroid below about 400 Hz. The calibration conga, a hand drum with an open tone, is at 1527 Hz. 400 Hz is probably too strict for a doum; this doc uses 150 to 900 Hz (inference). Plan not edited (`docs/arabian-dreams-plan.md` section 8).
2. **Doum decay unit.** Plan section 8 gives "decay 200 to 400 ms" with no level. This doc reads it as t30 (to -30 dB). If the plan means t60, the range is longer.
3. **Zill ring.** Plan section 8 says "tonal, ringing 1 to 2 s". The sagat figure (one to two seconds, a blog) describes the Egyptian one-hole cymbal; Western zills are said to ring three seconds or more. The sound to build should be named.
4. **Oud and loop caption.** Plan section 8 asks for "122 BPM" in the oud prompt. ACE-Step's tutorial says BPM belongs in the `bpm` parameter, not the caption (`vendor/ACE-Step-1.5/docs/en/Tutorial.md:700`). `tvai loop` already appends ", 122 BPM" (tvai.py:702), so repeating it would duplicate.
5. **Frame drum gate.** Plan section 8 gives "low boom under 200 Hz". Read as a centroid, that would reject a buzzing drum; this doc reads it as a fundamental (energy 60 to 200 Hz) and gives a centroid band (inference). The plan's wording is ambiguous.
6. **T6 keys.** The brief says "T6 keys 60 to 71" and the plan section 4 has no key list for T6. The T2 layout is assumed. Needs a decision.
7. **D minor keyscale.** D minor contains E and F naturals, both outside the Hijaz set on D (D Eb F# G A Bb C), and it lacks F#. The keyscale test with "D minor" will often fail the 85 % gate even when the melody is right. This is intended by the plan's test but worth knowing before the run. "G minor" (G A Bb C D Eb F) has one note outside the set, F, and no F#.
8. **Scratch folder.** The commands use `TVAI_OUT=$HOME/.cache/tvai-arabian`, outside the repo (CLAUDE.md asks for a scratch folder so experiments do not land in `out/`). The plan's `out/arabian-dreams/audition/` (section 9) is under `out/`. Check which one the user wants.
9. **Hindsight draft documents.** See the final report for what was ingested; the titles carry "draft".

