# Agent R: sample pool, wavetables, songs, auto_channels, kit tags, subtracks (2026-11-02, draft)

Status legend: CONFIRMED = the same record shape or value in at least 3 independent records, with no conflicting record. UNCONFIRMED = fewer records, or inferred from a partial vote, or a conflict is open. UNKNOWN = not decoded.

Inputs: 20 project copies in `/tmp/claude-1000/decode-R/copies/` (copied from the decode-O scratch copies, which are copies of `backups/card/` and `out-pipe-test/project-copies/Factory`). Nothing on the card was opened in place. Scripts: `tools/research/decode_R_common.py` (reader), `tools/research/decode_R_pool.py` (topic 1 and the Single Player test). Run: `vendor/rocksdb/.venv/bin/python -I tools/research/decode_R_pool.py`. Output of the run saved to `/tmp/claude-1000/decode-R/pool.txt`.

## Still unread / not run (as of 2026-11-02)

- Topic 2 (wavetables): the SRC index and machine id that hold the Wavefinder SLOT are NOT found (section 2.3).
- Topic 3 (songs): every copy is empty, so the row layout is UNKNOWN (section 3). Needs the device test.
- Topic 4: `ui_settings/data/subtracks/N` = track mapping is UNCONFIRMED (section 4c). `auto_channels` meaning UNKNOWN (section 4a).
- The 95 low pool ids in `UP_PRESUMABLE_EQUIPMENTB` that no Single Player or mapping slot names: their users are not decoded (section 1.3 and the census F in `pool.txt`).
- Wavetable file format (`.wa`) and the `_wt<size>` rule against the record: not checked (the names carry no suffix; the device has not been tested).
- Not reproduced: agent K's 380 hits and 101 misses (`docs/data/agent-K-src-machines.md` line 55), because K used another node set.

## 1. Sample pool

Script: `tools/research/decode_R_pool.py` (sections A to I).

### 1.1 Record shape (CONFIRMED)

Per sample id `samples/<id>` (id is a 10-digit key segment, for example `samples/0000000001`):

| Key under `samples/<id>/` | Value | Status |
|---|---|---|
| `tag` | `SampleV1` (UTF-8) | CONFIRMED (2,279 records in `FACTORY_pipe`, every copy with a pool) |
| `data/tag` | `Sample` (UTF-8) | CONFIRMED (same records) |
| `data/data` | the file path, relative to the card root, UTF-8, for example `Elektron/Tonverk Factory Library/3-Single Samples/2-Tonal/Phrases/1-Acoustic/Violin Ponticello.wav` or `User/Drum Sets/AI/AI Dub Kit 2/1_Kick_AIDubKit2.wav` | CONFIRMED (2,278 path records in the factory copy; a path record for every pool id in the 18 copies that have a pool) |

Shape counts (A in `pool.txt`): 7,711 pool records with exactly these three keys, and 2 BUFFER records with the longer key set below (the record counts are summed over copies, so one id can appear in several copies). No key holds length, sample rate, channel count, bit depth or flags. Those are read from the file on the card when the project loads (inference; UNCONFIRMED as the device behaviour, CONFIRMED that the project does not store them).

Path prefixes: `Elektron/` (factory library, `Elektron/Tonverk Factory Library/...`) and `User/` (user folders, for example `User/Elektron Site/...`, `User/Drum Sets/AI/...`, `User/Recordings/...`). No `/mnt/sdcard` prefix in pool records (presets use the absolute form, per `docs/tonverk-project-format.md`). CONFIRMED in the copies checked.

### 1.2 BUFFER entry (UNCONFIRMED, 2 copies)

`samples/0000001024` in `FACTORY_pipe` and `UP_Factory` (same base; `UP_Edewuuy` does not have it):

| Key | Value |
|---|---|
| `tag` | `SampleV1` |
| `data/tag` | `Buffer` |
| `data/data/tag` | `BufferV1` |
| `data/data/data/name` | `BUFFER` |
| `data/data/data/capacity/tag` | `TimeDurationV1` |
| `data/data/data/capacity/data/secs` | u64 366 |
| `data/data/data/capacity/data/nanos` | u32 60,000,000 (0.06 s) |

