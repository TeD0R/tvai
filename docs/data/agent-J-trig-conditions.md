# Agent J: trig condition storage in Tonverk project files

Status: complete for the read-only decode. Open points are marked UNCONFIRMED and need one device test (see Write recipe).

## Answer

A trig condition is stored as a `condition` field inside the modifier record of one event. A note event's record is `sequences/<seq>/data/event_modifiers/<event id, 10 digits>/data/condition`. A step-level record is `group_modifiers/<group, 5 digits>/data/condition`. Both hold `ConditionV1`: `some/data/negate` (one byte) and `some/data/kind/data/tag` (the variant name). Four variants exist in 17 project copies: `First` (1ST), `Previous` (PRE), `ModesEnabled` (u32 bit mask, most likely FILL) and `Ab` (A:B). Counts: 3,279 conditions (2,458 First, 6 Previous, 295 ModesEnabled, 520 Ab). Not found: NEI (neighbour) in any form, not-PRE, and any condition on a pitch modifier. Negation is the `negate` byte: 0 = plain, 1 = negated. The variant-to-manual mapping is UNCONFIRMED for the negate meaning of `First`, for `ModesEnabled` bit 0 = FILL, and for `Previous` (the name match is strong, but no negated sample exists).

## Stored form per condition

Common wrapper (all variants), keys under `/project/data/sequences/<seq>/data/event_modifiers/<id>/` or `.../group_modifiers/<group>/`:
- `data/condition/some/tag` = `ConditionV1`
- `data/condition/some/data/kind/tag` = `ConditionKindV1`
- `data/condition/some/data/kind/data/tag` = variant name (ASCII)
- `data/condition/some/data/negate` = one byte, 00 or 01
- no condition = `data/condition/none` (empty value)

| Manual condition (10.10.2) | Stored variant (`kind/data/tag`) | Extra keys under `kind/data` | Counts (event / step, negate 00 then 01) | Status |
|---|---|---|---|---|
| 1ST, the trig plays on the first loop | `First` (4669727374) | none | event 18 / 1,252; step 32 / 1,156 (total 50 plain, 2,408 negated) | Name matched. Negate meaning UNCONFIRMED (see below). |
| not-1ST | `First` with negate 01 | none | (same keys) | UNCONFIRMED mapping. |
| PRE, plays if the previous evaluated trig played | `Previous` (50726576696f7573) | none | event 4 / step 2, negate 00 only | Name matched. Plain form only seen. |
| not-PRE | not found | | | Not found. |
| FILL, plays in FILL mode | `ModesEnabled` (4d6f646573456e61626c6564), most likely bit 0 | `kind/data/data` = u32 LE, value `01000000` in all 295 cases | event 198 / step 85 plain; event 10 / step 2 negated | UNCONFIRMED. The name is generic; bit 0 = FILL is inferred. |
| not-FILL | `ModesEnabled` with negate 01 | as above | as above | UNCONFIRMED. |
| NEI, the neighbour track's last condition met | not found | | | Not found. A bit 1 (0x02) of `ModesEnabled` is also unseen. |
| not-NEI | not found | | | Not found. |
| 1:2 ... 8:8 (A:B) | `Ab` (4162) | `kind/data/data/tag` = `ABRatioV1` (4162526174696f5631), `kind/data/data/data/a` and `.../b` = one byte each | event 88 / step 420 plain; event 6 / step 6 negated (total 520) | Confirmed by range (see Evidence). Negate 01 = not A:B, from manual wording. |

Ranges for A:B (520 records): a values 1, 2, 3, 4, 5, 6, 8 (a = 7 not seen); b values 2, 3, 4, 5, 6, 8 (b = 7 not seen). a is never greater than b. The manual says A 1..8 and B 2..8, so every stored pair is in range. Pairs seen: (1,2) 44, (1,3) 4, (1,4) 4, (1,5) 20, (2,2) 308, (2,3) 24, (2,4) 18, (3,4) 42, (4,4) 47, (5,5) 2, (6,6) 2, (8,8) 5.

Value layout note: the stored A and B are the manual numbers (1:2 is a 1, b 2). This matches the manual example "1:2 plays on the first pass". Not checked on the device.

