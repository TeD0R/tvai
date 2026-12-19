# Parameter map from factory presets: Single Player FLTR, AMP, LFO and insert FX (2026-11-02)

Main session, read only. Method: every factory `.tvpst` on the card (175, of which 27 Single Player) against the kit nodes of the device-made projects in `backups/card/User-Projects-20261102-1642/*`, `FITTING SILICA-device-20261101-2255` and `out-pipe-test/project-copies/Factory` (7,473 nodes). A node is paired with the preset that shares at least 70 % of its distinctive values (not 0, 0.5, 1 or -1); each paired value then votes for the index where it sits. Scripts: `tools/research/param_vote_sp.py`, `tools/research/param_vote_fx.py` (run with `vendor/rocksdb/.venv/bin/python`, card mounted).

Status: **measured** from device saves; not yet written by us and loaded on the device. Values are stored as the preset strings (float32). Most are screen value / 127 (for example AMP DEC 0.503937 = 64/127, delay TIME 0.18110237 = 23/127). Some use another scale: Saturator Delay feedback 0.2020202 = 20/99. Every key needs one device screen check of its scale before a spec writes it.

## Single Player, node X04 (track N: node N x 100 + 4)

Rule: from `gen_oneshot_overdrive` on, the index equals the 0-based position of the name in the preset's `gen_oneshot_*` list (the order is the same in all 27 presets). Before it the order differs: index 0 machine, 7 sample slot, 8 tune, 9 play mode, 10 loop crossfade, 11 sample start, 12 loop start, 13 loop end, 14 sample end. 15 Single Player pairs.

| Index | Name | Votes |
|---|---|---|
| 15 | overdrive (AMP OVER) | 3/3 |
| 16 | base | 9/9 |
| 17 | width | 1/1 |
| 18 | filter_type | 4/4 |
| 19 | filter_frequency | 10/10 |
| 20 | filter_resonance | 9/9 |
| 21 | filter_env_delay | by rule |
| 22 | filter_env_attack | 6/6 |
| 23 | filter_env_decay | 6 (value collisions) |
| 24 | filter_env_sustain | 1/1 |
| 25 | filter_env_release | by rule |
| 26 | filter_env_depth | 7/7 |
| 27 | filter_env_reset | by rule |
| 28 | filter_env_stereo_spread | 4/4 |
| 29 | filter_env_key_track | 1/2 |
| 30 | amp_mode (2 in 25 presets) | by rule |
| 31 | amp_env_attack | 7/7 |
| 32 | amp_env_hold | 3/3 |
| 33 | amp_env_decay | 8 (value collisions) |
| 34 | amp_env_sustain | 4/4 |
| 35 | amp_env_release | 9/19 |
| 36 | amp_env_reset | by rule |
| 37 | volume | 8/13 |
| 38 | pan | 7/7 |
| 39 to 47 | lfo1 speed, multiplier, fade, wave, start phase, smoothing, trig mode, destination (46, 7/7), depth (47, 10/11) | |
| 48 to 56 | lfo2, same order (destination 55, 7/7; depth 56, 7/8) | |
| 57 to 64 | mod env delay, attack (58), decay, sustain, release, reset, destination (63), depth | |

## Insert FX, nodes X05 (FX1) and X06 (FX2), track 1 to 8

Index 0 is the machine. All machines share one flat index space, one contiguous block per machine, in the order of the preset keys.

| Id | Machine | Indices | Votes |
|---|---|---|---|
| 1 | Degrader | about 1 to 9 | weak (3/9 to 9/28) |
| 2 | Compressor | 10 SCF, 11 THR, 12 RAT, 13 ATK, 14 REL, 15 MUP, 16 MIX | 25/25 to 12/15 (matches the earlier decode) |
| 3 | Comb filter | 18 freq, 19 feedback, 20 damping, 21 mod start phase, 22 detune, 23 mod rate, 24 mod depth, 25 mix | 26/26 to 12/12 |
| 4 | Panoramic chorus | 26 to 30 (speed 27, width 29, mix 30) | 3/3 |
| 5 | Saturator Delay | 31 time, 32 mode, 33 width, 34 feedback, 35 HP, 36 LP, 37 mix | 28/28 to 17/17 |
| 6 | Filterbank | 38 to 45 (bands a to h) | 12/12 to 21/27 |
| 7 | Infinite flanger | 46 speed, 47 depth, 48 tune, 49 feedback, 50 feedback cutoff | 6/6 |
| 8 | Stege Fyra | 51 cutoff to 57 start phase (52 resonance, 54 speed) | 6/6 |
| 9 | Fazer | 58 cutoff, 59 feedback, 60 spread, 61 speed, 62 depth, 63 shape, 64 stage mix, 65 mix | 13/13 to 10/18 |
| 13 | Dirtshaper | 90 drive, 91 rectify, 92 HPF, 93 LPF, 94 X-noise, 95 noise freq, 96 noise reso, 97 mix | 69/87 to 20/20 |

Indices 66 to 89 belong to machines no factory preset uses (ids 10, 11, 12 and up: the rest of the manual's A.3 list). 0 and 12 appear in presets without parameters.

## Not covered

- Bus FX (T9 to T12) and send machines (T13 to T15): other id numbering (bus compressor id 3, indices 14 to 20). Not voted here.
- Subtracks per-voice FLTR and AMP: `docs/data/agent-F-param-index-map.md` section 5.1.
- Enumerations (filter type, amp mode, LFO waveform, destinations) are numbers whose screen names are not mapped.
- P-locks (per-trig values) are not decoded.
