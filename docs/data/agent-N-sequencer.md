# Agent N: sequencer, pattern and track fields (decode wave, 2026-11-02)

Status: UNCONFIRMED draft until the main session checks it. Status labels follow the wave rule: CONFIRMED = exact-value matches in at least 3 independent records with no conflicting votes; UNCONFIRMED = fewer, conflicting or inferred; UNKNOWN = not resolved.

Script: `tools/research/decode_N_sequencer.py` (sections `events defaults pattern mutes chance`; read only). Full output of the last run: `/tmp/claude-1000/decode-N/run_all.txt` (scratch, lost on reboot; rerun the script to regenerate).

Evidence: the 14 device-made projects in `backups/card/User-Projects-20261102-1642/` named in the brief (CHARGING GREATCOAT, DELICATE PLAIN, DEXTEROUS IMPROVISER, Edewuuy, Factory, FITTING SILICA, IMMINENT ECHELON, INDIFFERENT VERGE, INTEGRAL AREOSOL, PRESUMABLE EQUIPMENT, PRESUMABLE EQUIPMENTB, RESTORED MALNUTRITIOS, THEORETICAL TRANQUILLITY, USABLE ADDITION) plus `backups/card/FITTING SILICA-device-20261101-2255`. That makes 15 copies. Not used: AI TECHNO 01 and its device saves (our writes), AI_TECHNO_DEMO, AI WRITE TEST, DUB TECHNO 01, out-projects. Each copy was copied to a temporary folder and opened read only there.

Two caveats on evidence:
- Edewuuy and Factory share 6,556 of their 6,563 distinct event signatures (schedule, group, pitch, velocity, duration), so they are not independent. Counts that include both are weighted toward that shared content.
- DELICATE PLAIN and INTEGRAL AREOSOL hold 1 and 4 events, so they add almost nothing.

## Summary of rows

Rows in sections 1 to 5: 63. By leading status label: CONFIRMED 43, UNCONFIRMED 14, UNKNOWN 6. Several CONFIRMED rows carry an UNCONFIRMED part in the same cell (for example the screen scale), which is written out there. The status column in each table is the authority. The five most useful findings for a writer:
1. Micro timing is a tick offset on the trig's own schedule: `schedule = group x 120 + offset`. 23,108 of 23,171 events have an offset in [-60, 60]. A writer that moves a trig must also write the matching `ticks/<schedule>` index entry (23,171 of 23,171 have one).
2. A chord is several note events with the same schedule (3,412 ticks hold 2 to 12 note events). `tools/tvproj.py add_note` already writes that correctly when called twice on one step.
3. Mute maps are 128-bit masks with bit n = MIDI note n, least significant bit first in each byte. Subtrack mutes are notes 60 to 72. Project-level mutes (`muted`, `muted_notes`) are the GLOBAL mode, pattern mutes (`mute/notes`) the PATTERN mode.
4. The writer copies scale, swing, chord, retrig and mute settings from the template pattern and sequence (`copy_tree`, `ensure_sequence`). A new pattern therefore inherits the template's name, mutes and chord settings. Only the BPM, length, CHANGE, RESET, page mode and sequence links are set explicitly.
5. Track SPEED is stored as a ratio `numer / denom` (for example 2/1 for SPEED 2, 1/8 for SPEED 1/8). The manual examples 1/8 and 2 match stored (1,8) x 7 and (2,1) x 3.

## 1. Trig events (`sequences/<S>/data/events/<E>`, `ticks/<T>/data/events/<E>`)

Script section: `events`. Counts over 23,171 event records in 15 copies: 19,843 `Note` and 3,328 `NoOp` (lock trigs, no pitch).

