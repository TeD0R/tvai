# Library system: grouping, naming, manifest, card layout and migration (draft)

Status: research draft by Agent C, 2026-11-01. Nothing has been moved, renamed, deleted or pushed. Migration rows are a dry run. Sections marked UNCONFIRMED need the card, which is not visible (see section 5).

Sources: `CLAUDE.md`, `HANDOVER.md` (Agent C brief and Additions 2 and 3), `out/log.jsonl` (60 lines), `tvai.py` (`push` at line 935, `find_card` at 911, `samples_dir` at 899, `gates` at 141, `true_peak` at 132), manual text `references/manual/tonverk-manual-os1.4.0.txt` (page numbers from the form-feed footers).

## Summary

- Layout: one purpose folder per kind of material under `out/` (songs, kit, loops, textures, instruments, wavetables), plus `raw/` (never pushed) and `archive/`. The card gets the same split under `User/Single Samples/AI/`, with `Songs/` and `Library/<role>/` next to the existing date folder.
- Names: `<role>_<bpm>_<key>_<id>.wav` for loops, `<role>_<id>.wav` for one-shots, lower case, fixed-width BPM and Camelot key, 28 characters or fewer per stem. The manual sets no file-name length limit, so 28 is a working limit to test on the Tonverk.
- Migration of the 654 files under `out/`: 50 keep (raw and logs), 280 keep candidate (the current v2 and v3 batches, user pick), 278 archive, 4 archive candidate, 42 remove candidate. Totals in section 7.
- Gates: clipping, noise-only, repeated hit and tempo are measurable. The current v2 files show a problem: the true-peak limit in `tvai.py` (-1 dBTP) is stricter than the -0.8 dBFS ceiling the prep code aims at, so all 20 v2 files fail it, and 4 of them go over 0 dBTP.
- Nothing is pushed until a file has status `keep` in the manifest.

## 1. Top-level split by purpose (local, `out/`): proposal

```
out/
  songs/<bpm>_<key>_<name>/          master <bpm>_<key>_<name>_full.wav, sections flat
                                     (<bpm>_<key>_<name>_sNN_barBBB_<L>b.wav), cues.txt,
                                     stems/ (drums, bass, other, vocals: full and sections)
  kit/oneshots/<role>/               one-shot hits by role (kick, snare, rim, hat, ...)
  kit/drumsets/<kit name>/           .eldrum plus 8 wav; keep the folder name, because the
                                     .eldrum refers to its samples by relative path
  loops/<role>/                      tempo-locked loops by role (drum, bass, chord, ...)
  textures/                          tex_<id>.wav, whole clip kept
  instruments/                       empty until Agents A and B say what to make
  wavetables/                        <name>_wt<n>.wav (suffix rule, manual p.19-20)
  raw/<batch>/                       never pushed; generation output; log raw paths point here
  archive/<batch>/                   superseded batches; never pushed
  library.csv                        manifest (section 3), generated and tagged by tvai
  log.jsonl                          unchanged, never deleted
```

Reasons:
- Songs are one folder each, so the master, the sections and the cues stay together. The stems sit in a `stems/` subfolder because SELECT ALL on one folder does not select files inside subfolders (manual p.26, line 1385). Sections stay flat so SELECT ALL loads them in one step.
- The kit folder name is fixed. Renaming it would break the relative paths in the `.eldrum` file.
- One-shots sit under `kit/`, as the brief asked ("kit/ (curated drum sets and one-shots)"). Drum sets and one-shots are separate subfolders so one-shots by role do not mix with the kit slots.

## 2. Naming pattern and manual limits: proposal, limits partly UNCONFIRMED

### 2.1 Patterns

| kind | pattern | example | length without .wav |
|---|---|---|---|
| one-shot | `<role>_<id>` | `kick_dub01` | 10 |
| one-shot, tonal | `<role>_<key>_<id>` | `chord_08A_stab01` | 16 |
| loop | `<role>_<bpm>_<key>_<id>` | `bass_122_08A_wobble01` | 21 |
| loop (user example) | `loop_<role>_<bpm>_<key>_<id>` | `loop_bass_122_8A_wobble01` | 25 (uses `8A`, not `08A`) |
| texture | `tex_<id>` | `tex_dub01` | 8 |
| song master | `<bpm>_<key>_<name>_full` | `122_08A_yaleil_full` | 19 |
| song section | `<bpm>_<key>_<name>_sNN_barBBB_<L>b` | `122_08A_yaleil_s03_bar011_8b` | 28 |
| stem | `<stem>_<bpm>_<key>_<name>_sNN` | `drums_122_08A_yaleil_s03` | 24 |
| kit member | `<n>_<Slot>_<kit>` (unchanged, used by `.eldrum`) | `1_Kick_AIDubKit1` | 16 |
| wavetable | `<name>_wt<n>` (plus `r` for no interpolation) | `yaleil_wt2048` | 13 |

