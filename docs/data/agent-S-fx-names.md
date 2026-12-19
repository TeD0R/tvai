# Agent S: Tonverk FX machine ids still unnamed (decode, 2026-11-02)

Status: DRAFT. Written as the checks ran. Read only: nothing on the card was written, moved, renamed, deleted or unmounted, and no project was opened on the device. Inputs: `/tmp/claude-1000/decode-L/nodes.json` (17 kit projects, 2 duplicates dropped), factory presets on the card (175 `.tvpst`, read only), manual `references/manual/tonverk-manual-os1.4.1.txt` appendix A.3 (pp. 100 to 114), and the notes in `docs/data/agent-K-src-machines.md`, `docs/data/agent-L-bus-send-mix-fx.md` and `docs/tonverk-project-format.md`.

## Legend

- CONFIRMED: data evidence (a preset key family, a block position or a device readback) that agrees with the manual order and parameter count, and the manual-order hypothesis predicts every known id of that slot type (task rule).
- UNCONFIRMED: a plausible name or block from a partial fit, a single source, or manual order only.
- UNKNOWN: no usable evidence.

## Answer in short

- The manual's list order is NOT the id enumeration. On insert, the order predicts 0 of 10 known ids (0-based) or 1 of 10 (1-based). Stege Fyra and Fazer are not in the manual list at all.
- Insert ids 1 to 9 and 13 have names from preset key families (exact). By the task rule they stay UNCONFIRMED, because the rule also requires the manual order, which fails. The layout is one block per id in ascending id order, and the block sizes match the preset key counts.
- Insert ids 10, 11, 12, 14 and 15: names UNKNOWN. Blocks partly located: id 12 at 82 to 89 (8 slots), id 14 at 98 to 105, id 15 at 106 to 114 (9 slots, no manual machine has 9 parameters). Ids 10 and 11 must sit in 66 to 81, where no stored value was seen.
- Bus, send and mix: only the mix id 3 (compressor, user V4 readback) and the bus id 3 (compressor, node statistics) have names. Send names from block share (ids 1, 3, 6, 7) conflict with the manual send list, which has no Degrader, Comb, Filterbank or Infinite Flanger.

## Still unread / not run

- [x] Manual appendix A.3 lists and parameter counts (read).
- [x] Factory presets: fx keys per machine family and per id (run).
- [x] nodes.json: per slot id records and index sets (`decode_S_check.py`, run).
- [ ] Insert ids 10, 11, 12, 14, 15: no record with a name; not decodable from the data (device checks D-I1 to D-I3).
- [ ] Bus ids 0, 2, 5, 6, 7, 10, 11, 12, 13, 17, 22 to 29: not decoded.
- [ ] Send ids 1, 3, 6, 7, 11: not decodable against the manual send list.
- [ ] Mix ids 2, 7, 9, 11, 17: not decoded.
- [ ] Device checks: not run (no device action in this pass).

## 1. Insert FX (T1 to T8, nodes X05 = FX1 and X06 = FX2, index 0 = machine)

Hypothesis tested: id = position in the manual's insert list (A.3, p. 100: Bypass, Chrono Pitch, Comb Filter, Compressor, Daisy Delay, Degrader, Dirtshaper, Filter Folder, Filterbank, Frequency Warper, Infinite Flanger, Low-pass Filter, Panoramic Chorus, Phase 98, Saturator Delay). Result: 0 of 10 known ids hit with 0-based positions and 1 of 10 with 1-based positions. The hypothesis is REJECTED for insert. Misses (1-based): 1 is Bypass not Degrader; 2 is Chrono not Compressor; 5 is Daisy not Saturator; 13 is Panoramic not Dirtshaper. Stege Fyra (8) and Fazer (9) are not in the manual list at all.

Block sizes against the manual count (block = contiguous indices of one machine, factory presets vs manual; script output below):