Reading: a pool slot of a fixed recording buffer with a capacity of 366.06 s (not a file path). Status UNCONFIRMED: two copies, same base. Absent from the 12 other user copies that have a pool, so the user's own projects do not hold it.

### 1.3 Ids and the low block (CONFIRMED pattern, rule UNCONFIRMED)

Run B (`pool.txt`): low ids (below 4000) and high ids (4000 and above) per copy:

| Copy | Pool records | Low block | High block |
|---|---|---|---|
| `DEV_AI_TECHNO_01` (3 device saves) | 17 | 1 to 9 | 8184 to 8191 |
| `DEV_AI_TECHNO_01_V4` | 25 | 1 to 9 (ids 2, 3, 4 unused) | 8176 to 8191 |
| `UP_PRESUMABLE_EQUIPMENTB` | 255 | 1 to 113 | 8050 to 8191 |
| `UP_Factory`, `FACTORY_pipe` | 2,279 | 1 to 82 (plus BUFFER 1024) | 5996 to 8191 |

- Low ids are dense from 1 upward and are not re-used after an entry leaves its place (V4 keeps ids 2, 3, 4 with no reference; section F).
- In the three device saves of `AI TECHNO 01`, ids 1 to 9 are the Single Player samples in first-use order (section E: `[1, 2, 3, ..., 9]`, strictly increasing). UNCONFIRMED: the 3 copies are saves of one project, so they are not independent records. UNCONFIRMED as a general rule: in the user projects with more samples the first-use order breaks (`UP_PRESUMABLE_EQUIPMENTB`: `[82, 2, 54, 28, ...]`), so ids follow load order, not first use in the kit order. The load order itself is UNCONFIRMED (no load log).

### 1.4 The high block and mappings (CONFIRMED pattern)

Section H: each mapping's sample slots reference a run of consecutive ids, and the runs go down the pool as the mapping index goes up.

- User copies: the first mapping (index 0) of a project takes ids 8184 to 8191 (8 ids). Seen in `UP_DELICATE_PLAIN`, `UP_IMMINENT_ECHELON`, `UP_INDIFFERENT_VERGE`, `UP_INTEGRAL_AREOSOL`, `UP_DEXTEROUS_IMPROVISER`, `UP_USABLE_ADDITION`, `UP_PRESUMABLE_EQUIPMENT(B)` CONFIRMED (more than 3 records). Exception: `DEV_AI_TECHNO_01_V4` has one mapping (index 0, `AI T01 Perc`) at 8176 to 8183, and 8184 to 8191 are left over (section 1.5).
- The next mapping takes the run below it: `UP_PRESUMABLE_EQUIPMENT` and `UP_PRESUMABLE_EQUIPMENTB` mapping 1 = 8176 to 8183; `UP_USABLE_ADDITION` mapping 1 = 8176 to 8183, mapping 2 = 8168 to 8175; `UP_RESTORED_MALNUTRITIOS` mapping 1 = 8153 to 8183 (31 ids, a multi-sample), mapping 2 = 8145 to 8152. CONFIRMED (3 or more copies, no conflict in those runs).
- Factory base: mapping 0 holds 6097 to 6129 (33 ids), mapping 1 6084 to 6096, mapping 2 6076 to 6083, mapping 3 6059 to 6075. The factory's multi-sample runs are longer and do not start at 8191. CONFIRMED for `FACTORY_pipe`, `UP_Factory`, `UP_Edewuuy` (same numbers in all three).
- Mappings with mixed ids (a run in the high block plus some other ids, for example `UP_CHARGING_GREATCOAT` mapping 0 with ids 0 to 8191) show that a mapping can point at ids outside its own run. UNCONFIRMED (not traced).

### 1.5 Pool entries outlive their mapping (CONFIRMED, 4 device copies)

