# Agent B: .eldrum to RocksDB sample mapping (2026-11-01)

Status: reading verified on copies. Writing not tried. Every value below is read from a copy of the project folder (`cp -a`), never from the original. Scripts are in `/tmp/claude-1000/agentB/scripts/` (scratch, not in the repo).

Sources:
- Drum set: `/mnt/Storage/tonverk-ai/out-pipe-test/Pipe Test/kits/AI Dub Kit 2/AIDubKit2.eldrum` (read with `tomllib`).
- Project: `/mnt/Storage/tonverk-ai/out-pipe-test/project-copies/DELICATE PLAIN` (copied to `/tmp/claude-1000/agentB/copies/DELICATE_PLAIN_pt`).
- Factory examples: `backups/card/User-Projects-2026-11-01/IMMINENT ECHELON` (mapping 0 "Hybrid Bullet") and `INDIFFERENT VERGE` (mapping 0 "Dry Accurate"); `out-pipe-test/project-copies/Factory` (copy used as `FactoryCopy`, 36 DrumSet mappings).
- Format notes read first: `/mnt/Storage/tonverk-ai/docs/tonverk-project-format.md` and `/mnt/Storage/tonverk-ai/docs/tonverk-project-files.md`. `SCHEMA_SPEC.md`, which the second file cites, is not on disk.

Correction to the brief: the pool ids run the other way round. Kick is 8191 and Cymbal is 8184 (the ids count down from Kick, zone 0, to Cymbal, zone 7), not "from Cymbal to Kick".

## Running list of what is still open

- Done: mapping-level keys, per-zone table (all 8 zones), encodings, pool id allocation (13 projects), factory examples (2 drum sets plus 36 factory DrumSets counted).
- UNCONFIRMED: velocity byte formula for values other than 0.24705882; device behaviour when a pool id is freed; what the low id block (from 1 up) is used for.
- Not read: the `sample_mappings` of the `Edewuuy` MultiSample mappings beyond key-form counts (not needed for drum sets).

## 1. Mapping-level keys (DELICATE PLAIN, mapping 0000000000)

Verified by reading the copy (`decode_map.py`, `verify_delicate.py`).

| .eldrum field | RocksDB key (under `/project/data/sample_mappings/0000000000/`) | Stored value | Encoding |
|---|---|---|---|
| `name = "AI Dub Kit 2"` | `data/name` | `AI Dub Kit 2` | UTF-8 text, 12 bytes, no terminator |
| (file location, not in .eldrum) | `data/loaded_from/some` | `/mnt/sdcard/User/Drum Sets/AI/AI Dub Kit 2/AIDubKit2.eldrum` | Option "some" (leaf value), UTF-8 path, 59 bytes. Absolute `/mnt/sdcard` form |
| `version = 0` | no counterpart | none | static only: no key holds it |
| (kind implied by the .eldrum being a drum set) | `data/kind/some/tag` | `SampleMappingKindV1` | nested tag, ASCII |
| (same) | `data/kind/some/data/tag` | `DrumSet` | ASCII, 7 bytes |
| (the mapping itself) | `tag` | `SampleMappingV3` | ASCII type name, 15 bytes |
| the eight `[[key-zones]]` tables | `data/key_zones/<n>/` for n = 0000000000 to 0000000007 | 8 zones | see section 2 |

Other mapping-level keys: `data/key_zones` is a directory node (0 bytes). There are no others. The full set of key forms in one drum-set mapping is 24 (zones collapse to one form), and the total is 151 keys including directory nodes (`tvproj_dump.py`).

Decoded `loaded_from` uses the card path. The sample pool uses the card-relative form (no `/mnt/sdcard`), as in `docs/tonverk-project-files.md` section 1.

## 2. Per key zone (all 8 zones, DELICATE PLAIN)

Checked with `verify_delicate.py`: 105 comparisons, 105 match, 0 mismatch. "Stored" is decoded from the copy; "eldrum" is read from the .eldrum with `tomllib`.

