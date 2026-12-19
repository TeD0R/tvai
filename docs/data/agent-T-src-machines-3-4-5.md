# Agent T: SRC machine ids 3, 4 and 5 on track nodes (X04 index 0)

Status legend: CONFIRMED = two independent kinds of evidence agree and nothing conflicts. UNCONFIRMED = one kind of evidence only, or a conflict is open. UNKNOWN = no usable evidence.

Status: COMPLETE for the scope. No machine name for ids 3, 4 or 5 is CONFIRMED. The device has not been asked (see the device checks at the end). Read only: nothing on the card was written, and no project was opened in place.

Inputs: `backups/card/User-Projects-20261102-1642/*` (18 project folders), `backups/card/AI TECHNO 01-device-20261102-0234` and `backups/card/FITTING SILICA-device-20261101-2255`. Each was copied to `/tmp/claude-1000/decode-T/proj/` and only the copy was opened. Pickle: `/tmp/claude-1000/decode-T/data.pkl` (loader `tools/research/decode_T_load.py`).

Scripts (run with `vendor/rocksdb/.venv/bin/python -I`):
- `tools/research/decode_T_load.py <out.pkl> <source dirs...>`: copies and reads nodes, sample pool and wavetable records.
- `tools/research/decode_T_survey.py <pkl> [ids]`: per id, index set, node counts, ranges.
- `tools/research/decode_T_resolve.py <pkl>`: index 7 against the sample pool and the wavetable table.

## Still unread / not run

- Manual pages were read (A.2.1 to A.2.7, lines 4682 to 5411 of `references/manual/tonverk-manual-os1.4.1.txt`). Nothing outstanding there.
- Index 9 to 14, 18 to 35 and the blocks 86 to 104, 168 to 215 and 682 to 689 are not named (see tables).
- Factory presets carry no machine ids 3 to 5 (`gen_machine` is 0, 1 or 2 only, 175 files), so no preset gives names. Checked with `grep -h "^gen_machine" ...` on the card.
- No device test has been run. The checks at the end are proposals for the user.

## Manual facts used (OS 1.4.1)

Source: `references/manual/tonverk-manual-os1.4.1.txt`, Appendix A.2 (manual pages 86 to 99).

| Machine | Manual page | Parameters in page order (count) | Notes |
|---|---|---|---|
| Single Player (id 0 in data) | A.2.1, p. 86 to 87 | SRC: SAMPLE SLOT, TUNE, PLAY MODE, LOOP CROSSFADE, STRT, LSTR, LEND, END (8). AMP and FLTR are the standard pages | TUNE is bipolar, 0 st at centre |
| Multi Player (id 1) | A.2.2, p. 88 | TUNE, VIBR, SPD, FADE (4) | sample instruments |
| Subtracks (id 2) | A.2.3, p. 88 to 89 | per subtrack pages; supertrack for FX and LFO | 8 voices |
| Grainer | A.2.4, p. 89 to 92 | SRC p1: TUNE (+/- 2 oct), DENS, SIZE, SAMPLE SLOT, POS, SCAN, SPRD, PAN (8). SRC p2: AMNT, DIR, FADE, SHAPE, MODE (5). FLTR: LO.G, LO.F, HI.F, HI.G, FREQ, RESO, TYPE, SPRD (8, its own filter page, no FLTR p2). AMP not mentioned, so assumed standard | sample-based |
| Wavefinder | A.2.5, p. 93 to 95 | SRC p1: TUNE, LEV, POS, SLOT, SPD, A.LEV, A.POS, ANIM (8). SRC p2: DETUNE, LEV, POS, SLOT, SPD, A.LEV, A.POS, ANIM (8). SLOT loads wavetables (up to 127 per project). Filter and AMP standard | no sample; wavetable slot |
| Shape | A.2.6, p. 95 to 96 | FLTR: LO.G, LO.F, HI.F, HI.G (4). AMP: ATK, HOLD, DEC, SUS, REL, WDTH, ENV (7) | Bus and Send FX tracks only (manual p. 95), so not a track SRC |
| MIDI | A.2.7, p. 97 to 99 | TRIG p1: NOTE, VEL, LEN, PROB, RTRG, RTIM, RVEL, COND (8). TRIG p2: PTIM, PORT (2). SRC: CHAN, BANK, SBNK, PROG, PB, AT, MW, BC (8). FLTR p1 VAL1-8 (8), FLTR p2 SEL1-8 (8). AMP p1 VAL9-16 (8), AMP p2 SEL9-16 (8) | no sample, no tune |

