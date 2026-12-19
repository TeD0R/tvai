# Agent P: enumerated parameter values in kit nodes (decode, 2026-11-02)

Status legend: CONFIRMED (at least 3 exact matches from at least 3 distinct presets, no conflicting value), UNCONFIRMED (fewer matches, or a conflict, or the value is the default), UNKNOWN (no usable evidence: no pair carries a stored value for that string). A default value that every node stores does not count as a match (here: a value stored by at least 50 % of all observations of the enumeration on that machine, absent ones included).

Status: COMPLETE for the enumerations listed. Arp mode and MIDI destination ids are UNKNOWN (sections 8 and 9).

Read only. The card was not written to and no project was opened on the device. Inputs: the agent K pickle `/tmp/claude-1000/decode-K/data.pkl` (kit node values of 17 project copies; factory presets from the card). Scripts in `tools/research/decode_P_*.py`. Counts below come from `tools/research/decode_P_analyse.py`.

## Method and what the presets actually hold

- Preset strings: the LFO waveform and trig mode are names (`'Sine'`, `'Free'`). Everything else in this set is a number written as a string (`filter_type '1'`, `amp_mode '2'`, `lfo1_destination '3'`). Destinations of the top-level FX LFO (`lfo1_destination`) and of the MIDI routes are names (`'fx2_saturator_delay_feedback'`, `''`). So the brief's premise that filter type, amp mode and play mode are names is wrong for this factory set. Only LFO waveform and trig mode hold names on the Single Player and Multi Player machines.
- Index rules (K and F, re-checked here by `tools/research/decode_P_check_rules.py` on the numeric keys):
  - Single Player X04: index = position in the `gen_oneshot_*` list from `overdrive` (pos 15) on. Play mode (`gen_oneshot_playmode`) sits before overdrive and is taken at index 9 (manual map from K). Check: 103 equal, 2 differ (both `volume`), 70 absent.
  - Multi Player X04: index = 65 + position in the 60-key `gen_multi_*` list. Check: 243 equal, 28 differ (18 of them `filter_routing`, the known exception at index 70; K already found index 70 holds a sample-mapping id), 115 absent.
  - Subtracks X04: voice k block at 139 + 54 k, index = block + position in the 54-key `gen_drum_voice0_*` list. Check: 574 equal, 18 differ, 1217 absent.
  - FX LFO nodes X01 (LFO 1) and X02 (LFO 2): index = position in the top-level `lfo<N>_*` list of the preset (speed 0, multiplier 1, destination 2, depth 3, waveform 4, start phase 5, trig mode 6, smoothing or fade 7 or 8). Index 4 (waveform) and 6 (trig mode) are the only ones used here.
- Pairing: `tools/research/decode_P_enums.py` pairs each X04 node with the preset of its machine class that has the most equal distinctive numeric values at the rule indices (at least 5 equal, at most 10 % differing). Enumeration keys are kept out of the pairing. 135 X04 nodes paired: Single Player 30, Multi Player 57, Subtracks 48 (42 distinct presets). FX LFO nodes take the preset of their track's X04 node.
- Independence: identical node content in backup copies (`bk_Factory`, `pipe_Factory` and others are copies of one project) counts once. A "unit" is one node content signature (plus voice for Subtracks, or LFO for FX nodes).
- Absent node entries are read as the default (not stored), and are not counted as values.

Observed pattern across all enumerations: where a numeric destination or mode value is matched, the stored float32 equals the preset string (identity). Scaled values appear only as `k/127` for some filter types and `k/6` for LFO waveforms (see sections).

## Still unread / not run

- Not decoded: `arp_mode` and the other `arp_*` fields (section 8); MIDI destinations (section 9); Multi Player poly mode, note priority and velocity curve (not requested, not run).
- Device checks listed in each section are not run.

## 1. LFO waveform (`lfo1_wave`, `lfo2_wave`, FX `lfo1_waveform` / `lfo2_waveform`)

Stored values, all machine classes and the FX LFO nodes agree where they overlap: Triangle 0, Sine 1/6 (0.16666667), Square 1/3, Sawtooth 1/2, Exponential 2/3 (0.6666667), Random 1.0. Ramp was not seen in any pair (predicted 5/6 on the same scale, UNKNOWN).

