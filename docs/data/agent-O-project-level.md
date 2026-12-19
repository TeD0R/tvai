# Agent O: project-level decode (2026-11-02, draft)

Status legend: CONFIRMED = exact matches in at least 3 independent records, no conflicting votes. UNCONFIRMED = fewer, conflicting or inferred. UNKNOWN = not decoded.
Every section below was produced by a script in `tools/research/decode_O_*.py`. Scripts read COPIES in `/tmp/claude-1000/decode-O/copies/` (19 folders: the 14 `User-Projects-20261102-1642` projects, `FACTORY_pipe` = `out-pipe-test/project-copies/Factory`, five `*-device-*` saves). The card was only read (`tomllib` on `.elmulti` files, `open(...,'rb')`). Nothing was written.

## Still unread / not run (as of 2026-11-02)

- Section 9 (`samples/<id>`, pool entries, BUFFER): one BUFFER entry only (census below). Pool id blocks not decoded.
- Section 10 (`wavetables`): NOT RUN in this pass. The earlier scratch script `decode_O_wavetable.py` was inconclusive and is not in the report.
- Section 11 (songs): NOT RUN. Songs were empty in the 20 copies according to the earlier census; not re-checked here.
- `auto_channels`, `kits/<k>/tag`, `ui_settings/data/subtracks/N` check against machine-2 tracks: NOT RUN in this pass.

## Table of contents

1. Multi-sampled instruments: `.elmulti` file to `sample_mappings` record (CONFIRMED for the fields listed)
2. Multi Player track to its mapping (CONFIRMED)
3. Multi-sample velocity byte (CONFIRMED for 8 values; drum-set rule differs, see there)
4. Loop and keep-looping fields (CONFIRMED)
5. Divergences between the card `.elmulti` files and project records (CONFIRMED as facts, cause UNCONFIRMED)
6. Multi-sample pool ids (UNCONFIRMED)
7. Card `.elmulti` file inventory (CONFIRMED counts)
8. Multi-sample device tests
9. Global state census: master, node_to_kit, kits, signal flow, sequencer, ui, global nodes, pool BUFFER, track input channels

## 1. Multi-sampled instruments: `.elmulti` file to `sample_mappings` record

Scripts: `tools/research/decode_O_multi_match.py` (all mappings), `tools/research/decode_O_multi_fieldmap.py` (one zone table).

Field-by-field, `.elmulti` (TOML, plain text) to project keys, for mapping `0000000000` ("Baffoon", `loaded_from` = `Baffoon.elmulti`), zone 0 (`fieldmap_baffoon.md` in scratch, run output):

| `.elmulti` field | file value | RocksDB key under `sample_mappings/<id>/data/` | stored |
|---|---|---|---|
| `name` | `'Baffoon'` | `name` | `Baffoon` (UTF-8) |
| `version` | 0 | none | not stored |
| `[[key-zones]] pitch` | 24 | `key_zones/<z>/data/nominal_pitch` | u8 24 |
| `key-center` | 24.0 | `key_zones/<z>/data/pitch_keycenter` | float32 24.0 |
| `[[key-zones.velocity-layers]] velocity` | 0.49411765 | `key_zones/<z>/data/velocity_layers/<l>/data/nominal_velocity` | u8 126 (0x7e) |
| `strategy` | `'Forward'` | `.../velocity_layers/<l>/data/strategy/data/tag` | `Forward` |
| `[[...sample-slots]] sample` | `'Baffoon-000-024-c0.wav'` | `.../sample_slots/<s>/data/sample_slot` | u32 6129, which is pool `samples/0000006129/data/data` = `.../Baffoon/Baffoon-000-024-c0.wav` |
| `loop-mode` | `'Forward'` | `.../sample_slots/<s>/data/loop_mode/some/data/tag` | `Forward` |
| `loop-start` | 165191 | `.../sample_slots/<s>/data/loop_start/some` | u32 165191 |
| `loop-end` | 182810 | `.../sample_slots/<s>/data/loop_end/some` | u32 182810 |
| `loop-crossfade` (absent in this slot) | - | `.../loop_crossfade/none` | not set |
| `keep-looping-on-release` (absent) | - | `.../keep_looping_on_release/none` | not set |
| no field | - | `trim_start/none`, `trim_end/none` | not set |