Only Grainer among the manual's SRC machines (other than Single Player, Multi Player and Subtracks) has a sample slot. Wavefinder uses wavetables, MIDI has no sample, and Shape is not on tracks.

## Counts (from `decode_T_survey.py`)

Command: `vendor/rocksdb/.venv/bin/python -I tools/research/decode_T_survey.py /tmp/claude-1000/decode-T/data.pkl 3 4 5`

| id | nodes | distinct node contents | copies | tracks | indices stored | index range |
|---|---|---|---|---|---|---|
| 3 | 2 | 1 | PRESUMABLE EQUIPMENT and PRESUMABLE EQUIPMENTB (same node) | T8 | 52 | 0 to 609 |
| 4 | 9 | 6 | 6 copies (AI TECHNO 01 in two folders, PRESUMABLE EQUIPMENT and B, RESTORED MALNUTRITIOS, USABLE ADDITION) | T1, T5, T6, T7 | 132 | 0 to 771 |
| 5 | 11 | 7 | 5 copies (CHARGING GREATCOAT x2 kits, IMMINENT ECHELON, PRESUMABLE EQUIPMENT and B, USABLE ADDITION) | T5, T6, T7, T8 | 275 | 0 to 980 |

Reference counts for the same script: id 0 (Single Player) 512 nodes, 339 indices; id 1 (Multi) 215 nodes, 490 indices; id 2 (Subtracks) 218 nodes, 636 indices.

Caution on index sets: nodes store only some indices (many are absent on one node and present on another), so index-set sizes are not a machine size. Only indices present on every node of an id are reliable, and even those may hide defaults.

Index 7 test (`decode_T_resolve.py`): id 3 has index 7 = 0 on both nodes. Id 4 has index 7 nonzero on 4 node rows (AI TECHNO 01 T7 = 7, which is the `Tendril Am` pad sample; PRESUMABLE EQUIPMENT(B) T6 = 32, which is `User/Elektron Site/Twin Shot Sound Pack/PC Favvo Tamb.wav`). All 4 resolve to a sample record. Id 5 has index 7 nonzero on 1 node (USABLE ADDITION T5 = 7, which is `/mnt/sdcard/User/Recordings/REC0001.wav`). The PRESUMABLE value 32 is beyond that project's 12 wavetables, so index 7 is not a wavetable id there.

## 3. SRC machine id 3

Machine name: UNKNOWN. Status: UNKNOWN.

Evidence: 2 nodes, 1 distinct content (T8, PRESUMABLE EQUIPMENT and PRESUMABLE EQUIPMENTB). Index 7 = 0 (no sample loaded), index 8 = 0.5, index 9 = 1, indices 11 to 14 = 0, 0, 1, 1. This is the same shell as Single Player and id 4 with nothing loaded, so it carries no name evidence. Index 0 = 3 is the only stored value that is not shared with the other ids. Ids 4 and 5 are sample-based, so id 3 is probably sample-based too, but that is an inference from the shell only (UNCONFIRMED family, UNKNOWN name).

| index | parameter | value(s) seen | status |
|---|---|---|---|
| 0 | machine id | 3 on 2 nodes | CONFIRMED (id value) |
| 7 | sample pool id (family) | 0 | UNKNOWN (no sample loaded) |
| 8 | bipolar tune (family) | 0.5 | UNCONFIRMED |
| 9 | play mode or density (family) | 1.0 | UNKNOWN |
| 11 to 14 | start, loop start, loop end, end (family) | 0, 0, 1, 1 | UNKNOWN |
| 87 to 90, 171 to 175 and onward | block shared with ids 2, 4, 5 | see survey | UNKNOWN |

## 4. SRC machine id 4

Machine name: sample-based SRC; best candidate Grainer. Status: UNCONFIRMED.

