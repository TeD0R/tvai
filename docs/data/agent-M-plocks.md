# Agent M: per-trig locks (p-locks, velocity, chance, note, duration, BPM, quantisation, repeat, euclid) and pitch modifiers

Status: UNCONFIRMED for every meaning on the device. The data facts below are CONFIRMED where marked, and each device point has a test in the last section.

## Scope and method

- Input: 14 RocksDB project copies, read with rocksdict in raw mode from temp copies: `Factory` and 13 user projects (`CHARGING_GREATCOAT`, `DELICATE_PLAIN`, `DEXTEROUS_IMPROVISER`, `Edewuuy`, `FITTING_SILICA`, `IMMINENT_ECHELON`, `INDIFFERENT_VERGE`, `INTEGRAL_AREOSOL`, `PRESUMABLE_EQUIPMENT`, `PRESUMABLE_EQUIPMENTB`, `RESTORED_MALNUTRITIOS`, `THEORETICAL_TRANQUILLITY`, `USABLE_ADDITION`). The `DEV-*` device saves were not dumped in this run, so no count below includes them.
- Dumps: `/tmp/claude-1000/decode-M/dumps/*.pkl` (scratch, from `tools/research/decode_M_dump.py`). Nothing on the card was read or written, and no project was opened on the device.
- Records counted: event_modifiers 2131, group_modifiers 5002, pitch_modifiers 425.
- Scripts (all in `tools/research/`, run with `vendor/rocksdb/.venv/bin/python -I`):
  - `decode_M_dump.py <copy> <out.pkl> [--kits]`: dumps a copy to a pickle.
  - `decode_M_parse.py`: shared loader (`load`, `u8`, `u16`, `f32`).
  - `decode_M_census.py`, `decode_M_families.py`: key shapes and family states (key counts; see the record-level recount below for record counts).
  - `decode_M_record_states.py [dumps dir]`: record-level recount (used for every count below).
  - `decode_M_units.py <pkl ...>`: whole-number test of values under x127, x255, x480, x128, x100.
  - `decode_M_dest_table.py`: destination table (suffix x machine x node index).
  - `decode_M_links.py`: unlock-condition and link checks.
  - `decode_M_unlock_projects.py`: unlock variants per project.
  - `decode_M_worked_example.py`: the traced example below.
  - `decode_M_velocity_scale.py`: group velocity scale test.

## Lock families: record-level counts (CONFIRMED counts, UNCONFIRMED meaning)

Output: `/tmp/claude-1000/decode-M/record_states.txt` (from `decode_M_record_states.py`).

| Family | Source | Records with the family | Records in source | Scale evidence (`decode_M_units.py`) | Status |
|---|---|---|---|---|---|
| chance | event_mod | 416 | 2131 | whole under x100 32/32 (also whole under x127, x255, x480, x128: the test does not separate scales) | UNCONFIRMED |
| chance | group_mod | 40 | 5002 | whole under all scales 11/11 | UNCONFIRMED |
| chance | pitch_mod | 229 | 425 | whole under all scales 19/19 | UNCONFIRMED |
| repeat_enabled | event_mod | 30 | 2131 | 1 distinct value | UNKNOWN |
| repeat_enabled | group_mod | 58 | 5002 | 1 distinct value | UNKNOWN |
| repeat_enabled | pitch_mod | 204 | 425 | 2 distinct values, whole under all scales | UNKNOWN |
| repeat_time | event_mod | 30 | 2131 | x480 whole 6/6 | UNCONFIRMED |
| repeat_time | group_mod | 62 | 5002 | x480 whole 18/18 (x255 4/18, x127 1/18) | UNCONFIRMED |
| repeat_time | pitch_mod | 207 | 425 | x480 whole 26/26 (x255 10/26, x127 3/26) | UNCONFIRMED |
| repeat_velocity | event_mod | 20 | 2131 | x480 whole 3/10, x100 10/10, x127 0/10 | UNKNOWN |
| repeat_velocity | group_mod | 24 | 5002 | x127 3/9, x100 7/9 | UNKNOWN |
| repeat_velocity | pitch_mod | 160 | 425 | x127 10/16, x480 2/16 | UNKNOWN |
| duration | group_mod | 130 | 5002 | x480 whole 23/24 (x127 7/24) | UNCONFIRMED |
| duration | pitch_mod | 239 | 425 | x480 whole 34/37 (x127 9/37) | UNCONFIRMED |
| velocity | group_mod | 580 | 5002 | no single scale: 152 distinct values, x255 whole 61/152, x127 2/152, x480 65/152 | UNKNOWN |
| velocity | pitch_mod | 276 | 425 | x255 whole 94/94 (x127 1/94) | UNCONFIRMED |
| velocity | event_mod | 0 | 2131 | not present | UNKNOWN |
| bpm, note, quantization_depth, quantization_grid, repeat_euclid_density, repeat_euclid_length | event_mod and group_mod | 0 | 2131 / 5002 | not present in any dump | UNKNOWN |
| duration | event_mod | 0 | 2131 | not present | UNKNOWN |