| Id | Name (preset key family) | Block (device votes, `docs/data/param-map-presets.md`) | Preset keys | Manual count |
|---|---|---|---|---|
| 1 | Degrader | 1 to 8 (votes weak) | 8 | 8 |
| 2 | Compressor | 10 to 16 | 7 | 8 (SCS is bus and mix only, so 7 on insert) |
| 3 | Comb Filter | 18 to 25 | 8 | 8 |
| 4 | Panoramic Chorus | 26 to 30 | 5 | 5 |
| 5 | Saturator Delay | 31 to 37 | 7 | 7 |
| 6 | Filterbank | 38 to 45 | 8 | 8 |
| 7 | Infinite Flanger | 46 to 50 | 5 | 5 |
| 8 | Stege Fyra | 51 to 57 | 7 | not in manual |
| 9 | Fazer | 58 to 65 | 8 | not in manual |
| 13 | Dirtshaper | 90 to 97 | 8 | 8 |

Blocks are in ascending id order (checked by `decode_S_check.py`). Index runs not in a known block: 9, 17, 66 to 89, 98 to 114. Index 9 holds a value in 81 of 626 insert FX1 nodes, and 17 in 88, so the Degrader and Compressor blocks may be one slot longer than their key counts; not decided here.

| Slot | Id | Name | Name status | Index block | Block status | Evidence |
|---|---|---|---|---|---|---|
| insert | 1 | Degrader | UNCONFIRMED | 1 to 8 | CONFIRMED (votes) | 8 preset keys `fx1_d_grader_*`; manual order rejected (rule) |
| insert | 2 | Compressor | UNCONFIRMED | 10 to 16 | CONFIRMED (25/25 votes, 3 device nodes) | 7 preset keys `fx1_compressor_*`; `docs/tonverk-project-format.md` line 134 |
| insert | 3 | Comb Filter | UNCONFIRMED | 18 to 25 | CONFIRMED (26/26 votes) | 8 preset keys |
| insert | 4 | Panoramic Chorus | UNCONFIRMED | 26 to 30 | CONFIRMED (3/3 votes) | 5 preset keys |
| insert | 5 | Saturator Delay | UNCONFIRMED | 31 to 37 | CONFIRMED (28/28 votes) | 7 preset keys |
| insert | 6 | Filterbank | UNCONFIRMED | 38 to 45 | CONFIRMED (12/12 to 21/27) | 8 preset keys |
| insert | 7 | Infinite Flanger | UNCONFIRMED | 46 to 50 | CONFIRMED (6/6 votes) | 5 preset keys |
| insert | 8 | Stege Fyra | UNCONFIRMED (not in manual) | 51 to 57 | CONFIRMED (6/6 votes) | 7 preset keys `fx1_stege_*` |
| insert | 9 | Fazer | UNCONFIRMED (not in manual) | 58 to 65 | CONFIRMED (13/13 votes) | 8 preset keys `fx1_fazer_*` |
| insert | 10 | UNKNOWN | UNKNOWN | 66 to 81 (inferred, ascending order) | UNKNOWN | no stored value in 974 insert nodes at 66 to 81 |
| insert | 11 | UNKNOWN | UNKNOWN | 66 to 81 (inferred) | UNKNOWN | as id 10; the two blocks cannot be split from the data |
| insert | 12 | UNKNOWN | UNKNOWN | 82 to 89 (8 slots) | UNCONFIRMED (partly: 85 and 86 sparse) | K section 7; presence 82 to 89 in insert X05 nodes. Preset writer omits keys for id 12 (24 presets fx1, 5 fx2) |
| insert | 13 | Dirtshaper | UNCONFIRMED | 90 to 97 | CONFIRMED (69/87 votes) | 8 preset keys `fx1_dirtshaper_*` |
| insert | 14 | UNKNOWN | UNKNOWN | 98 to 105 | UNCONFIRMED (2 X05 records, 1 project; 9 X06 records, 4 projects) | K section 7 |
| insert | 15 | UNKNOWN | UNKNOWN | 106 to 114 (9 slots) | UNCONFIRMED (6 records; 9 slots fit no manual machine) | K section 7 |

