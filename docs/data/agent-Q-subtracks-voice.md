# Tonverk Subtracks voice parameter map (agent Q)

Date: 2026-11-02. Scope: `gen_drum_voice0_*` (54 names, voice block of the Subtracks SRC machine) and the non-voice `gen_drum_*` names, indexed on the kit node X04 (track N = node N x 100 + 4).

Status legend:
- CONFIRMED: at least 3 exact non-default matches in at least 3 distinct preset/node pairs, at least 2 voices with an exact match, and no index conflict (no "moved" case, see below).
- UNCONFIRMED: some exact matches but fewer or partly conflicting; or the position rule only, with no non-default preset value to test it.
- UNKNOWN: no usable evidence.

Scripts (read only): `tools/research/decode_Q_voice.py` (alignment and tests), `tools/research/decode_Q_classify.py` (per-name classification). Scratch: `/tmp/claude-1000/decode-Q/` (copies of the decode-K project copies, `data.pkl`, `pairs.pkl`, `classify_rows.pkl`).

Columns used in the tables: Non-default entries = preset voice values that differ from the most common value for that key across the Subtracks presets. Equal = node holds the same float32 at the predicted index. Moved = node differs at the predicted index, but the preset value is stored at another index of the same voice block (index conflict). Edited = node differs and the preset value is nowhere in that voice block (most likely a value changed on the device after loading the preset). Absent = nothing stored at the predicted index. Pairs and Voices are counts of distinct preset/node pairs and of voices with an exact match.

## Still unread / not run

- Non-voice names (section 3): no index found; the device test is still to be run.
- Choke group storage: no choke key exists in any `.tvpst` (checked by grep), so choke is not decoded here.
- Enumerations (play mode, amp mode, filter type, LFO wave, trig mode, destinations): numbers stored in the node are not mapped to their screen names.
- Scales (how the stored float maps to the screen value) are not decoded for any name.
- Device checks (set one value on the Tonverk, save a copy, diff) are not run. No device write or open was done.

## 1. Inputs, method and counts

- Presets: Subtracks presets are the files with `gen_machine = '2'` and `gen_drum_voice0_*` keys. There are 23 (`004 BEE KIT` and 22 others). Eight further files say `gen_machine = '2'` but hold only `gen_multi_*` keys (062 ORGAN MELLO ROTARY, 065 PSYCH VIOL, 113 80S NOW ARP, 114 80S VOX NOW, 119 BOG BODY, 144 OVE, 149 SHORTY SYNTO, 160 TRAUM). They are excluded. Agent F and agent K counted 34 Subtracks presets; the correct count is 23 (see "Found, not fixed").
- Preset file order: all 23 files have the same key order. The voice block has 54 keys per voice in this order (position p): 0 tune, 1 play_mode, 2 sample_start, 3 play_length, 4 loop_point, 5 overdrive, 6 base, 7 width, 8 filter_type, 9 filter_frequency, 10 filter_resonance, 11 filter_env_delay, 12 filter_env_attack, 13 filter_env_decay, 14 filter_env_sustain, 15 filter_env_release, 16 filter_env_depth, 17 filter_env_reset, 18 stereo_spread, 19 amp_mode, 20 amp_env_attack, 21 amp_env_hold, 22 amp_env_decay, 23 amp_env_sustain, 24 amp_env_release, 25 amp_env_reset, 26 volume, 27 pan, 28 to 36 lfo1 (speed, multiplier, fade, wave, start_phase, smoothing, trig_mode, destination, depth), 37 to 45 lfo2 (same order), 46 to 53 mod_env (delay, attack, decay, sustain, release, reset, destination, depth). Each name is 139 + p + 54 k.
- Node set: 246 kit nodes with suffix 04, track 1 to 8 and index 0 = 2.0, from the 17 scratch copies in `/tmp/claude-1000/decode-Q/proj/`. Copies are read through a temp copy each time (rocksdict read only).
- Alignment, with no index rule assumed: for each node and preset, every non-default numeric voice value votes for base b = node index - p - 54 k where the node holds the same float32. A pair is accepted when the best base has at least 60 % of the preset's distinctive voice entries and at least twice the second-best base. Result: 49 accepted node/preset pairs, 5,023 rejected candidates. The base is 139 in all 49 accepted pairs. That is the data, not the rule, choosing 139.
- Pair independence: the 49 pairs are 14 distinct node contents (15 presets). They come from two projects: `bk_Edewuuy` (and its identical copies `bk_Factory` and `pipe_Factory`), and `bk_THEORETICAL_TRANQUILLITY` (one pair). The evidence is therefore thin in sources, even though the per-pair count passes the rule. This is stated again in the caveats.
- Test of the "same index + 54 k in at least two voices" rule: column Voices in section 3.

