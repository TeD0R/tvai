# Agent AC: where a Subtracks voice keeps its sample

**Main session check (2026-12-11): the track-to-mapping link below (parameter 7) is wrong.** The voice-to-zone
part holds (zone by `nominal_pitch`, the voice block holds no sample). But a Subtracks track names its drum set at
SRC index 168, not 7: with 168, 282 of 311 trigs of CHARGING GREATCOAT and 67 of 67 of RESTORED MALNUTRITIOS land on
a filled zone, against 128 and 31 with 7. So the "empty zone" tables below mostly read the wrong mapping. See
`docs/tonverk-project-format.md`, "Subtracks drum set link". The "OTHER FINDING" (DUB TECHNO 01 dropped mapping 1)
is explained there too.

Status: DRAFT, findings verified by read-only scripts (see section 1). Open question: whether a note with no zone is silent or plays the nearest zone (section 8 test).

## Sections

### 1. Method (read only)
- Copies only, opened read only with rocksdict under `/tmp/claude-1000/-mnt-Storage-tonverk-ai/5c2ce1ce-21f9-4d0f-a892-805acc3c25f2/scratchpad/AC/`: CHARGING GREATCOAT, RESTORED MALNUTRITIOS, DUB TECHNO 01 (card 19:11 and device 18:34), AI TECHNO 01 (card 19:11, no Subtracks), GEOLOGIC SOUFFLE 18:43 and 19:49, and the local build `out-projects/DUB TECHNO 01` (copied, not opened in place). FITTING SILICA was copied but not analysed.
- Scripts (scratchpad, not in the repo): `voice_table.py` (per pattern and Subtracks track: mapping id, whether it exists, the zone of each voice by nominal note, sample name, trig counts), `scan_raw.py` (u32 and u16 values equal to a pool id outside sample mappings), `scan_ids.py` (float values equal to a pool id), `pool_refs.py` (pool entries no zone refers to), `refs_all.py` (every Subtracks node over all kits), `kvdiff.py` (key diff of two saves), `zones.py`, `kinds.py`, `node_dump.py`.
- Kit `i` is taken as the kit of pattern `i` (not checked against `node_to_kit`).

