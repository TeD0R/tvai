# Agent L: bus, send and mix FX machines and parameters (decode, 2026-11-02)

Status: draft from scripts run on 2026-11-02. Read only. Sources: local copies in `/tmp/claude-1000/decode-L/src/` (never the card, never a backup in place). Node values extracted to `/tmp/claude-1000/decode-L/nodes.json`.

## 0. Answer in short

- Bus, send and mix slots use machine ids that are not the insert ids and not the manual list positions. Only the parameter block of each id is partly decodable.
- CONFIRMED by data (block share): the send FX slot (X04, T13 to T15) stores most of its parameters inside the insert FX block of the same id for ids 1, 3, 5, 6 and 7. For send id 5 that is the insert saturator block 31 to 37 (section 2.3). The name saturator is UNCONFIRMED.
- CONFIRMED by data: the bus compressor (id 3) sits at 14 to 20 on X04; the mix compressor (id 3) sits at 21 to 27 on node 1604.
- CONFIRMED by data and manual: the mix has one FX slot (no mix FX2). Send tracks have one FX slot (X04). Nodes X05 and X06 on sends and node 1605 on the mix hold levels, not machines.
- UNCONFIRMED: names for almost all bus and send ids. Value matching against factory presets found nothing (bus and send values are the user's values, not factory values). Names below are inferred from block size and from earlier notes.
- UNKNOWN: the default machine on sends 1 and 3, and on the mix, in a new project. A new project stores no send or mix node at all (section 4). Send 2 = Saturator Delay is the user's statement (2026-11-01) and is not checked by data.

Counts below are records (one project, one kit, one node). Duplicates are excluded: `d-FITTING_SILICA` = `u-FITTING_SILICA` and `f-Factory-pipe` = `u-Factory`. Edewuuy is kept but equals `u-Factory` in 32 of 34 kits (checked by script), so it is not independent evidence for those kits.

## 1. Evidence inventory

- Projects (15 after dedupe): CHARGING GREATCOAT, DELICATE PLAIN, DEXTEROUS IMPROVISER, Edewuuy, Factory, FITTING SILICA, IMMINENT ECHELON, INDIFFERENT VERGE, INTEGRAL AREOSOL, PRESUMABLE EQUIPMENT, PRESUMABLE EQUIPMENTB, RESTORED MALNUTRITIOS, THEORETICAL TRANQUILLITY, USABLE ADDITION, plus `AI TECHNO 01-device-20261102-0234` (user's A06 edits). Not used: AI_TECHNO_DEMO, AI WRITE TEST, DUB TECHNO 01, out-projects.
- Node records on tracks 9 to 16: 1257 (`tools/research/decode_L_inventory.py`).
- Records per slot: bus FX1 (X04, T9 to T12) 242; bus FX2 (X05, T9 to T12) 101; send FX (X04, T13 to T15) 181; send X05 27; send X06 1; mix (1604) 91; mix X05 (1605) 36 (levels).
- Factory presets: 175 files on the card, 27 Single Player, insert FX only. Presets have no bus, send or mix keys (`grep` over all 175 files), so they cannot name bus or send machines.
- Manual (`references/manual/tonverk-manual-os1.4.1.txt`): Appendix A.3, p. 100 to 101. Lists per slot type: insert (T1 to 8) 15 machines, bus (T9 to 12) 18, send (T13 to 15) 9 (Bypass, Compressor, Daisy Delay, Filter Folder, Panoramic Chorus, Rumsklang Reverb, Saturator Delay, Steel Box Reverb, Supervoid Reverb), mix (T16) one FX slot.

## 2. Machine id tables per slot (script: `tools/research/decode_L_slots.py`)

Status rule: CONFIRMED = at least 3 records in at least 2 projects, and no conflicting record; UNCONFIRMED = otherwise or inferred; UNKNOWN = no name evidence.

### 2.1 Bus FX1 (node X04 of T9 to T12), 242 records

| Id | Records (projects) | Indices in at least half the records | Name | Block status |
|---|---|---|---|---|
| 0 | 5 (2) | none clear | UNKNOWN (maybe Bypass) | UNKNOWN |
| 2 | 18 (2) | 7, 10 to 14 | UNKNOWN | UNCONFIRMED |
| 3 | 25 (5) | 14, 15, 19, 20 (block 14 to 20: 14 in 24 records, 15 in 14, 16 in 12, 17 in 10, 18 in 6, 19 in 24, 20 in 16) | compressor (UNCONFIRMED) | CONFIRMED block: all 25 records hold values in 0 to 1 |
| 5 | 2 (2) | 26 to 28, 30 | UNKNOWN | UNKNOWN |
| 6 | 11 (5) | 31, 32, 35 to 38 | UNKNOWN | UNCONFIRMED |
| 7 | 12 (2) | 39 to 41, 43 to 45, 47 | UNKNOWN | UNCONFIRMED |
| 10 | 20 (8) | 58 to 64 | UNKNOWN | CONFIRMED block, shared with bus FX2 id 10 (13 records) |
| 11 | 19 (9) | 66 to 71 | UNKNOWN | UNCONFIRMED |
| 12 | 8 (2) | 72, 73, 75 to 79 | UNKNOWN | UNCONFIRMED |
| 13 | 15 (4) | 79 to 86 (A06 node 1204: 79, 80, 82, 83, 85, 86 stored; 81 and 84 not stored) | dirtshaper (UNCONFIRMED: 8 parameters, as the insert dirtshaper) | UNCONFIRMED (one device project for the values) |
| 17 | 36 (2) | 114 to 121 | UNKNOWN | UNCONFIRMED |
| 22, 23, 24, 26 | 2, 2, 8, 2 | few | UNKNOWN | UNKNOWN |
| 25 | 47 (5) | 169 to 176 | UNKNOWN | UNCONFIRMED |
| 27 | 9 (4) | 185 to 187 and 190 (at least half); 185 to 192 in some record | UNKNOWN (user's note: bus 27 in CHARGING GREATCOAT, PRESUMABLE EQUIPMENT(B), USABLE ADDITION) | CONFIRMED block, same as bus FX2 id 27 |
| 29 | 1 (1, Edewuuy) | none | UNKNOWN | UNKNOWN |

### 2.2 Bus FX2 (node X05 of T9 to T12), 101 records

| Id | Records (projects) | Indices | Name | Block status |
|---|---|---|---|---|
| 0 | 15 (2) | 6 cases, nothing consistent | UNKNOWN | UNKNOWN |
| 3 | 15 (8) | 14 to 20 (same as FX1 id 3) | compressor (UNCONFIRMED) | CONFIRMED block shared with FX1 id 3 (same indices) |
| 6 | 19 (8) | 31 to 38 (same as FX1 id 6) | UNKNOWN | UNCONFIRMED |
| 10 | 13 (6) | 58 to 61 and 64 (at least half); A06 node 1205 stores 58 and 60 to 64, 59 not stored | UNKNOWN | CONFIRMED block, shared with FX1 id 10 |
| 11 | 6 (4) | 66 to 71 | UNKNOWN | UNCONFIRMED |
| 27 | 6 (4) | 185 to 190 | UNKNOWN | CONFIRMED block, shared with FX1 id 27 |
| 2, 5, 7, 17, 22 to 25 | 2 to 8 each | various | UNKNOWN | UNKNOWN |

Note: the bus FX1 and FX2 slots take the same ids, and the same id gives the same index block on both (ids 3, 6, 10, 27). So the block depends on the id within the bus, not on the slot.

### 2.3 Send FX (node X04 of T13 to T15), 181 records

| Id | Records (projects) | Stored indices (at least half the records) | Name | Block status |
|---|---|---|---|---|
| 1 | 21 (5) | 2 to 5 | degrader (UNCONFIRMED, from block) | CONFIRMED block share (54% inside insert block 1 to 9) |
| 3 | 41 (3) | 17 to 22 | comb (UNCONFIRMED) | CONFIRMED block share (59% inside insert block 18 to 25) |
| 5 | 34 (6) | 31 to 35 | saturator delay (UNCONFIRMED) | CONFIRMED block share (71% inside insert block 31 to 37) |
| 6 | 38 (6) | 38 to 40, 42 | filterbank (UNCONFIRMED) | CONFIRMED block share (69% inside insert block 38 to 45) |
| 7 | 43 (6) | 45, 48 to 50 | infinite flanger (UNCONFIRMED) | CONFIRMED block share (69% inside insert block 46 to 50) |
| 11 | 4 (3) | 77 to 83 | UNKNOWN (user's note: Send 3 in AI TECHNO 01 A06) | UNKNOWN |

The insert machine ids in `docs/data/param-map-presets.md` are 1 degrader, 2 compressor, 3 comb, 4 panoramic, 5 saturator, 6 filterbank, 7 infinite flanger, 8 stege fyra, 9 fazer, 13 dirtshaper. The send ids 1, 3, 5, 6 and 7 match these for the blocks in the table (same id gives the best insert block in all five cases, from `tools/research/decode_L_blockshare.py`).

Send X05 and X06 (27 and 1 records) hold a non-integer value at index 0 (0.38 to 0.88): levels, not machines. A send has one FX slot (manual p. 100).

### 2.4 Mix (node 1604, T16)

| Id | Records (projects) | Stored indices | Name | Block status |
|---|---|---|---|---|
| 3 | 57 (13) | 21 to 27 (21 in 48, 22 in 50, 23 in 37, 24 in 42, 25 in 40, 26 in 55, 27 in 55 records); all values in 0 to 1 in 57 of 57 | compressor (UNCONFIRMED here; user readback in `docs/tonverk-project-format.md` agrees) | CONFIRMED block |
| 2, 7, 9, 11, 17 | 6, 2, 4, 2, 20 | several, not decoded | UNKNOWN | UNKNOWN |

Mix X05 (node 1605, 36 records) holds one non-integer value at index 0 (levels). The mix has one FX slot (manual p. 100), so there is no mix FX2. Status: CONFIRMED (manual and data).

## 3. Block tests (scripts: `decode_L_blocks.py`, `decode_L_blockshare.py`, `decode_L_send_sat.py`)

- Compressor: bus FX1 id 3 block 14 to 20 (25 records); mix id 3 block 21 to 27 (57 records). Insert compressor is 10 to 16. The block depends on the slot, not only on the id.
- Always-present block on bus X04 (`decode_L_blocks.py` (b)): indices 79, 81 to 85, 109, 111, 148, 149, 152 to 154 appear in 196 to 202 of 248 bus X04 records, for every machine id. They are not machine parameters. They look like a template block that the device writes for bus nodes. UNKNOWN what they are.
- Send id 5 at 31 to 37: 32 send X04 records hold some of 31 to 36. 27 of them store index 32, and 25 of those store exactly 1.0 (the factory saturator mode default is 1.0 in most presets). Values at 31 (time) and 36 (LP) are spread, as in a delay. Status UNCONFIRMED: the values are not exact matches to a preset.
- Dirtshaper-size block: bus FX1 id 13 (block 79 to 86) matches the 8-parameter dirtshaper size. Insert dirtshaper is 90 to 97. The bus block is 11 lower. UNCONFIRMED.

## 4. Default machine on each send and on the mix in a new project

Data: `u-DELICATE_PLAIN` and `u-INTEGRAL_AREOSOL` (kit 0, one kit each, 4 nodes) hold no node at all for T13 to T16 X04 (script `decode_L_blocks.py` (c)). A node the device has not written is at its default, so the default machine is not stored in the file.

| Slot | Default in a new project | Status |
|---|---|---|
| Send 1 (T13 X04) | not stored; name UNKNOWN | UNKNOWN (device test D1) |
| Send 2 (T14 X04) | not stored; user states Saturator Delay (2026-11-01), consistent with send id 5 block | UNCONFIRMED (device test D1) |
| Send 3 (T15 X04) | not stored; name UNKNOWN | UNKNOWN (device test D1) |
| Mix (T16 X04) | not stored in DELICATE PLAIN and INTEGRAL AREOSOL; the user's mix compressor is a user choice, not a factory default | UNKNOWN (device test D2) |

Also in the data: `u-RESTORED_MALNUTRITIOS` and `u-THEORETICAL_TRANQUILLITY` hold send ids on kit 0 (for example 6, 5, 7 and 7, 1, 3). These are user projects, not new ones.

## 5. Findings for the writer

1. Send FX blocks equal the insert FX blocks for ids 1, 3, 5, 6, 7 (section 2.3). A writer can reuse the insert parameter map for sends (CONFIRMED by block share, names UNCONFIRMED).
2. Bus FX and mix blocks are not the insert blocks. Use the bus block 14 to 20 for a bus compressor and 21 to 27 for the mix compressor (CONFIRMED block).
3. Mix and send have one FX slot each. A writer should not add a mix FX2 (CONFIRMED, manual p. 100).
4. Bus ids run past the manual's 18 entries (ids 22 to 29 seen). The bus enum is not the manual list.
5. A new project stores no send or mix machine. A writer that wants a named default must write the node (id and block) itself.

## 6. Device tests (for the main session to merge)

- D1 (defaults of sends, read only): open a new project (or DELICATE PLAIN copy loaded on the device, no edits), go to SEND FX track 13, then 14, then 15, on the FX page 1. Read the machine name on each. Settles the default of sends 1 and 3, and checks send 2 = Saturator Delay.
- D2 (mix default, read only): same project, TRACK 16, FX page 1. Read the machine name with no edit. Settles the mix default.
- D3 (names of bus ids, read only): load AI TECHNO 01 (the user's A06 save), pattern A06. Read the machine names of: T12 FX1 (expect Dirtshaper if id 13 is dirtshaper), T12 FX2 (id 10), T9 FX1 (bus compressor, id 3 expected), T15 send FX (id 11). Settles ids 10, 11, 13 and 3 in one look.
- D4 (send id 1, 3 and 6 names): in A06 or any project with sends, read the names on T13, T14, T15. Compare with the blocks in section 2.3.

## 7. Not checked or not verified

- Names of bus ids 0, 2, 5, 6, 7, 11, 12, 17, 22 to 29 and of send ids 1, 3, 6, 7, 11: no value match (bus and send values are user values, not factory values). Only block shapes were compared.
- The meaning of the always-present bus block (79, 81 to 85, 109, 111, 148, 149, 152 to 154): not decoded.
- Edewuuy and Factory share 32 of 34 kits, so counts for those kits are not two independent records.
- The default of sends in a fresh project was not read from the device (D1, D2).
- Enumerations of parameter values (filter type, mode) were not decoded.
- Mix nodes 1606 and 1612 to 1616 were looked at only in the inventory, not decoded.

## 8. Scripts (rerun from the project root)

- Extract all kit nodes to JSON (read only, copies): `vendor/rocksdb/.venv/bin/python tools/research/decode_L_extract.py /tmp/claude-1000/decode-L/nodes.json /tmp/claude-1000/decode-L/src/*`
- Inventory of tracks 9 to 16: `python3 tools/research/decode_L_inventory.py /tmp/claude-1000/decode-L/nodes.json`
- Id tables per slot: `python3 tools/research/decode_L_slots.py /tmp/claude-1000/decode-L/nodes.json BUSFX1 BUSFX2 SEND04 MIX04`
- Block share against insert blocks: `python3 tools/research/decode_L_blockshare.py /tmp/claude-1000/decode-L/nodes.json`
- Block tests and new-project defaults: `python3 tools/research/decode_L_blocks.py /tmp/claude-1000/decode-L/nodes.json`
- Send id 5 saturator test: `vendor/rocksdb/.venv/bin/python tools/research/decode_L_send_sat.py /tmp/claude-1000/decode-L/nodes.json`
- Node dump for one node: `python3 tools/research/decode_L_dump.py /tmp/claude-1000/decode-L/nodes.json 1204 1205`
- Preset value matching (found nothing for bus, send and mix; kept as a negative result): `vendor/rocksdb/.venv/bin/python tools/research/decode_L_match.py /tmp/claude-1000/decode-L/nodes.json`

Note for the scripts: the `decode_L_match.py` result is empty after the common-value filter. Before that filter it named "dirtshaper" for almost every bus record, through shared values such as 100/127. That is noise, not evidence.

## 9. Shape coverage (`docs/data/factory-key-shapes.txt`)

This unit covers the shapes `/project/data/kits/N/data/presets/N/data/parameters/N/data/data` and `.../tag` for nodes with suffix X04, X05 and X06 on tracks 9 to 16, and `/project/data/node_to_kit/N` (kit of node, not decoded here). Counts: 34,478 parameter shapes in the factory list; the bus, send and mix subset is covered in sections 2 to 4. Not covered: the `tag` shapes of these nodes (only the existence of the node is used), and `node_to_kit`.
