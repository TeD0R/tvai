# tvai Studio: the advanced UI (plan, 2026-12-11)

Goal (user, 2026-12-11): "plan more advanced UI, I can do everything". One local page where every `tvai` command can
be done, so the user rarely needs the terminal. Judged by the project goals: a playable result on the Tonverk sooner,
the device technique explained next to each action, room for the user's own ideas.

## Working decisions (dated 2026-12-11; reverse by telling me)

1. "Everything" means every `tvai` subcommand (18 today) gets a panel, or a stated reason why not (section 4). Chosen
   because it is checkable; the alternative (a DAW-like editor) has no end.
2. Grow `tools/arrange_ui.py` into a small server (`tools/studio/`), standard library only like today, 127.0.0.1 only,
   every POST keeps the `X-Tvai` header guard. Frontend stays plain HTML, CSS and JS in files, no build step.
3. Each command stays in `tvai.py`; the UI calls the same functions as jobs, so CLI and UI never diverge.
4. The old Build (`arrange-pattern`, one pattern copy per section) is rejected (memory `new-patterns-leave-mine`,
   HANDOVER 53). Until song rows are decoded the Build button is labelled "Legacy: pattern copies" and hidden behind
   "Advanced"; the grid still saves plans.

## Working decisions (dated 2026-12-12)

1. Arrange builds song rows (`tvai song-rows`), now that the writer exists. The pattern-copy build sits under
   "Advanced". The rows are not yet confirmed by a LOAD on the device, and the page says so. Reverse: the LOAD fails.
2. Section 8, question 2: all panels are built. Question 3: this PC only (127.0.0.1). Reverse: ask for the Mac.
3. No "Copy to card" button in Build (section 4 asked for one; section 3 says only `push` writes to the card).
   The page lists the manual steps. Least destructive; reverse: ask for the button, with a dry run.
4. Every page command starts as `python3 tools/arrange_ui.py`, also as `tvai studio` and `tvai ui <project>`.
   Panel contract: `tools/studio/static/studio.js` (header comment).
5. No file drop in Library prep: the page takes file paths. Reverse: add an upload route.

## 1. Blocker first: song rows (done 2026-12-12, device LOAD still open)

No backup holds a song, so rows cannot be written. Order:

1. User, on the device: in CONFIDENT TRANSITION use SONG, an empty slot, CREATE ROWS FROM CHAIN (manual 10.11.2), or
   build the SONG TEST (`docs/device-tests.md` part C). SAVE, disk mode.
2. Us: `tvai backup`, then `tools/tvproj_dump.py <copy> /project/data/songs/`, decode in
   `docs/tonverk-project-format.md` (packed layout, OS 1.5.0).
3. Us: `tvai song-rows <backup> <plan>` writes a new project folder: PTN = the source pattern on every row, ROW LENGTH
   from `bars` (2 to 1024 steps, manual p. 47 to 49), ROW MUTE from `play` and `drop`, LABEL, PLAY COUNT, TEMPO.
   The user's pattern stays byte-identical (test). `tvproj_check` PASS before anything is offered for the card.
4. The page's Build then calls `song-rows`.

Until step 1 happens, panels that need rows are built and tested against synthetic data only, and say so.

## 2. Architecture

- Jobs: `POST /api/job {cmd, args}` runs a command in a subprocess queue; `GET /api/job/<id>` streams the log
  (server-sent events). One GPU job at a time (Stable Audio, ACE-Step, stems share the 8 GB card); CPU jobs
  (backup, review, prep) run alongside. A job can be cancelled; the page survives a restart (jobs listed from
  `out/studio-jobs.jsonl`).
- Every job panel shows: the exact CLI line (copyable, fish syntax), a time estimate (song about 95 s, stems about
  6 min, batch of four sounds about 9 s), then the log, then the result files with audition buttons.
- Dry-run first: any action that writes outside the repo shows its dry run, then asks.

## 3. Guards the server enforces (each an endpoint check, each with a test)

- Nothing writes under `/run/media` except `push`; `push` only adds, skips existing files, shows the dry-run path
  list first and needs a typed confirm of the target folder. Nothing in the UI unmounts, ejects or powers off the
  card; a note says "eject it yourself".
- Projects are read from local backups only; writes go to `out-projects/<new name>`; an existing folder is never
  replaced (409, as now).
- `tvproj_check` PASS gate: "Copy to card" is disabled until it passes, and the copy is always a new folder.
- Experiments use `TVAI_OUT`; the UI offers "Scratch" vs "Library" for generation, default Scratch.
- ElevenLabs: shows a credit estimate and needs a click before each batch; never stores a token.
- Song captions: checked live against the rules (no sad words, keyword prefix, under about 190 tokens, short
  reverb wording); a failed check warns and explains, the user can override.
- Lyrics: banned stock phrases flagged (memory `lyrics-banned-phrases`).
- Path inputs are resolved and must sit inside the repo, `backups/`, or `/mnt/Storage/Music/Music` (read only).

## 4. Panels (checklist: every command has a home)

Navigation is a leading sidebar, top level only: Card, Pattern, Arrange, Build, Library, Make, Jobs.