Counts (over 54 voice names, 2,098 non-default preset entries in accepted pairs): equal 1,815; moved 15; edited 217; absent 51.

Status totals: CONFIRMED 30, UNCONFIRMED 24, UNKNOWN 0 (every voice name has at least a position-rule prediction). Of the 24 UNCONFIRMED, 8 have some exact matches or a conflict and 16 have no non-default evidence at all.

## 2. Priority rows for the envelope calculator

| Need | Name | Index | Status | Equal / non-default | Note |
|---|---|---|---|---|---|
| sample start | `gen_drum_voice0_sample_start` | 141 | CONFIRMED | 15 / 21 | Manual NRPN 20 "SRC start". Scale of the stored float not decoded. |
| sample end | `gen_drum_voice0_play_length` | 142 | CONFIRMED | 15 / 18 | The device stores a length (manual NRPN 21 "SRC length", p. 88 to 89): "Start + Length effectively defines the end point". There is no absolute end parameter. Sample end = start + length, in the same unit (scale not decoded, default 1). |
| amp attack | `gen_drum_voice0_amp_env_attack` | 159 | CONFIRMED | 39 / 48 | Manual NRPN 83 "AMP attack". |
| amp hold | `gen_drum_voice0_amp_env_hold` | 160 | CONFIRMED | 45 / 54 | Manual NRPN 84 "AMP hold". Agent F had the same index (87 equal / 1 differ on a different vote set). |
| amp decay | `gen_drum_voice0_amp_env_decay` | 161 | CONFIRMED | 160 / 178 | Manual NRPN 85 "AMP decay". |
| amp mode | `gen_drum_voice0_amp_mode` | 158 | UNCONFIRMED (position rule only) | 0 / 0 | Presets hold 1 in 179 voice entries and 2 in 5 (preset 059 KARPLUS HELL among them). The 2 values are not in an accepted pair, so no test. Manual NRPN 48 "AMP mode". |
| play mode | `gen_drum_voice0_play_mode` | 140 | UNCONFIRMED | 6 / 9 | 3 moved (index conflict in some voices). Only one voice has an exact match. Manual NRPN 17 "SRC play mode". |

Use with care: the three amp rows are the ones an envelope calculator needs first, and they are CONFIRMED on index only. The stored value is a preset float, not the screen value, so the screen scale (for example seconds, or a 0 to 127 step) still needs one device check per key before a writer uses it.

## 3. Voice block, all 54 names (voice 0 index; voice k = index + 54 k)

