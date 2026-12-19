# Tonverk project files: feasibility (Agent E)

Date: 2026-11-01. Read-only research. Nothing was written to the card or installed. The Tonverk card was not connected (`lsusb` showed no vendor 1935 device, `lsblk` no Tonverk volume), so every card-based check is UNCONFIRMED.

## Correction to HANDOVER.md

HANDOVER.md ("From a finished song to a Tonverk song", step 4) says a factory project is a LevelDB-style folder. The sources say otherwise. The project store is a RocksDB database (block-based table, format_version 5, XXH3 checksum, Snappy compression, Bytewise comparator), saved as one `.sst` file or as a RocksDB folder. Sources: romainguerif/tonverk-merger `SCHEMA_SPEC.md` and `FINDINGS.md` (section 0-1), and the Elektronauts Technical Q&A, post 309 (brian3kb).

## Verdict per level

| Level | Feasible for tvai now? | Evidence | Risk |
|---|---|---|---|
| 1. Sample pool plus relative paths | Partly. Paths are easy (card-relative, UTF-8). Pool IDs are project-local and sit inside the project DB. | Section 1 | Medium |
| 2. Track presets (`.tvpst`) | Partly, probably yes. The format is plain text (TOML-like). Not checked on a real card file. | Section 2 | Low to medium |
| 3. One pattern with trigs and sample locks | No, not yet. Patterns live inside the project DB, and the layout for more than one pattern is not documented. | Section 3 | High |
| 4. A song with rows and labels | No. Song records are listed as unknown in the best public spec. | Section 4 | High |
| 5. A whole project folder | Partly. Others have written projects, but only with their own tools and only on the developer's own OS 1.4.0 machine. Firmware acceptance of tool-written files is not reported by anyone. | Section 5 | High |

Only the preset level can be tested cheaply. The rest need a card, a backup, and the user's hands on the device.

## Still unread

- The card's `USER/PRESETS` and `.system` folders (UNCONFIRMED, card not connected).
- romainguerif/tonverk-merger `PARAMS_REFERENCE.md`, `tonverk/PARAM_MAP.json`, and its `SCHEMA_SPEC.md` (the raw and blob URLs returned 404 for the pieces I tried; the repo root and FINDINGS.md did load).
- Elektronauts "Free Tools for Tonverk" thread, post 131 and the Verkbench thread (search results only).
- Overlook's licence (not stated in the fetched page).

## 1. Sample pool plus relative paths

Verdict: partly feasible.

- The project keeps a sample pool of up to 1023 samples and 4 GB (manual p. 19, lines 1050-1052; sample pool limits at lines 1353-1397).
- In the project store, each sample record is `samples/<sid>/data/data`: a relative UTF-8 path such as `User/...`, `Elektron/...` or `_Samples/...`. It is never absolute. The record stores no size and no hash. Source: SCHEMA_SPEC.md "How sample paths are stored".
- Sample IDs (`<sid>`, u32) are local to each project. The same ID can point to a different path in another project. About 180 collisions were found.
- Slots are referenced only through `sample_mappings/<mid>/…/sample_slot` (u32). A value of 0 means empty. The spec calls this "the ONLY reference mechanism to samples in the whole database".
- `sample_mappings/<mid>/data/loaded_from/some` holds the only absolute path, in the form `/mnt/sdcard/….eldrum|.elmulti`. It records where a drum set or multi came from.
- Missing samples: "moving or deleting samples … will affect all projects that use the deleted or moved samples, and the samples will be missing" (manual lines 1401-1407, around p. 26). The forum adds that projects show missing samples and that no recovery route is documented (Elektronauts Tonverk SD-card thread, post 1 by mokomo). Overlook's author says its Card screen finds missing samples but does not repair them (Elektronauts Overlook thread, brkbeats).
- Implication for tvai: the path format is easy to match (the `User/Single Samples/AI/<date>/...` paths already used by `push`). Writing the pool records inside the project DB is the hard part.

Feasibility of the path string alone: yes. Feasibility of changing the pool inside a project file: see section 5.

## 2. Track presets (`.tvpst`)

Verdict: partly feasible, probably the cheapest real win. Not verified on the card.

