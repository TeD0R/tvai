# tvai: Elektron Tonverk workflow automation with AI

## Goals

What this project is for:
- Elektron Tonverk workflow automation: projects, patterns, kits and samples written straight to the card.
- AI-assisted song and pattern arrangement.
- AI sample generation and full song generation.
- Stem splitting and composition from the stems.

What it should bring:
- Faster song production.
- Faster learning.
- Inspiring creativity.
- Inspiration.

`tvai.py` generates one-shots, tempo-locked loops and full songs with local models, cleans them up for the
Tonverk (48 kHz / 24-bit WAV, peak -1 dBFS, mono when L = R), splits songs into stems and copies the results to
the SD card. The scripts in `tools/` read and write Tonverk projects (see "Projects" below).

## Tonverk handbook

https://ted0r.github.io/tvai/ is an unofficial handbook for learning the Tonverk: first week, instruments, techno
patterns you can play in the page, stabs and pads, atmosphere and compression. It is one file, `site/index.html`, and is
published from `main` by `.github/workflows/pages.yml`. Corrections are welcome as issues or pull requests; give the
manual page where you can.

## Status, licence and disclaimers

- Licence: MIT (`LICENSE`). Third-party code and models you install under `vendor/` keep their own licences.
- Not affiliated with, endorsed by or supported by Elektron Music Machines. "Tonverk" and "Elektron" are their
  trademarks. The Tonverk manual is Elektron's copyright and is not included: see `references/manual/README.md`.
- Models are not included. Stable Audio 3 is gated on Hugging Face: you accept its licence yourself (Setup, step 3).
  ACE-Step 1.5 and the separation models have their own terms; read them before you publish anything you generate.
- Writing to the card can lose projects. Back up first, never replace a project folder the device holds, and
  read `docs/tonverk-project-format.md` for what is and is not decoded. Use at your own risk.
- Paths such as `/run/media/USER/Tonverk` stand for your own user name and mount point.
- Folders `out/`, `backups/` and `vendor/` are local only and git-ignored. `docs/data/factory-catalogue.csv` is
  built from your own card with `tools/factory_catalogue.py`.
- Contributing: `CONTRIBUTING.md`.

## The page and the Makefile

    make studio        # tvai Studio: every command as a form, at http://127.0.0.1:8765
    make               # list the other targets (backup, review, push-dry, test)

The page runs on this computer only. It reads projects from local copies under `backups/card` and `out-projects`
(both stay on this computer and are not in the repository),
and only its Card panel can write to the card (`push`: dry run first, then a typed confirm). It never ejects the
card. Plan and decisions: `docs/ui-plan.md`.

## Setup (once)

Linux only for now: the card is found with `lsblk` and mounted with `udisksctl`. Install what you need; step 1 is
enough for `prep`, `kit` from your own files, `backup` and the page. Run every command from the repository root.