| Panel | Commands | What the page does |
|---|---|---|
| Card | `backup`, `push` | Card status; Backup button with byte-check result; project list, last saved first, song-row flag; Push: dry run, new-path list, typed confirm. |
| Pattern | `pattern`, `review`, `sync-track` | Track table with roles and sounds; review findings with technique and source (each finding explains the device technique); sync-track: pick track, source pattern, parts (src, fx1, fx2, lfo, mix), writes a new copy. |
| Arrange | `ui` (today), future `song-rows` | The sections by tracks grid (kept), plus a row sheet view: one row per section with PTN, LENGTH, PLAY COUNT, TEMPO, MUTE, LABEL. Suggest from a reference with the reference's arrangement drawn as a bar-by-bar heat strip next to it. Undo and redo. A "device sheet" button prints the rows as a table for entering by hand until writing works. |
| Build | `project`, `arrange`, `arrange-pattern` (legacy) | Spec editor (TOML with validation from `docs/project-spec.md`), sound-sheet and arrange stages, `tvproj_check` result, sound table of every change (user rule: report each change with a sound table), then "Copy to card as new folder" with a dry run. |
| Library | `list`, `tag`, `prep` (oneshot, loop, song) | Table of `library.csv` with filter and inline tag edit (role, style, energy, status, note); waveform and play; prep a dropped file with the right kind and BPM. |
| Make | `sfx`, `loop`, `kit`, `song` (`--eval`, `--preset`, `--ace`), `stems`, `vocal-chops` | One form per command with the CLI defaults; song form starts in eval mode (user rule 2026-11-05) with the preset picker (`specs/song/*.toml`); stems only on approved takes; a kit builder with eight slots in the factory order (Kick, Snare, Tom, Clap, Rim, ClosedHat, OpenHat, Cymbal). |
| Jobs | all | Queue, logs, cancel, results. |

Extras that serve the goals (after the checklist is covered): a bar-by-bar compare of two references; a "what does
this row do" tooltip quoting the manual page; "ideas" box that stores the user's own notes per section (their
creativity, not ours).

Not in the UI, with reasons: ejecting or unmounting the card (user rule); the device's own SAVE, LOAD and disk mode
(device only, shown as a numbered checklist on the Card panel); installing models or `uv sync` (needs approval).

## 5. Phases (each ends green, committed by path, tests listed)

Waves for a fresh session (`/fan-out-subs`; agents default to haiku-5-5 at medium effort unless the user says
otherwise; each unit writes only its own files):

- **Wave 0 (done 2026-12-11, inline):** refactor `arrange_ui.py` into `tools/studio/server.py` (routes, guard, job
  runner) with the page split into files. Check: existing `tests/check_arrangement.py` and a new
  `tests/check_studio_guards.py` pass; the page behaves as before.
- **Waves 1 to 3 (built 2026-12-12):** all seven panels, song rows in Arrange, `tvai studio`, `Makefile`. Open:
  the user's LOAD of a song-rows project; a real push and backup from the page (no card was connected); no job was
  run on the GPU from the page. Not built: the ideas box, the manual tooltips, the compare of two references and the
  bar-by-bar heat strip (a strip of the reference's parts instead).
- **Wave 1 (independent units, the plan as written):** (a) Card panel; (b) Pattern panel; (c) Library panel; (d) Jobs panel and SSE log.
  Check per unit: its endpoint test plus a screenshot set.
- **Wave 2:** (e) Make forms; (f) Build panel and spec editor; (g) Arrange row sheet. Depends on wave 0 and 1d.
- **Wave 3 (blocked on section 1):** song-rows writer, then wire Build. Check: user pattern byte-identical, `tvproj_check`
  PASS, the user LOADs it on the device.

## 6. UI quality (Apple HIG, user rule)

- Run the `apple-hig` skill before writing UI code and again before reporting.
- Standard controls first: sidebar navigation, segmented control for views, sheets for confirms (Cancel leading,
  verb button trailing, never a destructive default; push and delete-type actions use a typed confirm), progress in
  the button for slow actions, undo preferred to alerts.
- Dense desktop table cells keep a 32 px hit floor (say so in the report); touch is not a target (local desktop tool).
- Tokens for light and dark through `prefers-color-scheme`, no toggle; system font; contrast 4.5:1; full keyboard use
  with visible focus; `prefers-reduced-motion` respected; status never by colour alone.
- Screenshots saved to `~/.cache/screenshots/tonverk-ai/` (never committed): each panel, desktop and narrow, light
  and dark, plus an accessibility-tree snapshot per panel and a 200% text pass on Arrange, Make and Build.
- Real project data in screenshots stays out of the repo.

## 7. Tests

`tests/check_studio_guards.py` (path escape, `/run/media` writes, missing `X-Tvai`, push overwrite, existing folder,
one GPU job at a time), one endpoint test per panel on synthetic data, the existing arrangement tests, and
`vendor/rocksdb/.venv/bin/python tests/check_tvproj.py` after any `tools/tvproj.py` change.

## 8. Open questions for the user (first reply of the build session)

1. Will you make the song-rows device round (section 1)? Without it Wave 3 stays blocked.
2. Which panel first: Card and Pattern (safe, read-mostly) or Make (generation forms)? Default: Card, Pattern, Jobs.
3. Should the page run only on this PC, or also be reachable from your MacBook on the same network (a risk: push)?
   Default: this PC only.
