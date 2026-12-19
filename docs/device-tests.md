# Device tests for the decode (2026-11-02)

One sheet for everything the saved files cannot settle. Sources: `docs/data/agent-K` to `agent-T` reports and HANDOVER items 22 to 26. Write each answer in the right-hand column (or tell the session). Parts A and B take about 30 minutes; C and D are separate sittings.

Rules: never SAVE over a project we wrote while testing; part B is a NEW project, saved under its own name. When a project asks to save before loading another, answer NO in part A.

## A. Look only (no edits, no SAVE), about 10 minutes

| # | Where | What to read | Settles | Answer |
|---|---|---|---|---|
| A1 | DUB TECHNO 01 (or its SOUND sheet) | How it played: what sounds wrong, too loud, too quiet, too long | First spec-built song | |
| A2 | AI TECHNO 01, pattern A06, T7, [FUNC] + [SRC] | Name of the highlighted SRC machine, and the knob names on SRC page 1 | SRC id 4 (Grainer?) | |
| A3 | Same, BUS 4 (T12), FX page 1 and FX page 2 | Machine name on each | Bus ids 13 and 10 | |
| A4 | Same, BUS 1 (T9) FX page 1 | Machine name | Bus id 3 (compressor expected) | |
| A5 | Same, SEND 1, 2, 3 (T13, T14, T15) and MIX (T16), FX page | Machine name on each | Send id 11, send list conflict | |
| A6 | CHARGING GREATCOAT, T7, [FUNC] + [SRC] | SRC machine name | SRC id 5 | |
| A7 | PRESUMABLE EQUIPMENTB, T8, [FUNC] + [SRC] | SRC machine name | SRC id 3 | |
| A8 | A NEW project, no edits: T13, T14, T15, T16 FX page | Machine name on each | Default sends and mix (not stored in the file) | |
| A9 | Any project, load the multi-sample `Baffoon`, play one key three times at the same velocity | Same sample each time, or a different one each time | Round robin (`strategy = Forward`) | |
| A10 | Load `Carma Kick` (Multi Player) | Which key plays the sample named `...-044-g#1`: key 44 or 45 | Pitch field of `.elmulti` against the project | |
| A11 | Load `Smear Wave`, hold a key on a long sample | Does it loop? | Loop flag of `.elmulti` against the project | |

## B. One throwaway project `DECODE TEST`: edit, SAVE, disk mode

Make a NEW project and name it `DECODE TEST`. Put any one-shot sample on T1, T3 and T4 (Single Player), a factory drum set on T2 (Subtracks). Do all edits, SAVE once, turn on USB DISK MODE. The session backs it up and reads every value back. Write down what the screen shows wherever a line says "note".

**Sound pages (pattern A01)**

| # | Track and page | Set | Settles |
|---|---|---|---|
| B1 | T1 AMP | ATK 10, HOLD 20, DEC 64; note the envelope mode (ADSR or AHD) | Single Player AMP indices and scale |
| B2 | T1 SRC | STRT to a middle value, END to a lower value; note both screen values | STRT/END scale (stored on a 1/12000 grid) |
| B3 | T1 LFO 1 | Waveform SQUARE, trig mode ONE, destination FLTR FREQ | Waveform, trig mode, destination ids |
| B4 | T2 Subtracks, subtrack 1 | AMP DEC 30, HOLD 10, and the sample LEN/END to a lower value; note the screen values | Subtracks voice indices on OS 1.4 (aligned only) |
| B5 | T2 Subtracks | Choke group A on subtracks 2 and 3 (closed and open hat) | Choke storage (no preset key) |
| B6 | T1, T3, T4, T5 [FUNC] + [FX] | Only the machines without a known id (shortened 2026-11-02): T1 FX1 Chrono Pitch, T1 FX2 Daisy Delay, T3 FX1 Filter Folder, T3 FX2 Frequency Warper, T4 FX1 Low-pass Filter, T4 FX2 Phase 98, T5 FX1 Saturator Delay with TIME 24 (control: id 5 known), T5 FX2 Bypass. Note the full list as the device shows it (Stege Fyra and Fazer are on the device but not in the manual) | Insert FX ids 10, 11, 12, 14, 15 and Bypass |
| B7 | T5, T6, T7 [FUNC] + [SRC] | T5 Grainer, T6 Wavefinder (pick any wavetable), T7 MIDI | SRC ids and the Wavefinder SLOT |
| B8 | T13, T14, T15 | Pick a different send machine on each; note the names | Send ids |

