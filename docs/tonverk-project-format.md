# Tonverk project format (read from copies, 2026-11-01)

Status: reading works; writing not tried. Source: a copy of `User/Projects/Factory` (OS 1.4.1), read with `rocksdict` (`vendor/rocksdb/.venv`) through `tools/tvproj_dump.py`. Never open a project on the card itself; copy it first.

## Container

- A project is a RocksDB folder (`CURRENT`, `IDENTITY`, `LOCK`, `LOG`, `MANIFEST-*`, `OPTIONS-*`, `*.sst`, `*.log`). `LOG` says RocksDB 8.1.1.
- Keys are path-like byte strings under `/project`. Root tag `/project/tag` = `ProjectV10` (factory copy). Numbers in keys are zero-padded decimal (`00000`, `0000000001`).
- Each node has a `tag` key (type and version, for example `SampleV1`) and its content under `data`. Optional values appear as `.../some` or `.../none`.
- The factory copy has 396,376 keys: sequences 205,030, kits 107,157, sample_mappings 67,453, patterns 9,149, samples 6,842, tracks 529, node_to_kit 159, global_parameters 19, ui_settings 17, master_track 12, auto_channels 3, wavetables 1, songs 1 (empty in the factory project).

## What is where

| Part | Keys | Notes |
|---|---|---|
| Sample pool | `/project/data/samples/<10 digits>/data/data` | the value is the card-relative path, for example `Elektron/Tonverk Factory Library/3-Single Samples/...` (no `/mnt/sdcard` prefix; presets use the absolute form). 2,283 samples in the factory copy |
| Patterns | `/project/data/patterns/<5 digits>/data/tracks/<5 digits>/data/...` | per pattern and track: `sequence_id`, mute, playback direction and quantisation, BPM mode. 34 patterns in the factory copy. `sequence_id` values are 2 bytes (`0000`, `0100`, ...) |
| Sequences (trigs) | `/project/data/sequences/<n>/data/events/<n>/data/...` and `.../ticks/<n>/data/events/<n>` | each event has `schedule`, `group`, and note data `pitch`, `velocity`, `duration` (some or none) |
| Instruments and kits | `/project/data/kits/<n>/data/presets/<n>/data/parameters/<n>/...` | preset parameters per track; `node_to_kit` maps nodes to kits |
| Key zones | `/project/data/sample_mappings/<n>/data/key_zones/<n>/data/velocity_layers/<n>/data/sample_slots/<n>/data/sample_slot` | the same structure as `.eldrum` and the mapping inside `.tvpst` |
| Tracks | `/project/data/tracks/<n>/data/...` | 16 tracks: sequence id, solo, transport settings |
| Songs | `/project/data/songs` | empty in the factory copy; the layout of a song row is still unknown |

## Writing: what it would take (not tried)

1. Copy a project the user made (never the original), open the copy with `rocksdict`, change keys, close.
2. The written `.sst` must use options RocksDB 8.1.1 reads: `format_version` 5 and the XXH3 checksum (community notes, `docs/tonverk-project-files.md`). `rocksdict.BlockBasedOptions` has `set_format_version` and `set_checksum_type`. The bundled RocksDB in `rocksdict` is newer than 8.1.1; that is the main risk.
3. Put the result into `User/Projects/<NEW NAME>/` only after a backup of `User/Projects`, and let the user load it.

## Trigs, read from the user's project `INTEGRAL AREOSOL` (2026-11-01)

The user reported one trig on track 1, subtrack 1, step 1. The copy holds three note events, all in sequence `00000`, which pattern `00000` track `00000` points to (`sequence_id` `0000`).

| Event | `schedule` (u32 LE) | `group/some` (u16 LE) | `pitch/some` | velocity, duration |
|---|---|---|---|---|
| 0 | 120 | 1 | 60 | `none`, `none` |
| 1 | 360 | 3 | 60 | `none`, `none` |
| 2 | 1080 | 9 | 60 | `none`, `none` |

What this shows:
- Each event is `EventV1` > `EventDataV1` > `Note` > `NoteV2`. A second index, `sequences/<n>/data/ticks/<tick, 10 digits>/data/events/<event id>`, lists the events by tick. A writer must keep both in step.
- `pitch` 60 is key 60, the first key zone of a drum set, so the pitch picks the subtrack (60 62 64 65 67 69 71 72 for subtracks 1 to 8). `velocity` and `duration` `none` mean the track defaults.
- Pattern metadata: `pattern_length` 1920 and `playback_quantization_grid` 120, so 120 ticks per step and 16 steps. `bpm` is 29280 = 122.0 x 240 (BPM times 240, u32 LE).
- Confirmed by `DELICATE PLAIN` (one trig on step 1 only): step 1 is tick 0 and `group` 0. So tick = (step - 1) x 120 and `group` = step - 1, and INTEGRAL AREOSOL held trigs on steps 2, 4 and 10.
- Event ids are not reused: the single trig in DELICATE PLAIN has id 6. No next-id key exists; a writer takes the highest id plus 1.
- Sequence and track defaults: `default_note` 60, `default_note_duration` 480 (4 steps), `default_velocity` 0xC9, chance 100. A sequence also has `length` 1920 and its own `bpm`.
- The project name is the folder name; no key inside holds it.
- The sample pool holds the pipe-test loop (id 1) and the eight `AI Dub Mono` samples (ids 8191 down to 8184, Kick first; corrected 2026-11-01 by agent B).

