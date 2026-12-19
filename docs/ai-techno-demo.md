# AI_TECHNO_DEMO: the working demo project

`User/Projects/AI_TECHNO_DEMO` on the Tonverk card. It began as `AI TECHNO 01` (2026-11-01) and is the project tvai uses to try out its workflow ideas. The user gave it over on 2026-11-01: "from now on use it as you like". Changes need no separate approval, but each one is reported with its sound table.

128 BPM, A minor, 8 patterns in bank A, factory samples only. Built by `tools/make_techno_simple.py`, then `tools/update_techno01.py`, `tools/update_techno01_v3.py` and `tools/ai_techno_demo.py`, always from the copy the device last saved.

## How to change it

1. The user saves on the device (FUNC + SETTINGS) and turns on USB DISK MODE.
2. Back up the card folder to `backups/card/AI_TECHNO_DEMO-device-<date-time>` and check with `diff -r`.
3. Start every change from that backup, so the user's own edits stay. Build into `out-projects/`.
4. `vendor/rocksdb/.venv/bin/python tools/tvproj_check.py <build> backups/card/User-Projects-2026-11-01/* backups/card/*-device-*` must print PASS. Without the newer device saves it flags `ui_settings/data/parameter_page`, a key the device writes itself.
5. Replace the card folder with the build and check it with `diff -r`. Every user edit is already in the build, because step 3 started from the user's save.
6. The user leaves disk mode and uses PROJECT > RELOAD (manual p. 33 to 34), **not SAVE**. SAVE would write the old project from memory back over the new one, which is how v2 was lost. Whether RELOAD reads the replaced folder is UNCONFIRMED until the first such round; until then, also tell the user how to check one change by ear.

## Tracks

| Track | Sound | Notes |
|---|---|---|
| T1 | BD Hybrid Bullet (kick) | Alone, because the BUS 2 compressor listens to it (SCS TRK1). A03 LEV 98 (user). |
| T2 | Subtracks drum set "AI T01 Perc" | 60 CP Classic Bullet, 62 HH Hybrid Bullet closed, 64 HH Hybrid Bullet open, 65 RS Hybrid Bullet, 67 Royalty shaker, 69 Hybrid Bullet ride, 71 Hybrid Bullet tom, 72 CY Hybrid Crash |
| T3, T4 | empty | Free for new parts |
| T5 | Polaroid Pulse (bass), note 57 | ROUT BUS 2. A01 has a step-1 trig at note 60 (user edit). |
| T6 | CHORD Ken | A04: 32-step dub rhythm (steps 1 4 7 19 23 27), SND2 40 |
| T7 | Tendril Am (pad) | 64-step track in A04 and A06 |
| T8 | Empty Factory (texture); FX Cinematic in A05 | Texture on 128-step tracks; FX Cinematic on step 1 of a 64-step track |
| T10 | BUS 2: compressor, SCS TRK1 | SCF -6, THR 46, RAT 1.50, ATK 5, REL 11, MUP raw 9, MIX 60 (the user's own bus settings from PRESUMABLE EQUIPMENTB) |
| T13 to T15 | Sends at device defaults | Send 2 is Saturator Delay (user, 2026-11-01). Sends 1 and 3 not checked. |
| T16 | Mix compressor | Tuned by the user per kit; see "Defaults" |

## Patterns

Every pattern: 16 steps, CHANGE 64 (user, 2026-11-01: 256 is too long for a sequential change), RESET INF, page mode Track, transition mode Sequential. Chain for the whole track: A01 A02 A03 A03 A04 A05 A06 A06 A07 A08 (FUNC + PTN for the mode; chains need Sequential, manual p. 38 to 39). Each entry plays 4 bars.

| Pattern | Role | What plays |
|---|---|---|
| A01 | Intro | Kick, closed hat offbeats, texture, one bass hit |
| A02 | Build | Plus clap on 5 and 13, bass offbeats |
| A03 | Groove | 16th hats with open hats on the offbeats, chord on 1 |
| A04 | Break | No kick: dub chord rhythm with delay, pad, texture, quiet shaker. User: "like a dub techno breakdown" |
| A05 | Build | Kick, claps on every beat, FX Cinematic swell |
| A06 | Main | A03 plus the pad |
| A07 | Variation | A03 without chord |
| A08 | Outro | Kick, closed hats, texture |

## Defaults for other projects (user, 2026-11-01)

- Mix compressor (T16), the user's A06 settings: SCF -14, THR 91, RAT 1.50, ATK 28, REL 31, MUP raw 5, MIX 127 (SCF bipolar, stored 50 / 127 is -14 on screen if the centre is 64; MUP stored raw, its dB on screen not decoded; both to confirm on the device). Stored as node 1604 indices 21 to 27 (values / 127, RAT as n / 7). Kit 5 of the device copy holds the original.
- A bus compressor's MIX defaults to 0 %, so a sidechain bus does nothing until MIX is raised.
- CHANGE 64 and transition mode Sequential.
- Send 2 at its default is Saturator Delay, a good dub throw for chord stabs.

### Changing one sound in every pattern

Each pattern holds its own copy of each track's preset (manual section 9, p. 33). To change, for example, the kick everywhere: shape it in one pattern on the device, then run the round above with `python3 tvai.py sync-track <backup> --track 1 --from <pattern>` as the build step (step 3). For a sample swap alone, the device's Sample Pool REPLACE (manual 6.13.2, p. 27) changes the pool slot that every pattern points at; confirmed by the user on 2026-11-02: one REPLACE of the kick changed it in all 8 patterns.

## History

- `AI TECHNO 01` (v1): 8 Single Player tracks. Loads and plays.
- v2: never ran. The device's SAVE wrote v1 back from memory.
- V3: refused as corrupt. The drum-set key zones lacked seven sample-slot options. Backup in `backups/card/AI TECHNO 01 V3-broken-20261101`.
- V4: loads and plays (user, 2026-11-01). The user tuned the mix compressor in A04 and A06 and set CHANGE 64 on A02 and A03.
- AI_TECHNO_DEMO: V4 as saved, renamed, with CHANGE 64 everywhere, Sequential, the A05 swell on step 1 and an audible BUS 2 compressor.

## Open

- Choke group for the closed and open hat (T2 subtracks 2 and 3, group A): the user sets it on the device, then the index is read back.
- Whether RELOAD reads a folder replaced on the card (first update round).
- Song mode rows are not decoded, so the arrangement lives in a chain, which the device does not save.
