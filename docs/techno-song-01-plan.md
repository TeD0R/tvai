# Techno song 01: plan (2026-12-16)

A new techno song on T1 to T8, arranged as song rows over one pattern (memory `new-patterns-leave-mine`), built
by route (b): the user makes an empty project on the device, we write samples, drum sets, A01 trigs and song rows
into a copy, and it goes to the card as a NEW folder (memory `tonverk-project-writing`). Track layout and the
send FX and bus FX recommendations follow memory `track-layout-standard` (2026-12-16). Status: plan, waiting on the
user (section 6). Nothing built.

## 1. Reference

Planetary Assault Systems, "Labyrinth" (`/mnt/Storage/Music/Music/Techno/`, read only). Chosen because:
- the user tagged it themselves in dee-jay: function roll, energy E9 (owner label, not the model's);
- it is loop techno that a groovebox can play: one pattern, elements muted in and out, a single short break;
- its parts are already measured: `docs/data/ref-arrangements/Planetary Assault Systems - Labyrinth.json`.

Measured: 137 BPM, 188 bars (5:31). Parts: intro 4, groove 28, 20, 30, break 4, drop 16, groove 24, 12, 18, 12,
12, outro 8. Per 4-bar block the spectral detector finds kick, bass, hats and music in almost every bar (kick drops
out only at bars 1 to 2, 83 to 85 and 155): the track changes inside the loop (filter, accents), not by stacking
parts. So the reference gives the tempo, the phrase lengths and the single short break; which tracks enter when is
our design, by techno convention, on an 8-bar grid.

Key: a chroma estimate on the reference is weak (best fits C# minor 0.39, F# minor 0.38, bass energy on G and
F#). Most factory tonal samples are rooted on C, so the proposal is C Dorian: root and fifth in the bass, sus and
fifth chords in the stab (no minor third held under the hook), so it stays hypnotic, not sad (memory
`no-sad-music`). To confirm with the user before building (CLAUDE.md, ACE-Step section rule on keys).

Alternatives if the user prefers: Phil Berg "Dārin" (142 BPM, roll E9, breaks at bars 107 and 131), Sepehr
"Genesis Domain" (130 BPM, roll E7, two 4-bar breaks with 16-bar drops).

## 2. Tracks (T1 to T8 only)

Samples from the factory library first (memory `factory-samples-first`), picked from
`docs/data/factory-catalogue.csv` and confirmed by measurement on the card (kick centroid near 200 Hz, bass root,
hat centroid near 11 kHz) before the build.

| Track | Machine | Role | Candidates (catalogue) | Length |
|---|---|---|---|---|
| T1 | Single Player | Kick, alone (SCS source) | factory kick, measured: short tail, centroid about 200 Hz | 16 |
| T2 | Single Player | Rolling bass, offbeat 16ths, C and G | `Basses/1-Hit/Neon Bloom` (C1, 6.1 s) or `Polaroid Pulse` (C2, 1.5 s) | 32 |
| T3 | Subtracks | Clap on 2 and 4, rim ghosts, snare roll for the drop | factory clap, rim, snare | 16 |
| T4 | Subtracks | Closed hat 16ths with accents, open hat offbeats (choke A), ride | factory closed, open hat, cymbal | 16 |
| T5 | Subtracks | Industrial percussion: metal hit, tom, shaker, noise crash | factory perc, tom, FX | 32 |
| T6 | Single Player | Dub chord stab, sent to the delay | `Chords/Freesia C 5th-ish` or `Itsachord Csus2` | 32 |
| T7 | Single Player | Hypnotic lead sequence (enters late, carries the drop) | `Phrases/2-Synthetic/Ramps C-dorian` cut short, or a short bass played high | 64 |
| T8 | Single Player | Drone bed for intro, break and outro | `Drones/Soft Hum 5th` (C2, 14 s) or `Tunnelvision` | 64 |

T9 to T16 get no trigs and no samples (they are buses, sends and the mix; their sequencers drive MIDI only).

## 3. Buses (T9 to T12), insert FX

Manual 4.2 and A.3: buses take every insert FX plus Steel Box, Supervoid and Warble.

| Bus | Groups | FX1 | FX2 | Why |
|---|---|---|---|---|
| Bus 1 (T9) | T3, T4, T5 drums | Compressor, slow attack, ratio 2, gentle | Low-pass Filter, open | Glue the percussion as one kit; the filter is a performance sweep for the build into the drop. |
| Bus 2 (T10) | T2 bass | Compressor, SCS = TRK1, fast attack, release to the beat, **MIX raised from 0 %** | Bypass | The kick ducks the bass, so kick and bass do not fight for 40 to 100 Hz (memory `mix-taste-low-end`). |
| Bus 3 (T11) | T6, T7, T8 music | Compressor, SCS = TRK1, light, MIX about 50 % | Panoramic Chorus, low depth | A light pump that breathes with the kick, and width for the music, away from the mono low end. |
| Bus 4 (T12) | free | Bypass | Bypass | Kept free for the user (a vocal or a resampled layer later). |

## 4. Send FX (T13 to T15)

Manual A.3: sends take Compressor, Daisy Delay, Filter Folder, Panoramic Chorus, Rumsklang, Saturator Delay,
Steel Box and Supervoid. Reverb kept short (memory `reverb-restraint`).

| Send | Machine | Starting point | Who sends | Why |
|---|---|---|---|---|
| Send 1 (T13) | Steel Box Reverb | short room, high-passed | T3 clap, T4 open hat, T5 perc, a little | A small room puts the drums in one space without washing the mix. |
| Send 2 (T14) | Saturator Delay (the default) | dotted 1/8, feedback moderate, high-passed | T6 stab (main), T7 lead (a little) | The classic dub techno stab echo; saturation keeps the repeats darker than the dry stab. |
| Send 3 (T15) | Supervoid Reverb | long hall, dark | T8 drone, T6 in the break only (by hand) | Space for the break and the intro; kept off the kick and bass. |

T16 mix FX: the user's mix compressor (memory `tonverk-project-defaults`).

Not decoded on OS 1.5.0: send levels, bus routing (ROUT), bus FX machines and the compressor block. These are
recommendations for the user to set on the device, unless a device save decodes them first.

## 5. Arrangement (song rows over A01)

176 bars at 137 BPM, about 5:08. Rows on an 8-bar grid, phrase lengths after the reference.

| Row | Section | Bars | Plays | Reference part |
|---|---|---|---|---|
| 1 | INTRO | 16 | T1 kick, T4 hats, T8 drone | intro 4 + groove start |
| 2 | BUILD | 16 | + T2 bass, T5 perc | groove 28 |
| 3 | GROOVE A | 32 | + T3 clap, T6 stab | groove 20 + 30 |
| 4 | GROOVE B | 16 | + T7 lead, T8 out | groove 30 end |
| 5 | BREAK | 8 | T6, T7, T8 only | break 4 (8 for the grid) |
| 6 | DROP | 16 | all | drop 16 |
| 7 | GROOVE C | 32 | all but T6 | groove 24 + 12 |
| 8 | GROOVE D | 24 | T1 to T6 | groove 18 |
| 9 | OUTRO | 16 | T1, T4, T8 | outro 8 |

Writer: `tools/tvsong.py` (`tvai song-rows`). Its row mutes and PLAY COUNT were never confirmed on the device
(CONFIDENT SONG was deleted before a LOAD report), so this project is also that test.

## 6. Waiting on the user

1. Yes or change: reference, key C Dorian, 137 BPM.
2. On the device: new project; TEMPO 137; machines T1 Single Player, T2 Single Player, T3 Subtracks, T4 Subtracks,
   T5 Subtracks, T6 Single Player, T7 Single Player, T8 Single Player; SCALE menu in PER TRACK mode, CHANGE 64,
   RESET INF; no trigs. SAVE, then USB DISK MODE.
3. Then we: back up, measure and pick the samples, write A01 and the song rows, `tvproj_check` PASS, copy as a NEW
   folder.
