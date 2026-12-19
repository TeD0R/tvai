# Agent F: tvpst parameter names to kit node and parameter index

Date: 2026-11-01. Status: partly CONFIRMED. Rows marked CONFIRMED have exact-value support from several presets or project nodes. Rows marked UNCONFIRMED are inferred or have conflicting votes. Rows marked UNKNOWN were not resolved.

Scripts and intermediate files are in `/tmp/claude-1000/agentF/` (scripts in `/tmp/claude-1000/agentF/scripts/`). No file on the card was written, and no project was opened on the card. All reads used copies in `/tmp/claude-1000/agentF/proj/`.

## 1. Summary

- Kit parameter key: `/project/data/kits/<K>/data/presets/<N>/data/parameters/<I>/data/data`, a float32 LE value. `K` is the pattern (kit) number, `N` = track x 100 + suffix, `I` = parameter index.
- Values are stored exactly as the `.tvpst` value strings (float32 shortest form), for example `gen_drum_voice0_pan = '0.5078125'` is stored as 0.5078125 at node 704, index 166 in Factory kit 6. Enumerations are stored as integers in float form (SRC machine, FX machine, LFO destination -1 = none).
- CONFIRMED: the Subtracks voice block. Voice k (0 to 7) lives at voice0 index + 54 k (section 5.1). 25 voice-0 rows are supported by exact values.
- CONFIRMED: SRC machine at node X04 index 0 (values 0, 1, 2 match `gen_machine`). Sample pool id at X04 index 7 for Single Player.
- UNCONFIRMED: LFO speed (index 0), multiplier (index 1), destination (index 2). LFO FX machine ids at X05/X06 index 0 match the preset families (13 compressor presets with machine 2, and so on).
- Discrepancy: the compressor is FX machine 2 in all 13 presets that carry compressor keys, but node 1604 (track 16 mix FX) index 0 = 3.0 after the user added a compressor on device. The mix FX list may number machines differently. UNCONFIRMED.
- TRIG page: most fields are stored per sequence (`sequences/<S>/data/default_*`) or per group (`group_modifiers`). Track length, speed (scale), pattern change and reset are stored at the pattern level (section 6).

## 2. Inputs and counts

- Presets: 178 `.tvpst` files. 175 in `Elektron/Tonverk Factory Library/4-Presets`, 2 in `User/Presets` (`AIO`, `AI DUB MONO`), 1 pipe-test file. 890 distinct parameter keys. 59 keys occur in all 178 files. Parse failures: 0 (`preset_inventory.py`).
- Machine counts by `gen_machine`: 0 (Single Player) 27 presets, prefix `gen_oneshot_` (1,755 keys). 1 (Multi Player) 117 presets, prefixes `gen_multi_` (6,890) and `gen_drum_` (1,752). 2 (Subtracks) 34 presets, prefix `gen_drum_` (11,630).
- Project copies: 19 (14 from `backups/card/User-Projects-2026-11-01-before-techno01`, 5 from `out-pipe-test/project-copies`). Kit parameter rows: 125,827 float32 rows. Node suffix counts (all rows): 04: 82,858; 05: 19,871; 06: 9,892; 07: 3,722; 02: 2,999; 01: 1,865; 00: 964; 10: 1,929; 09: 647; 08: 319; 11 to 14: 589; 15 and 16: 6 each. Track 17 (node 1700) appears in 50 rows.
- Projects store only some parameters. `AI TECHNO 01 (device saved)` kit 0 holds only node X04 (parameters 0 and 7) and node 1604 (parameter 0 = 3.0). Other nodes are absent, so the stored set is probably the non-default set. UNCONFIRMED.

## 3. Preset key inventory

- Universal keys (all 178 files): `aftertouch_mod*`, `arp_enabled`, `arp_mode`, `arp_note_length`, `arp_range`, `arp_speed`, `breath_control_mod*`, `fx1_machine`, `fx2_machine`, `gen_machine`, `lfo1_*` (depth, destination, multiplier, smoothing, speed, start_phase, trig_mode, waveform), `lfo2_*` (plus `lfo2_fade`), `modwheel_mod*`, `pitchbend_mod*`.
- Enumeration values are strings (`'Sine'`, `'Triangle'`, `'Free'`, `'Forward'`). Their numeric storage is not mapped (UNKNOWN).
- FX families (preset counts, from `fx1_machine` and `fx2_machine`):

