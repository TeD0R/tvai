# Personal projects against the factory project (2026-11-02)

Main session. Sources: the user's 14 device-made projects in `backups/card/User-Projects-20261102-1642` (byte-identical to the card at 2026-11-02, checked with `diff -rq`) plus `AI TECHNO 01` (device save with the user's A06 edits), against `out-pipe-test/project-copies/Factory`. Scripts: `tools/research/key_shapes.py`, `tools/research/machine_survey.py`. Routed to the decode wave K to O (`docs/data/agent-K..O-*.md`).

## Key shapes in personal projects that the factory project lacks (17)

| Shape | In | Routed to |
|---|---|---|
| `sequencer_live_recording/data/note_quantization`, `parameter_quantization`, tag | every personal project | O |
| `track_input_channels/N/data/channels/N/data/data` and tags | all but Edewuuy and THEORETICAL TRANQUILLITY | O |
| `ui_settings/data/subtracks/N` | every personal project | O |
| `wavetables/N` | every personal project | O |
| `sequences/N/data/pitch_modifiers/N/data/plock_{chance,duration,repeat_enabled,repeat_time,repeat_velocity,velocity}/some/data/unlock_condition/data/data` | CHARGING GREATCOAT, Edewuuy, IMMINENT ECHELON, PRESUMABLE EQUIPMENT(B), RESTORED MALNUTRITIOS, THEORETICAL TRANQUILLITY, USABLE ADDITION | M |

## Machine ids (index 0 of X04, X05, X06) seen only in personal projects

Format `group.suffix:id x count`. T1-8 suffix 4 is the SRC machine, 5 and 6 the insert FX; BUS suffix 4 and 5 are FX1 and FX2; SEND and MIX suffix 4 is the FX.

| Group | Ids not in the factory project | Projects | Routed to |
|---|---|---|---|
| T1-8 SRC (X04) | 3, 4, 5 | PRESUMABLE EQUIPMENT(B) (3, 4, 5), USABLE ADDITION (4, 5), RESTORED MALNUTRITIOS (4), CHARGING GREATCOAT (5 x5), IMMINENT ECHELON (5), AI TECHNO 01 A06 T7 (4) | K |
| T1-8 insert FX (X05/X06) | 14, 15 (no factory preset uses them); 12 also on X06 | PRESUMABLE EQUIPMENT(B), THEORETICAL TRANQUILLITY, USABLE ADDITION | K |
| BUS FX (X04/X05) | 27, 29 | CHARGING GREATCOAT, PRESUMABLE EQUIPMENT(B), USABLE ADDITION (27); Edewuuy (29) | L |
| SEND FX (X04) | 11 | PRESUMABLE EQUIPMENT(B), AI TECHNO 01 | L |
| SEND X06 | 0 | THEORETICAL TRANQUILLITY | L |

Full per-project counts: rerun `machine_survey.py` (output of 2026-11-02 not kept, it is regenerated in seconds).