### 2. Layout (answer)
- Track to mapping: kit node `X04` of the track (`track*100+4`), parameter 0 = 2 (Subtracks), parameter 7 = sample mapping id. Parameter 7 is not a sample; it is the drum set.
- Voice to sample: voice k (subtrack k, k = 1 to 8) is the key zone of that mapping whose `nominal_pitch` is 60, 62, 64, 65, 67, 69, 71, 72 (the manual's subtrack notes, p. 8.4 and A.2.3). The zone's sample is `sample_mappings/<id 10 digits>/data/key_zones/<z>/data/velocity_layers/0000000000/data/sample_slots/0000000000/data/sample_slot`, a u32 pool id. The path is `samples/<id>/data/data`.
- No other place holds a voice sample: no pool id appears as a u32 or u16 value outside `sample_mappings` and `samples` (scan_raw, 0 families in CHARGING and GEOLOGIC), and no float in kit presets equals a pool id above 100 (scan_ids, 0 hits). The Subtracks voice block (171 + 62 k) holds tune, start, length and envelope, not a sample.
- Each zone has one velocity layer and one sample slot (64 zone keys in CHARGING for 8 mappings x 8 zones).

### 3. Why zone by note and not zone by position (evidence)
- GEOLOGIC SOUFFLE, `kvdiff.py` of the 18:43 and 19:49 saves: the only sample change is `sample_mappings/0/.../key_zones/0/.../sample_slot` 00000000 to ff1f0000 (8191), and `samples/8191` added (BD Arvegods.wav). Zone 0 is note 60, and in the same save subtrack 1 was edited (node 204, END 174, HOLD 192, DEC 193; B4). Index 165 (choke of subtrack 6) changed too. This shows the user's sample for subtrack 1 landed in zone 0 of mapping 0.
- The factory-style drum sets in the projects name their files by voice: `Dry Accurate` (RESTORED mapping 2) `1_Kick` at note 60 through `8_PercGrain` at note 72; `Cheap Toy` (CHARGING mapping 1) `CheapToy_1` to `_8` at notes 60 to 72; `AI Dub Kit 2` (DUB mapping 0) `1_Kick` to `8_Cymbal` at 60 to 72. The number in the name is the voice, and the zone is the note.
- Position and note agree on every 8-zone set. They differ only on multi-sample `Complex Digital` (RESTORED mapping 1, zones at 48, 50 ... 108). The manual says subtracks are triggered by notes 60 to 72, so note is the reading, but that is not a device test.

### 4. Per-voice tables (device-made projects, `voice_table.py`)

Voice 1 to 8 = notes 60 62 64 65 67 69 71 72. `-` = zone empty or absent (no sample stored in the project).

| Project (mapping) | Voices 1 to 8 resolve to | Trigs on a voice with a sample |
|---|---|---|
| CHARGING GREATCOAT (mapping 0 "New"; all 16 Subtracks kit nodes, tracks 1 to 6 in A01, A02, G01, H01) | v1 CP Kosmik.wav, v2 -, v3 -, v4 -, v5 SD Kosmik.wav, v6 -, v7 -, v8 - | 128 of 311 (all 16 pattern-tracks) |
| RESTORED MALNUTRITIOS (mapping 1 "Complex Digital", multi-sample, used by T1 to T4 in A01) | v1 Complex Digital-000-060-c3, v2 -062-d3, v3 -064-e3, v4 -, v5 -, v6 -, v7 -, v8 -072-c4 | 31 of 67 (4 pattern-tracks) |
| GEOLOGIC SOUFFLE 19:49 (mapping 0 "New", T2) | v1 BD Arvegods.wav, v2 to v8 - | no trigs in the save (0 of 0) |
| DUB TECHNO 01 device 18:34 (T2 points at mapping 1, which is not in the save; 9 pattern-tracks) | none (mapping 1 missing) | 0 of 57 |

Other projects, same tool: AI TECHNO 01 (card 19:11) has no Subtracks track.

Sanity checks on the voices that do have a sample:
- GEOLOGIC v1 BD Arvegods.wav: a kick on the kick voice (the user's DECODE TEST edit, B4). Plausible.
- RESTORED v1 to v3 and v8: pitched multi-sample notes (c3, d3, e3, c4) from `Complex Digital`. Plausible for a pitched multi-sample set, not a drum role. The user's intent is not in the backups.
- CHARGING v1 CP Kosmik.wav (a clap) and v5 SD Kosmik.wav (a snare). Not the factory order (Kick, Snare, Tom, Clap, Rim, ClosedHat, OpenHat, Cymbal: voice 1 should be a kick). The factory `Dry Accurate` order also differs (Perc at 3, Metal at 5). The user's role is not in the backups, so this is UNCONFIRMED.

### 5. The empty-zone voices (the task's proof standard, NOT MET)
- The task expected empty-zone voices to resolve to a real sample. They do not, in the saved data. In CHARGING all 45 pool entries are referenced by a zone (`pool_refs.py`: 45 of 45, none unreferenced), and no other reference to a pool id exists (`scan_raw.py`), so the samples for voices 2, 3, 4, 6, 7 and 8 of mapping 0 are not stored anywhere in the project.
- Trig counts on those empty voices are high. CHARGING T5 has 28 trigs (A01 and A02) on notes 62, 64, 69, 71 and 72, and 0 of them land on a sample. H01 T4 has 28 trigs with 0 on a sample.
- Two readings are open: (a) the device plays nothing for a note with no zone (the voice is silent), or (b) the device plays the nearest zone, pitched (a multi-sample fallback). Either fits the saved data. The manual does not say which. Reading (a) fits a drum set in which each voice is its own zone. Reading (b) would explain why a user keeps 28 trigs on a silent voice. Not decodable from the backups.

### 6. DUB TECHNO 01: the device dropped the voice zones, the pool kept the files
- Our build `out-projects/DUB TECHNO 01` has mapping 1 "AI DUB Perc" (T2, 9 kit nodes point at it). The device save 18:34 has no mapping 1, only mapping 0 "AI Dub Kit 2" (unused; `kinds.py`, `refs_all.py`).
- The pool kept the eight perc files, ids 8176 to 8183 (`samples_map.py`): CY Hybrid Crash, Recordcrackles_7, 8_Ride, 7_Shaker, RS Hybrid Bullet, HH Hybrid Bullet open, HH Vinyl, CP Classic Bullet. In the builder's order these are voices 8 (crash, 72), 7 (crackle, 71), 6 (ride, 69), 5 (shaker, 67), 4 (rim, 65), 3 (open hat, 64), 2 (closed hat, 62), 1 (clap, 60). So the files survive and the voice-to-file links (zones) do not.
- `pool_refs.py`: 13 of 21 pool entries in the DUB save are unreferenced (the 8 perc files and 5 factory singles).
- Cause not proven. Mapping 0 in the same save keeps `loaded_from` with a path, our mapping 1 has `loaded_from none`, but the CHARGING mappings with `loaded_from none` survived a device save, so that field alone does not explain it.

### 7. Ruled out
- A pool id stored in the Subtracks voice block or anywhere else in the kit: not found (`scan_ids.py` float, `scan_raw.py` u32 and u16; 0 hits outside mappings).
- A sample stored by a second mapping per track: each Subtracks node holds one mapping id (`refs_all.py`).
- Zone by position (zone k = voice k): consistent with the saved 8-zone sets, but the note reading matches the manual, and the Complex Digital set shows the difference (see section 3). Not decided by the data.
- An orphan sample for the empty voices of CHARGING: none (`pool_refs.py`, 45 of 45 referenced).

### 8. Proposed device test (decides the empty-zone question and confirms the voice-to-zone rule)
A new throwaway project `SUBTRACK ZONE TEST`, saved once, then disk mode (backup and read as usual):
1. T1 Subtracks with a factory drum set (for example `Zoo`). Clear nothing else.
2. Load a distinct one-shot (for example a long hi-hat `HH Tick`) on subtrack 2 only (note 62). Leave the other subtracks at their factory samples.
3. Use the manual's subtrack keys (C1 to C2) to play subtrack 2 and subtrack 3 (note 64) and note the sound of each.
Expected: subtrack 2 plays HH Tick and the zone at note 62 holds it (confirms zone = note). If you also clear subtrack 3 (no sample) and play it: silence means reading (a); a pitched copy of the neighbouring sample means reading (b) (nearest zone). Record the screen names of the voices as the device shows them.

## Still unread
- Sample-slot velocity layers and the `loop` fields of Subtracks zones (only slot 0 of layer 0 was read).
- `node_to_kit` and the choke parameters (indices 160 to 167) for each Subtracks track in every kit.
- Other device-made projects in `backups/card/` (only the four above and our local copy were read).