Rules:
- Role first, always from a fixed list: `kick snare clap rim hat tom cym perc drum bass chord stab pad lead vox fx mix`. `mix` marks a full-mix loop.
- The style code goes into `<id>` as three letters plus two digits: `dub`, `wrh` (warehouse), `acd` (acid), `fnk` (funk). A short descriptor (wobble, sub, dry) can replace the style code when the style is not the point. Style is always in the manifest.
- Characters: lower case `a-z`, digits and underscore only. Hyphens are not used in new names, although the existing names contain them.
- BPM is always three digits, zero padded (`085`, not `85`), so BPM sorts as a number.
- Camelot key is two digits and a letter (`08A`, `10A`). Without padding, `10A` sorts before `1A` and `8A` (tested below). A Camelot wheel reference was not checked against a source here, so verify the mapping before use: A minor = 8A (the user's example, and the mapping the brief gives).

### 2.2 Test against the manual

- Test name `loop_bass_122_8A_wobble01.wav` is 29 characters with `.wav`. It works, but the proposal drops `loop_` (the folder says loop) and pads `8A` to `08A`: `bass_122_08A_wobble01.wav` is 25 characters.
- Length limit: the manual gives no maximum file-name length (a search for `max`, `limit`, `length` and `character` in the file-name context found none). exFAT allows 255 UTF-16 units, but that is the filesystem specification, which was not checked here. Working limit: 28 characters before `.wav`, to be tested on the Tonverk by loading the longest name and checking whether the browser cuts it. The screen size is not in the manual (UNCONFIRMED).
- Character set: the naming screen takes letters, symbols and digits (manual p.23, section 6.7). The only file-name rule in the manual is for SFZ sample paths: no `=`, no angle brackets, no `//` or `/*` (Appendix E.3.1, p.125). The proposal stays inside `a-z0-9_`, which is safe under every reading.
- Wavetables: the wave size is read from the file name, `_wt<number>`, and a trailing `r` turns off interpolation (manual p.19-20, lines 1040-1044). A wavetable name must end with that suffix.
- Sorting: the manual does not say how the sample browser sorts (its only sorting text is for presets, lines 1868 and 1914, p.35). UNCONFIRMED. The design assumes plain alphabetical order; check it on the card.

### 2.3 How the names sort (test, 2026-11-01)

Current names of the 20 one-shots and loops from `log.jsonl` (sorted):
```
126_2b_deep-dub-techno_01.wav   (x4)
133_4b_hypnotic-minimal_01.wav  (x4)
a-deep-electronic-ki_01.wav     (x4)
closed-hi-hat-crisp_01.wav      (x4)
dry-tight-rim-shot-s_01.wav     (x4)
```
Role does not group these: they sort by prompt text, and the names are cut mid-word (`ki`, `-s`). The prompt slug is 20 characters at most, so this is a bug in the naming code, not a choice. Proposed names sorted: `bass_122_08A_wobble01`, `bass_122_1A_sub02`, `bass_126_10A_sub01`, `hat_c_dub01`, `kick_dub01`, `kick_dub02`, `rim_dry02`. Roles cluster. Unpadded Camelot sort gives `x_9_10A`, `x_9_1A`, `x_9_8A`, which is wrong; padded gives `01A`, `08A`, `10A`, which is right.

## 3. Manifest schema, and `tvai list` and `tvai tag` (spec only, no code)

`out/library.csv` is the human layer. `out/log.jsonl` stays the generation record. `tvai` rebuilds missing rows from the log, and tags are kept when the file is rebuilt.

Header (one row per file):

```
id,file,card_path,kind,role,style,bpm,key,camelot,bars,seconds,energy,status,gates,peak_dbfs,true_peak_dbtp,onsets,tempo_err_pct,model,seed,prompt,batch,raw,pushed,note
```

| field | values and meaning |
|---|---|
| id | four digits, unique, assigned once |
| file | path relative to `out/` (changes only when the file is moved locally) |
| card_path | empty until pushed; then the path on the card (write-once) |
| kind | `oneshot`, `texture`, `loop`, `kit`, `song`, `section`, `stem`, `wavetable`, `raw` |
| role | fixed list in section 2.1, or empty |
| style | `dub`, `wrh`, `acd`, `fnk`, or empty |
| bpm, key, camelot, bars, seconds | from the log and the measurements; `key` as `A minor` |
| energy | 1 to 5, set by the user from the listening sheet |
| status | `keep`, `candidate`, `reject`, `archive`, `remove-candidate`; new rows start as `candidate` |
| gates | `ok`, or a semicolon list of failed gates (section 4) |
| peak_dbfs, true_peak_dbtp, onsets, tempo_err_pct | measured values behind the gates |
| model, seed, prompt, batch, raw | copied from the log; `raw` is never changed |
| pushed | date of the push, blank before |
| note | free text |

Proposed commands (spec only):

- `tvai list [--kind loop] [--role bass] [--style dub] [--status keep] [--bpm 120-130] [--camelot 8A] [--energy 4+] [--not-pushed] [--card-names]`: prints one line per matching row, with the card name it would get. Read-only.
- `tvai tag <id|file> [--role ...] [--style ...] [--energy 1-5] [--status keep|candidate|reject] [--note ...]`: edits `library.csv` only. Never touches the card and never renames a file. A status change to `keep` needs the user's own command, not a script.
- `tvai tag --measure <id|file>`: re-runs the gate measurements and fills the gate columns. Does not change status.
- `tvai push --keep`: pushes rows with status `keep` and `gates` ok or flagged by the user, using the card name from the manifest. Keeps the existing rule: never overwrite, and dry run first.

## 4. Keep and reject gates: proposal with measurements

Measured on the 20 v2 one-shots and loops (`out/2026-11-01-v2/oneshots` and `loops`), in this session, with `tvai.load`, `tvai.onsets`, `tvai.measure_bpm` and `tvai.true_peak`:

| gate | rule | v2 result | status of the rule |
|---|---|---|---|
| clipping (samples) | any sample with abs(x) >= 1.0 | 0 of 20 | measured, pass |
| clipping (true peak) | true peak above 0 dBTP | 4 of 20 over 0: `closed-hi-hat-crisp_01` +1.3, `126_2b_deep-dub-techno_03` +0.3, `_04` +0.1, `closed-hi-hat-crisp_04` +0.1 | measured; soft flag |
| true-peak ceiling | true peak above -1 dBTP (the limit in `tvai.py:146`) | 20 of 20 above -1, the lowest is -0.8 | measured; the rule and the prep ceiling (-0.8 dBFS) disagree |
| repeated hit (one-shots) | `len(onsets(path)) > 1` | 1 onset in each of the 12 one-shots | measured, pass |
| noise-only | no decay, or flat spectrum | not measured | threshold needs calibration on known bad clips (full-scale noise under 3 s, CLAUDE.md); pending |
| tail (one-shots) | seconds above `tail_db` after the peak | durations 0.105 to 1.955 s, tail not measured | the duration cap of 2 s is a proposal, pending |
| tempo off (loops) | abs(measured - target) / target above 0.5% | 126.05 for 126 (+0.04%), 133.00 for 133 (0%) | measured, pass |
| tempo off (songs) | same, 0.5% | song 1 measured 123.04 for 122 (+0.85%), from CLAUDE.md, not re-measured here; song 2 at 122.0 | a fail for song 1 at 0.5% |
| mono sum | loss in dB when summed to mono | not defined | reserved for Agent D; `docs/club-mono-mix.md` section 10 is empty, so no threshold is set here |

Status rules (proposal):
- Hard fail sets `reject` with the reason: noise-only, repeated hit (for one-shots), any sample at or above full scale.
- Soft fail keeps `candidate` and writes the gate into the `gates` column: true peak above 0 dBTP, tail, tempo off, mono loss.
- The user sets `keep` by hand after listening. The default is "nothing is pushed until the user marks keep". The Tonverk plays samples 22 dB down (manual p.19, line 1027), so overs matter for hi-fi listening, not for the device itself.
- Recommended fix to record (not made here): change the true-peak limit in `tvai.py:146` to match the prep ceiling, or move the prep ceiling to -1 dBTP. This is a decision for the user, because it changes every loudness target.

## 5. Card layout: proposal, card state UNCONFIRMED

Card check (this session): `lsusb | grep -i 1935` returned nothing (exit 1). `lsblk` shows no exFAT volume (exit 1). `/run/media/USER` is empty (`ls -la /run/media/USER`). Every card row is UNCONFIRMED. The state below is taken from HANDOVER.md: `User/Single Samples/AI/2026-11-01/` holds 85 files from the first push and 249 files from the later songs and stems push (byte-checked then, not now); `User/Drum Sets/AI/AI Dub Kit 1/` holds the kit.

Proposed layout:

```
User/Single Samples/AI/
  2026-11-01/                existing; untouched (never renamed, moved or replaced by a script)
  Songs/<bpm>_<key>_<name>/  master, sections flat, cues.txt, stems/ for the four stems
  Library/<role>/            kept one-shots and loops by role, flat (SELECT ALL loads a role)
  Textures/                  kept textures
User/Drum Sets/AI/<kit name>/   existing kit folder, name unchanged
```

Rules:
- The card gets new paths only. Moving or renaming a file on the card makes every project that uses it lose the file (manual p.26, line 1404; CLAUDE.md cites p.75 for the same rule). Old copies stay until the user decides to delete them on the card. No script deletes.
- Duplicates are expected: a sound pushed under `2026-11-01/` and again under `Library/` appears twice in the browser. Accept this, or let the user delete the old copy by hand.
- `push` must read the card names from the manifest, not from the date folder. The current code (`cmd_push`, line 935) pushes every `*/*.wav` in `out/<date>/` into `AI/<date>/<folder>/`, so it cannot produce the layout above. Its "skip if it exists" rule stays.
- A project holds up to 1023 samples and 4 GB (manual p.25, sample pool text at line 1355). Keep one song plus its stems inside that.

## 6. File budget: proposal, user sets the numbers

| item | proposed cap | basis |
|---|---|---|
| one-shots kept | 20 per style, at most 6 per role per style | brief example; role cap keeps SELECT ALL readable |
| loops kept | 20 per style, at most 5 per role per style | brief example |
| textures kept | 10 per style | not measured; a guess |
| drum sets kept | 1 per style (8 slots each) | a drum set is one folder |
| songs kept | 6 full songs | see the size check below |
| total non-song files kept | 4 styles: 80 one-shots, 80 loops, 40 textures, 4 kits = 204 | counts |

Size check (from the inventory in section 7):
- one-shot average: 2.4 MB / 12 files = 0.20 MB (v2, `du`-style sum from the inventory); 80 one-shots about 16 MB.
- loop average: 12.7 MB / 8 = 1.6 MB; 80 loops about 128 MB.
- song: v3 holds 251 files for 2 songs, 1671.5 MB, so about 836 MB and 125 files per song.
- 6 songs about 5.0 GB on a 58 GB card (58 GB from CLAUDE.md, not checked).
- Pool per project: one song (master, 33 sections, four full stems) is about 1 + 33 + 4 = 38 files for the master and full stems, plus the sections of the stems if loaded. The RAM estimate (32-bit float, about 1.33 times the file size) is an assumption, not measured.

## 7. Migration table: dry run, nothing moved

Method: `find out -type f` (654 files, including `log.jsonl` and `.txt`, `.toml`, `.json`), sizes from `stat`, grouped by batch, folder and name shape. Inventory script: `/tmp/claude-1000/-mnt-Storage-tonverk-ai/2fece266-3ea4-4d43-8d2e-c4bb8a8200b0/scratchpad/inv.py` (output `inv.json` in the same folder). Sizes are decimal MB (1 MB = 1e6 bytes). `du -sh out` reports 4,9G in binary units; the total is 5.162 GB decimal.

Per-group rows (old path, new path, action, files, MB):

| old path (under `out/`) | new path (proposed) | action | files | MB |
|---|---|---|---|---|
| `log.jsonl` | unchanged | keep (never deleted) | 1 | 0.1 |
| `2026-11-01/raw/` (30 wav, 2 toml) | `raw/2026-11-01/` | keep; move only with a log path rewrite, default stay | 32 | 157.2 |
| `2026-11-01/stems/work/` | `raw/2026-11-01/stems-work/` | keep (raw separator output) | 12 | 1038.9 |
| `2026-11-01/songs/` | `archive/2026-11-01/songs/` | archive (superseded by v3, same names, different bytes) | 54 | 345.4 |
| `2026-11-01/stems/` | `archive/2026-11-01/stems/` | archive (superseded by v3) | 195 | 1328.3 |
| `2026-11-01/loops/` | `archive/2026-11-01/loops/` | archive (superseded by v2) | 8 | 12.7 |
| `2026-11-01/oneshots/` | `archive/2026-11-01/oneshots/` | archive (superseded by v2) | 12 | 2.4 |
| `2026-11-01/kits/AI Dub Kit 1/` (8 wav, 1 eldrum) | `archive/2026-11-01/kits/` | archive (superseded by v2) | 9 | 1.7 |
| `2026-11-01-v2/oneshots/` | `kit/oneshots/<role>/` with new names (`a-deep-electronic-ki` to `kick_deep01`, `closed-hi-hat-crisp` to `hat_c01`, `dry-tight-rim-shot-s` to `rim_dry01`) | keep candidate (v2 is the card version) | 12 | 2.4 |
| `2026-11-01-v2/loops/` | `loops/<role>/` (`133_4b_hypnotic-minimal` to `drum`, `126_2b_deep-dub-techno` to `chord`) | keep candidate | 8 | 12.7 |
| `2026-11-01-v2/kits/AI Dub Kit 1 v2/` | `kit/drumsets/AI Dub Kit 1 v2/` (folder name kept) | keep candidate | 9 | 1.7 |
| `2026-11-01-v3/songs/` (54 wav, 2 cues) | `songs/<bpm>_<key>_<name>/` | keep candidate (latest song set) | 56 | 344.2 |
| `2026-11-01-v3/stems/` | `songs/<bpm>_<key>_<name>/stems/` | keep candidate | 195 | 1327.3 |
| `2026-11-01-v3/log-scratch.jsonl` | unchanged | keep (never deleted) | 1 | 0.0 |
| `2026-11-01-v4-remix/` (3 wav, plan.json) | `archive/2026-11-01-v4-remix/` | archive candidate (remix test) | 4 | 310.7 |
| `sft-test/2026-11-01/raw/` (1 wav, toml) | `raw/sft-test/` | keep (raw) | 2 | 69.1 |
| `sft-test/2026-11-01/songs/` (1 full, 40 sections, 1 cues) | none | remove candidate (test run) | 42 | 206.9 |
| `sft-test/log.jsonl`, `sft-test/run.log` | unchanged | keep (logs) | 2 | 0.0 |

Totals by action (654 files, 5161.7 MB = 5.162 GB):

| action | files | MB | GB |
|---|---|---|---|
| keep (raw, logs; never deleted) | 50 | 1265.3 | 1.265 |
| keep candidate (v2 and v3, user pick) | 280 | 1688.3 | 1.688 |
| archive (superseded 2026-11-01 batch) | 278 | 1690.5 | 1.691 |
| archive candidate (v4-remix) | 4 | 310.7 | 0.311 |
| remove candidate (sft-test, user decides) | 42 | 206.9 | 0.207 |
| total | 654 | 5161.7 | 5.162 |

Card rows (UNCONFIRMED, card not visible):
- `User/Single Samples/AI/2026-11-01/` (85 + 249 files per HANDOVER.md): no change proposed now. The new `Songs/` and `Library/` copies are additive. Any delete is the user's, on the card.
- `User/Drum Sets/AI/AI Dub Kit 1/`: unchanged.
- Compare the card's `songs/` and `stems/` with `2026-11-01-v3` when the card is visible; HANDOVER.md says the card's songs were re-cut once, but does not say which batch they came from.

Log coverage (checked): `out/log.jsonl` has 60 lines (24 one-shot, 16 loop, 16 kit, 2 song, 2 stems). Every path it names exists. The two `stems` lines list 187 files; 195 stems exist in `2026-11-01/stems/`, so 8 full stems (4 per song) are not in the log. The v3, v4-remix and sft-test batches have no lines in `log.jsonl`.

## Still unread

- None of the required files. Not read: the Camelot wheel reference (only the brief's A minor = 8A), the browser sort order (manual gives none), the display size (manual gives none), the card (not visible).

## Found, not fixed

- `tvai.py:146`: the true-peak limit (-1 dBTP) conflicts with the -0.8 dBFS ceiling. All 20 v2 files fail it (section 4). Decision needed.
- Prompt slugs are cut mid-word: `a-deep-electronic-ki`, `dry-tight-rim-shot-s` (prompt slug at 20 characters). Source: `log.jsonl` file names; the cut is in the naming code (not read here).
- `log.jsonl` misses 8 full stems (section 7) and every v3, v4-remix and sft-test output line; the v3 log is `log-scratch.jsonl`.
- `cmd_push` (`tvai.py:935`) cannot write the proposed card layout and would push `out/<date>` as a whole; after the migration it would also add duplicates under new names.
- Song 1 tempo 123.04 for 122 (+0.85%), from CLAUDE.md; not re-measured here.
- Card state unconfirmed; the migration cannot be checked against the card until it is visible.
- Mono-sum gate not defined (Agent D). Noise-only and tail thresholds not calibrated.