| zone n | eldrum `pitch` | stored `nominal_pitch` (byte) | eldrum `key-center` | stored `pitch_keycenter` (float32) | eldrum `velocity` | stored `nominal_velocity` (byte) | eldrum `sample` | stored `sample_slot` (u32) | pool path at that id |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 60 | 0x3c (60) | 60.0 | 60.0 | 0.24705882 | 0x3e | 1_Kick_AIDubKit2.wav | 8191 | `.../AI Dub Kit 2/1_Kick_AIDubKit2.wav` |
| 1 | 62 | 0x3e (62) | 62.0 | 62.0 | 0.24705882 | 0x3e | 2_Snare_AIDubKit2.wav | 8190 | `.../2_Snare_AIDubKit2.wav` |
| 2 | 64 | 0x40 (64) | 64.0 | 64.0 | 0.24705882 | 0x3e | 3_Tom_AIDubKit2.wav | 8189 | `.../3_Tom_AIDubKit2.wav` |
| 3 | 65 | 0x41 (65) | 65.0 | 65.0 | 0.24705882 | 0x3e | 4_Clap_AIDubKit2.wav | 8188 | `.../4_Clap_AIDubKit2.wav` |
| 4 | 67 | 0x43 (67) | 67.0 | 67.0 | 0.24705882 | 0x3e | 5_Rim_AIDubKit2.wav | 8187 | `.../5_Rim_AIDubKit2.wav` |
| 5 | 69 | 0x45 (69) | 69.0 | 69.0 | 0.24705882 | 0x3e | 6_ClosedHat_AIDubKit2.wav | 8186 | `.../6_ClosedHat_AIDubKit2.wav` |
| 6 | 71 | 0x47 (71) | 71.0 | 71.0 | 0.24705882 | 0x3e | 7_OpenHat_AIDubKit2.wav | 8185 | `.../7_OpenHat_AIDubKit2.wav` |
| 7 | 72 | 0x48 (72) | 72.0 | 72.0 | 0.24705882 | 0x3e | 8_Cymbal_AIDubKit2.wav | 8184 | `.../8_Cymbal_AIDubKit2.wav` |

Note on the table: the stored `nominal_pitch` bytes are the MIDI note numbers (the raw byte `<` is 60, `>` is 62 and so on). The earlier `decode_map.py` output printed the characters, so the numbers above are the correct reading.

Per-zone keys (each zone has the same 18 leaf keys, relative to `data/key_zones/<n>/data/`). Values are the same in all 8 zones except the ones listed above:

| key (relative) | .eldrum | stored value | encoding |
|---|---|---|---|
| `nominal_pitch` | `pitch` | the MIDI note | u8, 1 byte |
| `pitch_keycenter` | `key-center` | 60.0 to 72.0 | float32 LE, 4 bytes |
| `velocity_layers/0000000000/data/nominal_velocity` | `velocity` | 0x3e | u8, 1 byte. See section 3 for the mapping |
| `velocity_layers/0000000000/data/strategy/data/tag` | `strategy` | `Forward` | ASCII, 7 bytes |
| `velocity_layers/0000000000/data/strategy/tag` | (none) | `SampleSelectionAlgorithmV2` | ASCII type name, 26 bytes |
| `velocity_layers/0000000000/data/sample_slots/0000000000/data/sample_slot` | `sample` (file name) | pool id 8184 to 8191 | u32 LE, 4 bytes |
| `velocity_layers/0000000000/data/sample_slots/0000000000/data/trim_start/none` | (no field) | empty | Option "none": the key name carries the state, value 0 bytes |
| `.../data/trim_end/none` | (no field) | empty | as above |
| `.../data/loop_start/none` | (no field) | empty | as above |
| `.../data/loop_end/none` | (no field) | empty | as above |
| `.../data/loop_mode/none` | (no field) | empty | as above |
| `.../data/loop_crossfade/none` | (no field) | empty | as above |
| `.../data/keep_looping_on_release/none` | (no field) | empty | as above |
| `velocity_layers/0000000000/data/sample_slots/0000000000/tag` | (none) | `MappedSampleSelectionV2` | ASCII type name, 23 bytes |
| `velocity_layers/0000000000/tag` | (none) | `VelocityLayerV1` | ASCII type name, 15 bytes |
| `tag` (zone) | (none) | `KeyZoneV1` | ASCII type name, 9 bytes |

Fields the .eldrum has that the project does not store separately: `sample` is only the pool id (the file name lives in the pool path). Fields the project stores that the .eldrum lacks: all the `/none` keys and the three tags.

The .eldrum has no trims, loops, keep-looping, or per-slot fields, so every slot takes the `/none` form (verified: 105 comparisons, all "absent in eldrum -> /none" checks passed).

## 3. Encodings and the velocity byte

Lengths and values from `enc.py` (DELICATE PLAIN) and `loopmode.py` (all projects).

