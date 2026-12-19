# Arrangement plan: how tvai builds a song on the Tonverk (2026-11-01)

Sources: the manual (`references/manual/tonverk-manual-os1.4.0.txt`: 5.2.2 SONGS, 5.2.3 PATTERNS, 10.1.3 CHAINS, 10.1.4 TRANSITION MODE, 10.9 PAGE SETUP, 10.11 SONG MODE, 10.12 PERFORM MODE), the handbook (`/mnt/Storage/tonverk/tonverk-handbook.html`, "Make it an arrangement" and "What bites beginners"), and the project format notes (`docs/tonverk-project-format.md`).

## What the Tonverk offers

- A **pattern** holds the trigs, the preset on every track (its kit), BPM, length, swing and the pattern mutes. 128 patterns per project, in 8 banks of 16 (p. 19).
- A **chain** plays up to 64 patterns in order. It works only in SEQUENTIAL transition mode and is lost when you build a new chain, select a pattern or a song, or switch off (p. 38 to 39). It cannot be saved.
- A **song** is up to 99 rows. Each row has a label, a pattern, a play count, a length in steps (2 to 1024), a tempo and track mutes. There are 16 songs per project, and the END row loops or stops (p. 47 to 49). Songs save with the project.
- **Live control** without a song: switch patterns (SEQUENTIAL waits for the end of the pattern; DIRECT JUMP, DIRECT START and TEMP JUMP switch at once), mute tracks and subtracks, hold FILL, and tweak in PERFORM mode, which is discarded on exit (p. 31 to 32, 39, 46, 49).

## Three ways to arrange, and what they cost

| Way | How it plays | Pros | Cons |
|---|---|---|---|
| A. Song mode | Song 1 plays the section patterns in rows, each with a play count | Hands-free and repeatable; plays a whole track for the Recorder in one take (p. 72); row mutes and row lengths give variation without extra patterns; saved with the project | Song row storage not yet decoded (no project on the card has a song); less room to improvise; row editing on the device is slow |
| B. Patterns per section, played live | One pattern per section in bank order; you move on by hand (SEQUENTIAL) or with a chain | Needs nothing new: patterns and trigs are already written correctly; the most live way, and how many Elektron users perform; you choose how long each section lasts | Chains are not saved; you count the bars yourself; every performance differs |
| C. Few patterns, arranged by mutes | One full pattern; sections come from muting and unmuting tracks and subtracks, plus FILL | Least data; mutes are the classic techno move; very live | No fixed structure; global and pattern mutes behave differently (p. 32); hard to repeat; the writer cannot express it beyond the start state |

## Sound first, then arrange (plan, 2026-11-02; replaces the recommendation below)

**Problem.** Each pattern holds its own copy of every track's preset (manual section 9, p. 33). With one pattern per section, a small change such as the kick's ATT or an FX1 setting has to be made in every pattern. The user rejected both workarounds for small changes: copy and paste on the device, and a USB DISK MODE round with `tvai sync-track`.

**Principle.** A sound lives in one kit. Sections differ only by what is not stored in the kit: trigs, mutes, row lengths and trig conditions.

### Working decision (user, 2026-11-03): every new project starts as a sound sheet
- New projects are sound design first: `tvai project <spec>` now writes only A01, the full pattern where every part
  plays (`--stage sound` is the default; `--stage song` writes all sections at once).
- The user inspects A01 on the device and changes sounds, FX, levels and also the pattern itself, then SAVEs.
- Only then is it rearranged into a song: `tvai arrange <backup of the saved sheet> <spec>`.
- Why: a sound tweak after arranging is per pattern (manual p. 33), so shaping first saves copy and paste.
- Pattern edits carry over (2026-11-03, `tvai arrange --trigs sheet`, the default): a section track whose spec
  trigs and length equal the ones the sheet was built from takes the saved A01 track as it is (trigs, velocities,
  p-locks, conditions, length). Since 2026-11-03 (later) a section variant (break rhythm, sparser hats) is the
  spec's difference from the sheet's part, applied to the saved A01 track, so A01 edits reach every section
  (`docs/project-spec.md`, "Two stages"). `sheet = false` on an entry, or `--trigs spec`, ignores A01's trigs.
- Working decision (2026-11-03): trigs the user added in A01 go into every section that plays the track,
  variants included, because the variant only says what to drop or add relative to the sheet. Reverse it (keep
  user additions out of variants, or only in variants that share a trig with the sheet) if breaks come out too
  busy; until then `sheet = false` keeps a section exactly as the spec writes it.
