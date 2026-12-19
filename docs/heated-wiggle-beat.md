# HEATED WIGGLE BEAT: project sheet

A vocal-first boom-bap beat, 90 BPM, key E, built on 2026-12-15 (HANDOVER items 62 and 63). From here on the
project is the user's: this sheet records what is in it, why, and techniques to try next. Page numbers are from the
OS 1.4.1 manual (`docs/device/Tonverk-User-Manual_ENG_OS1.4.1_260923.pdf`); the device runs OS 1.5.0.

## What is in it

Pattern A01, 32 steps (two bars of 16ths), swing 56 %. All samples come from `User/Wav Files/` and are played in
place. T5 to T16 are empty.

| Track | Machine | Sound | Trigs | Why |
|---|---|---|---|---|
| T1 kick | Single Player | `Kan Yeah Kit/K_Kick_202` (D, 73 Hz, 0.31 s) | 1, 8 (soft), 11, 17, 27, 31 (soft) | The fullest of the three Kan Yeah kicks; the others are mostly click or too short. |
| T2 808 | Single Player | `Bonus Bass Samples/Bass_1_E1` (E1, 41.2 Hz, long sustain) | E on 1 and 17, B on 11, D on 27, E on 31; notes 3 steps long | Follows the kick, so the low end hits as one. Root, fifth and flat seventh keep it hypnotic, not sad. |
| T3 snare | Subtracks | 1 `K_Snare_202`, 2 `K_Clap_201`, 3 `KW_Snare_202` | Snare on 2 and 4, 10 ticks late; clap layer on the last backbeat; quiet ghosts on 15, 24, 32 | The lowest-centroid snare (2.5 kHz) leaves the 1 to 4 kHz band to the voice. Late backbeat = lazy pocket. |
| T4 hats | Subtracks | 1 `K_Hat_204` closed, 2 `K_Hat_201` open; choke group A | Closed 8ths with accents, 16ths on 16 and 26, open on 31 (and the user's on 32) | Swing moves the 16ths only, so the 8ths stay steady and the pickups swing. The choke closes the open hat. |

User edits in the save of 2026-12-15 15:33: T1 envelope and filter, two insert FX on T1, T1 default VEL 116,
T4 closed hat DEC 20, an open hat on step 32, and GLOBAL mutes on T2, T3 and the closed hat (intended).

## Levels to know

Measured on the files (loudest 50 ms): kick -0.9 dBFS, 808 -1.8 dBFS, snare -5.1, clap -8.7, hats -27. The kick and
the 808 are both near full scale and land on the same steps, so they can clip together; the hats sit 26 dB under the
kick even at top velocity.

## Techniques to try

- **Duck the 808 under the kick.** Route T2 to a bus (FX page, ROUT), put a compressor on that bus with SCS = TRK1
  and raise MIX from its default 0 % (compressor p. 102). The 808 then dips each time the kick hits.
- **808 glides.** In TRACK SETUP on T2 set PLAY MODE to MONO (p. 50) and PORTAMENTO to MONO LEG (p. 51), then
  switch PORT on and set PTIM on TRIG PAGE 2 (p. 56). With MONO LEG only notes played legato glide, so make one
  808 note long enough to overlap the next and only that move slides; with MONO every note glides.
- **More or less pocket.** Hold a snare trig in GRID RECORDING and press [LEFT]/[RIGHT] for micro timing (p. 42).
  Late snare = laid back; early hats = urgent. The TEMPO menu sets swing from 50 to 80 % (p. 29).
- **Hat rolls.** Retrigs on a hat trig in GRID RECORDING, [TRIG PARAMETERS] (p. 43, TRIG PAGE 1 p. 55): a 1/32
  roll before the hook.
- **Variation without new patterns.** Trig conditions (p. 45), for example a ghost snare or open hat on 1:2 or 50 %,
  so the two bars change over time while you write.
- **Pocket for the voice.** Fewer hits between 1 and 4 kHz where the words land: drop the clap layer under the hook,
  keep the ghosts quiet.

## Tool notes

- Rebuild from the user's empty save: `vendor/rocksdb/.venv/bin/python tools/build_rap_beat.py
  "backups/card/User-Projects-20261215-1508/HEATED WIGGLE" <new folder>` (now also writes the choke group).
- Test: `vendor/rocksdb/.venv/bin/python tests/check_tvproj_packed_write.py`.
- Format notes: `docs/tonverk-project-format.md`, "Writing into a device-made OS 1.5.0 project".