Notes:
- The first census counted keys, not records (for example `event_modifiers chance some 2534` is keys). Use the table above, not the census file.
- Zero-record families are absent from all 14 dumps. That does not show the device lacks them. It shows these projects never used them.
- The velocity scale for group_mod is not a byte fraction. Its 152 distinct values include dense steps such as 0.026584 and 0.081381, and 0.0125 steps at the low end. The byte and x127 readings fail on most values. Treat the scale as unknown until a device test.
- `pitch_mod` velocity fits byte/255 for all 94 distinct values (x255 94/94). That is an encoding fit, not a device reading.
- `duration` and `repeat_time` fit x480 (one beat = 480 ticks) in every source. The unit is UNCONFIRMED on the device. Three pitch durations (0.234375, 0.359375, 0.265625) are whole under x128 only, not x480; the x480 fit is 34/37 for pitch duration.
- Under x480, a 480.0 pitch duration outlier was noted in an earlier run (37 records, mostly one project). It was not re-checked in this run.

## Structure: key shapes and links (CONFIRMED in the dumps)

| Row | Key shape (relative to the sequence record) | Value | Status |
|---|---|---|---|
| Lock value | `data/plock_<family>/some/data/value/data/data` | f32 little-endian (ParameterLockValueV1 > Constant) | CONFIRMED |
| Unlock condition tag | `data/plock_<family>/some/data/unlock_condition/data/tag` | `NextEvent` or `NextEventOfPitch` | CONFIRMED |
| Unlock byte | `data/plock_<family>/some/data/unlock_condition/data/data` | present only for NextEventOfPitch: one byte | CONFIRMED |
| Destination lock | `data/plocks_by_destination/<D>/data/node_plocks/<I>/data/value/data/data` | f32, D = destination node, I = node parameter index (both five-digit ids in the key) | CONFIRMED (shape); meaning of I UNCONFIRMED |
| Event to group | `events/<id>/data/group/some` | u16 group id | CONFIRMED (read in `decode_M_links.py`) |
| Pitch modifier record | `pitch_modifiers/<id>/...` | key is the subtrack pitch of the modifier | CONFIRMED (per earlier run) |

Destination D splits as track x 100 + suffix (for example 00404 is track 4, suffix 04). Table counts from `decode_M_dest_table.py`:
- event_mod rows by suffix: suffix 04 = 484.
- group_mod rows by suffix: 00 = 10, 01 = 21, 02 = 4, 04 = 2253, 05 = 592, 06 = 25, 07 = 844, 10 = 5, 12 = 5 (total 3754).

Suffix 04 is the one used for event-level locks in all dumps. Its meaning per suffix is UNCONFIRMED.

Machine index: kit node parameter 0 gives the machine id (0 Single Player, 1 Multi Player, 2 Subtracks, from agent F). Single Player is supported by the worked example below. Multi Player names are not resolved.

## Unlock conditions and pitch modifiers (CONFIRMED counts, UNCONFIRMED meaning)

Totals over all 14 dumps (`decode_M_links.py`, `decode_M_unlock_projects.py`):
- `NextEvent`: 571 records (`decode_M_unlock_projects.py`). `NextEventOfPitch`: 744 records, all in the seven named projects.
- In the seven named projects, `NextEvent` is 447 and `NextEventOfPitch` is 744.
- Per project, `NextEventOfPitch` counts: `PRESUMABLE_EQUIPMENTB` 210, `USABLE_ADDITION` 90, `PRESUMABLE_EQUIPMENT` 180, `THEORETICAL_TRANQUILLITY` 36, `CHARGING_GREATCOAT` 72, `Edewuuy` 132, `IMMINENT_ECHELON` 6, `RESTORED_MALNUTRITIOS` 18. `Factory` and the other user projects use `NextEvent` only.

NextEventOfPitch byte versus pitch (`decode_M_links.py`):
- For each of six pitch-modifier families (chance, duration, repeat_enabled, repeat_time, repeat_velocity, velocity), the unlock byte equals the pitch_modifiers record id in 124 of 124 cases.
- Event-level chance locks with a data-only unlock: the byte equals the event pitch in 34 of 36 cases; 2 have no match.

Reading (UNCONFIRMED): `NextEventOfPitch` appears to fire on the next event of that pitch, and `NextEvent` on the next event of any pitch. The manual text read (`references/manual/tonverk-manual-os1.4.1.txt`, lines 2440 to 2530, 10.10.1 and 10.10.2) describes lock trigs and trig conditions but gives no wording for these two unlock types. The device test in the last section decides it.

Subtracks voice-block unlock mismatches (67 of 523, mostly `CHARGING_GREATCOAT`) are from an earlier run and were not re-run here. Treat them as UNCONFIRMED.

## Worked example: a volume lock from key to screen value

Traced from `Factory` by `decode_M_worked_example.py` (output confirmed in this run):