| Machine value | Family (key prefix) | fx1 presets | fx2 presets |
|---|---|---|---|
| 0 | none | - | - |
| 1 | `d_grader` | 6 | 5 |
| 2 | `compressor` | 13 | 15 |
| 3 | `comb` | 13 | 7 |
| 4 | `panoramic` | 26 | 8 |
| 5 | `saturator` | 14 | 56 |
| 6 | `filterbank` | 4 | 5 |
| 7 | `infinite` (flanger) | 2 | 4 |
| 8 | `stege_fyra` | 1 | 4 |
| 9 | `fazer` | 10 | 7 |
| 13 | `dirtshaper` | 52 | 19 |

  Each preset has exactly one family per FX slot (checked with `presets_by_machine.py` and the FX family script). Value 12 appears in project nodes but in no preset (UNKNOWN).

## 4. Kit node inventory (project copies)

- Suffix 04 is the SRC node. Index 0 holds the machine (values seen 0 to 25, with 0, 1, 2, 3, 6, 7, 17 and 25 most common). Index 7 holds the sample pool id for Single Player (0 for most rows, 1 to 9 in user projects) or the sample mapping id for Subtracks.
- Suffix 05 and 06 are the two insert FX. Index 0 holds the FX machine. Most common values in project nodes: 13 (333 nodes at suffix 05), 12 (105), 1 (94), 0 (71), 9 (65), 5 (63), 3 (56), 2 (47). Index 7 is a float.
- Suffix 01 and 02 are LFO 1 and LFO 2. Index 0 = speed (values 32, 8, 16, 24, 64). Index 1 = multiplier. Index 2 = destination (-1 in 82 LFO 1 nodes and 112 LFO 2 nodes; other values are destination ids).
- Suffix 04 nodes carry 300+ indices in the Subtracks presets (up to index 594 in the Factory copy).

## 5. Name to node to index table

Encoding for every row: the stored float32 equals the preset value string (exact float32 equality). Scale is the raw preset value (no normalisation of its own).

### 5.1 Subtracks voice block (`gen_drum_voice<k>_<name>`, node X04, index = voice0 index + 54 k)

Source: `strong_rare_votes.tsv` (monotone alignment of 12 strong preset to node pairs, matched at least 30 values and 75% of stored indices, distinctive values only), checked by `verify_voice.py` over all Subtracks presets with a paired node (80 gen pairs in `lcs_pairs.tsv`; 11 of them are Subtracks presets). "Equal" counts the voices 0 to 7 where the node value at the predicted index equals the preset value. "Differ" counts voice rows where the node holds another value. "Absent" counts voice rows with no stored value (mostly preset defaults that the node does not store).