Whole-mapping result (`decode_O_multi_match.py`, 79 MultiSample mappings in `FACTORY_pipe`, each with its card file found):
- Zones: 2,398 zones compared; layer count matches in all (`layers ok` 2,398); slot count matches in 2,468 layers.
- Pitch and key-center match in 2,374 zones and differ in 24 (section 5).
- Strategy `Forward` matches in all 2,468 layers.
- Sample file name matches in 2,601 of 2,652 slots (51 differ, section 5).
- Loop-mode matches in 2,097 of 2,130 slots that carry one in the file (33 differ, section 4).
- loop-start, loop-end: 1,175 slots each, all match. loop-crossfade: 813 match.
- The same counts hold for the user copies of the factory structure (`UP_Factory`, `UP_Edewuuy`: 79 mappings each, same 8 mappings differ) and for the 3 MultiSample mappings of `UP_PRESUMABLE_EQUIPMENT` and `UP_PRESUMABLE_EQUIPMENTB`, which match with no differences (`match_user.txt`, run output). Records in `UP_Factory` and `UP_Edewuuy` repeat the factory content, so they are not independent evidence.
- Status: CONFIRMED for the key set and encodings in this table (exact value matches in more than 3 records).

Key encodings used by the table: `nominal_pitch` u8 MIDI note; `pitch_keycenter` float32 LE; `nominal_velocity` u8 (section 3); `sample_slot` u32 LE pool id; `loop_start`, `loop_end`, `loop_crossfade` u32 LE samples when present (`/some`); `loop_mode/some/data/tag` UTF-8 `Forward` or `Off`; `keep_looping_on_release/some` (a 1-byte leaf value, not decoded beyond that).
Writer rule (from the counts): a slot that the file does not mark with `loop-start` writes `loop_start/none`, `loop_end/none`, `loop_crossfade/none` (1,477 of 2,652 slots absent in the factory copy). `loop_mode` absent in the file (522 slots, all `none` in the project) writes `loop_mode/none`.

## 2. Multi Player track to its mapping

Script: `tools/research/decode_O_mp_link.py`.

- A SRC node (track N, node `N*100+4`) holds the machine at index 0. Multi Player is machine 1 (the same id as `gen_machine = '1'` in the factory presets, 117 presets).
- Its index 7 holds the sample mapping id (u32 as float32, same as the Subtracks rule in `docs/data/agent-B-eldrum-mapping.md`).
- Counts in `FACTORY_pipe` (`decode_O_mp_link.py`): 113 Multi Player nodes. Index 7 is a MultiSample mapping id for 101 of them (97 of those point at mapping 0 "Baffoon", the rest at 4 other mappings), a DrumSet for 2 (mapping 72 "3.5 layered"), a `kind none` mapping for 3, and 15 nodes have no index 7 (default). The 4 Multi Player nodes of `UP_PRESUMABLE_EQUIPMENT` and of `UP_PRESUMABLE_EQUIPMENTB` all point at index 7 = 1.0, which is mapping 1 "Zoo" (no `loaded_from`, so no card file).
- Worked pair: `FACTORY_pipe`, kit 0, track 3, node 304 (machine 1), index 7 = 0 -> mapping 0 "Baffoon" -> `Baffoon.elmulti` (the table in section 1).
- Status: CONFIRMED that index 7 of a Multi Player node is the mapping id (101 of 101 cases that resolve to a MultiSample mapping in the factory copy; 103 distinct (project, kit, track, mapping) pairs across the copies that were run).

## 3. Multi-sample velocity byte

Script: `decode_O_multi_match.py` (VELOCITY PAIRS, all copies together).