Encoding rules seen in the data:
- Type tags: ASCII names with no terminator (`KeyZoneV1`, `VelocityLayerV1`, `MappedSampleSelectionV2`, `SampleSelectionAlgorithmV2`, `SampleMappingV3`, `SampleMappingKindV1`, `SampleLoopModeV1`).
- Text values: UTF-8, no terminator (name, path, sample pool paths; all 7,627 pool paths in the 13 projects decode as UTF-8).
- Optional values: a key ending in `/none` with a 0-byte value means "not set". A key ending in `/some` holds the value at that key (leaf, for example `keep_looping_on_release/some` = `0x01`), or it has nested `tag` and `data/...` keys (for example `loop_mode/some`).
- Integers: u32 LE for `sample_slot` and for the loop positions (`loop_start/some` and `loop_end/some` are 4 bytes, `loop_crossfade/some` is 4 bytes; counted in the projects, not checked against a file).
- Floats: `pitch_keycenter` is float32 LE (`00007042` = 60.0).

Velocity byte (`nominal_velocity`, one byte):
- Verified pair: .eldrum `velocity = 0.24705882` is stored as `0x3e` (62) in all 8 zones of DELICATE PLAIN, and in the two factory drum sets (`Hybrid Bullet`, `Dry Accurate`, 8 zones each, all `0x3e`).
- Static only: a formula that fits this pair is `byte = round(velocity * 255) - 1`, which gives 0.24705882 -> 62. It also gives a clean value for `0x64` (100 -> 0.4). This is a hypothesis; no .eldrum with other values is on disk to test it.
- UNCONFIRMED for every other velocity. Counts across the 13 projects' DrumSet layers: `0x3e` 776, `0xff` 499, `0x7e` 48, `0xe4` 24, `0x64` 24, `0x75` 21, `0x11` 21, `0x2f` 21, `0x5f` 21, `0x48` 21. A writer should copy `0x3e` for a single layer per zone (the factory norm) and not invent other values.

Loop mode (drum sets; all counts from the 13 projects and FactoryCopy, 171 DrumSet mappings in the copies):
- `loop_mode/none` is the default for AI and most factory sets.
- `loop_mode/some` appears in factory sets `Quartzifer` (mapping 20, 80 slots, layers `0x64`/`0xe4`) and `Ferrum` (mappings 86 and 87, `0x7e`). Its `data/tag` is `Off` (ASCII `4f6666`). The `tag` is `SampleLoopModeV1`. The `Forward` tag (`466f7277617264`) appears in 6,097 slots across the projects. Its count in MultiSample mappings only was not split out. In DrumSet mappings it is 0 slots (`drumstats.py`).
- `keep_looping_on_release/some` is set only in multi-samples (2,037 slots across the projects, 0 in drum sets).

Trims: `trim_start/none` and `trim_end/none` in 12,114 slots across all projects. Zero `trim_*/some` anywhere. A writer can always write `/none`.

Empty zone: a zone with no sample has `sample_slot` = 0 (u32 zero, 4 bytes). In the user's projects this happens in 175 DrumSet slots (the `New` drum sets with `nominal_velocity` `0xff`).

## 4. Factory examples

Read from copies (`decode_map.py`, `keyset.py`, `factorydrums.py`). The factory `.eldrum` files are on the card under `Elektron/Tonverk Factory Library/` and are not on disk, so the factory side is read from the project keys only.

- `Hybrid Bullet` (IMMINENT ECHELON, mapping 0): name `Hybrid Bullet`; `loaded_from` `/mnt/sdcard/Elektron/Tonverk Factory Library/2-Drum Sets/1-Synthetic Drums/Hybrid Bullet/HybridBullet.eldrum`; 8 zones on keys 60 to 72; one velocity layer per zone, byte `0x3e` in every zone; `Forward`; no trims; all `/none` loop and keep-looping keys; pool ids 8184 to 8191 with Kick at 8191 and paths `.../Hybrid Bullet/<n>_<role>_HybridBullet.wav`. Key forms: 24 for this mapping, 24 for DELICATE PLAIN, 0 differences.
- `Dry Accurate` (INDIFFERENT VERGE, mapping 0): the same structure. Roles in order: Kick, Snare, Perc, Clap, Metal, ClosedHat, OpenHat, PercGrain. Velocity `0x3e` everywhere. 24 key forms, 0 differences from DELICATE PLAIN.
- `Quartzifer` (FactoryCopy mapping 20): the only one of these examples that uses loops. 16 layers (two per zone, bytes `0x64` and `0xe4`), 80 slots, `loop_mode/some` with `data/tag` = `Off` in all 80. Its key set differs from DELICATE PLAIN in one way only: `loop_mode/none` is replaced by `loop_mode/some/tag` (`SampleLoopModeV1`) and `loop_mode/some/data/tag` (`Off`). Lowest-cost writer rule: keep `loop_mode/none`.
- Factory DrumSet mappings in FactoryCopy: 36 in total. 34 have one layer per zone (8 layers). Quartzifer has 16. `Joeys` (mapping 138) has 36 layers across 8 zones, with six velocity bytes (`0x11`, `0x2f`, `0x3e`, `0x48`, `0x5f`, `0x75`). `Ferrum` (mappings 86 and 87) uses `Off` loops at velocity `0x7e`. No factory DrumSet has a trim, and none has an empty zone.