| Name (voice 0) | Index (voice 0) | Strong votes | Verify equal | Verify differ | Verify absent | Status |
|---|---|---|---|---|---|---|
| `gen_drum_voice0_tune` | 139 | 3/3 | 77 | 1 | 10 | CONFIRMED |
| `gen_drum_voice0_loop_point` | 143 | 7/7 | 72 | 0 | 16 | CONFIRMED |
| `gen_drum_voice0_overdrive` | 144 | 2/2 | 25 | 7 | 56 | UNCONFIRMED (7 differ) |
| `gen_drum_voice0_width` | 146 | 2/2 | 15 | 3 | 70 | UNCONFIRMED (3 differ) |
| `gen_drum_voice0_filter_type` | 147 | 1/1 | 17 | 0 | 71 | CONFIRMED |
| `gen_drum_voice0_filter_frequency` | 148 | 6/6 | 25 | 1 | 62 | CONFIRMED |
| `gen_drum_voice0_filter_resonance` | 149 | 6/6 | 21 | 0 | 67 | CONFIRMED |
| `gen_drum_voice0_filter_env_delay` | 150 | 3/3 | 4 | 0 | 84 | CONFIRMED (few values) |
| `gen_drum_voice0_filter_env_attack` | 151 | 4/4 | 11 | 0 | 77 | CONFIRMED |
| `gen_drum_voice0_filter_env_decay` | 152 | 6/6 | 14 | 0 | 74 | CONFIRMED |
| `gen_drum_voice0_filter_env_depth` | 155 | 4/4 | 17 | 0 | 71 | CONFIRMED |
| `gen_drum_voice0_amp_env_hold` | 160 | 2/2 | 87 | 1 | 0 | CONFIRMED |
| `gen_drum_voice0_amp_env_decay` | 161 | 2/2 | 87 | 1 | 0 | CONFIRMED |
| `gen_drum_voice0_volume` | 165 | 4/6 (2 conflicting votes) | 44 | 5 | 39 | CONFIRMED (majority) |
| `gen_drum_voice0_pan` | 166 | 1/1 | 42 | 1 | 45 | CONFIRMED |
| `gen_drum_voice0_lfo1_depth` | 175 | 1/1 | 16 | 0 | 72 | CONFIRMED |
| `gen_drum_voice0_lfo2_speed` | 176 | 1/1 | 6 | 0 | 82 | CONFIRMED (few values) |
| `gen_drum_voice0_lfo2_multiplier` | 177 | 1/1 | 7 | 0 | 81 | CONFIRMED (few values) |
| `gen_drum_voice0_mod_env_decay` | 187 | 2/2 | 7 | 0 | 81 | CONFIRMED (few values) |
| `gen_drum_voice0_mod_env_depth` | 192 | 2/2 | 9 | 0 | 79 | CONFIRMED (few values) |

Rejected or unresolved from the same run:
- `gen_drum_voice0_amp_env_release` at 95: 2 equal, 20 differ. Rejected. The value 0.2519685 is not at index 95 in the voice block.
- `gen_drum_voice0_lfo1_speed` at 99: 1 equal, 4 differ. Rejected.
- `gen_drum_voice0_mod_env_release` at 187: the same index as mod_env_decay, with conflicting votes. UNKNOWN.
- `gen_drum_voice0_filter_env_sustain` (153) and `gen_drum_voice0_filter_env_release` (154): 154 holds 0.11023622 in Factory kit 6 node 704, the same value as the preset `filter_env_release`. UNCONFIRMED.
- `gen_drum_voice0_amp_env_attack`, `amp_env_sustain`, `amp_mode`, `stereo_spread`, `sample_start`, `play_mode`, `play_length`, `base`, `lfo1_*`, `lfo2_fade`, `lfo2_destination`, `mod_env_attack`, `mod_env_sustain`, `mod_env_destination`: no rule established. UNKNOWN or UNCONFIRMED (conflicting votes at 140 to 143, 161, 194 and 245).

Totals for the verification run: 184 name rows with a voice-block prediction, 608 equal, 49 differ, 1,367 absent (all voices).

### 5.2 Subtracks non-voice gen names

- `gen_drum_tune` (8 of 7 votes at index 8), `gen_drum_gain` (9, 6 of 7 votes), `gen_drum_note_priority` (7, 7 of 7), `gen_drum_velocity_curve` (46, 1 of 2 votes), `gen_drum_filter_routing` and `gen_drum_mapping_slot` (no votes). Status: UNCONFIRMED. Votes are weak (7 or fewer each).

### 5.3 Single Player and Multi Player gen names

- Not resolved. Single Player (`gen_oneshot_*`) and Multi Player (`gen_multi_*`) votes are at most 11 for any name, and the strong pair filter found no Single Player pair. All rows UNKNOWN. Examples of weak votes, not used: `gen_oneshot_poly_mode` at 0 (11 votes), `gen_multi_poly_mode` at 0 (1 vote).

### 5.4 SRC machine and sample (node X04)