| `.elmulti` velocity (float) | project byte | `round(v*255)` | layers in the factory copy |
|---|---|---|---|
| 0.09803922 | 25 | 25 | 24 |
| 0.24313726 | 62 | 62 | 378 |
| 0.29411766 | 75 | 75 | 24 |
| 0.32941177 | 84 | 84 | 11 |
| 0.44705883 | 114 | 114 | 24 |
| 0.49411765 | 126 | 126 | 1,985 |
| 0.75294120 | 192 | 192 | 11 |
| 0.91764706 | 234 | 234 | 11 |

- Rule (CONFIRMED for these 8 values, 2,468 layers in the factory copy and 5,062 in the user copies): `nominal_velocity = round(velocity x 255)`.
- Conflict with the drum-set note in `docs/data/agent-B-eldrum-mapping.md`: there `velocity = 0.24705882` (= 63/255) is stored as 0x3e (62), so the drum-set rule is `round(v*255) - 1`. The multi-sample rule gives 63 for 0.24705882, but no multi-sample file has that value. The two rules are not yet the same formula. UNCONFIRMED for drum sets; device test D1.
- Writer: use `round(v*255)`; keep the velocity as the file gives it.

## 4. Loop and keep-looping fields

Script: `decode_O_multi_match.py` (LOOP and KEEP-LOOPING tables).

- `loop-mode` in the file (2,130 slots in the factory copy): `Forward` 1,854, `Off` 276. Project: `Forward` 1,854 as `loop_mode/some/data/tag` = `Forward` (match); `Off` 243 match; `Off` in file but `Forward` in project 33 (all from `Smear Wave`, mapping 25). Absent in file (522 slots): `loop_mode/none`.
- `keep-looping-on-release` in the file: 679 slots in the factory copy, each with `keep_looping_on_release/some`; the other 1,973 have `none`. Across the user copies: 1,358 with `some`, 4,072 `none`.
- Status: CONFIRMED for the state mapping (absent = none; present = some). The `Off` vs `Forward` disagreement is UNCONFIRMED (section 5).

## 5. Divergences between card `.elmulti` files and project records

Script: `decode_O_multi_match.py`, and `decode_O_elmulti_names.py` (names).

| Mapping (in factory copy) | Field | Count | Reading |
|---|---|---|---|
| 18 and 21 `Carma Kick` | pitch and key-center | 12 zones each (24 total) | from zone 8 on, the card file gives pitch 45 for sample `Carma Kick-000-044-g#1.wav`, the project gives 44 (the note in the name). The card toml skips 44 and 53 |
| 12, 46 `Dexhundred`; 47 `Utility Muffin 4`; 48 `Utility Muffin 2`; 51 `Degraded Piano` | sample name | 1, 5, 9, 11, 25 slots | the pool entry at the project's id is another file (for example `1_BD_3_5drive.wav`, `Bent metal-000-029-f0.wav`) |
| 25 `Smear Wave` | loop-mode | 33 slots | file says `Off`, project says `Forward` |

- The same 8 mappings differ in `UP_Factory` and `UP_Edewuuy`. `UP_PRESUMABLE_EQUIPMENT(B)` has none.
- Card-wide: the note in the sample file name (`-NNN-`) does not equal the toml `pitch` in 4,172 of 4,187 slots (`decode_O_elmulti_names.py`), so the name number is not a reliable pitch. The project's value (44) follows the name in the Carma Kick case; the card (45) does not. Which the device plays is a device test (D2).
- Status: the differences are CONFIRMED as facts; their cause is UNCONFIRMED (a device-side edit, or a card library file that changed after the factory project was made).

## 6. Multi-sample pool ids

- Every mapping slot holds a u32 pool id. Checked only for `Baffoon` zone 0 (ids 6129, 6128, 6127, descending with the slot order). Agent B's drum sets use the top block counting down from 8191; the multi-sample ids sit in the same high block (6100 to 6200 in `FACTORY_pipe`). Whether the rule is the same for every mapping is UNCONFIRMED.

## 7. Card `.elmulti` file inventory

Script: `tools/research/decode_O_elmulti_survey.py`.