| Key | Meaning (manual) | Encoding | Evidence (counts) | Status |
|---|---|---|---|---|
| `events/E/data/schedule` | trig position, absolute | u32 LE ticks, 120 per step (manual 10.5 and 10.9 imply the 16-step page) | 23,171 of 23,171 records; the index key `ticks/<schedule>/data/events/E` exists in 23,171 of 23,171 | CONFIRMED |
| `events/E/data/group/some` | step the trig was placed on (zero-based) | u16 LE; group = round(schedule / 120) in 23,092 records; = round(...) mod 16 in 22 (page relative, unexplained); other in 57 | 23,171 records have group | CONFIRMED for the step; UNCONFIRMED for the 79 exceptions |
| micro timing: schedule minus group x 120 | MICRO TIMING, manual 10.5 (p. 42; no unit or range printed) | signed ticks | in [-60, 60]: 23,108; outside: 63 (values -115 to +115; a few far outliers, for example 15,324 at group 0). Top: 0 (20,573), +10 (358), -10 (277), -5 (223) | CONFIRMED for the structure; UNCONFIRMED for the screen unit and the range beyond 60 |
| `.../data/data/data/data/data/pitch/some` | NOTE trig | u8 MIDI note | 19,843 Note events have it; 0 NoOp events. Top: 60 (3,715), 69 (3,058), 62 (1,620) | CONFIRMED |
| `.../velocity/some` | VEL trig | u8, observed 15 to 255; 11,895 records; 201 in 6,554 | `velocity/none` in 11,276 records | CONFIRMED for the byte; UNCONFIRMED for the screen scale |
| `.../velocity/none` | VEL at the track default | none | 11,276 | CONFIRMED structure; meaning UNCONFIRMED (default equals `default_velocity`, not shown) |
| `.../duration/some` | LEN trig | u32 LE, 4 to 30,774; 971 distinct values; 11,192 records | top 112 (224), 240 (188), 77 (110) | UNCONFIRMED: ticks by the 120-per-step rule, not checked against the screen |
| `.../duration/none` | LEN at the track default | none | 11,979 | UNCONFIRMED (no data proves the default lookup) |
| chord (several notes on one step) | CHORD mode, manual 8.5.1 and 10.3 | several Note events with the same schedule | 3,412 ticks hold 2 to 12 note events (2 events: 2,349 ticks; 4: 229; 8: 92) | CONFIRMED |
| `ticks/<T>/data/events/<E>` | index of events by tick | empty value; key = schedule | 23,171 of 23,171 | CONFIRMED (a writer must keep it in step) |
| `.../data/data/tag` and `.../data/data/data/tag` | event kind | `EventDataV1` / `Note` or `NoOp` | Note 19,843; NoOp 3,328 | CONFIRMED |

## 2. Sequence defaults (`sequences/<S>/data/...`, 1,384 sequences)

Script section: `defaults`. Sequence S = P x 16 + T (checked in section 5).

| Key | Meaning (manual) | Encoding | Evidence | Status |
|---|---|---|---|---|
| `length` | track LENGTH, PER TRACK mode (10.9.2) | u32 ticks | 1,920 (16 steps) in 905; 15,360 in 126; 30,720 in 100 | CONFIRMED |
| `bpm` | (none on screen) | u32, BPM x 240 | 28,800 (120 BPM) in 1,384 | CONFIRMED value; role UNKNOWN (pattern BPM is the one that plays) |
| `default_note` | NOTE default (12.2) | u8 MIDI | 60 in 1,020 | CONFIRMED |
| `default_velocity` | VEL default (12.2) | u8 | 201 in 1,210 | CONFIRMED value; screen scale UNCONFIRMED |
| `default_note_duration` | LEN default (12.2) | u32 ticks | 480 in 1,171; 1,920 in 32; 15,360 in 28 | CONFIRMED value; screen mapping UNCONFIRMED |
| `default_chance/data/value` | PROB default (12.2) | u8 percent | 100 in 1,336 | CONFIRMED |
| `default_note_repeat_enabled` | RTRG (12.2) | u8 0 or 1 | 0 in 1,308; 1 in 76 | CONFIRMED |
| `default_note_repeat_time` | RTIM (12.2, 1/16 = one trig per step) | u32, unit not decided | 480 in 852; 60 in 427; 120 in 16; 240 in 16 | UNCONFIRMED (see device test 4) |
| `default_note_repeat_velocity` | RVEL (12.2, -1 to +1) | u8; 0 in 1,334; others 255, 127, 217, 27 | the signed reading is UNCONFIRMED | UNCONFIRMED |
| `default_note_repeat_euclidean_density` / `_length` | not found in the manual text | u8 | 8 in 1,384 (both) | UNCONFIRMED (manual has no entry; `grep -i euclid` finds nothing) |