- A preset is `.tvpst`, a plain text TOML-like file with `version`, `category`, `tags`, a `[parameters]` table and a nested `gen_drum_mapping_slot` section. It captures SRC, FLTR, AMP, the two insert FX and MOD. It holds no audio, only sample references (Elektronauts SD-card thread, mokomo post 1; Elektronauts Technical Q&A, glitched post 329).
- A single-sample preset references one sample path. A subtracks preset references up to eight samples. A Multi Player preset references a `.elmulti`. Example paths are absolute, for example `/mnt/sdcard/Elektron/Tonverk Factory Library/...` (mokomo post 9).
- Presets are saved to `USER/PRESETS` (manual lines 1849-1901, section 9.1.4, p. 34). Loading a preset into a pattern makes an independent copy in the pattern, so a file written to `USER/PRESETS` does not change any project (manual lines 1743-1748).
- Overlook writes `.tvpst` files when it exports a drum set (Elektronauts Overlook thread).
- This matches the tvai fallback idea: a `.tvpst` file that points at AI samples, saved to `User/Presets` and then loaded by hand. The key names must be copied from a preset the Tonverk itself saved. UNCONFIRMED until a card file is read (`USER/PRESETS` on the card).
- Risk: low. It is a new file, and it cannot touch any project. The worst case is a preset that does not load, which the user can delete on the device.

## 3. One pattern with trigs and sample locks

Verdict: no, not yet. The layout is not public.

- Patterns are stored inside the project DB, not as files. Sequence keys are `seq_id = P×16 + track`, and the kit is `kit_id = P`. Patterns do not reference samples directly: they reach samples only through the presets and `sample_mappings` (SCHEMA_SPEC.md "How patterns and songs reference samples").
- Trigs: step mask is 32 bytes (256 bits). Ticks are u32 LE at 480 PPQN, 120 ticks per step. Parameter locks are f32 LE normalised 0..1. BPM is stored as u32 BPM × 240. The spec warns that the field, not the bytes, decides the meaning (SCHEMA_SPEC.md "Value encoding").
- Layout for more than one pattern is marked unknown: "a two-pattern capture is needed" (SCHEMA_SPEC.md, unknowns list). Pattern copy between projects is "still being worked on" (Overlook thread, brkbeats).
- The Verkbench developer says their tool writes patterns into a project but cannot read them back out (Elektronauts Overlook thread, first post).
- Manual facts that any pattern file must match: 128 patterns per project in 8 banks of 16 (p. 19, section 5.2.3); up to 16 tracks with presets (section 9, around line 1740). Pattern save and load are in section 9.1.3 (p. 34, lines 1832-1848).
- Risk: high. A wrong trig or lock could corrupt the pattern or the project. The fallback is the build sheet and template pattern described in HANDOVER, which the user sets up by hand.

## 4. A song with rows and labels

Verdict: no. Nothing public gives the record layout.

- Song limits from the manual: up to 99 rows per song, 16 songs per project. Each row has pattern, play count, length, tempo and mute (manual section 5.2.2, p. 19; section 10.11, p. 47).
- The public spec lists `songs` as unknown. The only song reference found is `song_slot` (Option) in `master_track`. No row or label layout is given (SCHEMA_SPEC.md, unknowns list).
- Risk: high. A bad song record might be ignored or might break the project. Either way the user would only see it on the device.

## 5. A whole project folder

Verdict: partly feasible in principle, not for tvai yet.

What is known:
- Container: one `.sst` file, or a RocksDB folder. Root tag `/project/tag` = `ProjectV12` in saved files, `ActiveDbV2` in the active database with `info/`, `pattern_storage/` and `project/` (SCHEMA_SPEC.md "Container").
- Options that the community says a rebuilt `.sst` needs: format_version 5, checksum kXXH3, Snappy data-block compression, no bottommost compression, Bytewise comparator, no filter, block size 4096, index kBinarySearch, restart interval 16, single column family `default` (FINDINGS.md section 0-1). Machine RocksDB version is 8.1.1; the local tool used by the author was RocksDB 11.1.2, which read and wrote the files (FINDINGS.md).
- Path of the saved project: `USER/PROJECTS` (manual section 9.1.1, p. 33, and the note at line 1816). Projects are saved and loaded through FILE > PROJECT (lines 1777-1824). The working state is `.system/active_project` (Elektronauts SD-card thread, mokomo post 1). The manual says the Tonverk boots into the active project (p. 19, line 1000).
- Precedent: the Overlook tool creates new projects with a kit and a pattern, and writes a pattern into an existing project after backing the project up first. Its author says it has been tested on OS 1.4.0 by the developer, and no user reported a file the Tonverk refused (Elektronauts Overlook thread). The author says it "never overwrites on the card without asking" (brkbeats).
- Caveat: the developer's test is their own. No one reports a rebuilt project loaded on hardware in the sources read. The merge tool's write path ("edit the live active_project database, reboot") is a proposal, not a tested result (FINDINGS.md section 9).
- The Verkbench developer warns that firmware changes may break the project format (Elektronauts Overlook thread, Lizard-of-Oz question, unanswered).