Block fits for the unknown ids, from the manual counts (machines not yet named on insert): Chrono Pitch 8, Daisy Delay 8, Filter Folder 8, Frequency Warper 8, Phase 98 8, Low-pass Filter 7, Bypass 0. So ids 10, 11 and 12 with 8-slot blocks could be any of the five 8-slot machines; the data do not say which. This is a candidate list, not a name.

Script output (`python3 -I tools/research/decode_S_check.py /tmp/claude-1000/decode-L/nodes.json`):
- insert FX1: 626 records; ids 0 to 9, 12 to 15 seen. insert FX2: 348 records; the same ids seen.
- insert base 0: 0 hits, 10 misses of 10 known. Base 1: 1 hit (id 3 Comb), 9 misses of 10 known.
- Block sizes: as the table above; all ten known blocks match the preset key counts exactly.

Note (id 12 in presets): the 24 presets with `fx1_machine = '12'` and the 5 with `fx2_machine = '12'` carry no `fx*_` keys. Id 0 is the same (no keys in 6 presets with fx1 0 and 40 with fx2 0). So the preset writer does not name id 12 (and 0). Id 12 has stored values in projects (82 to 89), so it is not a parameterless machine.

Hindsight: one draft note, "draft: Tonverk FX ids insert" (below).

## 2. Bus FX (T9 to T12, FX1 node X04, FX2 node X05)

Manual bus list (A.3, p. 100 to 101, 18 entries). Known ids: only id 3 (compressor, node statistics in `docs/tonverk-project-format.md` line 109). 0-based predicts Compressor for 3 (1 of 1 hit); 1-based does not (0 of 1). One known id is not enough for the rule, so the status stays UNCONFIRMED. Ids 22 to 29 seen in the data are above 18, so no manual position can name them.

Warning on block shares for bus: indices 14, 19, 79, 81 to 85, 109 and 111 hold non-zero values in 190 to 196 of 242 bus FX1 records, whatever the machine id. These are not per-machine blocks (L section 3 reports the same). So the "indices in at least half" column of the script is not a block test on bus; it is used here only for counts.