Related but separate: conditional parameter locks use `plocks_by_destination/<n>/node_plocks/<n>/unlock_condition` with tag `UnlockConditionV2` and variant `NextEvent` (no data, 5,548 records) or `NextEventOfPitch` (`data/data` = one byte, a MIDI pitch seen as 3c to 48, i.e. 60 to 72; 1,400 records). These are not in the manual's COND list. Their meaning is UNCONFIRMED (see Not checked).

## Write recipe

Source: sequence 00018 of the Edewuuy copy (dump at `/tmp/claude-1000/-mnt-Storage-tonverk-ai/774d9c4e-9f4d-415b-a6e1-1fd5464ebc33/scratchpad/seq18.txt`). It holds 5,363 keys. Event 14 is a Note on step 1 (group 0000, schedule 00000000, pitch 40, velocity c9, duration d7000000) with a First condition. The sequence has no group_modifiers entries, so event_modifiers is the only place for this condition.

Keys for one note event N with a condition (all under `/project/data/sequences/<seq 5 digits>/data/`). The event and tick rows already exist for any note the device made, so a writer copies them and changes only the condition:

1. `events/<N>/tag` = `EventV1` (4576656e745631).
2. `events/<N>/data/schedule` = u32 LE tick, step s gives tick 120 x (s-1) (e.g. 00000000 for step 1).
3. `events/<N>/data/group/some` = u16 LE, group = s-1 (e.g. 0000).
4. `events/<N>/data/data/tag` = `EventDataV1`, `events/<N>/data/data/data/tag` = `Note`, `events/<N>/data/data/data/data/tag` = `NoteV2`.
5. `events/<N>/data/data/data/data/data/{pitch/some (u8), velocity/some (u8), duration/some (u32 LE)}`.
6. Tick index: `ticks/<tick 10 digits>/tag` = `TickV1` (5469636b5631) and `ticks/<tick>/data/events/<N 10 digits>` with an empty value.

Condition for event N (the part to write):
1. `event_modifiers/<N 10 digits>/tag` = `ModifiersV1` (4d6f646966696572735631).
2. Delete `event_modifiers/<N>/data/condition/none` if present. Write the `some` branch instead (the seq18 dump has no `condition/none` for event 14).
3. `event_modifiers/<N>/data/condition/some/tag` = `ConditionV1` (436f6e646974696f6e5631).
4. `event_modifiers/<N>/data/condition/some/data/kind/tag` = `ConditionKindV1` (436f6e646974696f6e4b696e645631).
5. `event_modifiers/<N>/data/condition/some/data/kind/data/tag` = the variant name as ASCII: `First` 4669727374, `Previous` 50726576696f7573, `ModesEnabled` 4d6f646573456e61626c6564, `Ab` 4162.
6. `event_modifiers/<N>/data/condition/some/data/negate` = 00 (plain) or 01 (negated).
7. Variant payload:
   - First: nothing more.
   - Previous: nothing more.
   - ModesEnabled: `.../kind/data/data` = u32 LE (01000000 for bit 0, UNCONFIRMED meaning).
   - Ab: `.../kind/data/data/tag` = `ABRatioV1` (4162526174696f5631), `.../kind/data/data/data/a` = u8 (1..8), `.../kind/data/data/data/b` = u8 (2..8, b >= a).
8. Copy the other fields from an existing event_modifiers record of the same sequence: `chance/none`, 12 `plock_*/none` leaves, `plocks_by_destination` (empty) and `tag` = `ModifiersV1`. Seq18 shows this for every record; the Factory copy was not compared key by key.

Key counts for one First record in seq18 (verbatim): 4 keys under the condition (`kind/data/tag`, `kind/tag`, `negate`, `some/tag`). An Ab record has 7 (add `kind/data/data/tag`, `a`, `b`). A ModesEnabled record has 5 (add `kind/data/data`).

The step-level form (`group_modifiers/<group>/data/condition`) has the same wrapper and payloads. Observed on groups with one or more notes and on NoOp lock trigs (see Evidence). Which of the two the device writes for one note trig is UNCONFIRMED: both shapes exist on single-note steps (1,106 group-level records on one-note groups; 1,564 event-level records on notes). The event-level form is the one seq18 shows for a single note.