**Correction to agent K's guess (k/6 in manual order Triangle, Sine, Square, Sawtooth, Random, Exponential, Ramp):** the manual order is not the stored order. Random is stored at 1.0 (CONFIRMED on Single Player with 4 presets, Subtracks with 3 and FX LFO 2 with 3), not at 4/6, and Exponential is stored at 2/3, not 5/6 (one preset, UNCONFIRMED). Triangle to Sawtooth follow the manual order. The stored order that fits the data is Triangle 0, Sine 1, Square 2, Sawtooth 3, Exponential 4, Ramp 5, Random 6 (each over 6). This hypothesis is UNCONFIRMED until the device check below.

### lfo1_wave (SP)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Random` | 1 | 42 | 12 | 0 | 4 | 4 | 0 | no | CONFIRMED |
| `Sine` | 0.166666672 | 42 | 2 | 15 | 1 | 1 | 0 | no | UNCONFIRMED |
| `Triangle` | 0 | 42 | 1 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |


### lfo1_wave (Multi)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Exponential` | 0.666666687 | 102 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `Random` | 1 | 102 | 6 | 0 | 2 | 2 | 0 | no | UNCONFIRMED |
| `Sawtooth` | 0.5 | 102 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `Sine` | 0.166666672 | 102 | 12 | 27 | 4 | 4 | 0 | no | CONFIRMED |
| `Triangle` | 0 | 102 | 6 | 0 | 2 | 2 | 0 | no | UNCONFIRMED |


### lfo1_wave (Sub)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Random` | 1 | 170,224,278... | 30 | 18 | 10 | 3 | 0 | no | CONFIRMED |
| `Sine` | 0.166666672 | 170,224,278... | 57 | 279 | 19 | 3 | 0 | no | CONFIRMED |


### lfo2_wave (SP)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Exponential` | 0.666666687 | 51 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `Random` | 1 | 51 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `Sine` | 0.166666672 | 51 | 6 | 3 | 2 | 2 | 0 | no | UNCONFIRMED |
| `Triangle` | 0 | 51 | 3 | 12 | 2 | 2 | 0 | no | UNCONFIRMED |


### lfo2_wave (Multi)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Random` | 1 | 111 | 6 | 0 | 2 | 2 | 0 | no | UNCONFIRMED |
| `Sine` | 0.166666672 | 111 | 9 | 0 | 3 | 3 | 0 | no | CONFIRMED |
| `Triangle` | 0 | 111 | 6 | 36 | 2 | 2 | 0 | no | UNCONFIRMED |


### lfo2_wave (Sub)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Random` | 1 | 449 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `Triangle` | 0 | 179,233,287... | 21 | 360 | 7 | 4 | 0 | no | CONFIRMED |


### lfo_waveform (FX_LFO1)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Random` | 1 | 4 | 6 | 0 | 2 | 2 | 0 | no | UNCONFIRMED |
| `Sawtooth` | 0.5 | 4 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `Sine` | 0.166666672 | 4 | 21 | 6 | 0 | 0 | 0 | yes | UNCONFIRMED |


### lfo_waveform (FX_LFO2)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Random` | 1 | 4 | 9 | 0 | 3 | 3 | 0 | no | CONFIRMED |
| `Sawtooth` | 0.5 | 4 | 6 | 0 | 2 | 2 | 0 | no | UNCONFIRMED |
| `Sine` | 0.166666672 | 4 | 14 | 0 | 3 | 3 | 5 | no | UNCONFIRMED |
| `Square` | 0.333333343 | 4 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `Triangle` | 0 | 4 | 22 | 0 | 0 | 0 | 0 | yes | UNCONFIRMED |


Index: SP 42 (LFO 1) and 51 (LFO 2); Multi 102 and 111; Subtracks 170 + 54 k and 179 + 54 k; FX LFO 1 and 2 on X01 and X02 at index 4.

Conflicts: FX LFO 2 `Sine` has 5 conflicting pairs, all from two presets (MONOGAZ, GRITTY BASS) whose node reads 0.0 (Triangle). Probably edited after loading; not resolved. Device check (not run): on one Single Player track set LFO 1 WAVE to Exponential and Ramp in turn, save a copy, read X04 index 42. Expect 2/3 and 5/6 if the hypothesis holds.


## 2. LFO trig mode (`lfo1_trig_mode`, `lfo2_trig_mode`, FX `lfo1_trig_mode` / `lfo2_trig_mode`)

Stored values: Free 0, Trig 0.25, Hold 0.5, Half 1.0 (one preset, UNCONFIRMED). One was not seen in any pair (UNKNOWN). The values fit the manual order Free, Trig, Hold, One, Half on a k/4 scale, so One would be 0.75. That is a hypothesis, not a finding.