| Preset name | Node | Index | Evidence | Status |
|---|---|---|---|---|
| `gen_machine` | X04 | 0 | DUNK KIT (`013`) preset value 2 = Factory kit 6 node 704 index 0 = 2.0. Values 0, 1 and 2 are the only machines in presets. Pairing rule required index 0 = `gen_machine` for all 12 strong pairs | CONFIRMED |
| sample id (Single Player) | X04 | 7 | `AI TECHNO 01 (device saved)` kits 0 to 7: index 7 holds ids 1 to 9 in each kit's track pattern. The pool id matches the sample list in `samples/` | CONFIRMED (device copy) |
| sample mapping id (Subtracks) | X04 | 7 | DEXTEROUS IMPROVISER, IMMINENT ECHELON and DELICATE PLAIN point at mapping 0 (`docs/data/agent-B-eldrum-mapping.md`) | UNCONFIRMED |

### 5.5 LFO (node X01 for LFO 1, X02 for LFO 2)

| Preset name | Index | Values seen in project nodes (count of nodes) | Status |
|---|---|---|---|
| `lfo1_speed`, `lfo2_speed` | 0 | 32 (197 of 360 LFO 1 nodes; 319 of 545 LFO 2 nodes); 8, 16, 24, 64 | UNCONFIRMED (value sets fit; no preset pair) |
| `lfo1_multiplier`, `lfo2_multiplier` | 1 | LFO 1: 1 (237 nodes); LFO 2: 3 (267 nodes). Presets: default `lfo1_multiplier` = 1, `lfo2_multiplier` = 3 | UNCONFIRMED (defaults fit, 504 nodes) |
| `lfo1_destination`, `lfo2_destination` | 2 | -1 (82 LFO 1 nodes, 112 LFO 2 nodes). Other values are destination ids, not decoded | UNCONFIRMED |
| `lfo1_depth`, `lfo2_depth` | 3 | 0 in most nodes; -17.8 and 39.8 in others | UNCONFIRMED (not checked against presets) |
| `lfo*_waveform`, `lfo*_trig_mode`, `lfo*_start_phase`, `lfo*_fade`, `lfo*_smoothing` | 4 to 8 | not mapped | UNKNOWN |

Note: the voice LFO inside the Subtracks block (`gen_drum_voice0_lfo1_depth` at 175, verified) is a different node. The track LFO page (`lfo1_*` in presets) lives at X01/X02.

### 5.6 FX machine (nodes X05 and X06, index 0)

- The preset families in section 3 give the machine number for each value. Only the compressor link is tested directly here: all 13 presets with `fx1_machine = 2` carry only compressor keys, and all 15 `fx2_machine = 2` presets carry only compressor keys. So machine 2 = compressor (CONFIRMED for insert FX, 13 and 15 presets).
- Conflict: `AI TECHNO 01 (device saved)` kit 0 node 1604 index 0 = 3.0 after the user put a compressor on track 16 MIX FX 1. Node 1604 is a SRC-suffix node on a mix track, so the mix FX list may number machines differently from the insert FX list. UNCONFIRMED. Do not reuse 3 for compressor on insert FX.
- FX parameters (for example `fx1_compressor_threshold`) are not mapped. UNKNOWN.

### 5.7 Other names

- `arp_*`, `pitchbend_mod*`, `modwheel_mod*`, `aftertouch_mod*`, `breath_control_mod*`, `midi_*`, `fx*_machine` on nodes 08, 09, 10 and 14: not mapped. UNKNOWN.

## 6. TRIG page, track length, speed, pattern change and reset

Pattern-level keys are under `/project/data/patterns/<P>/data/metadata/data/`. Track-level keys are under `/project/data/patterns/<P>/data/tracks/<T>/data/`. Sequence keys are under `/project/data/sequences/<S>/data/`, with `S` = P x 16 + (T - 1) (CONFIRMED in `tvproj.py`, `seq_id_for`). Counts are over the 19 copies (151 pattern metadata sets, 2,416 track sets, 1,866 sequences).

