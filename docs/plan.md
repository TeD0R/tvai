# Plan after the research (one page, 2026-11-01)

From the five research files: `tonverk-file-matrix.md` (A), `composition-workflow.md` (B), `library-system.md` (C), `club-mono-mix.md` (D), `tonverk-project-files.md` (E). The card was not connected, so every card fact is still UNCONFIRMED. Nothing is built until you choose.

## 1. Route (Agent B)

- One route for all three purposes: **short building blocks**. Loops of 4 to 16 bars per role (drums, bass, chords, lead, vocal phrase), generated at the project tempo and key, arranged on the Tonverk in patterns and song rows. It fits the Tonverk (16-bar patterns, no time-stretch, sample locks) and makes about 20 files per style instead of 250 per song.
- Finished songs: **hybrid**. One generated song as a sketch, keep only the few sections that pass the checks and the listening sheet, your own Tonverk drums and bass on top, then record the arrangement with the Recorder from MAIN (manual p.72-73) as the finished file.
- Not now: generating the vocal and the instrumental separately and gluing them (ACE-Step's vocal "lego" failed four times; stretching to fix tempo costs audible quality).

## 2. What to make for the Tonverk (Agent A)

| Make | Machine | Status |
|---|---|---|
| Loops at project tempo, one-shots | Single Player, sample locks | `tvai` makes them |
| Drum set `.eldrum` plus 8 samples | Subtracks | `tvai` makes it; loading on the Tonverk not yet confirmed |
| Long held sounds (pads, vocal phrases) | Grainer | any sustained AI sound; best source length unknown |
| Wavetables `name_wt<N>.wav` | Wavefinder | not built; small tool, test on device |
| Track presets `.tvpst` | any track | best first experiment for "load ready-made" (Agent E) |
| Projects, patterns, songs written by `tvai` | | not feasible now (undocumented RocksDB) |
| MIDI | | AI cannot help (no MIDI import) |

Generate only for gaps: textures, vocal phrases, evolving pads, Arabic melodic material are the guesses; the factory library must be checked on the card first.

## 3. Library (Agent C)

- Local: `out/songs/<bpm>_<key>_<name>/` (master, sections, `stems/`), `out/kit/`, `out/loops/<role>/`, `out/textures/`, `out/wavetables/`, `out/raw/` (never pushed), `out/archive/`, plus `out/library.csv` with role, BPM, key, bars, energy, status.
- Names: `<role>_<bpm>_<camelot>_<id>.wav`, for example `bass_122_08A_wobble01.wav`; at most 28 characters (to test on the Tonverk).
- Card: new folders only, `User/Single Samples/AI/Songs/<song>/` and `User/Single Samples/AI/Library/<role>/`. The old `AI/2026-11-01/` stays until you delete it.
- Nothing goes to the card until you mark it `keep`. Budget proposal: 20 one-shots and 20 loops per style, 1 drum set per style.
- Your rule: all of today's AI output (654 files, about 5.2 GB in six folders) is an archive or removal candidate, except `raw/` and `log.jsonl`.

## 4. Sound (Agent D)

- Mono-safe chain: everything below 200 Hz mono (side high-pass), optional side cut above 4 kHz where hats cancel. Bass stems mono; drums, pads and vocal stereo.
- Checks to add to `tvai`: mono-sum loss under 1.5 LU, no band worse than -2 dB.
- The listening sheet `docs/listening-protocol.md` turns each thing you hear into a number.

## 5. Your choices

1. Route: building blocks for everything, hybrid for finished songs? (recommended: yes)
2. Loudness target: keep -10 LUFS for loops and songs, or move to Agent D's club target of -12 to -12.5 LUFS?
3. Budget: 20 one-shots and 20 loops per style, or other numbers?
4. Today's output: which (if any) of the songs or samples to keep; the rest goes to `archive/` locally. On the card, delete `AI/2026-11-01/` or leave it?
5. Preset experiment (Agent E): yes or no. Overlook (community project tool, licence unknown): yes or no.

## 6. Build order once you choose

1. End-to-end pipe test: one 8-bar loop through generation, prep, push to a new path, load on the Tonverk, place in a pattern; and the `.eldrum` load test. Needs the card.
2. Library layout, `library.csv`, `tvai list` and `tvai tag`; `push` learns the new card folders.
3. Migration of `out/` (dry run first, you confirm).
4. One test song by the chosen route (Agent B's one-hour plan, section 9).
5. Only then the audio fixes (true-peak check, mono chain, per-section master) on what survives.