1. Basics: git, Python 3.11 or newer with numpy, ffmpeg built with soxr, the `rubberband` command and udisks2, all
   from your distribution. Steps 2 to 5 also need [uv](https://docs.astral.sh/uv/).

       git clone https://github.com/TeD0R/tvai
       cd tvai

2. Projects (read, review, arrange, repair mutes): `rocksdict` in its own environment.

       uv venv --python 3.12 vendor/rocksdb/.venv
       uv pip install --python vendor/rocksdb/.venv/bin/python rocksdict

3. Samples and loops (`sfx`, `loop`, `kit` from a style): Stable Audio 3, NVIDIA GPU.

       git clone https://github.com/Stability-AI/stable-audio-3 vendor/stable-audio-3
       uv sync --project vendor/stable-audio-3 --python 3.12

   On Hugging Face, log in and accept the licence on
   https://huggingface.co/stabilityai/stable-audio-3-small-sfx and
   https://huggingface.co/stabilityai/stable-audio-3-small-music,
   then run `uvx hf auth login` and paste a read token.
4. Stems, downbeats and reference analysis (`stems`, `prep song`): Beat This! and python-audio-separator. Without it
   `prep song` falls back to a rougher guess of the first beat of the bar.

       uv venv --python 3.12 vendor/analysis/.venv
       uv pip install --python vendor/analysis/.venv/bin/python beat-this "audio-separator[gpu]" audioread

5. Full songs (`song`): ACE-Step 1.5, NVIDIA GPU with 8 GB or more. The models are about 10 GB.

       git clone https://github.com/ace-step/ACE-Step-1.5 vendor/ACE-Step-1.5
       uv sync --project vendor/ACE-Step-1.5 --python 3.12

Versions in use here (2026-12-19): stable-audio-3 at `5f5e6ac`, ACE-Step-1.5 at `ca1e85f`, rocksdict 0.3.29,
beat-this 1.1.0, audio-separator 0.48.0. If a newer one breaks something, check out or pin these.

Check the result with `make test`: it names every test it skips and what that test needs.

## Use

    python3 tvai.py sfx  "A classic recording of 14-inch hi-hats played tightly closed, very fast decay" -n 4
    python3 tvai.py sfx  "dark underground tunnel drone with distant metal" --texture --dur 20
    python3 tvai.py loop "TrackType: Instrument. Deep dub techno chord stab, tape delay, no drums" --bpm 126 --bars 2
    python3 tvai.py kit  "Dub Kit 2" --style "dub techno, analog drum machine,"
    python3 tvai.py kit  "My Kit" k.wav s.wav t.wav c.wav r.wav ch.wav oh.wav cy.wav
    python3 tvai.py prep oneshot ~/Downloads/*.wav           # any audio file (--whole keeps all of it)
    python3 tvai.py prep loop --bpm 133 --bars 4 some-loop.wav
    python3 tvai.py prep song --bpm 122 --key "A minor" downloaded-song.mp3   # full song -> 8-bar sections
    python3 tvai.py song "Arabic deep house, ..." --bpm 122 --key "A minor" --lyrics lyrics/ya-leil-arabic-deep-house.txt
    python3 tvai.py push --dry-run                           # then without --dry-run

Output: `out/<date>/oneshots`, `textures`, `loops`, `kits/<name>`; raw model output in `raw`.
Every file is logged with prompt and seed in `out/log.jsonl`.

`push` needs the Tonverk in SETTINGS > USB DISK MODE (playback stops). Singles go to
`User/Single Samples/AI/<date>/`, kits to `User/Drum Sets/AI/<name>/`. It never overwrites,
because projects that use a sample lose it when it is moved or replaced (manual p. 75).
It never unmounts the card either: eject it yourself, then press [NO] on the Tonverk.

## Library (pick before you push)

`out/library.csv` has one row per file: id, kind, role, style, BPM, key, Camelot, energy, status.
`list` adds rows for new files by itself; tags are never overwritten. New rows start as `candidate`.

    python3 tvai.py list --kind loop --role bass --bpm 120-126 --card-names
    python3 tvai.py tag 0042 0043 --status keep --energy 4
    python3 tvai.py tag 0044 --status reject --note "repeats the hit"
    python3 tvai.py push --keep --dry-run                    # then without --dry-run

`push --keep` copies only rows marked `keep`, to short names that sort by role, BPM and key:
`User/Single Samples/AI/Library/<role>/<role>_<bpm>_<camelot>_<style><id>.wav` (for example
`Library/chord/chord_122_08A_dub0001.wav`), and songs with their sections and stems to
`AI/Songs/<song>/`. The card path is written back into the row.

## Prompting (Stable Audio 3 small)

- Describe the source, how it is struck and the room, as in
  `vendor/stable-audio-3/docs/guides/prompting.md`. "deep techno kick drum" gave a whole groove;
  "a deep electronic kick drum from an analog drum machine, recorded dry, ..." gave single kicks.
- `sfx` adds `TrackType: SFX.` and "One single hit, then silence." itself. For loops, start the
  prompt with `TrackType: Instrument.` and the tool adds the BPM.
- Under about 3 s the model returns full-scale noise or a misplaced hit, so `sfx` always
  generates at least 3 s and trims afterwards.
- The model often repeats a hit inside one clip. One-shot mode splits at every attack (a rise of
  6 dB or more) and keeps the loudest hit, then cuts the tail 30 dB down (`--tail` changes it).

## Drum sets

`kit` writes a folder with eight WAVs and a `.eldrum` mapping in the same layout as the factory
drum sets (keys 60 62 64 65 67 69 71 72 = subtracks 1 to 8, one velocity layer). The manual does
not document this format; it was copied from `Elektron/Tonverk Factory Library/2-Drum Sets`.
Kit samples are always mono, and every WAV is written as plain PCM (format tag 1, `fmt` and
`data` chunks only), like the factory files: the first AI kit (stereo, WAVE_FORMAT_EXTENSIBLE)
failed to load on Subtracks.

## How loops are locked

The Tonverk has no time-stretch, so a loop must already be at the project tempo and an exact
number of bars long. `prep loop` measures the tempo within 12% of `--bpm` (so state the BPM in
the prompt), stretches with Rubber Band R3, finds the first kick from the low band, snaps to the
attack and cuts exactly `bars * 4 * 60 / bpm * 48000` samples. On the Tonverk, trig it on the
first step of every loop length.

## Subtrack mutes that stop working after a reload

On some Subtracks tracks, muting one subtrack does nothing after SAVE and a reload, while muting the whole track
still works. The affected tracks have the flag `note_mutes_enabled` off in the project
(`docs/tonverk-project-format.md`, "Subtrack mutes flag"). Needs Setup steps 1 and 2. With the Tonverk in
SETTINGS > USB DISK MODE:

    python3 tvai.py backup                                            # copies User/Projects to backups/card/<backup>
    vendor/rocksdb/.venv/bin/python tools/tvproj_fix_mutes.py check backups/card/<backup>/*
    vendor/rocksdb/.venv/bin/python tools/tvproj_fix_mutes.py fix backups/card/<backup>/"MY PROJECT" out-projects/"MY PROJECT MFIX"

`check` lists the tracks with the flag off. `fix` writes a repaired copy to a new folder and changes nothing else.
Keep the new name to 24 characters. Copy that folder to `User/Projects/` next to the original, eject the card and LOAD the copy. Confirmed on one
Tonverk with OS 1.5.0.

## Projects (RocksDB folders on the card)

The Tonverk keeps each project as a RocksDB folder in `User/Projects/`. The tools work only on local copies:

    vendor/rocksdb/.venv/bin/python tools/tvproj_readback.py <copy>          # settings, routing, FX, trigs per pattern
    vendor/rocksdb/.venv/bin/python tools/tvproj_diff.py <copy a> <copy b>   # key diff of two copies
    vendor/rocksdb/.venv/bin/python tools/tvproj_check.py <copy> backups/card/User-Projects-2026-11-01/* backups/card/*-device-*
    python3 tools/tvproj_render.py <copy> <out dir>                          # offline render and mix measurements
    vendor/rocksdb/.venv/bin/python tools/ai_techno_demo.py <saved copy> <new dir>

`tvai project`, below, writes the OS 1.4.x format only: a build in that format did not work on OS 1.5.0. Its default
template is not in this repository, so give `--template` a backup of a project you saved on the device.

To write a new project from a spec (format: `docs/project-spec.md`; example: `specs/ai_techno_demo.toml`):

    python3 tvai.py project specs/my_song.toml                # -> out-projects/<name> SOUND (sound sheet), then tvproj_check
    python3 tvai.py project specs/my_song.toml --stage song   # -> out-projects/<name>, every section at once
    python3 tvai.py project specs/my_song.toml --out out-projects/"MY SONG 2" --template <device-made copy>

Since 2026-11-03 the default is the sound sheet (see below): new projects start as one full pattern on A01, and the
song is arranged from the user's saved sheet.

It starts from a local copy of a device-made project (default DELICATE PLAIN), never touches the card, refuses an
existing folder and prints `Ready` only when the check passes. Copy the folder to `User/Projects/` as a new folder
and LOAD it. Regression test of the writer: `vendor/rocksdb/.venv/bin/python tests/check_tvproj.py`.

The Tonverk keeps a separate copy of every track's sound in each pattern (manual section 9, p. 33), so a new
kick in A03 is not in A01. The way round it is to shape the sounds before arranging, in two stages
(`docs/arrangement-plan.md`, "Sound first, then arrange"):

    python3 tvai.py project specs/dub_techno_01.toml                  # -> out-projects/DUB TECHNO 01 SOUND
    # on the device: LOAD it, shape every sound (ATT, FX, filter, levels, sends, compressors), SAVE; then disk mode
    python3 tvai.py arrange backups/card/<backup>/"DUB TECHNO 01 SOUND" specs/dub_techno_01.toml   # -> DUB TECHNO 01 ARR

The sound sheet is one pattern, A01, where every track of the song plays. `arrange` gives every section pattern
that saved A01 kit unchanged. A section that plays a track's full part (the same trigs as the sheet) gets your
saved A01 track, edits and locks included; a section variant gets the spec's trigs (`--trigs spec`: always the
spec's). The spec's per-section LEV, sends, named pages and insert FX are listed and skipped unless the spec
says `override = true`. Tests: `tests/check_tvproj_stage.py`,
`tests/check_tvproj_arrange.py`. Once song rows are decoded, `arrange` will write one pattern with song rows
instead, so a later tweak is a tweak everywhere.

### A pattern you made on the device, into a song (2026-12-11)

For a pattern you built and perfected on the Tonverk itself (no spec behind it). SAVE, turn on disk mode, and
back up every project in one step. It copies `User/Projects` to a new `backups/card/User-Projects-<date-time>`
folder, byte-checks it, lists the projects with the one you saved last on top, says which ones hold song rows,
and prints the next two commands. The card stays mounted; you eject it.

    python3 tvai.py backup

Then open the arrangement page:

    python3 tvai.py ui backups/card/<backup>/"MY PROJECT"              # http://127.0.0.1:8765/ ; --pattern B03 for another pattern

Before arranging, a review of the pattern: routing, the kick sidechain on the bass bus, dry kick and bass,
ghost hats, choke groups and the mix compressor, each with the technique and its source:

    python3 tvai.py review backups/card/<backup>/"MY PROJECT" --out review.md

The page lists your pattern (tracks, sounds, roles, the first bar of trigs) and lays the song out as sections by
tracks. Press a cell to turn a track, or one drum-set voice, on or off in a section. "Suggest" fills the sections
from a reference track (the user's Techno roll tracks, analysed into `docs/data/ref-arrangements/`): where the
kick, bass, hats and music play in that track decides which of your tracks play in each section. It is a draft:
change it freely; Undo (Ctrl+Z) takes back each change. "Save Plan" writes `specs/arrange/<project> <pattern>.toml`;
"Build Project" writes `out-projects/<name>` and checks it. Then back up `User/Projects`, copy the folder to the
card as a NEW folder, LOAD it and play the chain printed in `<name>.plan.json` (TRANSITION Sequential).

The same without the page:

    python3 tvai.py pattern backups/card/<backup>/"MY PROJECT" --json pattern.json        # what the pattern holds
    python3 tools/arrangement.py suggest pattern.json "docs/data/ref-arrangements/<track>.json" --out plan.toml
    python3 tvai.py arrange-pattern backups/card/<backup>/"MY PROJECT" plan.toml           # -> out-projects/<name>
    python3 tools/arrangement.py analyse <audio files>                                     # add more references

Each section becomes a copy of your pattern (A02, A03, ... after A01) with the silent tracks emptied, so your
sounds, locks and track lengths carry over exactly. Tweaks after that are per pattern again (the Tonverk keeps a
copy per pattern); once song rows are decoded, the same plan will become song rows over your one pattern. Plan
format: `docs/project-spec.md`, "Arrangement plan from one pattern". Tests: `tests/check_tvproj_arrange_pattern.py`,
`tests/check_arrangement.py`.

For a project that already has one pattern per section: shape the sound once on the device, SAVE, back the
project up in disk mode, then:

    python3 tvai.py sync-track backups/card/<backup>/AI_TECHNO_DEMO --track 1 --from A03            # to every other pattern
    python3 tvai.py sync-track <backup copy> --track 1 --from A03 --to A01 A02 --with-mix          # only some, with level and sends
    python3 tvai.py sync-track <backup copy> --track 1 --from A03 --only fx1                       # only insert FX 1, rest stays

It copies the whole preset (SRC, FLTR, AMP, both insert FX, MOD) into a new folder `out-projects/<name> SYNC T<n>`
and runs `tvproj_check`. `--only` copies just the named parts (`src`, `fx1`, `fx2`, `lfo`, `mix`; buses `fx1`,
`fx2`, `mix`) and leaves the rest of each pattern's sound alone. FLTR and AMP cannot be picked alone yet (not decoded).
LEV, ROUT and send levels stay per pattern unless you give `--with-mix`; trigs and
sample locks are never touched. To swap only the sample of a sound everywhere without the computer, use the
Sample Pool on the device instead: FUNC + SAMPLING, SAMPLE BANKS, highlight the sample, RIGHT, REPLACE
(manual 6.13.2, p. 27); it changes every pattern that uses that sample (confirmed 2026-11-02). Test: `vendor/rocksdb/.venv/bin/python tests/check_tvproj_sync.py`.

`tvproj_check.py` must print `RESULT PASS` before a copy goes to the card: a missing key makes the Tonverk refuse
the whole project as corrupt. Never replace a project the device holds in memory and then press SAVE: SAVE writes
the old project back. The working demo project is `AI_TECHNO_DEMO`; its sheet and update round are in
`docs/ai-techno-demo.md`, the format notes in `docs/tonverk-project-format.md`.
