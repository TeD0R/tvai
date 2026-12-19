# Agent K: SRC machines, track pages and node shells on T1 to T8 (decode wave, 2026-11-02)

Status: COMPLETE for the scope that could be checked. Every row carries CONFIRMED, UNCONFIRMED or UNKNOWN. Read only: the card was not written to, and no project was opened on the device.

Inputs: scratch copies in `/tmp/claude-1000/decode-K/proj/` of the `backups/card/User-Projects-20261102-1642` folders, `FITTING SILICA-device-20261101-2255`, `AI TECHNO 01-device-20261102-0234` and `out-pipe-test/project-copies/Factory` (17 copies in all, including the personal projects in `docs/data/personal-projects-extra.md`). Factory presets read from the card (175 `.tvpst`). Loader: `tools/research/decode_K_load.py`, pickle at `/tmp/claude-1000/decode-K/data.pkl`.

Evidence rule used here: CONFIRMED needs an exact-value vote with at least 3 equal matches and no conflicting index, or a mapping-id test with 0 misses. UNCONFIRMED is a plausible position from a partial vote. UNKNOWN is no usable evidence.

## Counts

- Multi Player kit names (60 rows, index 65 to 124): CONFIRMED 24, UNCONFIRMED 29, UNKNOWN 7.
- Single Player X04 names (index 15 to 56): see section 1; the position rule is confirmed by the census and vote scripts.
- SRC machine ids 3, 4, 5 (node suffix 04, T1 to T8): UNCONFIRMED ids and index sets; names UNKNOWN.
- Insert FX ids 12, 14, 15: UNCONFIRMED (indices only).
- Subtracks index 7: sample-mapping id, UNCONFIRMED (221 hits, 4 misses).

## 1. Multi Player kit parameters (index rule, 60 names)

Rule: Multi Player index = 65 + position of the name in the `gen_multi_*` list of the factory preset (60 keys). Checked by `tools/research/decode_K_rule.py <pkl> 1 gen_multi_ 65 4 0.7`: equal 1323, differ 593, absent 1164. Most differing values sit in index 70 (see below) and in nodes paired with near-match presets.

Table: `/tmp/claude-1000/decode-K/mp_rows.md`, one row per name, columns `name | index | equal | differ | absent | status`. Counts from `tools/research/decode_K_vote.py` and the rule test. Notable rows:

- index 70 (`gen_multi_filter_routing` in the name list): 0 equal, 54 differ, 1 absent. Not the filter routing. It holds a sample-mapping id (section 4).
- Seven names have no usable value, status UNKNOWN: `gen_multi_reuse_voices`, `gen_multi_filter_routing`, `gen_multi_lfo1_wave`, `gen_multi_lfo1_trig_mode`, `gen_multi_lfo2_wave`, `gen_multi_lfo2_trig_mode`, `gen_multi_mod_env_delay`.
- Four presets are gen_drum-only and carry no Multi Player values; they were left out of the counts.

Device test (Multi Player, one node): set `gen_multi_vibrato_depth` to a known screen value in a test project, save to a copy, and read index 72. Expect value / 127 if the scale matches the Single Player rule.

## 2. Subtracks non-voice indices

`tools/research/decode_K_subtracks_nonvoice.py <pkl>`: brute-force search of the 60 paired nodes. Results are default-dominated (most matches are the default value), so nothing is CONFIRMED. Status UNKNOWN for all non-voice names. Voice block rule (index = voice-0 index + 54k) is from agent F and not re-tested here.

Device test: on a Subtracks track, change one non-voice control (for example choke) to a non-default value, save to a copy, and diff with `tools/tvproj_diff.py`.

## 3. SRC machine ids 3, 4, 5 on T1 to T8