| Name (`gen_drum_voice0_<name>`) | Index (voice 0) | Status | Non-default entries | Equal | Moved | Edited | Absent | Pairs | Voices | Manual NRPN LSB |
|---|---|---|---|---|---|---|---|---|---|---|
| `gen_drum_voice0_tune` | 139 | CONFIRMED | 115 | 100 | 0 | 15 | 0 | 28 | 8 | 16 |
| `gen_drum_voice0_play_mode` | 140 | UNCONFIRMED | 9 | 6 | 3 | 0 | 0 | 6 | 1 | 17 |
| `gen_drum_voice0_sample_start` | 141 | CONFIRMED | 21 | 15 | 0 | 6 | 0 | 15 | 4 | 20 |
| `gen_drum_voice0_play_length` | 142 | CONFIRMED | 18 | 15 | 0 | 3 | 0 | 12 | 2 | 21 |
| `gen_drum_voice0_loop_point` | 143 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 22 |
| `gen_drum_voice0_overdrive` | 144 | CONFIRMED | 171 | 119 | 0 | 43 | 9 | 31 | 8 | 88 |
| `gen_drum_voice0_base` | 145 | CONFIRMED | 87 | 78 | 0 | 9 | 0 | 18 | 8 | 78 |
| `gen_drum_voice0_width` | 146 | CONFIRMED | 60 | 60 | 0 | 0 | 0 | 15 | 8 | 79 |
| `gen_drum_voice0_filter_type` | 147 | UNCONFIRMED | 86 | 80 | 6 | 0 | 0 | 28 | 7 | 76 |
| `gen_drum_voice0_filter_frequency` | 148 | CONFIRMED | 158 | 137 | 0 | 21 | 0 | 34 | 8 | 74 |
| `gen_drum_voice0_filter_resonance` | 149 | CONFIRMED | 112 | 100 | 0 | 9 | 3 | 31 | 8 | 75 |
| `gen_drum_voice0_filter_env_delay` | 150 | UNCONFIRMED | 9 | 9 | 0 | 0 | 0 | 3 | 1 | 46 |
| `gen_drum_voice0_filter_env_attack` | 151 | CONFIRMED | 18 | 15 | 0 | 0 | 3 | 9 | 2 | 70 |
| `gen_drum_voice0_filter_env_decay` | 152 | CONFIRMED | 113 | 110 | 0 | 3 | 0 | 22 | 8 | 71 |
| `gen_drum_voice0_filter_env_sustain` | 153 | UNCONFIRMED | 9 | 9 | 0 | 0 | 0 | 3 | 1 | 72 |
| `gen_drum_voice0_filter_env_release` | 154 | UNCONFIRMED | 12 | 12 | 0 | 0 | 0 | 6 | 1 | 73 |
| `gen_drum_voice0_filter_env_depth` | 155 | CONFIRMED | 104 | 98 | 0 | 6 | 0 | 22 | 8 | 77 |
| `gen_drum_voice0_filter_env_reset` | 156 | CONFIRMED | 6 | 6 | 0 | 0 | 0 | 3 | 2 | 45 |
| `gen_drum_voice0_stereo_spread` | 157 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 80 |
| `gen_drum_voice0_amp_mode` | 158 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 48 |
| `gen_drum_voice0_amp_env_attack` | 159 | CONFIRMED | 48 | 39 | 0 | 3 | 6 | 21 | 4 | 83 |
| `gen_drum_voice0_amp_env_hold` | 160 | CONFIRMED | 54 | 45 | 0 | 9 | 0 | 18 | 7 | 84 |
| `gen_drum_voice0_amp_env_decay` | 161 | CONFIRMED | 178 | 160 | 0 | 18 | 0 | 37 | 8 | 85 |
| `gen_drum_voice0_amp_env_sustain` | 162 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 86 |
| `gen_drum_voice0_amp_env_release` | 163 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 87 |
| `gen_drum_voice0_amp_env_reset` | 164 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 49 |
| `gen_drum_voice0_volume` | 165 | UNCONFIRMED | 275 | 200 | 6 | 51 | 18 | 40 | 8 | 89 |
| `gen_drum_voice0_pan` | 166 | CONFIRMED | 177 | 153 | 0 | 21 | 3 | 36 | 8 | 10 |
| `gen_drum_voice0_lfo1_speed` | 167 | CONFIRMED | 12 | 12 | 0 | 0 | 0 | 6 | 4 | 102 |
| `gen_drum_voice0_lfo1_multiplier` | 168 | CONFIRMED | 21 | 18 | 0 | 0 | 3 | 9 | 5 | 103 |
| `gen_drum_voice0_lfo1_fade` | 169 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 104 |
| `gen_drum_voice0_lfo1_wave` | 170 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 106 |
| `gen_drum_voice0_lfo1_start_phase` | 171 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 107 |
| `gen_drum_voice0_lfo1_smoothing` | 172 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | not in manual |
| `gen_drum_voice0_lfo1_trig_mode` | 173 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 108 |
| `gen_drum_voice0_lfo1_destination` | 174 | CONFIRMED | 45 | 42 | 0 | 0 | 3 | 18 | 5 | not in manual |
| `gen_drum_voice0_lfo1_depth` | 175 | CONFIRMED | 45 | 42 | 0 | 0 | 3 | 18 | 6 | 109 |
| `gen_drum_voice0_lfo2_speed` | 176 | UNCONFIRMED | 6 | 6 | 0 | 0 | 0 | 6 | 1 | 110 |
| `gen_drum_voice0_lfo2_multiplier` | 177 | CONFIRMED | 12 | 12 | 0 | 0 | 0 | 12 | 2 | 111 |
| `gen_drum_voice0_lfo2_fade` | 178 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 112 |
| `gen_drum_voice0_lfo2_wave` | 179 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 114 |
| `gen_drum_voice0_lfo2_start_phase` | 180 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 115 |
| `gen_drum_voice0_lfo2_smoothing` | 181 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | not in manual |
| `gen_drum_voice0_lfo2_trig_mode` | 182 | UNCONFIRMED (position rule only) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 116 |
| `gen_drum_voice0_lfo2_destination` | 183 | CONFIRMED | 18 | 18 | 0 | 0 | 0 | 15 | 3 | not in manual |
| `gen_drum_voice0_lfo2_depth` | 184 | CONFIRMED | 12 | 12 | 0 | 0 | 0 | 12 | 2 | 117 |
| `gen_drum_voice0_mod_env_delay` | 185 | UNCONFIRMED | 3 | 3 | 0 | 0 | 0 | 3 | 1 | 123 |
| `gen_drum_voice0_mod_env_attack` | 186 | CONFIRMED | 6 | 6 | 0 | 0 | 0 | 6 | 2 | 118 |
| `gen_drum_voice0_mod_env_decay` | 187 | CONFIRMED | 15 | 15 | 0 | 0 | 0 | 6 | 4 | 119 |
| `gen_drum_voice0_mod_env_sustain` | 188 | CONFIRMED | 6 | 6 | 0 | 0 | 0 | 6 | 2 | 120 |
| `gen_drum_voice0_mod_env_release` | 189 | CONFIRMED | 9 | 9 | 0 | 0 | 0 | 6 | 3 | 121 |
| `gen_drum_voice0_mod_env_reset` | 190 | CONFIRMED | 6 | 6 | 0 | 0 | 0 | 6 | 2 | 122 |
| `gen_drum_voice0_mod_env_destination` | 191 | CONFIRMED | 21 | 21 | 0 | 0 | 0 | 9 | 4 | not in manual |
| `gen_drum_voice0_mod_env_depth` | 192 | CONFIRMED | 21 | 21 | 0 | 0 | 0 | 9 | 4 | 125 |