In the three `AI TECHNO 01` device saves and in V4, the pool holds the 8 ids 8184 to 8191 (the AI Dub Kit 2 drum set, see `User/Drum Sets/AI/AI Dub Kit 2/`), but no `sample_mappings` record points at them (section F: "no reference found" 8). The pool entries stay after the mapping has gone. This matches the device note in `docs/tonverk-project-format.md` (Sample Pool REPLACE changes the sample in every pattern that points at that pool id). CONFIRMED for 4 device copies (3 saves of one project and V4).

### 1.6 Single Player index 7 against the pool (CONFIRMED that index 7 is a pool id)

Test (section C): Single Player = X04 node (track x 100 + 4) with index 0 = 0. Index 7 is compared with the pool of the same copy.

| Result | Count (the 14 copies with Single Player nodes, section C) |
|---|---|
| Non-zero integer that is a pool id of the same project | 643 |
| Zero (no sample) | 4 |
| Non-integer float | 3 |
| Index 7 absent (default) | 4 |
| Integer not in the pool | 2 (both in `UP_FITTING_SILICA` and `DEV_FITTING_SILICA`, which have no pool records at all, value 1.0) |

- CONFIRMED: Single Player index 7 is the pool id of the sample (643 of 643 non-zero integer values resolve in the same project).
- Agent K's 380 hits and 101 misses (`docs/data/agent-K-src-machines.md`, line 55) came from testing the same values against the sample-mapping ids. Those misses are the pool ids that are not mapping ids: the two numbering spaces overlap. In this run 376 Single Player values are in both sets and 267 are only pool ids, so the mapping test is the wrong test for Single Player. I could not reproduce K's exact 380/101 because K used another node set (decode-K pickle). UNCONFIRMED reconciliation.
- Unresolved: `FACTORY_pipe` and `UP_Factory` kit 11 node 904 index 7 = 0.2047244 (float, 1 node each); track 9, machine 0. UNKNOWN. `UP_FITTING_SILICA` kit 0 node 104 index 7 = 1.0 with no pool. UNKNOWN (the copy has no pool records).
- Index 7 on Subtracks (machine 2) holds mapping ids: 0 with 205 zero values (mapping 0 is a real mapping id) and 30 mapping ids also in the pool (overlap). Multi Player (machine 1): 291 zero values read as mapping 0 (`Baffoon`), agreeing with `docs/data/agent-O-project-level.md` section 2.
- Other machines with a pool id at index 7: machine 4 (3 nodes, pool id, not a mapping id) and machine 5 (1 node). UNCONFIRMED: candidate sample-based machines (the names are not decoded, see `docs/data/agent-T-src-machines-3-4-5.md`).

### 1.7 Empty slots (CONFIRMED that zero is stored, meaning UNCONFIRMED)

Section I: mapping slots with `sample_slot = 0`: `UP_Edewuuy` 51 of 3,911, `UP_PRESUMABLE_EQUIPMENT` 41 of 183, `UP_PRESUMABLE_EQUIPMENTB` 41 of 191, `UP_CHARGING_GREATCOAT` 19 of 64, `UP_THEORETICAL_TRANQUILLITY` 16 of 40, `UP_USABLE_ADDITION` 7 of 64. Factory and the device saves have none. Zero is never a pool id. Reading: empty slot. UNCONFIRMED.

### 1.8 Limits (conflict with the manual)

Manual p. 20 (`references/manual/tonverk-manual-os1.4.1.txt`, lines 1051 to 1055 and 1418): the sample pool holds 1,023 samples and the wavetable pool 127. The factory copy holds 2,278 path records and `UP_Edewuuy` 2,340. Both are project copies, possibly built with a different tool. CONFIRMED conflict. Device check needed: load more than 1,023 samples in a project and see whether the device refuses. The user's rule says the manual wins for device facts; this is recorded as a conflict, not a fix.

### 1.9 Counts for the device test

- A device-made project with one sample loaded per track gives the low block 1 upward. The device test (user makes one song or one project on the card) should record the ids of new Single Player samples in load order, to settle 1.3.

## 2. Wavetables

Script: `tools/research/decode_R_wavetables.py` (sections A to C), output in `/tmp/claude-1000/decode-R/wavetables.txt`.

### 2.1 Record shape (CONFIRMED)