Storage options (from `OPTIONS-000007` and `LOG`): RocksDB 8.1.1, `format_version=5`, `checksum=kXXH3`, `compression=kSnappyCompression`, bottommost compression disabled. A writer must match all four.

## First write test (2026-11-01)

- `tools/tvproj_write_test.py <copy> 5 9 13` added three kick trigs (steps 5, 9, 13, pitch 60) to a local copy of DELICATE PLAIN, named `AI WRITE TEST`. With the existing step-1 trig that makes a four-on-the-floor kick.
- rocksdict bundles RocksDB 9.8.4. The new `.sst` uses format_version 5, XXH3 and Snappy as set. The 9.8.4 `OPTIONS` file it wrote was deleted, because a RocksDB database opens without one and the older reader might reject options it does not know. The 8.1.1 `OPTIONS-000024` stays. The `MANIFEST` is now written by 9.8.4; whether 8.1.1 reads it is the test.
- rocksdict also leaves `rocksdict-config.json` in the folder, even when it opens read-only. The script deletes it.
- Copied to the card as the new folder `User/Projects/AI WRITE TEST` (diff identical). Waiting for the user to load it.

## Machines and nodes (2026-11-01)

- No key names the machine. `kits/<n>/data/presets/<node>` holds one `NodePresetV1` per node, with float32 `PresetParameterValueV1` values. Track N uses nodes N x 100 + 0 to 15. Track 1 with a Subtracks drum set: nodes 104, 108, 110, 114. 128 kits match 128 patterns; whether each pattern has its own kit is UNCONFIRMED.
- AI WRITE TEST (trigs written by rocksdict) loaded and played on the Tonverk on 2026-11-01.

## Machines and sounds, read from the user's projects (2026-11-01)

- Node suffixes per track N (node = N x 100 + suffix): 01 LFO 1 and 02 LFO 2 (speed 32, multipliers 1 and 3, as in the preset defaults), 04 the SRC machine, 05 and 06 the two insert FX (parameter 0 is the FX machine number, as `fx1_machine` and `fx2_machine` in presets), 07 a level stage (parameter 3 is -6). 08, 09, 10 and 14 are UNCONFIRMED.
- Node X04 parameter 0 is the machine: 0 Single Player, 2 Subtracks (the same numbers as `gen_machine` in `.tvpst`, where 1 is Multi Player). Seen in the projects: 0, 1, 2, 3, 4, 5 on tracks 1 to 8, and 10, 11, 13, 25, 27 on tracks 9 and up. 5 also points at a drum-set mapping; what it is is UNCONFIRMED.
- Node X04 parameter 7 is the sound: for Single Player the sample pool id (for example USABLE ADDITION kit 0 track 3, id 10 = `CP Kosmik.wav`), for Subtracks the sample mapping id (DEXTEROUS IMPROVISER, IMMINENT ECHELON, DELICATE PLAIN all point at mapping 0, a named drum set with 8 zones).
- Projects store few parameters per node; it looks like only values that differ from the defaults are kept. UNCONFIRMED.
- Kit numbers match pattern numbers in USABLE ADDITION (kits 0 to 3 differ track by track). UNCONFIRMED as a rule.
- Songs: no project on the card has a song row, so the song format is still unknown.

## Template request (to the user, 2026-11-01; superseded)

Most of it was answered from the user's own projects (section above). Only the song test remains: see `docs/arrangement-plan.md`, "How it gets built", step 1.

One project made on the Tonverk, `AI TEMPLATE`, to learn machines, the Single Player sample reference and song rows:
- T1 Subtracks with any factory drum set; T2 Single Player with a factory bass; T3 Single Player with a factory chord; T4 Multi Player with a factory multi-sampled pad or synth; T5 Grainer with a factory texture; T6 Single Player with any vocal.
- One trig on step 1 of every track in pattern A01. Copy A01 to A02 and add a trig on step 9 of T2 there.
- A song with two rows: A01 played twice, then A02 once.
- Then save the project, and save a copy as `AI TEMPLATE B` with only T2's sample changed to another factory bass.

## Next reads


- A project with one song row, to map songs.

## Sequences, kits and drum-set mappings (agents B and C, 2026-11-01)

- `sequence_id = pattern x 16 + track` (zero-based track); 1,664 links in 12 user projects, 0 mismatches. Kit N goes with pattern N. Sequences exist only when they hold trigs. Details: `docs/data/agent-C-sequencer-fields.md`.
- Drum-set mapping (`sample_mappings/<10 digits>/`): every `.eldrum` field has a key; DELICATE PLAIN's mapping 0 matches the AI Dub Kit 2 `.eldrum` (checked here: notes 60 to 72, `pitch_keycenter` float, `nominal_velocity` 0x3e for 0.24705882, slots point at the right files). Mapping-referenced samples sit in a contiguous top block counting down from 8191; Single Player samples use a low block from 1 up. Details: `docs/data/agent-B-eldrum-mapping.md`.

## Arranged project written (2026-11-01)

- `AI TECHNO 01` (`tools/make_techno_simple.py`, local build in `out-projects/`): 8 Single Player tracks, patterns A01 to A08. Copied to the card as a new folder after a backup (`backups/card/User-Projects-2026-11-01-before-techno01`, 357 files, diff identical); card copy diff identical. Waiting for the user to load it.