Manual cross-check (names only): `references/manual/tonverk-manual-os1.4.1.txt` Appendix D.3 (p. 123 to 124) gives an NRPN LSB for each Subtracks parameter. The LSBs for tune, play mode, start, length and loop point are 16, 17, 20, 21 and 22, the same order as indices 139 to 143. The manual's names agree with the indices confirmed here for amp attack, hold and decay (NRPN 83, 84, 85 to indices 159, 160, 161). The manual gives no index numbers, so this supports the names only, not the index. The check covered the names above, not every voice name.

## 4. Non-voice `gen_drum_*` names (6 names)

| Name | Preset value (23 of 23 files) | Status | Index |
|---|---|---|---|
| `gen_drum_note_priority` | 0 | UNKNOWN | not found |
| `gen_drum_note_reuse_voices` | 1 | UNKNOWN | not found |
| `gen_drum_velocity_curve` | 3 | UNKNOWN | not found |
| `gen_drum_tune` | 0.5 | UNKNOWN | not found |
| `gen_drum_gain` | 1 | UNKNOWN | not found |
| `gen_drum_filter_routing` | 5 | UNKNOWN | not found |

Why UNKNOWN: every one of the 23 presets holds the same value for each of these six names, and that value is the default. If the node stores a value only when it differs from the default (agent F's working assumption, not tested here), the node holds nothing for these names and nothing can vote for them. `--test nonvoice` in `decode_Q_voice.py` gives 0 non-default pair values for all six (see the command list). Index 0 is the machine (2 = Subtracks, the selection test for these nodes), and the index space below 139 is not empty, but the low indices of Subtracks nodes also hold values left over from other machines (Single Player style values at 8 to 14, and values at 70 up to 548 that look like sample or mapping ids). Those values cannot be assigned to a name from these data.

Agent F's votes (note priority at 7, tune at 8, gain at 9) are not reproduced: index 7 holds 0 to 60 in Subtracks nodes, which fits a sample id, not a 0 to 2 enumeration, and no node holds a non-default `gen_drum_note_priority` value. Treat those votes as unsupported.

Choke group: no choke key exists in any `.tvpst` file (checked by grep for `choke` over the 23 Subtracks presets). The choke setting is therefore not in the preset and is UNKNOWN here.

Device test needed (not run): on one Subtracks track, set each non-voice value away from its default (note priority to LAST, velocity curve to LOG, filter routing to another route, gain to another value), save a copy, and diff the node at index 0 to 138 with `tools/tvproj_diff.py`. One change per copy keeps the diff readable.

## 5. Decisions and caveats

- Decision (2026-11-02): the status rule is the one in the legend, with "moved" as the index conflict. "Edited" is not treated as a conflict, because the most likely reason is a value changed on the device after loading the preset. Reverse this if a device test shows an edited value at the rule index.
- Decision: "sample end" is `play_length` at 142, because the manual defines the end as Start + Length (A.2.3, p. 89). A writer that wants an absolute end must compute it.
- Decision: the 60 % threshold and the 2x margin for accepted pairs were set by hand before the run and not tuned afterwards. With them, the base is 139 in all 49 accepted pairs, and the search rejected 5,023 other candidates.
- Caveat (circularity): base 139 is voted from the same 49 pairs that are then counted per name. A leave-one-name-out run was not done. The 49 of 49 agreement on base 139 is the stronger check, but the per-name counts are in-sample.
- Caveat (sources): the evidence comes from two projects (the Edewuuy family, with identical copies, and THEORETICAL TRANQUILLITY). Every pair is a device-made project matched to a factory preset. No other project supports any name.
- Caveat (earlier decode): agent F listed `loop_point` (143) as CONFIRMED with 7 of 7 votes. In the accepted pairs, every loop point value is the default (`-0.00008333333`) except two entries in presets that have no accepted pair. It is therefore UNCONFIRMED here (position rule only).
- Caveat (scale): every value here is the float stored in the node (the preset string as float32). The screen scale (seconds, percent, steps of 127) is not decoded. The envelope calculator must not assume a unit until one device check per key is done.
- Caveat (stale values): the Subtracks nodes keep values from other machines (Single Player indices 8 to 14 and 15 and up, Multi Player index 70). Votes outside 139 to 192 were not used for any voice name.

## 6. Commands run and counts

Working directory: `/mnt/Storage/tonverk-ai`. Python: `vendor/rocksdb/.venv/bin/python -I`.

1. `vendor/rocksdb/.venv/bin/python -I tools/research/decode_Q_voice.py --rebuild`: 23 Subtracks presets used; 8 excluded (gen_multi keys only); 246 Subtracks SRC nodes; 49 accepted pairs (14 distinct node contents, 15 presets); 5,023 rejected candidates; base index 139 for 49 of 49 accepted pairs.
2. `vendor/rocksdb/.venv/bin/python -I tools/research/decode_Q_voice.py` (full run, the done check): prints equal, differ and absent per voice name (54 rows, `differ` = moved plus edited) and the non-voice search (6 rows, 0 non-default pair values each). Output kept in `/tmp/claude-1000/decode-Q/final_voice.txt`.
3. `vendor/rocksdb/.venv/bin/python -I tools/research/decode_Q_classify.py`: 54 rows. CONFIRMED 30; UNCONFIRMED 24 (8 with some evidence, 16 position rule only); UNKNOWN 0. Sums over 2,098 non-default entries: equal 1,815, moved 15, edited 217, absent 51. Output in `/tmp/claude-1000/decode-Q/final_classify.txt`.

Non-voice names: UNKNOWN 6 of 6. Non-voice test: 0 non-default pair values (see section 4).

## 7. Found, not fixed

- Subtracks preset count is wrong in `docs/data/agent-F-param-index-map.md` (section 5, "Subtracks") and `docs/data/param-map-presets.md`, which both say 34 Subtracks presets. The correct count is 23 with `gen_drum_*` keys; 8 more files carry `gen_machine = '2'` with only `gen_multi_*` keys (list in section 1). Not fixed (write scope).
- Agent F's `gen_drum_note_priority` at 7, `gen_drum_tune` at 8, `gen_drum_gain` at 9 and `loop_point` as CONFIRMED are not supported by these data (section 4 and section 5). Not fixed (write scope).
- Choke groups have no preset key, so their storage place is unknown. Not decoded.