| Setting (manual page) | Stored at | Encoding | Counts and evidence | Status |
|---|---|---|---|---|
| Pattern BPM | `metadata/data/bpm` (u32) | BPM x 240 (28800 = 120; 30720 = 128; 31920 = 133) | 36 distinct values, 151 patterns | CONFIRMED |
| Pattern length | `metadata/data/pattern_length` (u32) | ticks, 120 per step (1920 = 16 steps) | 149 patterns 1920, 2 patterns 1800 | CONFIRMED |
| Swing | `metadata/data/swing` (u8) | 50 = no swing | 136 at 50; 58, 53, 57 in others | CONFIRMED (default) |
| CHANGE (pattern change, 10.9) | `metadata/data/change_quantization` (u32) | ticks: 1920 = 16 steps, 3840 = 32 steps | 104 at 1920, 20 at 7680, 15 at 3840, 6 at 30720. The user's edit (1920 to 3840) is present in `AI TECHNO 01 (device saved)` pattern 0 | CONFIRMED (encoding from 120 ticks per step); the 1920 to 3840 edit is the user's report, checked only in the device copy |
| RESET (pattern reset, 10.9) | `metadata/data/reset_length`: tag `Infinite` (no data) or tag `Finite` with `data/data` (u32 ticks) | INF = `Infinite`; a number of steps = `Finite`, value in ticks | Infinite: 138 patterns. Finite: 13 patterns, values 15360 (6), 7680 (4), 30720 (3) | CONFIRMED (tags); UNCONFIRMED (ticks for the reset steps, by the same 120 rule) |
| PAGE MODE (per pattern or per track, 10.9) | `metadata/data/page_mode/data/tag` | `Pattern` or `Track` | Track: 134 patterns, Pattern: 17. The device copy pattern 0 reads `Track`. The "from Pattern" starting state is not in any copy | CONFIRMED (tag values); UNCONFIRMED (before state) |
| Pattern tempo scale | `metadata/data/tempo_scale/data/numer` and `denom` (u8) | 1/1 in all rows | 151 of 151 at 1/1. Not the track speed | CONFIRMED (unused in copies) |
| Track SPEED (10.9.2) | `tracks/<T>/data/bpm_mode/data/data/data/numer` and `denom` (u8) | numerator/denominator, so 1/8 = (1, 8), 2 = (2, 1), 3 = (3, 1) | (1,1): 2,366 rows (default); (1,2): 18; (1,4): 10; (1,8): 10; (2,1): 4; (2,3): 3; (3,1): 5. The value 3/4 is not present in any copy | CONFIRMED (ratio storage); UNCONFIRMED (display names for 2/3 and 3/4) |
| Track LENGTH (10.9.2) | `sequences/<S>/data/length` (u32) | ticks (1920 = 16 steps) | Linked sequence lengths: 1920 (1,162), 15360 (189), 30720 (150), 7680 (140), 3840 (95), 23040 (30), 1800 (20). 551 tracks have no sequence | UNCONFIRMED (per-track length set in PER TRACK mode; not tested on device) |
| Track mute | `tracks/<T>/data/mute/data/notes` (16 bytes) and `direct` | bitmask | 2,407 rows all zero | CONFIRMED (format), UNCONFIRMED (bit order) |
| Track playback direction | `tracks/<T>/data/playback_direction/data/tag` | `Forward` | 2,416 of 2,416 | CONFIRMED (only value seen) |
| Track playback quantisation | `tracks/<T>/data/playback_quantization_grid` (u32), `_depth` (u8) | grid 120 ticks; depth 0 (127 in 9 rows) | grid 120 in 2,416 rows | CONFIRMED |
| Track sequence link | `tracks/<T>/data/sequence_id` (u16) | P x 16 + T | 1,664 links, 0 mismatches (`agent-C-sequencer-fields.md`) | CONFIRMED |

TRIG page (manual 12.2 and 12.3):