| Slot | Id | Name | Name status | Index block | Block status | Evidence |
|---|---|---|---|---|---|---|
| bus FX1 and FX2 | 3 | Compressor | UNCONFIRMED | FX1 14 to 20; FX2 14 to 20 (same block, 15 FX2 records in 8 projects) | UNCONFIRMED (7 of the manual's 8, SCS stored on X11) | manual 0-based 1 of 1; `docs/tonverk-project-format.md` lines 109, 133 |
| bus | 10 | UNKNOWN | UNKNOWN | FX1 58 to 64 (20 records, 8 projects); FX2 58 to 64 (13 records) | UNCONFIRMED (overlaps insert id 9 Fazer block 58 to 65; not a clean machine block) | `decode_S_check.py` bus rows |
| bus | 11 | UNKNOWN | UNKNOWN | 66 to 71 (L) | UNKNOWN | 19 FX1 records, 9 projects |
| bus | 12 | UNKNOWN | UNKNOWN | 72 to 79 (L) | UNKNOWN | 8 FX1 records |
| bus | 13 | UNKNOWN | UNKNOWN | 79 to 86 includes the always-present 79, 81 to 85 | UNKNOWN | L's Dirtshaper guess is not supported: the 8-slot fit uses the template indices |
| bus | 27 | UNKNOWN | UNKNOWN | 185 to 190 (FX1 9 records, FX2 6 records; 4 projects) | UNCONFIRMED | L section 2.1 and 2.2 |
| bus | 0, 2, 5, 6, 7, 17, 22 to 26, 29 | UNKNOWN | UNKNOWN | various (see script output) | UNKNOWN | few records or no block |

Ids 22 to 26 and 29 are above the manual's list, so the manual order does not apply to them at all.

## 3. Send FX (T13 to T15, node X04)

Manual send list (A.3, p. 100, 9 entries): Bypass, Compressor, Daisy Delay, Filter Folder, Panoramic Chorus, Rumsklang Reverb, Saturator Delay, Steel Box Reverb, Supervoid Reverb. Known: only the user's statement that the default send 2 is Saturator Delay (2026-11-01, not an id).

- 0-based: Saturator Delay would be id 6; 1-based: id 7. Block share puts Saturator at id 5, which is neither (the test is 0 of 1 for the position rule, so it is rejected for sends too).
- Send ids 1, 3, 6 and 7 match, by block share in L section 2.3, the insert Degrader, Comb, Filterbank and Infinite Flanger. Those four are NOT in the manual send list, so the block-share names conflict with the manual. Recorded as conflict, not as names.
- Send id 11 is outside the 9-entry list (0-based 0 to 8, 1-based 1 to 9), so no manual position applies.

| Slot | Id | Name | Name status | Index block | Block status | Evidence |
|---|---|---|---|---|---|---|
| send | 1 | UNKNOWN (block share says Degrader; manual send list has none) | UNKNOWN | 2 to 5 (3 indices in at least half; 21 records) | UNCONFIRMED (conflict) | L 2.3 |
| send | 3 | UNKNOWN (block share says Comb; not in manual send list) | UNKNOWN | 17 to 22 (41 records, 3 projects) | UNCONFIRMED (conflict) | L 2.3 |
| send | 5 | Saturator Delay (block share only) | UNCONFIRMED | 31 to 35 (34 records, 6 projects) | UNCONFIRMED (5 of 7; 31 to 37 insert saturator block) | L 2.3; rule test failed |
| send | 6 | UNKNOWN (block share says Filterbank; not in manual send list) | UNKNOWN | 38 to 42 (38 records, 6 projects) | UNCONFIRMED (conflict) | L 2.3 |
| send | 7 | UNKNOWN (block share says Infinite Flanger; not in manual send list) | UNKNOWN | 45 to 50 (43 records, 6 projects) | UNCONFIRMED (conflict) | L 2.3 |
| send | 11 | UNKNOWN | UNKNOWN | 77 to 83 (4 records, 3 projects) | UNKNOWN | outside the list; the user's AI TECHNO 01 send 3 |
| send default | - | Saturator Delay (user) | UNCONFIRMED | not stored at default | UNKNOWN | `docs/data/agent-L-bus-send-mix-fx.md` section 4 |

Open conflict to resolve on the device, not in the data: either the send machine list in the manual is incomplete, or the block shares for sends 1, 3, 6 and 7 are not the insert machines. Only a device readback of one of these ids settles it.

## 4. Mix FX (T16, node 1604, one slot)

| Slot | Id | Name | Name status | Index block | Block status | Evidence |
|---|---|---|---|---|---|---|
| mix | 3 | Compressor | CONFIRMED (user V4 save readback; 1 of 1 known id under 0-based manual order) | 21 to 27 (57 records, 13 projects; 7 of the manual's 8, SCS elsewhere) | CONFIRMED (device readback of settings) | `docs/tonverk-project-format.md` lines 110, 130 to 134 |
| mix | 2 | UNKNOWN | UNKNOWN | 8 to 112 (6 records) | UNKNOWN | 0-based manual order would give Comb, untested |
| mix | 7 | UNKNOWN | UNKNOWN | (2 records) | UNKNOWN | 0-based gives Filterbank, untested |
| mix | 9 | UNKNOWN | UNKNOWN | (4 records) | UNKNOWN | 0-based gives Infinite Flanger, untested |
| mix | 11 | UNKNOWN | UNKNOWN | (2 records) | UNKNOWN | 0-based gives Multimode, untested |
| mix | 17 | UNKNOWN | UNKNOWN | 8 to 121 (20 records, 2 projects) | UNKNOWN | 0-based gives Warble, untested |

Manual order for mix: 0-based predicts Compressor at 3 (1 hit of 1 known), 1-based does not. Mix has 18 manual entries; ids above 17 would be outside it.

## 5. Device checks that would settle the UNCONFIRMED and UNKNOWN names in one look

Read only, on the device, no SAVE. Each line: screen, track, pattern, what to expect.

1. AI TECHNO 01, pattern A06, BUS 4 (track 12), FX page 2 (FX2): machine name. Stored id 10 (node 1205). Settles bus id 10.
2. AI TECHNO 01, pattern A06, SEND 3 (track 15), FX page: machine name. Stored id 11. Settles send id 11 and tests the send list (it must be one of the 9 manual send machines).
3. AI TECHNO 01, pattern A06, T7 SRC page (FUNC + SRC): SRC machine name for stored id 4. SRC, not FX; listed for completeness.
4. AI TECHNO 01, pattern A06, BUS 4 FX1 (track 12): machine name, expected Dirtshaper if id 13 is Dirtshaper (L's guess, UNCONFIRMED).
5. Any project with a send on SEND 1 (track 13), SEND 2 (track 14), SEND 3 (track 15): read the name for each one. Compare with send ids 1, 3, 6, 7 (block-share names that conflict with the manual list). This is the test that settles the conflict.
6. Mix (track 16), FX page: name of the stored mix id. Not-yet-known mix ids 2, 7, 9, 11, 17 can be read from projects that hold them (L's table names them by node 1604 index 0).
7. Insert ids 10, 11, 12, 14, 15: a new scratch project (not the card project in use). On track 1, FX2 machine picker, step through each machine and note the name shown. Then the user saves the scratch project under a new name and turns on disk mode; a readback of node 106 index 0 gives the id for each picked machine. The user does the save and disk mode, per the project rules.
8. Default sends and mix in a new project (L's D1 and D2): read tracks 13 to 16 FX page 1 with no edits. The default is not stored in the file, so only a device read gives it.

## 6. Done check (script run)

Command: `cd /mnt/Storage/tonverk-ai && python3 -I tools/research/decode_S_check.py /tmp/claude-1000/decode-L/nodes.json` (run after the fix of the string-key bug in the record filter).

Counts printed:
- projects after dedupe: 15.
- Records: insert FX1 626; insert FX2 348; bus FX1 242; bus FX2 101; send FX 181; mix FX 91.
- Manual-order test: insert base 0 0 hits, 10 misses of 10 known; insert base 1 1 hit, 9 misses of 10; bus base 0 1 of 1; bus base 1 0 of 1; send base 0 0 of 1; send base 1 0 of 1; mix base 0 1 of 1; mix base 1 0 of 1.
- Insert block sizes: 10 known blocks, all match the preset key counts; blocks ascending in id: True.

Other command run: a read of preset fx keys (`grep` and `uniq` over the 175 presets on the card) for the fx1/fx2 machine census and key families.

## 7. Not checked

- Names of bus ids 0, 2, 5, 6, 7, 11, 12, 17, 22 to 29 and of send ids 1, 3, 6, 7, 11: no device readback and no manual-order fit.
- The Degrader block end (index 9) and Compressor block end (index 17): not decided.
- Insert ids 10 and 11 blocks: no stored value found, so their size is not measured.
- No device action, no project opened on the device, no copy made on the card. Scratch copies in `/tmp/claude-1000/decode-L/src/` were not re-read; the analysis used the extracted `nodes.json`.
- Provenance of the send ids in the user's `RESTORED MALNUTRITIOS` and `THEORETICAL TRANQUILLITY` projects (whether the device or the writer made them) was not checked.

## Found, not fixed

- The manual's list order is not the id enumeration on insert (0 of 10 known ids). The "working hypothesis" in the task is rejected. Recorded here; not written to the project findings register (the main session should add it to `docs/findings.md`).
- Stege Fyra (id 8) and Fazer (id 9) are used in factory presets but are not in the OS 1.4.1 manual list.
- Send block-share names for ids 1, 3, 6 and 7 (L section 2.3) conflict with the manual send list (no Degrader, Comb, Filterbank or Infinite Flanger on sends). The conflict is open until a send readback is made.
- Non-zero values for all machine blocks are stored on one node (the node holds other machines' parameters too). Per-id index sets in `decode_L_slots.py` and `decode_S_check.py` therefore overstate a machine's block on insert and bus. Only preset keys (exact) and votes give clean blocks.
- Bus L-guess "dirtshaper = bus id 13 at 79 to 86" uses the always-present template indices. Not supported.