## Second pass on AI TECHNO 01 (2026-11-01, night)

- Per-track length: with `page_mode` Track, a track's length is `sequences/<S>/data/length` (ticks); `pattern_length` stays 1920 (seen in Edewuuy and CHARGING GREATCOAT, sequences of 64, 128 and 256 steps in one pattern). Written for A04: chord 32 steps, pad 64, texture 128.
- CHANGE is `change_quantization` (u32 ticks), up to 30720 (256 steps) seen. RESET INF is `reset_length/data/tag` = Infinite with no `data/data`.
- A user-defined drum set: `sample_mappings/<id>` with 8 key zones (keys 60 62 64 65 67 69 71 72), `nominal_velocity` 0xff, `loaded_from/none`, `kind` DrumSet, a `name`; its samples take ids counting down below the lowest high id already used. Subtracks track: node `t04` parameter 0 = 2, parameter 7 = mapping id.
- Per-trig velocity: `.../pitch/some` sits next to `velocity/some` (one byte) in place of `velocity/none`.
- Writer: `tools/update_techno01.py` (uses `tools/tvproj.py`).

## Decoded from FITTING SILICA and the user projects (2026-11-01, night)

The user built the decode project `FITTING SILICA` on the device (copy `backups/card/FITTING SILICA-device-20261101-2255`). Values below come from it, cross-checked with node statistics over the 12 backed-up user projects.
- Audio track node `X07` (FX page 1): index 0 LEV (value / 127), index 1 ROUT (0 MIX AB, 1 OUT CD, 2 OUT EF, 3 BUS 1, 4 BUS 2, 5 BUS 3, 6 BUS 4), index 3 always -6 when the node exists, indices 4, 6, 8 SND1, SND2, SND3 (value / 127).
- Bus tracks 9 to 12: node `X04` index 0 is the FX1 machine (compressor = 3), node `X05` is FX2, node `X06` holds LEV, ROUT and sends as `X07` does on audio tracks, node `X11` index 0 is SCS (0 MAIN, 1 TRK1, 2 TRK2, ...).
- Insert FX node `X05` index 0: compressor = 2 (device and presets). Mix node 1604 index 0: compressor = 3; its settings sit at indices 21 to 27 (23 = RAT as n / 7; 27 is 1.0 by default, probably MIX). The FX machine numbers are internal per slot, not positions in the manual's lists. This settles the open conflict in `docs/findings.md`.
- Send tracks 13 to 15, node `X04` index 0: machine ids 7, 3, 6, 5, 1 and 11 seen; not mapped. Which machine is on each send by default is not decoded. Insert FX ids from factory presets, and the user's A06 changes in AI TECHNO 01 (bus FX2 seen, id 10): `docs/findings.md`, 2026-11-02.
- Velocity: the `velocity/some` byte runs 0 to 255 and the screen shows byte x 127 / 255. The default 201 shows as VEL 100.
- Event `group/some` holds the step index (tick // 120), also above step 16.
- Choke groups: `gen_drum_voice<k>_choke_group` exists in presets (`User/Presets/AIO.tvpst`) but outside the 54-parameter voice block (indices 139 to 192). No user project sets one, so its project index is unknown until the user sets one on the device.
- Device SAVE writes the project held in memory (manual p. 33 to 34). Replacing a project folder on the card while the device has that project loaded is undone by the next SAVE. This overwrote AI TECHNO 01 v2. Every update now goes to the card as a new folder (`AI TECHNO 01 V3`), which the user LOADs.
- Tools: `tools/tvproj_readback.py` (per-pattern settings, routing, sends, FX and trigs), `tools/tvproj_diff.py` (key diff of two copies), `tools/tvproj_render.py` (offline render from trigs and samples; see `docs/findings.md`).
- Sample slots in key zones (`.../velocity_layers/<n>/data/sample_slots/<n>/data/`) must hold seven options besides `sample_slot`: `trim_start`, `trim_end`, `loop_mode`, `loop_start`, `loop_end`, `loop_crossfade`, `keep_looping_on_release`, each `none` (empty value) or `some`. Without them the Tonverk refused AI TECHNO 01 V3 as corrupt (2026-11-01). `tools/tvproj_check.py` catches missing keys like these; run it before every copy to the card.

## Kits per pattern and node shells (2026-11-02)

- Every device-saved project holds exactly 128 kits, `kits/00000` to `kits/00127`, one per pattern (AI TECHNO 01, FITTING SILICA, USABLE ADDITION, AI_TECHNO_DEMO; the factory project holds 34). This settles the UNCONFIRMED "kit N goes with pattern N" above. Kits of unused patterns are all identical.
- `node_to_kit/<node>` (u16) holds the same kit number for every node: 5 in AI TECHNO 01 (saved while A06 played), 0 in FITTING SILICA and USABLE ADDITION. It is most likely the pattern active at SAVE. UNCONFIRMED; the sync tool does not touch it.
- Node shells: the device writes a node's `tag` and an empty `data/parameters` for nodes at their defaults, for example nodes 100 to 115 in kit 5 of AI_TECHNO_DEMO (the active pattern at SAVE). `tools/tvproj_sync.py` replaces parameter values only and keeps every shell.
- Track sync (`tvai sync-track`, `tools/tvproj_sync.py`): copies nodes `track x 100 + 0 to 99` except the mix node (`X07` on T1 to T8, `X06` on T9 to T12) between kits. Checked on the user's AI TECHNO 01 save: T1 from A06 to the 7 other patterns changed 637 keys, all inside T1 nodes 104, 105 and 106 of the target kits; `tvproj_check` PASS against 18 device-made projects.
- Sample Pool REPLACE on the device changes the sample in every pattern whose preset points at that pool id (user, 2026-11-02, AI_TECHNO_DEMO kick). Projects written by `tools/tvproj.py` share one pool id per file (`add_sample` reuses it), so this works on our projects too.
- Songs: no project on the card holds a song row (all 18 checked on 2026-11-02 have only the empty `songs` key).

## Compressor settings, pattern transition and sends (2026-11-01, night)

Decoded by node statistics over the user projects and confirmed against the user's V4 save (mix compressor read back as the user set it).
- Compressor parameters sit in one block in the preset order `sidechain_filter, threshold, ratio, attack, release, makeup, mix` (screen SCF, THR, RAT, ATK, REL, MUP, MIX). Values are stored as 0 to 1. THR, ATK, REL and MIX print as value x 127 (MIX 0 to 127 is in the manual, p. 103). RAT is n / 7 over the manual's eight ratios 1.50, 2.00, 3.00, 4.00, 6.00, 8.00, 16.00, 20.00 (0 = 1.50). SCF is bipolar on screen (negative low-pass, positive high-pass, p. 103); factory presets store 64 / 127 as the centre, so the screen value is taken as value x 127 - 64 (to confirm on the device). MUP is shown in dB on the device (p. 103); its scale is not decoded, so it is kept raw (value x 127). Correction (2026-11-02): earlier notes gave SCF as value x 127 (SCF 50 and 58); those are -14 and -6.
  - Mix compressor, node 1604: indices 21 to 27.
  - Bus compressor, node `X04` on T9 to T12: indices 14 to 20.
  - Insert compressor (track FX, T1 to T8; manual p. 99), nodes `X05` (FX1) and `X06` (FX2), machine id 2: indices 10 to 16. Confirmed 2026-11-02: three device nodes (CHARGING GREATCOAT, Edewuuy, Factory) hold all seven values of a factory preset's insert compressor in this order from index 10. Insert compressors have no SCS (p. 103), but they do have SCF.
  - Send tracks can also hold a compressor (manual p. 99 to 100); its machine id there is not decoded. Bus FX2 (node `X05` on T9 to T12) is not decoded either.
- A bus compressor's MIX defaults to 0 % (user), so a fresh one does nothing. Write index 20 as well as the machine id.
- Pattern transition mode: `/project/data/ui_settings/data/pattern_transition/data/tag`, values such as `Sequential` and `DirectJump`. Chains need `Sequential` (manual p. 38 to 39).
- CHANGE per pattern: `patterns/<n>/data/metadata/data/change_quantization`, u32 ticks (120 per step; 64 steps = 7680).
- Send machines at their defaults are not stored. On this OS, Send 2 at its default is Saturator Delay (user, 2026-11-01). Sends 1 and 3 are not checked.
- Readback: `tools/tvproj_readback.py` prints insert, bus and mix compressors by name, for example `T16 FX1 compressor SCF -14 THR 91 RAT 1.50 ATK 28 REL 31 MUP raw 5 MIX 127`.

## Parameter map and records, decode waves 1 and 2 (2026-11-02)

Read only, from copies of the factory project, the user's own projects and our device saves, against the 175 factory presets. Agent reports: `docs/data/agent-K-src-machines.md` to `agent-T-src-machines-3-4-5.md`, `docs/data/param-map-presets.md`; scripts in `tools/research/`. Every row below was rerun or recounted by the main session. CONFIRMED means at least 3 exact matches with no conflict. None of it has been written by us and loaded on the device yet: the first writer of each key needs one device check of its screen scale.

- **Two layouts.** `signal_flow_version` is 0x21 (33) in Factory, Edewuuy and THEORETICAL TRANQUILLITY, and 0x28 (40) in every project saved on OS 1.4.x, including ours. The Subtracks voice block moved between them (below). Single Player index statistics are the same in both.
- **Single Player, node X04.** 0 machine (0 Single Player, 1 Multi Player, 2 Subtracks), 7 sample pool id (643 of 643 integer values resolve to `samples/<id>` of the same project; agent R), 8 tune, 9 play mode, 10 loop crossfade, 11 sample start, 12 loop start, 13 loop end, 14 sample end. From 15 on, index = 0-based position in the preset's `gen_oneshot_*` list: 15 overdrive, 16 base, 17 width, 18 filter type, 19 frequency, 20 resonance, 21 to 29 filter envelope, 30 amp mode, 31 attack, 32 hold, 33 decay, 34 sustain, 35 release, 36 reset, 37 volume, 38 pan, 39 to 47 LFO 1, 48 to 56 LFO 2, 57 to 64 mod envelope. CONFIRMED (agent K reran the vote).
- **Sample positions.** STRT, END, loop start and loop end (and the Subtracks length) are a fraction of the sample length on a 1/12000 grid: all 67 distinct preset positions and 18 lengths fit. -1/12000 is "loop off". CONFIRMED on presets; device screen scale not read.
- **Subtracks voice block, node X04.** Each voice has 54 parameters (version 33) or 62 (version 40) in the preset order `tune, play_mode, sample_start, play_length, loop_point, overdrive, ...`. Version 33: voice k at 139 + 54 k (agent Q, 30 names CONFIRMED). Version 40: voice k at 171 + 62 k; offsets 0 to 4 match on 452 of 452 values, the rest is aligned on defaults only and is UNCONFIRMED. Offsets: start 2, length 3 (end = start + length, manual p. 88 to 89; there is no end parameter), amp attack 20, hold 21, decay 22. Non-voice Subtracks parameters (choke, filter routing, velocity curve): UNKNOWN.
- **Multi Player.** Index = 65 + position in the `gen_multi_*` list (24 CONFIRMED, 29 UNCONFIRMED); index 70 holds the sample-mapping id (312 of 312), so `filter_routing` is elsewhere (UNKNOWN). `.elmulti` to `sample_mappings` field map: agent O sections 1 to 4.
- **Insert FX, X05 and X06.** One flat index space, one block per machine in preset key order: 1 Degrader 1 to 9, 2 Compressor 10 to 16, 3 Comb 18 to 25, 4 Panoramic 26 to 30, 5 Saturator Delay 31 to 37 (feedback stored /99), 6 Filterbank 38 to 45, 7 Infinite flanger 46 to 50, 8 Stege Fyra 51 to 57, 9 Fazer 58 to 65, 13 Dirtshaper 90 to 97. Names from the preset key families (exact), so CONFIRMED. Ids 10, 11, 12, 14 (98 to 105), 15 (106 to 114): names UNKNOWN. The manual's list order is not the id order (0 of 10 known ids fit; agent S).
- **Bus, send, mix.** Bus compressor id 3 at 14 to 20, mix compressor id 3 at 21 to 27 (CONFIRMED). Send ids 1, 3, 5, 6, 7 share the insert block of the same id (54 to 71 % of values); their names conflict with the manual's send list and stay UNCONFIRMED. Sends and mix have one FX slot. A new project stores no send or mix node. Other bus, send and mix names: UNKNOWN until read on the device.
- **SRC ids 3, 4, 5** (user projects only): sample-based, names UNKNOWN; id 4 is most likely Grainer (UNCONFIRMED). Shape is bus and send only (manual A.2).
- **Enumerations** (agent P). LFO waveform: Triangle 0, Sine 1/6, Square 1/3, Sawtooth 1/2, Random 1.0 (CONFIRMED), Exponential 2/3 (one preset). LFO trig mode: Free 0, Trig 0.25, Hold 0.5 (CONFIRMED), Half 1.0 (one preset). Filter type, amp mode and play mode store the preset number unchanged (screen names not mapped). FX LFO destinations are large float ids, UNKNOWN.
- **P-locks** (agent M). `sequences/<S>/data/{event,group}_modifiers/<id>/data/plocks_by_destination/<node>/data/node_plocks/<index>/data/value/data/data`; destination = node, index = parameter index as above (2,021 of 2,023 factory locks sit on their own track). An X07 index 1 lock holds the ROUT enum, so routing can change per trig. Duration and repeat time are in ticks (x 480 per beat).
- **Sequencer** (agent N). Event tick = group x 120 + micro timing offset (23,108 of 23,171 within plus or minus 60); chords are several events on one tick; mute masks are 32 bytes (correction 2026-11-02: every pattern `mute/data/notes` and project `muted_notes` value in AI_TECHNO_DEMO is 32 bytes, not the 16 that agents N and F give), bit n = MIDI note n, least significant bit first; what bits 128 to 255 hold is unknown; project `muted_notes` is GLOBAL mode, pattern mutes are PATTERN mode.
- **Sample pool** (agent R). `samples/<10-digit id>` holds only the card-relative path (tag `SampleV1`). Single samples count up from 1; drum-set and multi-sample runs count down from 8191, one contiguous run per mapping. Entries stay after their mapping is removed. The factory copy holds 2,278 entries against the manual's limit of 1,023 (open).
- **Wavetables.** `wavetables/<id>` = path only, ids 1 to N, 35 records in 7 projects. Which parameter points at one (Wavefinder SLOT): UNKNOWN.
- **Other keys.** `auto_channels/0000000000` tag `ChannelRoutingV1`, value `Off` (20 of 20); `kits/<k>/tag` `KitV2`; `songs` is empty in all 20 copies, so song rows need the SONG TEST project.

## DECODE TEST read back (GEOLOGIC SOUFFLE, 2026-11-02)

Row by row in `docs/device-tests.md`, "Results of part B". In short:
- Device-confirmed scales: AMP ATK, HOLD, DEC and VOL are value / 127; STRT and END are fractions on the 1/12000 grid; LFO waveform SQUARE = 1/3; LFO destination FLTR FREQ = 9.
- Insert FX ids, complete for the manual's insert list: 1 Degrader, 2 Compressor, 3 Comb, 4 Panoramic Chorus, 5 Saturator Delay, 6 Filterbank, 7 Infinite Flanger, 8 Low-pass Filter (preset family `stege_fyra`), 9 Phase 98 (`fazer`), 12 Chrono Pitch, 13 Dirtshaper, 14 Daisy Delay, 15 Frequency Warper, 16 Filter Folder; Bypass stores no node. Ids 10 and 11 are not on the insert list (bus id 10 was seen before).
- Choke groups: Subtracks node X04, index 160 + (subtrack - 1), 0 none, 1 = group A, 2 = group B (second save, 19:49); stored in the kit, so per pattern. New indices 1 to 3 (2, 1, 0) open.
- Second save (19:49): AMP envelope mode AHD = 1 (index 30); LFO trig mode TRIG = 0.25; Saturator Delay TIME is (screen - 1) / 127 (24 stored 23/127); Subtracks subtrack 1 parameters sit at the Single Player index + 160 (END 174, AMP HOLD 192, DEC 193); MIDI machine = 3 at X04 index 0, with a new node X09 (index 0 = 1, index 2 = track number, likely the MIDI channel). `node_to_kit` and the project `tracks/*` keys follow the pattern that was active at SAVE.
- Trig locks: velocity is a `plock_velocity` lock (byte / 255), length a `plock_duration` lock (1/16 = 0.25), chance `plock_chance` (percent), parameter locks under `plocks_by_destination/<node>/data/node_plocks/<index>`. Micro timing one step of the knob = 5 ticks.
- Pattern fields: per-track SPEED `tracks/<t>/data/bpm_mode/data/data/data/{numer,denom}`; scale and chord under `metadata/data/scale_config`; PATTERN mutes per track `mute/data/notes` with `note_mutes_enabled`; GLOBAL mutes `project tracks/<t>/data/muted`.
- Defaults of a new project, not stored: sends T13 Panoramic Chorus, T14 Saturator Delay, T15 Supervoid Reverb.

## Subtracks drum set link (decoded 2026-12-11, offline)

- A Subtracks track names its drum set (sample mapping) in its SRC node X04, **index 168**. Index 7 is the link
  for Multi Player only; on Subtracks the device leaves index 7 at a stale value (0 or 1 in device saves) and
  does not read it. `tools/tvproj.py` `MAPPING_INDEX`.
- Proof, device saves only: reading the link at 168, 282 of 311 Subtracks trigs of CHARGING GREATCOAT and 67 of
  67 of RESTORED MALNUTRITIOS land on a filled key zone, against 128 and 31 at index 7. In CHARGING GREATCOAT kit 0
  the five Subtracks tracks hold 168 = 1, 1, 0, 4, 1 (index 7 = 0 on all), kit 1 holds 3, 3, 5, 4, 1, 6, and
  the eight mappings are all in use. RESTORED MALNUTRITIOS: Subtracks tracks 168 = 2 ("Dry Accurate"), the Multi
  Player track index 7 = 1 ("Complex Digital").
- This explains the 2026-11-02 DUB TECHNO 01 SAVE: our build wrote index 7 = 1 and left 168 = 0, so the device
  played mapping 0 (the template's AI Dub Kit 2) and dropped the unreferenced mapping 1 on SAVE. Our other
  builds worked because `compact_mappings` had moved the drum set to mapping 0, the value 168 defaults to.
- A voice's sample is the zone whose `nominal_pitch` is its note (60 62 64 65 67 69 71 72, manual 8.4 p. 30).
  `sample_slot` u32 = pool id; a pool id with no `samples/<id>` entry (0 in "New" sets) is an empty subtrack.
  The voice block (171 + 62k) holds no sample reference (agent AC, `docs/data/agent-AC-subtracks-voice-samples.md`).
- The writer now writes 168 (and 7, as before) in `set_subtracks` and `set_machine`, and `compact_mappings`
  follows 168 (test `tests/check_tvparams.py` check 10, device layout case). Device confirmation: `docs/device-tests.md` part E.


## OS 1.5.0 layout (decoded 2026-12-11, offline)

The user updated the Tonverk to OS 1.5.0 (release 2026-11-25; Elektron's release notes say nothing about the
project format). Projects saved on it are written by RocksDB 10.4.2 with `signal_flow_version` 0x3b (59), and pack
most objects into one value each. Read from CONFIDENT TRANSITION, GRAINY GLORIFICATION and INHOSPITABLE HINT
(`backups/card/User-Projects-20261211-2157`); `tools/tvproj.py` (`Project.packed`, `unpack_*`) reads both layouts,
and `tests/check_tvproj_packed.py` checks it. All values below are little-endian; "varint" is unsigned LEB128.

| Object | OS 1.4.x (40) | OS 1.5.0 (59) |
|---|---|---|
| Event | `events/<id>/...` subtree (`data/schedule`, `group/some`, `pitch/some`, `velocity/...`) | `events/<id>` = `02 02 00 01, pitch, 00 or 01 + velocity byte, 01, step - 1 (varint), tick (varint)` |
| Tick | `ticks/<tick>/data/events/<id>` keys | `ticks/<tick>` = `02, count, ids` (varints); the device leaves emptied ticks as `02 00` |
| Event modifier | subtree | `event_modifiers/<id>` one value, see "Packed trig modifiers" below |
| Sample | `samples/<id>/data/data` = path | `samples/<id>` = `02, length (varint), path` (card-relative) |
| Sample mapping | `sample_mappings/<id>/data/...` subtree | one value, see "Packed sample mapping" below |
| Kit parameter | `kits/<k>/data/presets/<node>/data/parameters/<n>/data/data` (f32), tag NodePresetV1 | `.../parameters/<n>` = f32, tag NodePresetV3 |
| Pattern track | `patterns/<p>/data/tracks/<t>/...` subtree with `sequence_id` | `patterns/<p>/data/tracks/<t>` = one 66-byte value (a `bitvec::order::Lsb0` header; not decoded); no sequence id, which stays `pattern x 16 + track - 1` |

- Unchanged: pattern metadata keys (`bpm`, `pattern_length`, `change_quantization`, `reset_length`), sequence
  settings (`length`, `default_note`, `default_velocity`), the kit tree down to the parameter index, and the
  meaning of SRC index 0 (machine) and 168 (Subtracks drum set): T1 to T5 and T8 read Subtracks with drum sets
  whose zones hold the samples the trigs need, T7 Wavefinder.
- Not confirmed for this layout: every other parameter index (LEV, ROUT, sends, choke, compressor). OS 1.5.0 added
  per-subtrack send routing, new machines and FX, so the Subtracks block may have moved as it did between 33 and
  40. `tvai review` says so in its output.
- Writing: `tvai arrange-pattern` works on a packed project because it copies whole objects and deletes events
  (removing the id from the tick list). The writers that build keys from scratch (`add_note`, `set_param`,
  `add_sample`, `add_drumset`, `compact_mappings`, `set_subtracks`) refuse a packed project. All three OS 1.5.0
  saves hold pattern A01 only, so no device save yet shows a second pattern in this layout: the first LOAD of an
  arranged OS 1.5.0 project (CONFIDENT TRANSITION ARR, 2026-12-11) is that test.
- `tvproj_check` compares a build only with device saves of its own layout; the three saves above are in
  `PROJ_REFERENCE`. With so few references, device saves fail against each other on value lengths (tag names,
  paths); a build from one of them copies its values, so the check holds for builds from a reference.

### Packed sample mapping (completed 2026-12-20)

`02, zone count`, the zones, `kind`, `path`, `name`. An option is `00` (none), or `01` and its value.

- Zone: `pitch, f32 pitch, 01 (velocity layers), velocity byte, 01 (slots)`, then the slot: options
  `keep_looping_on_release, loop_crossfade, loop_end, loop_mode, loop_start`, the sample id (varint, 0 = empty),
  options `trim_end, trim_start`, and one byte for the strategy (0 = Forward). This is the OS 1.4.x slot in
  alphabetical order, with `sample_slot` in its place.
- `loop_mode` 1 = Off: the 16 zones of Limbo in AQUATIC SUBSPACE, and `Limbo.elmulti` has `loop-mode = 'Off'` in every
  slot. 0 is most likely Forward (not seen). No other option was seen set, so `unpack_mapping` refuses those.
- `kind`: 0 = DrumSet, 1 = MultiSample, none for older "New"-style sets, as `kind/some/data/tag` on OS 1.4.x. This was
  the undecoded "one byte" flag.
- Checked: all 158 mappings in the OS 1.5.0 backups from 2026-12-11 to 2026-12-20 decode and re-pack to their own
  bytes. Test: `tests/check_tvproj_mapping.py` (runs without backups).

### Packed trig modifiers (decoded 2026-12-20)

`event_modifiers/<event id>`, `group_modifiers/<step - 1>` and `pitch_modifiers/<note>` hold one value each, the OS
1.4.x `ModifiersV1` fields in alphabetical order. An option is `00`, or `01` and its value.

`02 | chance | condition | locks: bpm, chance, duration, note, quantization_depth, quantization_grid, repeat_enabled,
repeat_euclid_density, repeat_euclid_length, repeat_time, repeat_velocity, velocity | node count, per node: node
(varint), count, per lock: index (varint), lock`

- Lock: unlock condition (0 next event; 1 and a pitch: next event of that pitch), `00` (constant), f32. Velocity is
  0 to 1 (x 127 on the screen), chance in percent, duration in beats (0.25 = 1/16).
- Condition: `01 | 0, a, b` (A:B) or `01 | 2, bitvec of 32 bits` with bit 0 = FILL, then one negate byte (0 = plays on
  FILL, 1 = plays when FILL is off; the screen was not checked).
- Conditions `First` and `Previous` and a set `chance` option were not seen; `unpack_modifiers` refuses them.
- A trig's velocity can therefore sit in three places: the event byte, the step (group) and the note (pitch).
- Checked: 2,545 values in the OS 1.5.0 backups re-pack to their own bytes (`tests/check_tvproj_modifiers.py`).

### Writing into a device-made OS 1.5.0 project (2026-12-15)

Built for HEATED WIGGLE BEAT (HANDOVER item 63): the user makes the project on the device and saves it; we add only
decoded values (`tools/tvproj.py`, `packed_*` methods; test `tests/check_tvproj_packed_write.py`).

- Samples: `samples/<id>` = `02, varint length, path`. User files are card-relative (`User/Wav Files/Street 1/...` in
  111 KICK HATS); recordings appear as `/mnt/sdcard/User/Recordings/...`. Single Player samples take ids 1 up, drum
  set samples count down from 8191, as in every device save.
- Single Player sample link: SRC node X04 index 7 = sample id. Checked on 111 LAYERED KIT 5PAT: 18 of 18 Single
  Player nodes with a non-zero index 7 point at a sample in the pool. Index 168 can hold a stale value there.
- Drum set zones: change only the sample id varint of each zone in the device's own mapping value
  (`repack_mapping_samples`); 30 of 30 mappings in ten OS 1.5.0 saves re-pack to their own bytes. 126 DRY KIT
  CHORD WAVE mapping 1 is the device's own case: a "New" drum set with two zones filled and six at 0.
- New sequence: the 19 keys of an empty device sequence (120 DRY HATS sequence 3, `tvproj.PACKED_SEQUENCE`), then
  `length` and `default_note_duration` (ticks). Events: `pack_event`, the inverse of `unpack_event` (599 of 599
  device events re-pack to their bytes). Event modifiers are not needed: 126 CHEAP TOY PERC has 33 events and none.
- Micro timing: the event's tick and its tick key include the offset; device saves show -5, +5 and +10 ticks.
- `tools/tvproj_check.py` now decodes packed samples and mappings instead of comparing their length (paths and
  names vary).
- Not written (not decoded on OS 1.5.0): machines, choke, LEV, AMP, sends, swing. The user sets them on the device.
- Choke on OS 1.5.0 (decoded 2026-12-15 from the user's save of HEATED WIGGLE BEAT, backup
  `User-Projects-20261215-1533`): T4 subtracks 1 and 2 in group A stored as SRC X04 index 160 and 161 = 1.0, the
  same `tvparams.CHOKE_INDEX` (160 + subtrack - 1) and group values as OS 1.4.x. One save; group B not seen.
  The same save shows subtrack 1 AMP HOLD 0 and DEC 20 at index 192 and 193 (the OS 1.4.x positions, +160), and
  three values in the new OS 1.5.0 range (253, 258, 259) whose meaning is not known.

## Song rows (decoded 2026-12-12, one device save, OS 1.5.0)

Source: `backups/card/User-Projects-20261212-1305/CONFIDENT TRANSITION ARR`, a song of two rows on A01, no row mutes.

- `songs/<song>/tag` `SongV1`. `songs/<song>/data/metadata` (tag `SongMetadataV1`): `bpm` u32 (BPM x 240), `name`, `end_behavior` (tag `SongEndBehaviorV1`, `data/tag` `Repeat`; STOP not seen).
- `songs/<song>/data/rows` is an empty list key; row r is `rows/<r>` with tag `SongRowV2`.
- Row fields: `pattern_slot` u16 (0 = A01), `repeat_count` u16 (0 and 1 seen; screen value probably one higher, UNCONFIRMED), `bpm` (`SongRowBpmV1`, `Own`, u32 BPM x 240), `length` (`SongRowLengthV1`, `Own`, u32; 360 and 1920 seen; probably ticks, 120 a step, UNCONFIRMED), `label` (`SongRowLabelV1`, `PatternName` with no value, or `Text` with `INTRO`).
- `mute` is an empty list key, then 16 entries `mute/<t>` (tag `MuteSoloComponentsV1`): `direct` u8 and `notes` 32 bytes. Same struct as the project's global mutes. `notes` bit n = MIDI note n, least significant bit first (seen in pattern mutes on the drum set keys 60 to 72); not yet seen set in a song row.
- `master_track/data/song_slot`: `some` = u16 0 once a song exists, in place of `none`.

## Subtrack mutes flag (decoded 2026-12-15, offline)

Source: `backups/card/User-Projects-20261215-1409` (all 41 projects), read with `tools/tvproj_fix_mutes.py check`.

- Each pattern track has `note_mutes_enabled`. OS 1.4.x: its own u8 key `patterns/<p>/data/tracks/<t>/data/note_mutes_enabled`.
  OS 1.5.0: inside the packed pattern-track value (66 bytes in every save so far), the byte before the tail
  `01 00 78 <varint>`, at offset 61.
- Factory and Edewuuy: 1 on all 58 and 71 Subtracks pattern tracks. CONFIDENT TRANSITION, GRAINY GLORIFICATION,
  INHOSPITABLE HINT, RESOLUTE EPIC: 1 on every Subtracks track. Not one non-Subtracks track has it on in the OS 1.5.0
  saves.
- In 17 of the user's projects (OS 1.4.x and 1.5.0) only T1 (the new-project template's Subtracks track) has it on;
  tracks turned into Subtracks later have 0. Several of them hold GLOBAL subtrack mutes on those tracks (SMASHING
  PINE and MUTTERING GIGGLE: T4 note 69, subtrack 6, the open hat), which matches the user's report (2026-12-15):
  after SAVE and a restart, muting one subtrack in GLOBAL mute mode does nothing. Elektronauts users report the same
  bug (subtrack mutes ignored after a reload; muting the whole track still works).
- Reading: 1 = subtrack (note) mutes are honoured on this pattern track. Unconfirmed on the device; the test is
  SMASHING PINE MFIX and MUTTERING GIGGLE MFIX on the card (only this byte changed, 5 and 1 tracks).
- Our builders: `set_subtracks` left it at 0 (AI_TECHNO_DEMO and DUB TECHNO 01 T2); it now sets 1 on OS 1.4.x.
- The tail varint: pattern x 16 + track - 1 in device-made patterns (USABLE ADDITION A04: 0x30 to 0x33), so it is
  probably the sequence id. Patterns built by `arrange-pattern` keep A01's values (CONFIDENT TRANSITION ARR and
  CONFIDENT SONG: 0 to 15 on A02 to A13). See `docs/findings.md`, 2026-12-15.