- `wavetables` (the list key) exists in all 20 copies with an empty value.
- `wavetables/<id>` (10-digit id, from `0000000001` upward) holds only the file path as UTF-8, for example `Elektron/Tonverk Factory Library/6-Wavetables/FM Two.wav`. There is no `tag` and no `data/tag` key. CONFIRMED (35 records in 7 copies, no other key under `wavetables/`).
- The id runs 1 to N with no gaps in the copies seen (1 to 12 in the two PRESUMABLE copies, 1 to 3 in IMMINENT and USABLE, 1 to 2 in CHARGING GREATCOAT and THEORETICAL TRANQUILLITY, 1 in Edewuuy). CONFIRMED for the 7 copies. Same reading as the sample pool: load order (UNCONFIRMED).
- The name shows no `_wt<size>` suffix in any record. The manual (p. 20) says the wave size comes from the suffix, and a wavetable without the suffix is still loadable. Not tested on the device.

### 2.2 Which projects hold wavetables (CONFIRMED counts)

| Project copy | Wavetable records | Names |
|---|---|---|
| `UP_PRESUMABLE_EQUIPMENT` | 12 | Mayhem, FM Two, HS Trapezoid, Folded Fun, Hexen Bottle, Noise Slurred, Sign To The Saw, MM Vocalist, Engine, HS Trapezoid, Pew pew pew, HS Sine (`.wav`) |
| `UP_PRESUMABLE_EQUIPMENTB` | 12 | the same 12 in the same order |
| `UP_IMMINENT_ECHELON` | 3 | Pew pew pew, Dystopian, HS Tri |
| `UP_USABLE_ADDITION` | 3 | Quant Noise, Pew pew pew, Taro Finder |
| `UP_CHARGING_GREATCOAT` | 2 | FM Two, Soft Loft |
| `UP_THEORETICAL_TRANQUILLITY` | 2 | Mega Metal, Spacecraft |
| `UP_Edewuuy` | 1 | Folder |

No wavetable record in the other 13 copies: the factory copy, the four device AI TECHNO saves, the device and user FITTING SILICA copies, and the other user projects. All 19 distinct paths exist on the card under `Elektron/Tonverk Factory Library/6-Wavetables/` (checked read only, 19 of 19).

### 2.3 Link from a track to a wavetable (UNKNOWN)

- Not decoded. The Wavefinder machine (manual A.2.5, p. 93 to 95) has a SLOT parameter on each oscillator page. Its node index and its machine id are not known. `docs/data/agent-T-src-machines-3-4-5.md` also lists Wavefinder as not yet identified.
- Probes run (script `tools/research/decode_R_wavetables.py`, output `/tmp/claude-1000/decode-R/wavetables.txt`):
  - Every SRC node (track x 100 + 4) by machine id, any index that holds an exact integer in 1 to N (N = number of wavetable records of the copy). Output: small integers occur in many indices and machines (for example Edewuuy machine 0 index 215: 117 nodes at value 1). Not a slot signal.
  - Indices 3 and 11 (the two SLOT positions if each page has 8 parameters, manual order TUNE, LEV, POS, SLOT, ...): no node in the 7 copies had an exact integer in range (section B, all 0). So the slot is not stored as an integer id at those indices, or the page layout differs. UNCONFIRMED.
  - Indices with at least two distinct wavetable-range integers across copies: machine 0 index 7 (the Single Player sample, see section 1.6), machine 2 index 190 and 168 (Subtracks, 4 to 6 copies), machine 4 index 704 (3 copies). None is a clear slot.
- Status: the link is UNKNOWN. The next test is the device: put one wavetable on one oscillator, save a copy, diff the node (`tools/tvproj_diff.py`).

### 2.4 Pool

Manual: wavetable pool holds 127 (p. 20). The largest copy here holds 12. No copy reaches the limit, so this is not tested.

### 2.5 Commands run

- `vendor/rocksdb/.venv/bin/python -I tools/research/decode_R_wavetables.py > /tmp/claude-1000/decode-R/wavetables.txt` (exit 0). Counts as in the file: 7 projects with records, 35 records, 19 distinct paths, 19 of 19 found on the card (read only), 0 names with `_wt`.