Device test that would settle the open points: on a fresh pattern, set one trig to 1ST, one to not-1ST, one to PRE, one to FILL, one to not-FILL, one to 1:2 and one to not-1:2. Save, copy to backups/, and read `event_modifiers/<N>/.../kind/data/tag` and `negate`. That gives the 1ST negate mapping, the Previous negate, and whether a single trig uses event-level or group-level storage. A second test with NEI and not-PRE would fill the two gaps; the device may not offer NEI as a trig-page option in OS 1.4.1 (the manual lists it).

## Evidence

Commands run (all read-only; each project copied to `/tmp/claude-1000/-mnt-Storage-tonverk-ai/774d9c4e-9f4d-415b-a6e1-1fd5464ebc33/scratchpad/copies/` before opening; the card was never opened):
- `vendor/rocksdb/.venv/bin/python probe.py copies` (key shapes with `condition` in the name): 17 project copies (12 user projects, Factory, 5 device copies `DEV-*`), 3,759 unlock_condition shapes plus condition shapes.
- `probe2.py copies` (decoded variant, negate and payload for each condition record): 7,558 records in total, including `none`. Condition records with `some`: 3,279 (group 1,703, event 1,576). Pitch modifiers: 425 `none`, 0 `some`.
- `probe3.py copies` (per-project tally): the device copies `DEV-*` hold 0 condition records.
- `totals.py copies` (kind x negate): First 18/1,252 event, 32/1,156 group; Ab 88/6 event, 420/6 group; ModesEnabled 198/10 event, 85/2 group; Previous 4 event, 2 group. Sum 3,279.
- `ab.py copies`: 520 Ab records. a in {1,2,3,4,5,6,8}, b in {2,3,4,5,6,8}, a > b in 0 records, non-1-byte values 0.
- `dumpseq.py copies/Edewuuy 00018`: 5,363 keys in the sequence; event 14 full key set (listed in the recipe).
- `linkcheck.py copies`: note events (EventDataV1/Note) carry 1,564 event-level records; 1,106 + 354 + 179 + 14 + 6 + 4 + 2 group-level records sit on steps whose events are Note (1 to 7 notes per step), 26 on NoOp steps (14 + 8 + 4), 12 event-level records have no event (orphans), 12 group-level records have no event on the step (orphans).
- `dumpseq.py copies/Edewuuy 00000`: step-level record `group_modifiers/00007` with an Ab condition: keys listed, a=02 b=02 negate 00.
- `unlock2.py copies` (Factory copy only, 2,756 unlock blocks): `NextEvent` blocks have tag and no data (2,479), `NextEventOfPitch` blocks have data/data and data/tag (277).

Manual check: `references/manual/tonverk-manual-os1.4.1.txt` lines 2473 to 2530, section 10.10.2. The list of conditions is FILL, not-FILL, PRE, not-PRE, NEI, not-NEI, 1ST, not-1ST, and A:B (A 1..8, B 2..8). The manual example "1:2 plays the first time, then the third" matches a=1, b=2 storage.

Observation: the Edewuuy and Factory copies have identical condition counts (the same numbers in every row) but differ in 363 values and 13,340 keys (`cmpproj.py`). Not explained. Both were read as they are.

## Not checked

- No device test. All negate meanings, the ModesEnabled bit and Previous negation are inference (marked UNCONFIRMED above).
- NEI and not-PRE: no stored sample found. Could be unsupported, or only used on a device setting that the copies do not hold.
- Whether one note trig uses event-level or group-level storage: both are present, the device rule is UNCONFIRMED.
- NextEvent and NextEventOfPitch (conditional locks): what they mean. The manual's text on conditional locks (lines 2478 to 2530) does not name them. Their pitch byte values 3c to 48 (60 to 72) suggest a subtrack pitch, but this is inference.
- The 12 + 12 orphan records: not explained; they are probably stale after deleted events.
- Writer code: none written, as the task was read-only.

## Still unread

- Nothing left unread among the condition records (all 17 copies were scanned by probe2). The unlock shapes were decoded for the Factory copy only; the other copies carry the same tags (NextEvent 5,548; NextEventOfPitch 1,400 across all copies) but their shapes were not checked one by one.
- Docs: `docs/tonverk-project-format.md` (Trigs sections) and `docs/data/agent-C-sequencer-fields.md` line 11 were read. `docs/data/agent-F-param-index-map.md` line 162 says the COND tag list was not decoded; this file supersedes it for the variant names.