| Parameter | Stored at | Encoding | Counts | Status |
|---|---|---|---|---|
| NOTE (trig note) | Event `pitch/some` (u8) per trig; sequence `default_note` (u8) | MIDI note; default 60 | `default_note` 60 in 1,401 of 1,866 sequences. 28,589 events with `pitch/some` | CONFIRMED |
| VEL (trig velocity) | Event `velocity/some` (u8); sequence `default_velocity` (u8) | 0 to 255; default 201 | `default_velocity` 201 in 1,668 sequences. Event `velocity/some` 12,685 rows (201 in 9,831) | CONFIRMED (default); UNCONFIRMED (event scale) |
| LEN (trig length) | Event `duration/some` (value length not checked); sequence `default_note_duration` (u32) | ticks; 480 = 4 steps | `default_note_duration` 480 in 1,602 sequences. Event `duration/some` 11,794 rows, `duration/none` 16,795 | CONFIRMED (default); UNCONFIRMED (event duration encoding) |
| PROB (probability) | `group_modifiers/<G>/data/chance/some` (or `none`); sequence `default_chance/data/value` (u8) | percent, default 100 | 1,796 sequences at 100. `chance` shape in 7,451 group sets | CONFIRMED (default); UNCONFIRMED (group encoding) |
| RTRG (retrig on/off) | sequence `default_note_repeat_enabled` (u8); group `plock_repeat_enabled` | 0 or 1 | 1,790 at 0, 76 at 1 | CONFIRMED |
| RTIM (retrig rate) | sequence `default_note_repeat_time` (u32); group `plock_repeat_time` | ticks; 480 in 1,275 sequences, 60 in 478 | the 1/16 default (one trig per step, 120 ticks) is not the most common value; the mapping is UNCONFIRMED | UNCONFIRMED |
| RVEL (retrig velocity) | sequence `default_note_repeat_velocity` (u8); group `plock_repeat_velocity` | 0 default | 1,808 at 0 | CONFIRMED (default); UNCONFIRMED (fade scale) |
| COND (trig condition) | group `condition/some/data/kind` (tag, for example `AbRatioV1`, a, b) and `negate` (u8) | tag and ratio pair | 2,549 `condition/some` rows; 635 with a and b | UNCONFIRMED (tag list not decoded) |
| Parameter locks | group `plock_*` (note, velocity, duration, chance, bpm, quantization, repeat) and `plocks_by_destination` | `some` and `none` wrappers | 7,451 group sets | CONFIRMED (keys); UNCONFIRMED (value encodings) |
| PTIM (portamento time), PORT (portamento on/off) | not found | not found in any pattern-track, sequence or group key shape | 0 keys | UNKNOWN |

Pattern-level and track-level keys that the copies show but the manual does not name: `global_quantization_depth` (u8), `name` (text), `note_mutes_enabled` (u8), `default_note_repeat_euclidean_*` (u8, all 8), `event_modifiers`, `group_modifiers`, `pitch_modifiers`, `tick_modifiers`. Status: UNCONFIRMED purpose.

## 7. Unknowns

1. Single Player (`gen_oneshot_*`) and Multi Player (`gen_multi_*`) names: no paired node. Need a Single Player or Multi Player preset loaded in a project copy, or a device-made copy with one known value.
2. FX parameters (`fx1_*`, `fx2_*`, all machines): none mapped. Need the machine list in `references/manual` appendix A.3 and a device-made project with one FX parameter changed.
3. Mix FX numbering (node 1604 index 0 = 3.0 for compressor, versus insert FX compressor = 2). Need one more device edit: a compressor on a mix track in one project, and the list of mix FX numbers.
4. LFO index 2 destination ids (`lfo*_destination`): decode from `Appendix B` (LFO and mod envelope destinations) plus one device edit that sets a known destination.
5. Enumeration strings (`Sine`, `Triangle`, `Free`, `Forward`, `Pattern`, `Track`, `Finite`, `Infinite`, `Off`): numeric storage not mapped for presets. Pattern and track tags are mapped by tag name only.
6. Track length in PER TRACK mode: sequence length is the candidate (1,162 sequences at 1920, 189 at 15360), not tested on device.
7. Speed display values 2/3 and 3/4: the stored pair (2, 3) exists; (3, 4) is absent.
8. Event `duration` value width and scale.
9. Node suffixes 03, 07 (level stage, 3,722 rows), 08, 09, 10, 11 to 16, and track 17 (node 1700): not mapped.
10. Mod envelope (`gen_drum_voice0_mod_env_*` at 185 to 192, verified only for decay and depth) and the release conflict at 187.
11. Songs (`/project/data/songs`): not analysed.