### lfo1_trig_mode (SP)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Free` | 0 | 45 | 2 | 21 | 1 | 1 | 0 | no | UNCONFIRMED |
| `Hold` | 0.5 | 45 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `Trig` | 0.25 | 45 | 4 | 0 | 2 | 2 | 0 | no | UNCONFIRMED |


### lfo1_trig_mode (Multi)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Free` | 0 | 105 | 12 | 36 | 4 | 4 | 0 | no | CONFIRMED |
| `Trig` | 0.25 | 105 | 9 | 0 | 3 | 3 | 0 | no | CONFIRMED |


### lfo1_trig_mode (Sub)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Free` | 0 | 173,227,281... | 18 | 315 | 6 | 3 | 0 | no | CONFIRMED |
| `Half` | 1 | 173,227,281... | 24 | 0 | 8 | 1 | 0 | no | UNCONFIRMED |
| `Hold` | 0.5 | 281,389,443 | 9 | 0 | 3 | 2 | 0 | no | UNCONFIRMED |
| `One` | none | 227 | 0 | 18 | 0 | 0 | 0 | no | UNKNOWN |


### lfo2_trig_mode (SP)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Free` | 0 | 54 | 2 | 21 | 1 | 1 | 0 | no | UNCONFIRMED |
| `Half` | 1 | 54 | 6 | 0 | 2 | 2 | 0 | no | UNCONFIRMED |
| `Trig` | 0.25 | 54 | 1 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |


### lfo2_trig_mode (Multi)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Free` | 0 | 114 | 6 | 42 | 2 | 2 | 0 | no | UNCONFIRMED |
| `Hold` | 0.5 | 114 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `Trig` | 0.25 | 114 | 6 | 0 | 2 | 2 | 0 | no | UNCONFIRMED |


### lfo2_trig_mode (Sub)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Free` | 0 | 182,236,290... | 3 | 378 | 1 | 1 | 0 | no | UNCONFIRMED |
| `Hold` | 0.5 | 452 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |


### lfo_trig_mode (FX_LFO1)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Free` | 0 | 6 | 21 | 9 | 0 | 0 | 0 | yes | UNCONFIRMED |
| `Trig` | 0.25 | 6 | 6 | 0 | 2 | 2 | 0 | no | UNCONFIRMED |


### lfo_trig_mode (FX_LFO2)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `Free` | 0 | 6 | 23 | 24 | 6 | 8 | 0 | no | CONFIRMED |
| `Hold` | 0.5 | 6 | 7 | 0 | 3 | 3 | 0 | no | CONFIRMED |


Index: SP 45 and 54; Multi 105 and 114; Subtracks 173 + 54k and 182 + 54k; FX LFO on X01 and X02 index 6.

Device check (not run): on a Single Player track set LFO 1 MODE to One and read X04 index 45. Expect 0.75 if the k/4 hypothesis holds.

## 3. LFO destination (`lfo1_destination`, `lfo2_destination`, FX `lfo*_destination`)

Node machines (Single Player, Multi Player, Subtracks): the preset string is an integer and the stored float32 equals it (identity). Matches are CONFIRMED for a few values only (Single Player 3, Multi Player 6, Subtracks 0 and 26); the rest have one or two presets. No conflicts in any of the three machine classes. Meaning of the numbers (manual Appendix B order) not checked here.

FX LFO destinations are names in the preset. The node stores a large float per name, not the index: `fx1_comb_detune` 90917, `fx1_dirtshaper_noise_freq` 389825, `fx1_saturator_delay_hp` 143665, `fx2_saturator_delay_time` 127782, and so on. Empty destination is -1.0 (the default, so it does not count as a match). These floats do not look like a 0 to 127 index. Their meaning is UNKNOWN. Conflicts: 19 in total (presets whose node holds another destination, or -1 where the preset has a name, probably edited after loading). Stored values for 'fx' names are UNCONFIRMED (one preset each).

### lfo1_destination (SP)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `0` | 0 | 46 | 2 | 3 | 1 | 1 | 0 | no | UNCONFIRMED |
| `1` | 1 | 46 | 6 | 0 | 2 | 2 | 0 | no | UNCONFIRMED |
| `11` | none | 46 | 0 | 3 | 0 | 0 | 0 | no | UNKNOWN |
| `26` | 26 | 46 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `3` | 3 | 46 | 9 | 0 | 3 | 3 | 0 | no | CONFIRMED |
| `5` | 5 | 46 | 1 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `9` | 9 | 46 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |


### lfo1_destination (Multi)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `0` | 0 | 106 | 6 | 15 | 2 | 2 | 0 | no | UNCONFIRMED |
| `14` | 14 | 106 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `16` | 16 | 106 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `22` | 22 | 106 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `23` | 23 | 106 | 6 | 0 | 2 | 2 | 0 | no | UNCONFIRMED |
| `3` | 3 | 106 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `6` | 6 | 106 | 15 | 0 | 5 | 5 | 0 | no | CONFIRMED |
| `7` | 7 | 106 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |


### lfo1_destination (Sub)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `0` | 0 | 174,228,282... | 60 | 246 | 20 | 3 | 0 | no | CONFIRMED |
| `1` | 1 | 174,228,282... | 27 | 0 | 9 | 2 | 0 | no | UNCONFIRMED |
| `10` | 10 | 228,444,552 | 9 | 18 | 3 | 2 | 0 | no | UNCONFIRMED |
| `12` | 12 | 498 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `23` | 23 | 444,552 | 6 | 0 | 2 | 1 | 0 | no | UNCONFIRMED |
| `26` | 26 | 282,390,444... | 15 | 0 | 5 | 3 | 0 | no | CONFIRMED |


### lfo2_destination (SP)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `0` | 0 | 55 | 2 | 12 | 1 | 1 | 0 | no | UNCONFIRMED |
| `1` | 1 | 55 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `11` | none | 55 | 0 | 3 | 0 | 0 | 0 | no | UNKNOWN |
| `25` | 25 | 55 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `26` | 26 | 55 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `28` | 28 | 55 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `6` | 6 | 55 | 1 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |


### lfo2_destination (Multi)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `0` | 0 | 115 | 6 | 33 | 2 | 2 | 0 | no | UNCONFIRMED |
| `17` | 17 | 115 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `22` | 22 | 115 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `24` | 24 | 115 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `6` | 6 | 115 | 6 | 0 | 2 | 2 | 0 | no | UNCONFIRMED |
| `8` | 8 | 115 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |


### lfo2_destination (Sub)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `0` | 0 | 183,237,291... | 39 | 330 | 13 | 4 | 0 | no | CONFIRMED |
| `12` | 12 | 561 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `22` | 22 | 453 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `26` | 26 | 453 | 6 | 0 | 2 | 2 | 0 | no | UNCONFIRMED |
| `3` | 3 | 291 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |


### lfo_destination (FX_LFO1)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `''` | -1 | 2 | 21 | 0 | 0 | 0 | 0 | yes | UNCONFIRMED |
| `fx1_comb_detune` | 90917 | 2 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `fx1_dirtshaper_noise_freq` | 389825 | 2 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `fx1_saturator_delay_hp` | 143665 | 2 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `fx2_d_grader_freeze` | 33374 | 2 | 6 | 0 | 1 | 1 | 3 | no | UNCONFIRMED |


### lfo_destination (FX_LFO2)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `''` | -1 | 2 | 28 | 0 | 4 | 6 | 12 | no | UNCONFIRMED |
| `fx1_dirtshaper_hpf` | 377437 | 2 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `fx1_dirtshaper_lpf` | -1 | 2 | 3 | 0 | 1 | 1 | 2 | no | UNCONFIRMED |
| `fx1_dirtshaper_noise_freq` | 389825 | 2 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `fx1_dirtshaper_rectify` | -1 | 2 | 2 | 0 | 1 | 1 | 2 | no | UNCONFIRMED |
| `fx1_fazer_speed` | 250661 | 2 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `fx1_saturator_delay_time` | 127281 | 2 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `fx2_d_grader_dropout` | 37070 | 2 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `fx2_infinite_flanger_tune` | 197114 | 2 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `fx2_saturator_delay_time` | 127782 | 2 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |


Index: SP 46 and 55; Multi 106 and 115; Subtracks 174 + 54k and 183 + 54k; FX LFO on X01 and X02 index 2.


## 4. Filter type (`filter_type`)

Presets hold numbers: `0` (most), `1` (ten Multi Player presets and five Single Player), and a few continuous values. The continuous values are each a multiple of 1/127 (for example 0.5118110 = 65/127, 0.8582677 = 109/127), so they look like 0 to 127 knob values, not the eight manual types (Low-pass 4, Low-pass 2, Band-pass 2, High-pass 2, Low-pass notch, Notch 1, Notch 2, Off). Their type is UNKNOWN.