**Trigs and locks (T1 and T3, patterns A01 and A02)**

| # | Where | Set | Settles |
|---|---|---|---|
| B9 | T1 step 2 | Micro timing: hold the trig, [RIGHT] once; note the value | Micro timing unit and sign |
| B10 | T1 steps 1, 3, 5 | VEL 127, 64, 8 | Velocity byte scale |
| B11 | T1 step 7 | LEN 1/16; step 9 LEN 1 bar | Length ticks |
| B12 | T1 step 11 | Lock VOL to 101 | Volume lock scale (x 127) |
| B13 | T1 step 13 | Lock chance to 50 % | Chance scale |
| B14 | T3, no trig held | RTIM 1/32, RVEL +0.5; add a trig on step 1 | Retrig defaults |
| B15 | T3 step 5 | One lock each of quantisation, BPM, note and euclid if the screen offers them | Lock families absent from all files |
| B16 | Pattern A02 | ROOT D, GUIDE SNAP, chord TYPE MIN, SHAPE 1-2-5 | Scale and chord fields |
| B17 | Pattern A02, T3 | SPEED 3/4 | Speed numerator and denominator |
| B18 | Pattern A02, PATTERN mute mode | Mute only subtrack 3 of T2; then in GLOBAL mode mute T4 | Mute bits and modes |

## C. SONG TEST (separate project)

Exact steps in `HANDOVER.md` item 25, (3): three song rows with labels, play counts, row length, tempo and mutes, and six trig conditions (1ST, NOT 1ST, 1:4, NOT 1:2, FILL, NOT FILL). SAVE, disk mode. This unlocks song rows, so an arrangement survives power-off, and the trig condition polarity.

## D. AMP calibration recording (after the session builds `AMP CAL`)

The manual gives AMP ATK, HOLD and DEC no time scale (p. 58), so the envelope calculator can set STRT and END exactly but not the fade. The session will write a project `AMP CAL`: a steady test tone on T1 to T8, each track with a different DEC (and later HOLD and ATK), one track playing at a time across a few patterns. You LOAD it, connect USB in normal mode (not disk mode; the Tonverk is a class-compliant USB audio device, manual 6.10), and press play once while the computer records about one minute. The recording gives the DEC to milliseconds curve for every value.

Not yet built: say when you want it, and check first that the computer sees the Tonverk as a sound card in normal mode.

## E. SUBTRACK DRUM SET CHECK (2 minutes, no SAVE, added 2026-12-11)

Why: a Subtracks track names its drum set in SRC parameter 168, not 7 as our writer assumed (decoded offline on
2026-12-11 from CHARGING GREATCOAT, RESTORED MALNUTRITIOS and DUB TECHNO 01; `docs/tonverk-project-format.md`,
"Subtracks drum set link"). This confirms it on the device.

1. LOAD CHARGING GREATCOAT, pattern A01. Select T1 and open its SRC page: the instrument should read
   "Cheap Toy". T4 should read "New", and its subtrack 1 should sound a muted conga (PC Conga Mute).
2. In A01, T1 plays four trigs on note 48, which has no key zone. Mute T2 to T8, play A01 and say whether
   you hear eight kicks per bar or four (four means a note with no zone is silent).
3. No SAVE. Tell the session what you saw and heard.