1. Sequence 355 = pattern 22 x 16 + track index 3 (track 4 when counted from one).
2. Group 21 holds event id 6 (`events/6`, read through `data/group/some`).
3. The destination lock is `data/plocks_by_destination/00404/data/node_plocks/00037/data/value/data/data` in `group_modifiers/21`. D = 404 (track 4, suffix 04), I = 37.
4. Value: 0.7952755689620972. Under x127 this is 101.0000 to four places (whole within float error). Under byte/255 it is 202.80 (not whole), so the byte reading is ruled out for this lock. x127 is the working scale for volume (UNCONFIRMED on device).
5. Machine: `kits/22/presets/404/parameters/0` = 0.0, which is machine 0, Single Player (agent F map).
6. Parameter 37 on Single Player: named volume by agent F with 8 of 13 votes. Name UNCONFIRMED.
7. Screen value: 101 under x127. UNCONFIRMED until the device shows the same number.

Source of the step 6 and 7 names: `/tmp/claude-1000/decode-M/` scratch notes (agent F). The names are not in the repo.

## Device tests (for the user, on the Tonverk; nothing was run on the device)

1. Volume scale: on one Single Player track, lock VOL to a value the screen shows as 101, save, and check the readback against the lock value 0.79527557. Confirms x127 and parameter 37.
2. Unlock condition: put a chance lock on the first note of a pattern, then a note with another pitch, then a note with the same pitch. Check whether the lock applies to the next note of any pitch (NextEvent) or only the next note of the same pitch (NextEventOfPitch).
3. Duration unit: set a DUR lock to one beat on a note trig, read back, and compare with 480 ticks (x480).
4. Chance percent: set a chance lock to 50 and check the screen shows 50 and the value is 50 under x100.
5. Group velocity: set VEL locks at 64 and 127 on two steps of one track, read the values back, and compare with the list of distinct group values (152 values, no single scale).
6. Repeat velocity: set a repeat velocity lock on a note with repeats on, and compare with the repeat_velocity values (mixed scale, 3 of 9 under x480).
7. Quantisation, BPM, note, euclid: set each once on a copy, save, then dump the copy with `decode_M_dump.py` to see the key shape (these families are absent from all 14 dumps).

## Not checked

- No device run, no card read or write, no project opened on the device. All meanings are UNCONFIRMED until a device test.
- `DEV-*` device saves were not dumped in this run.
- Orphan counts (100 event_mod, 96 group_mod in an earlier run) were not re-run here.
- Multi Player parameter names are not resolved.
- FX machine 23 parameter indices 156 to 163 are unmapped (earlier run).
- The `decode_M_*` scripts read the scratch dumps by default (`/tmp/claude-1000/decode-M/dumps`). Rerun the dump step first if the dumps are gone.
- Euclid, quantisation, BPM and note families are absent from every dump, so no values were decoded.

## Status counts

25 map rows (19 family rows, 6 structure rows), last status cell of each row:
- CONFIRMED: 6 (structure rows; the destination row is CONFIRMED for shape, with the meaning of the node index UNCONFIRMED).
- UNCONFIRMED: 9 (chance x3, repeat_time x3, duration x2, pitch velocity).
- UNKNOWN: 10 (repeat_enabled x3, repeat_velocity x3, group velocity, event velocity, event duration, zero-record composite row).

## Five most useful findings

1. Destination locks are keyed by D = track x 100 + suffix and I = node parameter index, both five-digit ids (structure table). Suffix 04 carries all 484 event-level locks.
2. NextEventOfPitch unlock byte equals the pitch_modifiers record id in 124 of 124 cases per family, and all 744 NextEventOfPitch records sit in the seven named projects. NextEvent (571 records) is used everywhere else.
3. duration and repeat_time fit x480 in every source (group duration 23/24, group repeat_time 18/18, pitch repeat_time 26/26), so one beat = 480 ticks is the working unit.
4. Group velocity has no single scale: 152 distinct values, byte/255 whole in 61 of them. Treat group velocity as a different encoding until the device test is done.
5. Five lock families (bpm, note, quantisation, euclid) are absent from all 14 dumps. Any device test on them is the only way to decode them.

## Commands

From the repo root, with the scratch dumps in `/tmp/claude-1000/decode-M/dumps`:
- `vendor/rocksdb/.venv/bin/python -I tools/research/decode_M_record_states.py /tmp/claude-1000/decode-M/dumps`
- `ls /tmp/claude-1000/decode-M/dumps/*.pkl | grep -v kits | xargs vendor/rocksdb/.venv/bin/python -I tools/research/decode_M_units.py`
- `vendor/rocksdb/.venv/bin/python -I tools/research/decode_M_links.py`
- `vendor/rocksdb/.venv/bin/python -I tools/research/decode_M_unlock_projects.py`
- `vendor/rocksdb/.venv/bin/python -I tools/research/decode_M_worked_example.py`
- `vendor/rocksdb/.venv/bin/python -I tools/research/decode_M_velocity_scale.py`
- `vendor/rocksdb/.venv/bin/python -I tools/research/decode_M_dest_table.py` (reads the `*.kits.pkl` dumps too; add `--kits` to `decode_M_dump.py` when regenerating them)
