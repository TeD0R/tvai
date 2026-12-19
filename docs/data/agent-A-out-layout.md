# Agent A: generate commands write the new out/ layout

Status: DONE. Every section below was verified by the commands it names. Nothing is marked UNCONFIRMED.

Scope: `tvai.py` only. Backup taken first: `docs/data/tvai.py.bak-2026-11-01-layout`.
No generation was run, no model was loaded, nothing was installed.

## 1. Changes made to tvai.py

Only `tvai.py` was edited. `today()` (old line 609) is gone. Its callers now use the helpers added at lines 617-650:

- `batch()`, `raw_dir()`: `out/raw/<YYYY-MM-DD>/`. The batch name is the date, as the 2026-11-01 migration did (`raw/2026-11-01/`).
- `song_dir(stem)`: `out/songs/<stem>/`. The stem keeps its `_NN` index, as the migrated folders do (`songs/122_Am_ya-leil_01/`).
- `drumset_dir(name)`: `out/kit/drumsets/<kit name>/`.
- `oneshot_dir(role)`: `out/kit/oneshots/<role>/`, and `misc` when no role matches.
- `loop_dir(role)`: `out/loops/<role>/`, and `misc` when no role matches.
- `texture_dir()`: `out/textures/`, flat, as `docs/library-system.md` section 1 has it.
- `role_of(text, kind)`: the same guess as `lib_sync` (drum-only words first for loops, then `ROLE_WORDS`). It uses `guess_words`, so the folder and the library row agree.

Call sites changed:

| Command | Line | Before | After |
|---|---|---|---|
| all generation (`generate`) | 669 | `out/<date>/raw` | `raw_dir()` |
| `sfx` | 689 | `out/<date>/oneshots` or `textures` | `oneshot_dir(role_of(prompt))` or `texture_dir()` |
| `loop` | 703 | `out/<date>/loops` | `loop_dir(role_of(prompt))` |
| `prep song` | 717 | `out/<date>/songs` | `song_dir(stem)` |
| `prep oneshot` | 720 | `out/<date>/oneshots` | `oneshot_dir(role_of(file stem))` |
| `prep loop` | 723 | `out/<date>/loops` | `loop_dir(role_of(file stem))` |
| `song` | 750 | `out/<date>/raw/ace_*` | `raw_dir()/ace_*` |
| `song` | 782 | `out/<date>/songs` | `song_dir(stem)` |
| `stems` | 831 | `<date>/stems` (parent of parent) | `songs/<song>/stems/` (parent of the song file) |
| `stems` | 832 | `<date>/stems/work/<stem>` | `raw/<date>/stems-work/<stem>` (the migration moved it there) |
| `kit` | 906 | `out/<date>/kits/<name>` | `kit/drumsets/<name>` |

Also changed: the docstring example at line 10 (`tvai stems out/songs/<song>/<name>_full.wav`).

Not changed: the audio processing, `log()`, `lib_sync`, `cmd_list`, `cmd_tag`, `cmd_push`, the card code. Only the path expressions moved.

Decisions recorded here (no separate decisions file exists for tvai):
- The raw batch is the date of the run, as the migration did.
- Kit WAVs and the `.eldrum` go in one folder, `kit/drumsets/<name>/`, as the migration mapped `kits/` to `drumsets/`.
- Unknown roles go to `misc`, as the migration did.
- Reverse these by changing the helpers only.

Next: path probe (section 2).

## 2. Path probe

Script (scratch, not in the repo): `/tmp/claude-1000/tvai-probe/probe.py`. It imports `tvai` and calls only the helpers, with `TVAI_OUT=/tmp/claude-1000/tvai-probe/out`. Nothing is written. Exit 0. Output (paths shown relative to OUT; "today" is 2026-11-01):

```
sfx one-shot 'dry dub rim shot'    kit/oneshots/rim/dry-dub-rim-shot_01.wav
sfx texture                        textures/x.wav
loop 'dub groove'                  loops/drum/x.wav
loop 'warm minor chord pad'        loops/chord/x.wav
oneshot fallback misc              kit/oneshots/misc/x.wav
raw batch dir                      raw/2026-11-01/x_1.wav
song master                        songs/133_Am_ya-leil_01/133_Am_ya-leil_01_full.wav
song section                       songs/133_Am_ya-leil_01/133_Am_ya-leil_01_s01_bar001_8b.wav
stems (folder)                     songs/133_Am_ya-leil_01/stems/133_Am_ya-leil_01_vocals_full.wav
stems work (raw)                   raw/2026-11-01/stems-work/133_Am_ya-leil_01/x.wav
ace raw                            raw/2026-11-01/ace_name_1/x.wav
kit drumset folder                 kit/drumsets/Dub Kit 2/1_Kick_DubKit2.wav
prep oneshot 'Hat-Closed-01'       kit/oneshots/hat/x.wav
prep loop 'Kick Groove 16ths'      loops/drum/x.wav
```

Roles: `dub groove` gives `drum` (drum-only words first). `warm minor chord pad` gives `chord`. `ambient field recording` gives `misc`.

Limit of the probe: it checks the helpers, not the command bodies. The wiring at each call site is checked by reading the diff (section 1) and by the syntax check, not by running a command.

## 3. Test and CLI checks

- `python3 tests/check_prep.py` with `TVAI_OUT=/tmp/claude-1000/tvai-probe/out`: 4 of 4 lines printed `ok` (three loops at 0.4 to 2.4 ms off the grid, one one-shot), exit 0.
  - One run was made by mistake with `TVAI_OUT` set to an empty string. It printed the same 4 `ok` lines and exit 0. Nothing new appeared in the project folder. The rerun above is the one that counts.
- `python3 tvai.py list --help`: prints usage, exit 0.
- `python3 tvai.py push --help`: prints usage, exit 0.
- `python3 tvai.py --help`: exit 0.
- `ast.parse` on tvai.py: syntax ok.
- `grep today()`: no callers left.
- `out/` and the card were not touched. `list` was not run without `--help`, because it would write the real `out/library.csv`.

## 4. Not checked

- No generation, no model, no `uv run`, no install (the user stopped generation). So no real file was written by the new paths.
- `lib_sync` was not run on the new layout. Its fallback walk (line 1103) uses `"kits" in parts` to set kind `kit`, which does not match the new `drumsets` folder. The `log.jsonl` rows still carry kind `kit`, so only files without a log row are affected.
- `push` (date mode, `cmd_push`, near line 1257 to 1262 in the new file) still reads `out/<date>/`. After this change, plain `push` finds nothing for new generations. `push --keep` reads the manifest and is not affected. This is a consumer, outside the generate commands, so it was left alone.
- Role guesses use substring matches, so `hat` matches `chatter` and `tom` matches `bottom`. This is the existing `guess_words` behaviour, mirrored, not fixed.
- `tvai stems` on a file still under `out/<date>/` now writes `stems/` beside it, not in the date folder's parent. Nothing in the new layout does this.
- The `docs/`, `tools/`, `out/` and card files were not touched.

## Found, not fixed

- `cmd_push` date mode (line 1192, `out/<date>/` glob) cannot see files written to the new layout. Use `--keep`, or rewrite date mode in a separate change.
- `lib_sync` fallback (line 1103): drumset WAVs with no log row get no `kit` kind (`"kits"` check).