## 8. Scripts and counts

Scripts are in `/tmp/claude-1000/agentF/scripts/`. All were read-only on copies. Counts are from the run.

| Script | What it does | Count from the run |
|---|---|---|
| `extract_kit_params.py` | Dumps every kit parameter row (float32) from project copies to `kit_params.tsv` | 125,827 float32 rows from 19 copies (14 + 5) |
| `preset_inventory.py` | Key names and value types for all `.tvpst` files | 178 files, 0 parse failures, 890 distinct keys |
| `presets_by_machine.py` | Machine counts and key prefixes | Machine 0: 27; 1: 117; 2: 34 presets |
| `match_nodes.py` | Exact-value preset to node scoring (first attempt, too slow; superseded) | not used for results |
| `calib.py` | Single preset to node check, DUNK KIT against Factory kit 6 node 704 | 461 numeric names; 409 present in node 704 |
| `pair_v2.py` | Pairs presets to nodes by rare values | 890 pair rows: gen_ 57 paired, fx1_ 10, fx2_ 5, lfo1_ 1, lfo2_ 7 |
| `lcs_align.py` | Monotone (LCS) alignment of preset key order to node index order | 80 gen, lfo1 and lfo2 pairs; 25 with 20 or more matches |
| `strong_votes.py` | Votes from strong pairs (matched at least 30, ratio at least 0.75) | 12 strong pairs; 328 names voted |
| `strong_rare.py` | Votes using distinctive values only | 12 pairs; 184 names voted; 173 with one index |
| `verify_voice.py` | Checks index = voice0 + 54 k over all Subtracks pairs | 184 names; 608 equal, 49 differ, 1,367 absent |
| `dump_pattern_meta.py`, `dump_track_meta.py`, `dump_all_pattern_track.py` | Pattern, track and metadata keys and histograms | 151 pattern metadata sets; 2,416 track sets; 19 copies |
| `track_speed_length.py` | Track speed (numer/denom) and linked sequence length | 2,416 track rows; 50 with non-default speed |
| `dump_seq_meta.py`, `seq_defaults_hist.py`, `event_fields.py`, `group_mod_shapes.py` | Sequence defaults, event fields and group modifier shapes | 1,866 sequences; 33,579 events; 7,451 group sets |
| `inline checks (python -I -)` | FX family mapping (machine value to family), LFO value histograms, SRC index 0 and 7 histograms | FX: 13 compressor presets with machine 2 (fx1), 15 (fx2); LFO nodes 360 (LFO 1) and 545 (LFO 2) |

Intermediate outputs (for re-use): `kit_params.tsv`, `lcs_pairs.tsv`, `lcs_votes.tsv`, `strong_votes.tsv`, `strong_rare_votes.tsv`, `verify_voice.tsv`, `subtracks_voice_table.tsv`, `pattern_hist.txt`, `seq_hist.txt`, all in `/tmp/claude-1000/agentF/`.

## 9. Not read or not checked

- Manual appendix A.2 (SRC machines), A.3 (FX machines) and Appendix B (LFO destinations) were not read. Section 12.4 to 12.15 was read (`references/manual/tonverk-manual-os1.4.1.txt`, lines 3030 to 3530).
- The Factory project's songs and most of its 34,478 kit rows were not analysed beyond the Subtracks voice block.
- `AI TECHNO 01` before the device edit is not in any copy. The change_quantization and page_mode "before" values are the user's report only.
- Per-track length, speed display names and reset steps were not tested on a device.
- Nothing was loaded on the Tonverk.

## 10. Unread list

- `references/manual/tonverk-manual-os1.4.1.txt` appendix A.2, A.3 and B.
- `docs/data/agent-C-sequencer-fields.md` (read earlier for `seq_id_for`; only the header was used).
- Songs in every project copy.