- Reverse this decision if arranging from the spec proves slower than building the song at once.

### Stage 1: sound sheet (one pattern)
- `tvai project --stage sound <spec>` writes one pattern, A01, with every part of the song playing at once (each sound that appears anywhere), 64 steps, long samples on longer track lengths.
- The user tweaks anything on the device: ATT, FX, filter, levels, sends, bus and mix compressors. SAVE. No disk mode in this stage.

### Stage 2: arrange once (one disk-mode round)
- `tvai arrange <device save> <spec>` keeps the saved A01 kit exactly as the user left it (all 16 tracks) and adds only trigs, song rows and mutes.
- Target: **one pattern for the whole song**. Sections are song rows: pattern A01, ROW MUTE for tracks and subtracks, ROW LENGTH, play count (manual 10.11, p. 47). Variation inside a section comes from trig conditions: 1ST, A:B (a crash on 1:8), FILL (manual 10.10.2, p. 45).
- Track budget: 8 audio tracks. T2 Subtracks holds 8 percussion voices, so section-only parts (the build clap on every beat, the break's chord rhythm) get their own subtrack or track and are muted in the rows where they do not belong.
- Only when the material does not fit into 8 tracks does a second pattern appear (for example the break), cloned from the A01 kit. At most 2 or 3 patterns.
- The spec never overwrites the user's kit values. A per-section LEV, send, named page (`[amp]`, `[fltr]`, ...) or insert FX (`[fx1]`, `[fx2]`) from the spec needs `override = true` and is listed in the report.

### Stage 3: after arranging
- A tweak in the one pattern is a tweak everywhere. SAVE; no computer needed.
- For songs with a second or third pattern, `tvai sync-track --only <part>` stays as the rare fallback.

### What blocks it, in order
1. Song rows (the user's SONG TEST, HANDOVER item 25): row label, pattern, play count, length, tempo, track and subtrack mutes, END.
2. Trig conditions: 1ST, A:B and FILL on a few trigs, in the same test project (same disk-mode round).
3. Then build: spec v2 (`[[sections]]` with bars, mutes and pattern), `--stage sound`, `tvai arrange`, tests, and DUB TECHNO 01 redone as the first two-stage song.

### Built (2026-11-02)
- Stage 1: `tvai project <spec> --stage sound` (`tools/tvproj_build.py`, test `tests/check_tvproj_stage.py`). Deviation from the plan above: the pattern is the spec's length (16 steps) and each track keeps its own length (64 for the pad and rain), which plays the same in page mode Track and keeps the spec's trigs as written. DUB TECHNO 01 SOUND is on the card (2026-11-02), every track from A07 Main.
- Stage 2, fallback layout: `tvai arrange <saved sheet backup> <spec>` (`tools/tvproj_arrange.py`, test `tests/check_tvproj_arrange.py`). One pattern per section, each with the saved A01 kit; trigs from the spec; sound values only with `override`.
- Trig conditions: decoded read-only from 3,279 stored records (`docs/data/agent-J-trig-conditions.md`); not written yet.

### Until song rows are decoded
- Stage 1 already works with today's writer (one pattern from the spec).
- Stage 2 can fall back to the old layout: one pattern per section, each a clone of the tweaked A01 kit (the user's proposal, 2026-11-02). Tweaks made before arranging are kept; tweaks after it are per pattern again, which is why the song-row target replaces it once rows are decoded.
- Live, without a song: play A01 and arrange with mutes (way C above).

## Recommendation (2026-11-01, superseded by "Sound first, then arrange")

Write the project so that **B works on its own and A is added on top**, because both use the same patterns:

1. One pattern per section, in playing order in bank A (A01 intro to A08 outro), each section's tracks already muted or unmuted by its trigs (no reliance on mute state).
2. Song 1 lists those patterns with play counts, so [SONG] plays the whole track and [PTN] plus a trig key still lets you jump around live.
3. C stays available by hand: mutes and FILL work on any of the patterns.

Until the song rows are decoded, step 1 alone is a usable project.

## First project: simple, ordered techno

Rules for "simple, without chaos": one kick pattern all through, no trig conditions, no parameter locks, no probability, 16-step patterns (one bar), 4 to 6 elements, every change on a phrase boundary, each section adds or removes at most two elements.

- Tempo 128 BPM, key A minor. Factory tonal samples are mostly rooted on C (`docs/findings.md`), so trigs carry the pitch: A is note 57 for a sample rooted on C at note 60, assuming the factory tuning; the first test checks it by ear.
- Tracks (audio tracks 1 to 8). Changed on 2026-11-01 from one Subtracks drum track to eight Single Player tracks, so every element has its own track mute and the project does not wait on the `.eldrum` to sample-mapping work. Reverse by giving T1 a Subtracks mapping once `docs/data/agent-B-eldrum-mapping.md` confirms the format.

| Track | Machine | Sound (card-relative, from `docs/data/factory-catalogue.csv`) | Note | Part |
|---|---|---|---|---|
| T1 | Single Player | `BD Hybrid Bullet` (factory, synthetic kick) | 60 | four on the floor, steps 1 5 9 13 |
| T2 | Single Player | `CP Classic Bullet` (factory) | 60 | steps 5 and 13; every beat in the build |
| T3 | Single Player | `HH Hybrid Bullet closed` (factory) | 60 | offbeats 3 7 11 15; even sixteenths where the open hat plays |
| T4 | Single Player | `HH Hybrid Bullet open` (factory) | 60 | offbeats 3 7 11 15 in groove, peak and groove out |
| T5 | Single Player | `Polaroid Pulse` (factory bass, estimated C2) | 57 (A) | offbeats 3 7 11 15 |
| T6 | Single Player | `CHORD Ken` (Elektron Site Twin Shot pack, estimated A1) | 60 | one stab on step 1 |
| T7 | Single Player | `Tendril Am` (factory pad, 18.5 s) | 60 | one long note on step 1 in the break and the peak |
| T8 | Single Player | `Empty Factory` (factory soundscape); `FX Cinematic` riser in A05 only | 60 | step 1 of intro, groove in, break, build, outro |

- Sections (play counts are in bars; 152 bars at 128 BPM is about 4 minutes 45 seconds):

| Pattern | Section | Bars | Elements |
|---|---|---|---|
| A01 | Intro | 16 | kick, closed hat, texture |
| A02 | Groove in | 16 | + bass, + clap |
| A03 | Groove | 32 | + chord stab, + open hat |
| A04 | Break | 16 | no kick, no bass; pad, chord held, texture |
| A05 | Build | 8 | kick back, clap on every beat, closed hat, FX riser on T8 |
| A06 | Peak | 32 | everything, pad under the groove |
| A07 | Groove out | 16 | minus chord and pad |

Built by `tools/make_techno_simple.py <local template copy> <new local folder>` (2026-11-01). It clones the template, clears trigs and kit-0 machines on tracks 1 to 8, writes the pool, kit 0, copies kit 0 to kits 1 to 7 (kit 4 gets the riser on T8), and writes patterns A01 to A08 at 128 BPM, 16 steps. A plan file `<folder>.plan.json` lists the play counts in bars for each pattern; they are for you to play (or for song rows later), since the patterns themselves loop.
| A08 | Outro | 16 | kick, closed hat, texture |

## How it gets built (writer steps)

1. Song rows: one tiny device test, a copy of any project with song 1 holding two rows (A01 twice, A02 once). Until then, write patterns only.
2. `tools/tvproj.py`, a small library on top of rocksdict that opens a local copy only and writes: the sample pool (card-relative paths), the machine (node X04 parameter 0) and its sound (parameter 7: sample id or sample-mapping id), a sample mapping from a factory `.eldrum`, one kit per pattern, pattern metadata (BPM x 240, length 120 ticks per step), sequences per pattern and track, and later the song rows. Afterwards it deletes the newer OPTIONS file and `rocksdict-config.json`.
3. `tvai project --style techno-simple --bpm 128 --key Am --name <NEW NAME>`: picks sounds from the catalogue by role (seeded, so the choice can be repeated), writes the sections above into a copy of a blank template, and prints the choices. Dry run first; then copy to a new folder in `User/Projects/` only (never overwrite), after a backup of `User/Projects`.
4. You load it, play pattern by pattern, then the song, and fill in `docs/listening-protocol.md`.

## Open questions, checked only on the device

- Do untouched parameters default correctly when only parameters 0 and 7 are written for a new Single Player track? Projects store few parameters per node, which suggests they keep only the values that differ from the defaults, but this is UNCONFIRMED.
- Does each pattern need its own kit entry? Kit numbers match pattern numbers in your projects; UNCONFIRMED for empty patterns.
- The maximum pattern length (pages of 16 steps) is not stated in the sections read; 16-step patterns avoid the question for now.
- Machine number 5 points at a drum-set mapping in two of your projects, but which machine it is remains unknown. The writer uses only 0 (Single Player) and 2 (Subtracks).