String 0 maps to 0.0 and string 1 maps to 1.0 on all three classes (identity). The 1.0 match is CONFIRMED on each class. Subtracks shows 6 conflicts for `0`: voices where the node holds 1.0 against a preset 0, probably edited after loading. Its status stays UNCONFIRMED.

### filter_type (SP)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `0` | 0 | 18 | 2 | 15 | 1 | 1 | 0 | no | UNCONFIRMED |
| `0.48818898` | 0.488188982 | 18 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `0.8582677` | 0.858267725 | 18 | 1 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `1` | 1 | 18 | 9 | 0 | 3 | 3 | 0 | no | CONFIRMED |


### filter_type (Multi)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `0` | 0 | 78 | 18 | 21 | 6 | 6 | 0 | no | CONFIRMED |
| `0.511811` | 0.511811018 | 78 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `0.9212598` | 0.92125982 | 78 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `1` | 1 | 78 | 12 | 0 | 4 | 4 | 0 | no | CONFIRMED |


### filter_type (Sub)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `0` | 0 | 147,201,255... | 42 | 288 | 12 | 3 | 6 | no | UNCONFIRMED |
| `0.12598425` | 0.125984251 | 255 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `0.2992126` | 0.299212605 | 525 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `0.503937` | 0.503937006 | 471 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `0.87401575` | 0.874015749 | 201 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `0.96062994` | 0.96062994 | 147 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `1` | 1 | 147,255,363... | 39 | 0 | 13 | 6 | 0 | no | CONFIRMED |


Index: SP 18; Multi 78; Subtracks 147 + 54k.

## 5. Amp mode (`amp_mode`)

Presets: Single Player `1` (2 presets) and `2` (25); Multi Player `2` (all 121); Subtracks `1` (all voices of 27 presets). Index: SP 30, Multi 90, Subtracks 158 + 54k.

String 1 is stored as 1.0 on Single Player (one preset, UNCONFIRMED). String 2 is stored as 2.0 on Single Player (two presets). Its three conflicting pairs all come from one preset, CYBER WOLF, whose node reads 1.0 where the preset says 2 (repeated across three copies; probably edited). Multi Player `2` is stored only three times, against 54 absent entries: the absent value is the default and is not counted, so the 2.0 is UNCONFIRMED. Subtracks `1` is absent in most voices and stored as 1.0 in a few, not a match by the default rule.

### amp_mode (SP)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `1` | 1 | 30 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `2` | 2 | 30 | 6 | 21 | 2 | 2 | 3 | no | UNCONFIRMED |


### amp_mode (Multi)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `2` | 2 | 90 | 3 | 54 | 1 | 1 | 0 | no | UNCONFIRMED |


### amp_mode (Sub)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `1` | 1 | 158,212,266... | 36 | 348 | 12 | 2 | 0 | no | UNCONFIRMED |


## 6. Play mode (Single Player `gen_oneshot_playmode`, Subtracks `gen_drum_voice<k>_play_mode`)

Single Player presets hold numbers: `1` (8 presets), `0.6666667` (18 presets), `0.33333334` (1 preset). The brute-force index search on the Single Player pairs shows index 9 holds the stored value for most pairs (KORDA and CYBER WOLF hold 0.6666667 at 9; OVERTONES and BRUSBASS hold 1.0 at 9). Two conflicts: GRITTY BASS reads 0.6666667 as 1.0 at index 9. Status UNCONFIRMED, since each string has only two presets or fewer.

Subtracks: the preset strings are `1` in almost every voice (one preset has `0`, and some have `0.6666667`). Index 140 + 54k for voice k, the play mode entry at position 1 of the voice block (agent F gives the same block). 1.0 is stored by most nodes, so it is the default and does not count as a match.

### play_mode (SP)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `0.33333334` | 0.333333343 | 9 | 1 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `0.6666667` | 0.666666687 | 9 | 8 | 9 | 2 | 2 | 2 | no | UNCONFIRMED |
| `1` | 1 | 9 | 6 | 6 | 2 | 2 | 0 | no | UNCONFIRMED |


### play_mode (Sub)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `0` | 0 | 302 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `0.6666667` | 0.666666687 | 302 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `1` | 1 | 140,194,248... | 309 | 69 | 0 | 0 | 0 | yes | UNCONFIRMED |