## 3. Songs (CONFIRMED empty in all 20 copies; row layout UNKNOWN)

Script: `tools/research/decode_R_songs_misc.py` (section 3), output `/tmp/claude-1000/decode-R/songs_misc.txt`.

- The key `songs` exists in all 20 copies with an empty value. No key under `songs/` exists in any copy: 0 rows and 0 keys in 20 of 20 copies. CONFIRMED.
- Which project holds the most: none. All 20 are empty, so there are no default values to report.
- Row layout: UNKNOWN. Nothing to decode. The device test (one song on the Tonverk, saved, then copied and diffed with `tools/tvproj_diff.py`) is the only way to get it. Expected keys to look for (from the manual, section 10.11, p. 47 to 49): song row number (1 to 99), pattern, row play count, row tempo override, label, and the end row (LOOP or STOP). These are manual facts, not decoded keys.

## 4. Other keys

Script: `tools/research/decode_R_songs_misc.py` (sections 4a to 4c).

### 4a. `auto_channels` (CONFIRMED shape, meaning UNKNOWN)

- One child per copy: `auto_channels/0000000000` (10-digit id 0), with `tag` = `ChannelRoutingV1` and `data/tag` = `Off`.
- Present in 20 of 20 copies, with the same two keys and the same value. CONFIRMED shape. Meaning UNKNOWN: `Off` is the only value seen, so the setting is not varied in any copy. The name suggests automatic channel routing (the audio input routing of the Tonverk's USB/IN path). UNCONFIRMED.
- The O note said `AutoChannelV1` for this record. Not seen here: the tag is `ChannelRoutingV1` in every copy. Correction to `docs/data/agent-O-project-level.md` section 9 "not run" list.

### 4b. `kits/<k>/tag` (CONFIRMED)

- Every kit has `tag` = `KitV2`. Counts: 2,281 kit tags across the 20 copies (128 in each user and device copy with 128 kits, 34 in FACTORY_pipe and UP_Factory, 37 in UP_Edewuuy). CONFIRMED (one value, 20 of 20 copies).
- Meaning: the record type, not a setting. Nothing else in the tag.

### 4c. `ui_settings/data/subtracks/N` (values CONFIRMED, meaning UNCONFIRMED, check against Subtracks tracks inconclusive)

- The key is sparse: 1 to 8 children per copy (the copies that have it), not always all 8 (the four device AI TECHNO copies hold 1 child each, value 0; `UP_PRESUMABLE_EQUIPMENTB` holds 8). The key name is `subtracks/<5-digit index>` with one byte per child.
- Values seen in the 20 copies: 0 most often, then 1 to 7 (the 0 to 7 range fits subtrack 1 to 8 selection, not tested).
- Check: index `i` read as track `i + 1` against "has a Subtracks machine (X04 index 0 = 2) in some kit of that track". Result: 28 agree, 30 disagree. The test does not separate the readings, because most tracks run Subtracks in at least one kit, and the mapping index to track is itself the assumption. Status: index = track is UNCONFIRMED. Device test: on track 3 of a Subtracks track, change the Subtracks voice selection, save a copy, diff `ui_settings/data/subtracks/00002`.
- Example: `UP_INDIFFERENT_VERGE` has entries 2 (value 2) and 3 (value 6); its Subtracks tracks are 3 and 4, which fits index = track - 1 on that copy.

## 5. Decisions and corrections

- Correction (for `docs/data/agent-O-project-level.md` section 9): the `auto_channels` record is `ChannelRoutingV1`, not `AutoChannelV1`, in all 20 copies (section 4a here).
- Correction (for `docs/data/agent-K-src-machines.md` line 55 and `docs/tonverk-project-format.md`): Single Player index 7 is a pool id (section 1.6). The mapping test K used gives misses for pool ids and should not be used for machine 0.
- Working decision: section 1.2 reports the BUFFER entry as UNCONFIRMED (2 copies), not as a confirmed record, because the rule needs 3 independent records.