Answer to "do factory sets carry trims, loops or several velocity layers": trims no (0 of 36, and 0 of 12,114 slots in all projects); loops rarely (`Off` tag in 3 of 36 factory sets, and nothing else); several velocity layers yes in 2 of 36 (`Quartzifer` and `Joeys`), otherwise one per zone. Writers can always produce the one-layer, no-loop form that the AI kit uses.

## 5. How pool ids are allocated (13 projects: the 12 backups plus FactoryCopy)

Counted by `alloc.py`, `pool.py` and `idconflict.py`.

- Ids are local to each project. Of 2,368 distinct ids, 227 point at different paths in different projects (`idconflict.py`). A writer must never copy an id from another project.
- Two blocks per project:
  - Top block (ids 5000 and up): contiguous in all 13 projects (0 holes). It reaches 8191 in 12 of 13 (RESTORED MALNUTRITIOS stops at 8183). It holds the samples that drum sets and multi-samples reference from `sample_mappings`: 7,128 ids in total. Two ids in it are unreferenced (THEORETICAL TRANQUILLITY).
  - Low block (ids 1 upward): present in 10 of 13 projects, 499 ids in total. Every low id is unreferenced by any `sample_mappings` slot (10 of 10 projects). It probably holds Single Player samples, which store their pool id in the node (see `docs/tonverk-project-format.md`). Not checked: this is UNCONFIRMED.
- Within a fully filled 8-zone DrumSet (140 mappings in the copies): 51 have ids that descend by 1 in zone order (Kick highest), 89 do not (ids reused or mixed from other imports). 31 more have empty zones.
- Empty zone: `sample_slot` 0 (175 DrumSet slots).
- Pool size: 11 user projects hold 8 to 255 entries. The two factory-style copies hold 2,278 (FactoryCopy) and 2,340 (Edewuuy). The manual says 1,023 samples per pool (the format note in `docs/tonverk-project-files.md`). The observed counts are above that limit, so the limit is not checked against the device.

Answer to the open question "max id plus one, or counting down from 8191?": counting down from 8191 in the top block, not max plus one. The top block has no holes in any project, so the next free id is (lowest top id in use) minus 1. In a new project the first set takes 8191 for zone 0 and 8184 for zone 7 (DELICATE PLAIN, IMMINENT ECHELON, INDIFFERENT VERGE, INTEGRAL AREOSOL all have exactly 8184 to 8191). A writer can take the lowest top id in the project, subtract 1 per new sample, and write zone 0 first. What the device does after a sample is deleted (reuse of a gap, or the top block shrinking) is UNCONFIRMED: no project in the copies shows a freed id being reused.

## 6. Not checked, and limits

- No write to any project, no card access, nothing installed. The originals were not opened: all reads were on `cp -a` copies in `/tmp/claude-1000/agentB/copies/`.
- The factory `.eldrum` files are not on disk, so no factory .eldrum was decoded. Factory facts come only from the project keys.
- `version = 0` has no counterpart in the project (static only).
- Velocity: only one .eldrum value (0.24705882 to `0x3e`) is verified. The formula in section 3 is static only.
- Multi-sample loop positions (`loop_start` and `loop_end`) are not decoded beyond their 4-byte length.
- Single Player references and the low pool block were not traced through the presets. UNCONFIRMED.
- The `SCHEMA_SPEC.md` cited by `docs/tonverk-project-files.md` is not on disk, so its rules are not checked.
- The pool size above the manual's 1,023 limit (section 5) is observed, not explained.
- Scripts used: `/tmp/claude-1000/agentB/scripts/` (`decode_map.py`, `verify_delicate.py`, `survey.py`, `alloc.py`, `idconflict.py`, `drumstats.py`, `order8.py`, `factorydrums.py`, `keyset.py`, `enc.py`, `loopmode.py`, `someforms.py`).

## 7. Summary

- Mapping-level: 5 keys verified (`name`, `loaded_from/some`, `kind/some/tag`, `kind/some/data/tag`, `tag`); `version` has no counterpart.
- Per zone: 13 checks (pitch, key-center, layer count, velocity byte, strategy, sample, and 7 "/none" absence checks), times 8 zones, plus the mapping name. 105 comparisons, 105 match, 0 mismatch (`verify_delicate.py`).
- Verified velocity pair: 0.24705882 to `0x3e`. All other velocity bytes UNCONFIRMED.
- Pool ids: counting down from 8191 in the top block; `sample_slot` 0 for empty.
