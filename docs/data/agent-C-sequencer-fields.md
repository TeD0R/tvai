# Agent C: sequencer fields, kits and the pattern-to-sequence rule (2026-11-01)

Written by the main session from agent C's final report (haiku, medium, read-only); the agent did not write this file itself. Its scripts were in `/tmp/claude-1000/agentC/scripts/` (scratch, lost on reboot). Rows marked "checked" were rerun by the main session; the rest are the agent's claims.

## Answers

1. Trig note data (per event under `sequences/<seq>/data/events/<id>`): `schedule` u32 LE ticks, 120 per step; `group/some` u16 LE zero-based step; `pitch/some` u8 (7 to 110 seen, 60 most common); `velocity/some` u8 (15 to 255) or `velocity/none` (track default); `duration/some` u32 LE ticks (4 to 30774) or `duration/none`. Track `default_velocity` 0xC9 = 201, possibly 100 on a 0 to 127 display (201 = round(100 x 255 / 127)); UNCONFIRMED against the UI. `default_note_duration` 480 = 4 steps. Counts: 12,891 events (11,225 Note, 1,666 NoOp).
2. Pattern length (u32 LE ticks): 1920 in 68 of 70 patterns, 1800 in 2. `change_quantization` 1920, 3840, 7680, 11520, 15360 and 30720 seen; meaning UNCONFIRMED. Sequence length up to 30720 (256 steps). Manual p. 43: up to 256 steps in 16 pages of 16.
3. Kit N belongs to pattern N: 70 of 70 patterns with events have kit N with presets (content match not checked). **Rule: `sequence_id = pattern x 16 + track` (track zero-based).** Checked by the main session: 1,664 links in 12 backed-up projects (104 patterns), 0 mismatches. Subtracks share one track sequence and differ by pitch (UNCONFIRMED).
4. Pattern BPM = BPM x 240 (u32 LE), fractional BPM included. Track `own_bpm` and `sequences/<n>/data/bpm` were 28800 (120 BPM) everywhere and do not follow the pattern BPM.
5. Modifiers: `event_modifiers/<event id>`, `group_modifiers/<step>`, `pitch_modifiers/<pitch>`. Probability: `chance/none` plus `plock_chance/some` (f32 percent). `condition/some` (ConditionV1: First, Previous, A:B with a and b bytes, ModesEnabled u32), 1,652 seen. Velocity lock `plock_velocity` f32 0 to 1. NoOp events are lock trigs (1,665 of 1,666 sit on a step with `group_modifiers`; manual p. 44). 85 orphan event_modifiers, not explained.
6. Manual references: NOTE, VEL, LEN p. 55; VELOCITY trig mode 8 to 127, p. 32; pattern length p. 43; lock trigs p. 44 (10.10.1).

## Not checked

Velocity and duration scales against the screen; Subtracks pitch mapping; `change_quantization` and `plock_duration` meanings; orphan modifiers. The writer sets sequence `bpm` to the pattern BPM; the user projects keep 28800 there. Harmless so far (AI WRITE TEST played), but noted.