Source: `tools/research/decode_K_src_ids.py <pkl>` and `tools/research/machine_survey.py` (rerun 2026-11-02 at the coordinator's request, personal projects included).

| SRC id | Node suffix | Tracks seen | Nodes | Copies (examples) | Status |
|---|---|---|---|---|---|
| 3 | 04 | T8 only | 2 | PRESUMABLE EQUIPMENT(B) | UNCONFIRMED |
| 4 | 04 | T1, T5, T6, T7 | 8 | PRESUMABLE EQUIPMENT(B), RESTORED MALNUTRITIOS, USABLE ADDITION, AI TECHNO 01-device | UNCONFIRMED |
| 5 | 04 | T5 to T8 | 11 | CHARGING GREATCOAT, IMMINENT ECHELON, PRESUMABLE EQUIPMENT(B), USABLE ADDITION | UNCONFIRMED |

Index sets are shared across machine ids: indices 0, 7 (sample slot) and a block at 8 to 14 appear on all of them. Names are UNKNOWN. Conflict to resolve on the device: the manual says Shape is only on bus and send (`references/manual/tonverk-manual-os1.4.1.txt`, A.2 range around line 5221), yet machine 5 is seen on T5 to T8 (track sources, not bus). A bus or send id must be checked against the track page before naming it.

Device test: on T6, pick each SRC machine from the list in turn, save a copy after each, and read node 6 04 index set. Compare with the table above.

## 4. Sample-mapping ids (index 70 on Multi Player, index 7 on Subtracks)

Test: `tools/research/decode_K_mapping_ids.py <pkl> <index> <machine>`, which checks whether the value is a sample-mapping id from the project's `sample_mappings`.

- Multi Player, index 70: 312 hits, 0 misses (Edewuuy, Factory, pipe_Factory). CONFIRMED as mapping id.
- Subtracks, index 7: 221 hits, 4 misses. UNCONFIRMED as mapping id (4 misses are not explained).
- Single Player, index 7: 380 hits, 101 misses. Not a clean mapping id on Single Player; sample pool id there, UNCONFIRMED.

Where the Multi Player filter routing is stored is UNKNOWN.

## 5. Single Player X04 (position rule, cross-check)

`tools/research/decode_K_vote.py <pkl> 0 gen_oneshot_` and `decode_K_rule.py <pkl> 0 gen_oneshot_ 0 4 0.7` (equal 293, differ 115, absent 492; the overdrive-onward block is clean). Votes match `docs/data/param-map-presets.md` for overdrive (15), base (16), filter (18 to 20), filter env (22 to 28), amp env (31 to 35), volume (37), pan (38) and LFO 1 (39 to 47) and LFO 2 (48 to 56). Status CONFIRMED for those rows. Enumerations still UNKNOWN.

## 6. LFO indices (X01 and X02)

`tools/research/decode_K_lfo_hyp.py <pkl>`: exact-value hypothesis test.

- Multiplier at index 1: strong (CONFIRMED).
- Depth at index 3: weak (UNCONFIRMED).
- Smoothing at index 8: weak but exact (UNCONFIRMED).
- Waveform: stored as k/6 over the manual order Triangle, Sine, Square, Sawtooth, Random, Exponential, Ramp (`references/manual/tonverk-manual-os1.4.1.txt` around line 3368). Default-based evidence only, UNCONFIRMED.
- Trig mode: manual order Free, Trig, Hold, One, Half (around lines 3380 to 3393). Stored step value not decoded: UNKNOWN.
- Destination: stored as a large float id or -1 for none. Not decoded: UNKNOWN.

Pairing approach `tools/research/decode_K_lfo.py` found no pairs at its threshold; superseded by the hypothesis script.

Device test: set LFO 1 waveform to Square on a Single Player track, save a copy, and read X01 index 1 to 8 for the k/6 value.

## 7. Insert FX on X05 (FX1) and X06 (FX2), ids 12, 14, 15

From `tools/research/decode_K_fx_blocks.py <pkl>` and `docs/data/param-map-presets.md`.

- Id 14 at indices 98 to 105 (8 slots), id 15 at indices 106 to 114. Block positions are from the data. Names UNCONFIRMED (candidates by parameter count only).
- Id 12 seen on X06 and on T9 to T12 in personal projects (PRESUMABLE EQUIPMENT(B), THEORETICAL TRANQUILLITY, USABLE ADDITION, Edewuuy). Indices 82 to 89 seen. UNCONFIRMED.
- Indices 66 to 89 are unassigned to any named machine in the factory list (likely ids 10, 11, 12).

Device test: add Insert FX 14 on T1 FX1, save a copy, list the indices that change from default.

## 8. Enumerations and nodes X00, X03, X08 to X16

- Enumerations (playmode, amp_mode, filter_type, velocity_curve): not tabulated in this pass. Partial vote values only (amp_mode index 90 is 3 of 9 votes, UNCONFIRMED). UNKNOWN.
- Node suffixes 00, 03, 08 to 16: meaning UNKNOWN. Suffix census in `tools/research/decode_K_census.py <pkl>`.
- Suffix family check (`tools/research/decode_K_suffix_families.py`): value sharing is inconclusive (gen 04 0.93, fx1 05 0.98, fx2 06 0.90, arp 04/00, lfo1 01). Not evidence of meaning.
- Arp and MIDI values seen on suffix 04 (arp_note_length index 46 and 0, arp_range index 0 and 46). Not tested against a device page: UNKNOWN.

## Scripts (all under `tools/research/`, run with `vendor/rocksdb/.venv/bin/python -I`)

- `decode_K_load.py <out.pkl> <copy dirs...>` (loader; copies must be scratch copies)
- `decode_K_census.py <pkl>`
- `decode_K_src_ids.py <pkl>`
- `decode_K_vote.py <pkl> <machine> <prefixes> [suffix]`
- `decode_K_rule.py <pkl> <machine> <prefixes> <base> [suffix] [threshold]`
- `decode_K_mapping_ids.py <pkl> <index> <machine>`
- `decode_K_fx_blocks.py <pkl> [machine ids]`
- `decode_K_lfo.py <pkl>` (superseded), `decode_K_lfo_hyp.py <pkl>`
- `decode_K_subtracks_nonvoice.py <pkl>`
- `decode_K_suffix_families.py <pkl>`

## Not checked

- LFO destination mapping and trig-mode step values.
- Filter routing index on Multi Player (not at 70).
- Grainer, Wavefinder and Shape node indices (manual A.2.4 to A.2.6, pp. 89 to 97, not read in this pass).
- Insert FX names for ids 12, 14, 15.
- Subtracks non-voice indices.
- X00, X03, X08 to X16 meaning.
- Enumeration numeric values.
- Nothing was loaded on the device; device tests above are proposals, not run.

## Found, not fixed

- Multi Player `gen_multi_filter_routing` is not at index 70 (index 70 holds sample-mapping ids). Location unresolved.
- Subtracks index 7 has 4 unexplained misses against the mapping ids.
- Manual says Shape is bus or send only, but machine 5 is seen as a track source on T5 to T8.