## 3. Project track records (`tracks/<T>/data/...`, 240 records = 15 copies x 16)

| Key | Meaning | Encoding | Evidence | Status |
|---|---|---|---|---|
| `muted` | GLOBAL mute of the track (8.6) | u8 0/1 | 1 in 22 records | CONFIRMED (project mute mode is Global in 14 of 15 copies) |
| `muted_notes` | GLOBAL mute per subtrack | 16 bytes, bit n = MIDI note n, LSB first | 30 non-empty, all subsets of {60, 62, 64, 65, 67, 69, 71, 72} | CONFIRMED |
| `soloed`, `soloed_notes` | solo | u8 and 16 bytes | all 0 in 240 | UNKNOWN (no value other than 0) |
| `chance/data/value` | track PROB default | u8 percent | 100 in 238 | CONFIRMED |
| `default_note` | NOTE default | u8 | 60 in 210 | CONFIRMED |
| `default_velocity` | VEL default | u8 | 201 in 219 | CONFIRMED value |
| `default_note_duration` | LEN default | u32 ticks | 480 in 226 | CONFIRMED value |
| `default_note_repeat_enabled` | RTRG | u8 | 0 in 231; 1 in 9 | CONFIRMED |
| `default_note_repeat_time` | RTIM | u32 | 60 in 210; 480 in 16; 120 in 5 | UNCONFIRMED (unit, see device test 4) |
| `default_note_repeat_velocity` | RVEL | u8 | 0 in 233 | UNCONFIRMED |
| `note_repeat_euclidean_density` / `_length` | not in manual | u8 | 8 in 240 each | UNCONFIRMED |
| `own_bpm` | not on screen | u32 BPM x 240 | 28,800 in 240 | UNKNOWN (role) |
| `loop_point_behavior/data/data` | not on screen | u16; equals the track index in 144 records, other values in 96 | tag `PlaySequence` in 240 | UNKNOWN |
| `playback_direction` | not in the manual for sequencer tracks | tag `Forward` | 240 of 240 | CONFIRMED value only; manual mapping UNKNOWN |
| `playback_quantization_grid` | QUANTIZE (10.8) | u32 ticks; 120 | 240 of 240 | CONFIRMED |
| `playback_quantization_depth` | QUANTIZE TRK (10.8) | u8; 0 in 240 | 0 in 240 | UNCONFIRMED (range 0 to 127 seen in pattern rows) |
| `sequence_id` | track to sequence link | u16 = P x 16 + T | see section 5 | CONFIRMED |
| `transport_source`, `transport_sync_mode` | sync (not in this wave's manual sections) | tags `MasterTrack`, `Soft` | 240 of 240 each | UNKNOWN (role); constant in all copies |

## 4. Pattern metadata (`patterns/<P>/data/metadata/data/...`, 105 patterns)

Script section: `pattern`.

| Key | Meaning (manual) | Encoding | Evidence | Status |
|---|---|---|---|---|
| `bpm` | pattern tempo | u32, BPM x 240 | 28,800 in 17; 30,480 in 7 | CONFIRMED (already decoded, agent F) |
| `pattern_length` | steps in the pattern (10.9) | u32 ticks | 1,920 in 103; 1,800 in 2 | CONFIRMED |
| `change_quantization` | CHANGE (10.9) | u32 ticks, 120 per step | 1,920 in 65; 7,680 in 19; 3,840 in 13; 30,720 in 4 | CONFIRMED |
| `reset_length` tag and `data/data` | RESET (10.9) | tag `Infinite` (94) or `Finite` (11) with u32 ticks: 15,360 (5), 7,680 (4), 30,720 (2) | CONFIRMED tag; ticks UNCONFIRMED |
| `page_mode/data/tag` | PAGE MODE (10.9) | `Track` 99, `Pattern` 6 | CONFIRMED tags |
| `swing` | SWING (7.5.1, p. 29): ratio 50 to 80 percent, default 50 | u8 percent | 50 in 95; 58 in 4; 53, 57, 55 in 2 each | CONFIRMED (manual range 50 to 80 and default 50) |
| `global_quantization_depth` | PATTERN quantise (10.8) | u8; 0 in 102; 127 in 2; 4 in 1 | the value 127 matches the manual's "higher value, more quantisation" but its scale is not known | UNCONFIRMED |
| `scale_config/data/scale/data/tag` | SCALE (8.5.1, Appendix C p. 119) | tag from the scale name: Aeolian 80, Chromatic 9, Phrygian 6, Dorian 2, Iwato 2, InSen 2, Lydian 2, Ionian 1 | every seen name is in Appendix C (IN-SEN is `InSen`, IONIAN is `Ionian`); the CamelCase rule for the other names is UNCONFIRMED | CONFIRMED for the 8 seen names |
| `scale_config/data/root/data/note` | ROOT (8.5.1) | u8, values 0 (83), 1, 3, 6, 2, 9, 8, 4 | that 0 means C is UNCONFIRMED | UNCONFIRMED |
| `scale_config/data/chord_mode/data/tag` | CHORD on or off (8.5.1) | `Off` 95, `On` 10 | matches the manual's CHORD on/off | CONFIRMED |
| `scale_config/data/chord_form/data/tag` | SHAPE (8.5.1 example 1-3-5 and 1-3-5-7) | `OneThreeFive` 96; `OneThreeFiveSeven` 6; `OneFive` 2; `OneTwoFive` 1 | the first two match the manual's examples; `OneFive` and `OneTwoFive` are not named in the manual | CONFIRMED for two; UNCONFIRMED for two |
| `scale_config/data/chord_pattern/data/tag` | TYPE (8.5.1, chord types MAJ, MIN, ...) | `Major` 98; `Minor` 7 | inferred from the manual's TYPE list | UNCONFIRMED |
| `scale_config/data/note_input_behavior/data/tag` | GUIDE (8.5.1; OFF, LIGHT, SNAP, FILTER) | `Off` 86; `Lock` 13; `Lead` 4; `Snap` 2 | the manual says "FILTER set to LOCK" (8.5.1), so `Lock` is probably FILTER; `Lead` has no manual name | UNCONFIRMED; `Lead` UNKNOWN |
| `tempo_scale` numer and denom | pattern tempo scale (not on screen) | u8 1 and 1 | 105 of 105 | CONFIRMED (unused) |
| `name` | pattern name | text | empty in 39; non-empty in 66 | CONFIRMED |

## 5. Pattern tracks (`patterns/<P>/data/tracks/<T>/data/...`, 1,680 rows = 105 patterns x 16 tracks)

| Key | Meaning (manual) | Encoding | Evidence | Status |
|---|---|---|---|---|
| `sequence_id` | track to sequence link | u16 = P x 16 + T (T zero-based) | 1,680 of 1,680 match | CONFIRMED |
| `mute/data/notes` | PATTERN mute, per subtrack (8.6) | 16 bytes, bit n = MIDI note n, LSB first | 11 non-empty rows; all subsets of {60, ..., 72}; the set {62, 64, 65, 67, 69, 71, 72} in 3 rows | CONFIRMED |
| `mute/data/direct` | not named | u8; 1 in 4 rows (all in Edewuuy, with empty note masks) | 4 | UNKNOWN |
| `note_mutes_enabled` | not named | u8; 1 in 1,169; 0 in 511 | 1,680 | UNKNOWN |
| `bpm_mode/data/data/data/numer` / `denom` | track SPEED (9.9.2, 10.9.2) | ratio numer / denom | (1,1) 1,645; (1,2) 12; (1,4) 8; (1,8) 7; (2,1) 3; (3,1) 3; (2,3) 2 | CONFIRMED (manual 1/8 and 2 match) |
| `bpm_mode/data/tag` | | `GlobalRelative` | 1,680 | CONFIRMED value |
| `playback_direction` | | `Forward` | 1,680 | CONFIRMED value only |
| `playback_quantization_grid` | QUANTIZE | u32 ticks, 120 | 1,680 | CONFIRMED |
| `playback_quantization_depth` | QUANTIZE TRK (10.8) | u8; 0 in 1,673; 127 in 6; 4 in 1 | the scale is not decoded | UNCONFIRMED |

Mute modes (project level, `ui_settings/data/mute_mode/data/tag`): `Global` in 14 copies, `Pattern` in 1 (manual 8.6 says GLOBAL is saved with the project). Status CONFIRMED.

## 6. Trig probability (`sequences/<S>/data/group_modifiers/<G>/data/chance`)

Script section: `chance`. Group modifiers carry `chance/none` in all 5,002 records and `chance/some` in none. So a trig's probability is the track default (100) unless a lock trig sets `plock_chance`, which another unit decodes. Status: CONFIRMED for the default inheritance in these 15 copies.

## 7. Key shapes in this unit

Checklist: `docs/data/factory-key-shapes.txt`. Covered by a row above:
- Pattern metadata: 28 shapes, all covered in section 4 except the sub-shapes `scale_config/tag` and `tag` (type tags, constant).
- Pattern tracks: 15 shapes, covered in section 5.
- Project tracks: 33 shapes, covered in section 3 (type tags and `data/tag` enums listed; the `loop_point` and `transport` shapes UNKNOWN).
- Sequence defaults, length and bpm: 12 shapes, covered in section 2.
- Events and ticks index: 14 shapes (11 event plus 3 index), covered in section 1.
- `group_modifiers` chance: 1 shape, covered in section 6. Other modifier families (`event_modifiers` 59 shapes, `group_modifiers` other 69 shapes, `pitch_modifiers` 53, `tick_modifiers` 1) are lock and condition families and belong to other units. Not decoded here.

## 8. What `tools/tvproj.py` writes for each field

Read from the code (not run against a device).
- Pattern: `bpm` written (`ensure_pattern`, BPM x 240). `pattern_length` and `change_quantization` written as steps x 120. `page_mode` written as `Track`; `reset_length` tag written as `Infinite` only (other values raise).
- Pattern from template: `scale_config` (all tags), `swing`, `global_quantization_depth`, `tempo_scale` and `name` are copied from the template pattern by `copy_tree`. `name` is copied too, so a new pattern carries the template's name.
- Pattern tracks: `sequence_id` written (P x 16 + T). `mute`, `note_mutes_enabled`, `bpm_mode`, `playback_*` are copied from the template pattern, so template mutes reach every new pattern.
- Sequence: `length` written (steps x 120). `bpm` and every default (`default_note`, `default_velocity`, `default_note_duration`, `default_chance`, `default_note_repeat_*`, euclid) are copied from the template sequence by `ensure_sequence`.
- Events (`add_note`): `schedule` = (step - 1) x 120, `group/some` = step - 1, `pitch/some` written, `duration/none` and `velocity/none` written (track defaults), and the `ticks/<schedule>` index written. `set_velocity` writes `velocity/some`. Chords work when `add_note` is called several times on one step.
- Not written: micro timing (every trig sits on the grid), `duration/some` (so LEN is always the track default), retrig (inherits the template default), chance locks, mutes (inherit), project tracks (inherit from the template project), and `own_bpm` or the sequence `bpm` (inherit 28,800).

Risk to report: inheritance from one template project means every new pattern carries that template's mutes, retrig defaults, chord settings and name. The template is the user's choice, so a project built from a template with mutes set will be muted in every new pattern.

## 9. Device tests (for the main session to merge)

Each test reads back with the same script after a SAVE and a disk-mode copy. Use a new project folder, never the card's live project.
1. Micro timing and its unit. Project `DECODE N`, pattern A01, track 1, step 2 (kick). Hold [TRIG] on step 2 and press [RIGHT] once, read the MICRO TIMING value on screen. Repeat with [UP] once. Save. Settles: ticks per screen unit and the sign. Then move the same trig with [RIGHT] until it crosses the next step and save again: settles the group rule for offsets beyond 60 ticks (the 63 outliers).
2. Velocity scale. Track 1, steps 1 to 3, set VEL to 127, 64 and 8 (hold [TRIG], then DATA ENTRY). Save. Settles: byte = screen x 255 / 127 or another scale (expected byte 255, 128, 16).
3. Length scale. Track 1, step 5, LEN set to 1/16 (or the shortest value the screen shows), then 1 bar. Save. Settles: `duration/some` in ticks (120 per step) against the screen value. Also set the track default LEN with no trig held, add a trig without changing its LEN, and check it stores `duration/none`.
4. Retrig defaults. On a fresh track with no trig held, set RTIM to 1/16, 1/32 and 1/8 in turn, saving after each. Read `default_note_repeat_time` (expected 120, 60, 240 if ticks per retrig; or the values seen). Also read the factory default on a fresh track. Then set RVEL to -1, -0.5, +0.5 and +1 and read `default_note_repeat_velocity`. Settles: RTIM and RVEL encodings.
5. Root note. Pattern A02, set ROOT to C, then D, then B. Read `scale_config/root`. Settles: whether 0 means C.
6. Note input behaviour. Set GUIDE to OFF, LIGHT, SNAP, FILTER in turn (CHORD off) and read `note_input_behavior` each time. Settles `Lock`, `Lead` and `Snap`.
7. Chord shape and type. With SCALE set to CHROMATIC, set TYPE to MAJ and to MIN, and SHAPE to 1-5 and 1-2-5. Read `chord_pattern` and `chord_form`. Settles `OneFive`, `OneTwoFive`, `Major` and `Minor`.
8. Mutes. In PATTERN mute mode mute only subtrack 3 of a Subtracks track (note 64) on A01, then only subtrack 1 (note 60). Read `mute/notes`. In GLOBAL mode mute track 2 and read `muted`. Settles `direct` and `note_mutes_enabled`.
9. Track SPEED 2/3 and 3/4 on track 3 of A01 (2/3 is not in the manual's examples). Read `bpm_mode` numer and denom.

## 10. Not checked

- Screen values of VEL, LEN, RTIM, RVEL, micro timing and ROOT (no manual numbers exist; device tests 1 to 5).
- The euclidean retrig keys: the manual text has no entry for them (`grep -i euclid` finds nothing), so their screen name is unknown.
- Trig conditions, lock trigs, `plock_*`, `tick_modifiers` and `pitch_modifiers`: other units (agents J and M).
- Songs and the `own_bpm` and `loop_point_behavior` roles (no manual text found).
- Other projects: the sample of 15 copies is small; the mute and retrig statistics rest on 1 to 3 projects each.
- Writing: nothing written to any project, card or backup. `tools/tvproj.py` was read, not run.

## Still unread / not run

- Nothing from the section list is open. Device tests 1 to 9 are for the main session.
- Section 6 (chance) has one row only; its status is stated in the section.