Verdict for tvai: no direct write yet. The safe route is to use Overlook (or the Tonverk's own SAVE AS) to create a project, then study it. Writing a RocksDB file by hand needs a RocksDB writer. Installing one needs the user's approval.

## Paths: by path or by hash?

- Samples are referenced by card-relative path, stored as `samples/<sid>/data/data`. Not by hash. The record has no size and no hash (SCHEMA_SPEC.md).
- Sample IDs are local to the project.
- A missing path leaves the sample slot empty or broken, shown as missing. No recovery is documented (manual line 1401-1407; Elektronauts thread).

## Verified and unverified

Verified from sources read: formats, container options, path rules, manual limits and save locations (see the citations above).

Unverified: anything on the card (not connected); whether the firmware accepts a rebuilt project; how a missing sample behaves on the device; the pattern and song layouts.

## Recommended next step

1. Preset experiment (lowest risk, no project touched). On the Tonverk, the user saves one single-sample preset (FUNC + PRESET > SAVE AS, sample `User/Single Samples/AI/...` already on the card). The user then does a USB DISK MODE backup of `USER/PRESETS` (manual section 6.10.1, p. 24), and we read the saved `.tvpst` file, then write one new preset with the same keys pointing at another AI sample to a new name. Load it on the Tonverk and report. Then check that the sample resolves.
2. Ask the user whether Overlook is acceptable (licence unknown). If yes, test it on a throwaway project in a spare slot, after a full USER folder backup, and report what the Tonverk shows.
3. Only after 1 and 2: decide whether to write a RocksDB project. That needs a RocksDB writer, which means an install (user's approval), and a machine test on a spare project slot.

## Safe procedure and risks (no card writes until the user says so)

- Risk: a corrupt project can lose the user's work, including the active project in `.system`. Manual section 6.10 says to back up first and to use only the USER folder when restoring. The active project is replaced at load time (manual lines 1783-1784, "Be sure to save your active project").
- Steps: (a) full backup of the card's `User` folder and `.system` folder, copied to the PC (USB DISK MODE, manual 6.10.1); (b) check the copy with file sizes and checksums; (c) write only to a new spare project slot, never a slot in use; (d) never overwrite or rename files on the card (manual section 17.1, p. 75; HANDOVER); (e) the user loads and reports; (f) stop if the Tonverk shows any error.
- The mount, eject and power-off rules apply: the user does unmount.

## Not checked

- The card, the Tonverk, the user's projects, `USER/PRESETS`, `.system`. All UNCONFIRMED.
- tonverk-merger's `SCHEMA_SPEC.md` full text (404 on the URLs tried), `PARAMS_REFERENCE.md`, `PARAM_MAP.json`.
- elmconv `ELMULTI_FORMAT_SPEC.md` (read via WebFetch from raw.githubusercontent.com, main branch). Its field names are from a model summary of the page, not a byte-level check against a real file.
- The factory `.eldrum` and `.elmulti` files on the card (not connected).
- No RocksDB library was installed, and no project file was opened.

Sources: https://github.com/romainguerif/tonverk-merger (README, FINDINGS.md at blob/master); https://github.com/asatamax/tonverk-elmulti-converter; https://www.elektronauts.com/t/tonverk-technical-q-a/238273?page=15; https://www.elektronauts.com/t/tonverk-sd-card-about-its-folders-and-filetypes-only/238640; https://www.elektronauts.com/t/overlook-for-tonverk-drum-sets-instruments-and-wavetables-straight-to-the-card-mac-windows/256372; manual at /mnt/Storage/tonverk-ai/references/manual/tonverk-manual-os1.4.0.txt.