- 110 `.elmulti` files under `1-Multi-sampled Instruments` (`tomllib` parse failures: 0). Top-level keys: `version` (always 0), `name`, `key-zones`.
- 3,623 zones; each zone has `pitch`, `key-center` and `velocity-layers`. Layers per zone: 1 in 3,488 zones, 3 in 57, 4 in 40, 6 in 38. 4,047 velocity layers, `strategy` always `Forward`.
- 4,187 sample slots: 3,977 layers with one slot, 70 with three (round robin, see device test D3). Slot keys: `sample` (4,187), `loop-start` 1,460, `loop-end` 1,460, `loop-crossfade` 1,031, `keep-looping-on-release` 881, `loop-mode` 3,119 (`Forward` 2,341, `Off` 778, absent 1,068).
- No `.elmulti` field is for trim or per-slot velocity beyond the layer.

## 8. Multi-sample device tests

- D1 (round robin): Load `Baffoon` (factory, Multi Player, 3 sample slots in each velocity layer, strategy `Forward`). Play one key three times on that track with the same velocity. Distinct samples on each hit means `Forward` with several slots cycles through them; one sample every time means the other way. Settles the meaning of `strategy = Forward` with 3 slots (70 layers in the card library).
- D2 (Carma Kick pitch): Load `Carma Kick` (factory, Multi Player, mapping 18 or 21 in the factory project). Play the keys 44 and 45 and the zone 8 sample name `Carma Kick-000-044-g#1.wav`. Which key sounds the `044` sample? Settles section 5 (card toml pitch 45 against project pitch 44).
- D3 (Smear Wave loop): Load `Smear Wave` (mapping 25 in the factory project). Hold a key on a long sample. Is it looping (Forward) or one-shot (Off)? The file says `Off` and the project says `Forward` on all 33 slots; settles which record the device uses.

## 9. Global state census

Scripts: `tools/research/decode_O_global.py` (master, node_to_kit, kits, signal flow, sequencer, ui; output `/tmp/claude-1000/decode-O/global.txt`, 20 copies) and `tools/research/decode_O_globalnodes.py` (global nodes, track input channels, pool BUFFER; output `/tmp/claude-1000/decode-O/globalnodes_all.txt`, one run per copy).