## 7. Modulation envelope destination (`mod_env_destination`)

Numbers as strings, stored as the same number (identity). Index: SP 63; Multi 123; Subtracks 191 + 54k. Only Subtracks `0` (3 presets) is CONFIRMED. No conflicts.

### mod_env_destination (SP)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `0` | 0 | 63 | 2 | 24 | 1 | 1 | 0 | no | UNCONFIRMED |
| `33` | 33 | 63 | 1 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `9` | 9 | 63 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |


### mod_env_destination (Multi)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `0` | 0 | 123 | 6 | 45 | 2 | 2 | 0 | no | UNCONFIRMED |
| `22` | 22 | 123 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |
| `7` | 7 | 123 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |


### mod_env_destination (Sub)

| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |
|---|---|---|---|---|---|---|---|---|---|
| `0` | 0 | 191,245,299... | 42 | 321 | 14 | 3 | 0 | no | CONFIRMED |
| `1` | 1 | 191,299,353... | 18 | 0 | 6 | 2 | 0 | no | UNCONFIRMED |
| `4` | 4 | 353 | 3 | 0 | 1 | 1 | 0 | no | UNCONFIRMED |



## 8. Arp fields (`arp_mode`, `arp_range`, `arp_speed`, `arp_note_length`, `arp_enabled`)

Status: `arp_mode` UNKNOWN. Its preset strings are small integers (`1`, `2`, `3`), which the value search cannot separate from defaults, so no row can be built. `arp_note_length` has a few distinctive values (33, 78, 84 and so on). `tools/research/decode_P_midi_arp.py` found their value in 3 places, all at suffix 00, index 2 of one track's node set (one unit, not a pattern). That is UNCONFIRMED and too thin to name the index. Not checked: whether the arp is kept in the kit at all, or at the pattern level. The arp pages of the manual were not read in this pass.

## 9. MIDI destinations (`aftertouch_mod*`, `modwheel_mod*`, `pitchbend_mod*`, `breath_control_mod*`)

Status: destination ids UNKNOWN. Presets hold names (`gen_multi_overdrive`, `fx2_saturator_delay_mix`, `lfo1_depth`) in the top level. The depth values were located in the nodes of the same track: `modwheel_mod1_depth` and `pitchbend_mod1_depth` in 3 places each, at suffix 12 and suffix 10, index 2 (UNCONFIRMED, one track). The aftertouch depth search was not run (the depth values are non-distinctive in the factory set). No destination float was linked to a name.

## Counts, commands and checks

- `vendor/rocksdb/.venv/bin/python -I tools/research/decode_P_enums.py`: paired X04 nodes 135 (Single Player 30, Multi Player 57, Subtracks 48), distinct presets 42, observations 5193.
- `vendor/rocksdb/.venv/bin/python -I tools/research/decode_P_analyse.py`: rows 136 (CONFIRMED 22, UNCONFIRMED 111, UNKNOWN 3). Per enumeration totals are in the script output (pairs, matches, conflicts, rows by status).
- `vendor/rocksdb/.venv/bin/python -I tools/research/decode_P_check_rules.py`: Single Player 103 equal, 2 differ, 70 absent; Multi Player 243 equal, 28 differ, 115 absent; Subtracks 574 equal, 18 differ, 1217 absent.
- `vendor/rocksdb/.venv/bin/python -I tools/research/decode_P_midi_arp.py`: arp_note_length 3 hits, modwheel and pitchbend depth 3 hits each (weak, see sections 8 and 9).
- Table generation: `tools/research/decode_P_table.py` (the tables above come from its output).

## Not checked

- No device test was run. All device checks above are proposals.
- Pairing uses the agent K pickle, so copies are only as good as K's loader. Nodes edited after loading show as conflicts and were not repaired.
- Multi Player poly mode, note priority, velocity curve and filter routing were not decoded.
- Ramp (LFO), One (LFO trig) and the continuous filter type values are not in the data.

## Found, not fixed

- Agent K's LFO waveform guess (k/6 in manual order) is wrong for Random and Exponential (section 1). Not fixed in agent K's report.
- Multi Player index 70 (filter routing rule) conflicts with the rule (K already noted). Not resolved here.
- The FX LFO destination floats (for example 90917 for `fx1_comb_detune`) are not explained by any index map. UNKNOWN.
- Filter type stored as k/127 for some presets; the eight manual types do not match that scale. UNKNOWN.