Evidence for "sample-based":
- Index 7 is a sample pool id: 4 nonzero node rows resolve to sample records (Tendril Am on AI TECHNO 01 T7; PC Favvo Tamb on PRESUMABLE EQUIPMENT(B) T6, which is outside that project's wavetable count of 12). Kind 1 (records).
- Index 7 sits at the same position as Single Player SAMPLE SLOT (`docs/data/param-map-presets.md`, K section 5). Kind 2 (position in the manual's Single Player list).

Evidence for "Grainer" (weaker):
- Grainer is the only manual SRC with a sample slot that is not Single Player, Multi Player or Subtracks.
- Index 8 = 0.5 on 3 nodes (centre of a bipolar TUNE). Grainer's first SRC page starts with TUNE.
- Index 31 to 35 hold ATK 0.047, DEC 0.52, SUS 0, REL 0.047 on the AI TECHNO and PRESUMABLE copies. These fit the amp order ATK, HOLD, DEC, SUS, REL. Grainer's amp is assumed standard.

Against or open:
- Indices 18 to 26 (0.74, 0.57, 0.24, 0.21, 0.45 on the one AI TECHNO node) sit at the Single Player filter and envelope positions (type 18, frequency 19, resonance 20, envelope 25 and 26). The manual says Grainer has its own filter page, so either these positions are not Grainer's or the index order differs. OPEN CONFLICT.
- Wavefinder is rejected only weakly: no index repeats as an integer in the wavetable range across nodes that have wavetables (`decode_T_resolve.py` shows only scattered hits), and index 7 is a sample record, not a wavetable.
- MIDI is rejected: it has no sample, and index 8 = 0.5 is not an OFF default.

| index | parameter | value(s) seen (nodes) | status |
|---|---|---|---|
| 0 | machine id | 4 (9) | CONFIRMED (id value) |
| 7 | SAMPLE SLOT (pool id) | 0 (5), 7 (AI TECHNO 01 T7, 2), 32 (PRESUMABLE EQUIPMENT(B) T6, 2) | CONFIRMED (records resolve; same position as Single Player SAMPLE SLOT) |
| 8 | TUNE (bipolar, 0.5 = 0 st) | 0.5 (3) | UNCONFIRMED |
| 9 | DENS (Grainer) or PLAY MODE (Single Player) | 1.0 (3) | UNKNOWN |
| 10 | UNKNOWN (SIZE or loop crossfade) | 0 (2) | UNKNOWN |
| 11, 12 | UNKNOWN (POS or STRT and LSTR) | 0 (3) | UNKNOWN |
| 13 | UNKNOWN (SCAN or LEND) | 0 or 1 (3) | UNKNOWN |
| 14 | UNKNOWN (SPRD or END) | 0.9999 or 1.0 (3) | UNKNOWN |
| 18 | filter type (Single Player position) or Grainer SHAPE | 0.7402 (1) | UNKNOWN |
| 19 | filter frequency (Single Player) | 0.5708 (1) | UNCONFIRMED position, conflicts with Grainer FLTR |
| 20 | filter resonance (Single Player) | 0.2441 (1) | UNCONFIRMED position, conflicts with Grainer FLTR |
| 25, 26 | filter envelope release and depth (Single Player) | 0.2126, 0.4531 (1) | UNCONFIRMED position |
| 31 | amp attack | 0.0472 (3) | UNCONFIRMED |
| 33 | amp decay | 0.5197 (2) | UNCONFIRMED |
| 34 | amp sustain | 0 (2) | UNCONFIRMED |
| 35 | amp release | 0.0472 (2) | UNCONFIRMED |
| 682 to 689 | unnamed block, index 683 integers 3 to 88 | 7 to 9 nodes | UNKNOWN (not decoded) |

Not run for id 4: the Grainer parameter order against an actual device save (see checks).

## 5. SRC machine id 5

Machine name: sample-based SRC, name UNKNOWN. Status: UNKNOWN.

Evidence:
- Index 0 = 5 on 11 nodes (tracks 5 to 8, 5 copies).
- Index 7 = 0 on 10 nodes. Only USABLE ADDITION T5 has index 7 = 7, and that resolves to `/mnt/sdcard/User/Recordings/REC0001.wav`, a recorded sample. One node is too few to be a pattern.
- Shell 8 = 0.5, 9 = 1, 11 to 14 = 0, 0, 1, 1 on 7 nodes, the same as ids 3 and 4.
- Indices 15 to 70 are absent on all 11 nodes. The sparse storage (see counts) means this is weak.

Why no name: if id 5 were Grainer, id 4 could not also be Grainer, and the manual names no second sample-based SRC for id 5. Shape is bus-only and MIDI has no sample. So id 5 is either Grainer with id 4 wrong, or an unlisted machine. Neither is checked.

| index | parameter | value(s) seen (nodes) | status |
|---|---|---|---|
| 0 | machine id | 5 (11) | CONFIRMED (id value) |
| 7 | sample pool id | 0 (10), 7 (1, USABLE ADDITION T5, REC0001.wav) | UNCONFIRMED |
| 8 | TUNE-like, 0.5 | 0.5 (7) | UNCONFIRMED |
| 9 | 1.0 | 1.0 (7) | UNKNOWN |
| 11 to 14 | 0, 0, 1, 1 | 7 each | UNKNOWN |
| 86 | integer 3 or 11 | 3 (CHARGING GREATCOAT, 4), 11 (PRESUMABLE EQUIPMENT, 2) | UNKNOWN |
| 87 to 104 | float block (0.5, 0 to 0.8, ...), shared with ids 3 and 4 at 87 to 90 | 4 to 7 nodes | UNKNOWN |
| 103, 106 | integers 1 and 2 | 4 nodes each | UNKNOWN |
| 171 to 175 and then every 62 to 609 | 0.5, 1, 0, 1, -0.000083 block, also in Subtracks (id 2) | 7 to 8 nodes | UNKNOWN |

## Structure seen in the survey

- The 8-index shell at 7 to 14 is the Single Player SRC page order. Multi Player (id 1) and Subtracks (id 2) also carry it, so it marks sample playback, not one machine.
- A block of 5 values (0.5, 1, 0, 1, -0.000083) recurs at 171 + 62k for k = 0 to 7 in ids 2, 3, 4 and 5. It is not machine-specific.
- The wavetable-slot test found no index that holds the same integer in the wavetable range on nodes of the same id. Wavefinder's two SLOT indices would be expected to show this, so Wavefinder is not supported for id 4 or 5. Weak, because the slots may be empty (0) on every node that was checked.

## Found, not fixed

- `docs/data/agent-K-src-machines.md` gives the Subtracks voice block as voice-0 index + 54k. The survey shows the 8 blocks at 171 + 62k (171, 233, 295, 357, 419, 481, 543, 605) in id 2 nodes. K's rule should be checked against these, not changed here.
- Index 7 "beyond wavetable count" hits partly come from projects with 0 wavetables (AI TECHNO 01). Only PRESUMABLE EQUIPMENT(B) is a real out-of-range case.
- The manual lists no machine for ids 4 and 5 with a sample and a TUNE shell other than Grainer, so the name conflict for id 5 is open.

## Device checks that would settle each name in one look

No device check has been run. Each check is read only except the first step, which needs a new project folder in `User/Projects/` and must not overwrite a project the device may hold in memory (`CLAUDE.md`, device rules).

1. Id 4 (Grainer test): on the device, open the existing `AI TECHNO 01` pattern A06 (copy of its project only if needed), select track 7, press [FUNC] + [SRC]. The highlighted entry is the machine on the track. If it reads GRAINER, id 4 = Grainer (CONFIRMED). Then press [NO] to leave without change.
2. Id 4 order check: on track 7, open SRC page 1 with Grainer selected. If the first knob after TUNE is DENS, SIZE and then SAMPLE SLOT, the index order differs from the Single Player shell (index 7 would then not be the sample slot). If the screen order is SAMPLE SLOT first, index 7 = SAMPLE SLOT is confirmed.
3. Id 5: `CHARGING GREATCOAT` tracks 7 and 8 (kit 0). Open [FUNC] + [SRC] on track 7. The machine name shown tells the id. If it is not Grainer, record the name and the first SRC page parameter names.
4. Id 3: `PRESUMABLE EQUIPMENTB` track 8 (pattern and kit as in the copy). Open [FUNC] + [SRC] on track 8 and read the highlighted machine.
5. Wavefinder and MIDI reference: on a spare track in a new project, assign Wavefinder, then MIDI, one after the other, and read the stored index 0 with `tools/research/decode_T_survey.py` on a saved copy. The stored id for each machine settles the mapping for ids 3 to 5 in one save.