| Key | Count across the 20 copies | Status | Note |
|---|---|---|---|
| `master_track` pattern id | 20 copies, one value each (0, 1, 3, 4, 5, 112, 35 seen) | CONFIRMED that the value is present; meaning UNCONFIRMED | Matches the active pattern at save (hypothesis) |
| `node_to_kit` entries equal to master pattern id | 17 copies have entries; 16 copies match on every entry (158/158, 184/184, 172/172); `UP_Edewuuy` 172 of 173 (one entry is 0, master is 35) | CONFIRMED for equality (16 exact copies, one exception); meaning UNCONFIRMED | 3 copies have no entries (`DELICATE_PLAIN`, `INDIFFERENT_VERGE`, `INTEGRAL_AREOSOL`) |
| kit count | 128 in 17 copies, 34 in 2 (`FACTORY_pipe`, `UP_Factory`), 37 in 1 (`UP_Edewuuy`) | CONFIRMED as counts; the `kits/<k>/tag` value is UNKNOWN | Factory-style copies carry fewer kits |
| `signal_flow_version` | 40 in 16 copies, 33 in 4 (`FACTORY_pipe`, `UP_Factory`, `UP_Edewuuy`, `UP_THEORETICAL_TRANQUILLITY`) | CONFIRMED as values; meaning UNCONFIRMED | The two values follow the factory-style split |
| `sequencer_live_recording/data/note_quantization` | present with `none` in 16 copies (blank value) | CONFIRMED shape (16 of 16 identical); meaning UNKNOWN | Only in copies with signal flow 40 |
| `sequencer_live_recording/data/parameter_quantization` | `some`, u32 120 in 16 copies | CONFIRMED shape (16 of 16 identical); meaning UNCONFIRMED | 120 is one value in all copies, so it could be a default |
| `sequencer_live_recording/tag` | hex `4c6976655265636f7264696e675631` = ASCII `LiveRecordingV1`, 16 copies | CONFIRMED (16 of 16) | |
| `sequencer_live_recording_quantization/none` | present in 7 copies, some of them also among the 16 above | UNCONFIRMED | Looks like an older key name for the same setting; no value stored |
| `sequencer_pre_roll_length/none` | present with `none` in 20 copies | CONFIRMED shape | Value is not stored, so no value is decoded |
| ui `edit_track`, `keyboard_focus_track` | 4 hex digits, for example `0200`, `0f00`, `0800`; the two keys are equal in most copies | CONFIRMED as values (20 copies); meaning UNCONFIRMED | Reading as a little-endian u16 track index is the hypothesis; not tested on the device |
| ui `keyboard_octave` | u8: 0 in 13 copies, 254 in 5, 253 in 1, 255 in 1 | CONFIRMED as values; meaning UNCONFIRMED | Reading as a signed octave (-1 to -3, 0) fits the values, not tested |
| `global_parameters/data/nodes/02001` | 5 of the 7 copies run by `decode_O_globalnodes.py`: idx 1 = 35 or 32, idx 2 = 0 or 16, idx 3 = -6.75 or -22 | UNCONFIRMED; node meaning UNKNOWN | Values differ between copies; not tied to a manual control |
| global nodes `01611`, `01612`, `02006` | present in `FACTORY_pipe`, `UP_Factory`, `UP_Edewuuy` only (identical values in each) | UNCONFIRMED (3 copies, all from the same factory base) | `01612` idx 5 = -90, idx 7 = 1024; meaning UNKNOWN |
| global nodes `00002`, `00006`, `00007`, `01624`, `01625`, `01902` | `UP_PRESUMABLE_EQUIPMENT(B)` only | UNKNOWN | One copy only |
| pool BUFFER `samples/0000001024` (366 s capacity) | `FACTORY_pipe`, `UP_Factory` | UNCONFIRMED | The earlier note said `UP_Edewuuy` too; this run found it only in the two factory-base copies (correction) |
| `track_input_channels/0/data/channels/<n>/data/data` | identity 1 to 16 in 16 of 20 copies (absent in `FACTORY_pipe`, `UP_Factory`, `UP_Edewuuy`, `UP_THEORETICAL_TRANQUILLITY`) | CONFIRMED (16 of 16 present copies identical) | Meaning UNCONFIRMED; looks like input routing per channel index |

Not run: `auto_channels` (ChannelRoutingV1 against AutoChannelV1), the `ui_settings/data/subtracks/N` check against machine-2 tracks, the wavetable track reference, songs, `samples/<id>` pool id blocks.

## 10. Personal-project items (coordinator addition)

Source: `docs/data/personal-projects-extra.md`.

- `sequencer_live_recording/data/note_quantization` and `parameter_quantization`: see section 9 (present only in the personal and device copies).
- `track_input_channels/N/data/channels/N/data/data`: identity 1 to 16 in the 16 copies that have the key. Absent in `FACTORY_pipe`, `UP_Factory`, `UP_Edewuuy` and `UP_THEORETICAL_TRANQUILLITY` (the coordinator note expected absence only in Edewuuy and THEORETICAL TRANQUILLITY; the two factory-base copies also lack it). Status: CONFIRMED identity; UNCONFIRMED as input routing. Not tested against the USB IN recorder.
- `ui_settings/data/subtracks/N`: u8 values 0 to 7 across the copies (counts over the 20 copies: 0 in 34 entries, 1 in 2, 2 in 6, 3 in 2, 4 in 3, 5 in 3, 6 in 5, 7 in 3). The check against machine-2 tracks was NOT RUN.
- `wavetables/N`: NOT RUN in this pass (see the unread list).

Status summary for this section: CONFIRMED rows counted in section 9 and 10; UNCONFIRMED and UNKNOWN as listed.
