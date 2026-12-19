# Project inventory and clean-up (2026-12-15)

Read from the card's `User/Projects` after the subtrack-mute repair (backup before it:
`backups/card/User-Projects-20261215-1434`). Made by `vendor/rocksdb/.venv/bin/python tools/tvproj_inventory.py
<copy of User/Projects> --md <file> --csv docs/data/project-inventory.csv`; run it again after any clean-up.

How to read it:
- **Sound edits**: kit parameters that differ from the usual value in the user's own projects. Near 0 means
  untouched sounds; hundreds mean sounds shaped over some time. A rough measure: 1.4 and 1.5 projects are counted
  against separate baselines.
- **Verdict**: `worked on`, `check` (some work, listen first), `sketch` (little in it), `tvai build` (made by this
  repo), `factory demo`, or `replaced by ... MFIX` (the original whose subtrack mutes are broken; the MFIX copy
  holds the same project with the mutes fixed).
- **Saved**: the Tonverk's clock. For an MFIX copy it is the original's save time.

## Clean-up done (2026-12-15)

The plan was carried out the same day: `docs/card-cleanup-2026-12-15.md` (renames, deletions, restore).
The table below is the card after it. Sound edits are counted against the projects present, so the numbers moved
when the card shrank.

## Table

| Project | Verdict | Saved | OS | Patterns with trigs | Trigs | Sound edits | Own samples | Song rows | Mute fault | What plays |
|---|---|---|---|---|---|---|---|---|---|---|
| 127 ZOO JAM 8PAT | worked on | 2026-12-15 14:53 | 1.4 | A01, A02, A03, A04, A05, A06 (+2) | 696 | 1741 | 66 | - | - | T1 Subtracks: Zoo; T2 Subtracks: Zoo; T3 Subtracks: Royalty; T4 Subtracks: Royalty; T5 Subtracks: Zoo; T6 Subtracks: Zoo; T7 Multi: Zoo; T8 Subtracks: Plastic Analog |
| 111 LAYERED KIT 5PAT | worked on | 2026-12-15 14:53 | 1.5 | A01, A02, A03, A04, A05 | 252 | 976 | 3 | - | - | T1 Subtracks: 3.5 layered; T2 Subtracks: New; T3 Single: CP Kosmik; T4 Single; T5 Single: Dusky; T6 Single: REC0003; T7 Single: PC Dub Shaker; T8 Single: PC Dub Claves |
| 133 CHEAP TOY WAVES 4PAT | worked on | 2026-12-15 14:53 | 1.4 | A01, A02, G01, H01 | 334 | 828 | 0 | - | - | T1 Subtracks: Cheap Toy; T2 Subtracks: Cheap Toy; T3 Subtracks: New; T4 Subtracks: New; T5 Subtracks: Cheap Toy; T6 Wavefinder; T7 Wavefinder; T8 Wavefinder |
| 133 DRY KIT DIGI GRAINER | worked on | 2026-12-15 14:53 | 1.4 | A01 | 82 | 600 | 0 | - | - | T1 Subtracks: Dry Accurate; T2 Subtracks: Dry Accurate; T3 Subtracks: Dry Accurate; T4 Subtracks: Dry Accurate; T5 Multi: Complex Digital; T6 Grainer |
| 136 HATS CYMBAL GRAINER | worked on | 2026-12-15 14:53 | 1.5 | A01 | 64 | 469 | 0 | - | - | T1 Subtracks: New; T2 Subtracks: New; T3 Subtracks: New; T4 Subtracks: New; T5 Subtracks: New; T6 Subtracks: Lunchlåda; T7 Grainer; T8 none |
| 129 KICK LAYERS 2PAT | worked on | 2026-12-15 14:53 | 1.4 | A01, A02 | 92 | 362 | 4 | - | - | T1 Subtracks: New; T2 Subtracks: New; T3 Single: Cult-000-065-f3; T4 Subtracks: New; T5 Subtracks: New; T6 Single: Desire_conga note; T8 Single: 6_ClosedHat_DirtyLayer |
| 126 CHEAP TOY PERC | worked on | 2026-12-15 14:53 | 1.5 | A01 | 33 | 321 | 0 | - | - | T1 Subtracks: Cheap Toy; T2 Subtracks: Cheap Toy; T3 Subtracks: Cheap Toy; T4 Subtracks: Cheap Toy |
| 127 ROYALTY RIMS WAVES | worked on | 2026-12-15 14:53 | 1.4 | A01 | 44 | 261 | 0 | - | - | T1 Subtracks: Royalty; T3 Subtracks: Royalty; T4 Subtracks: Royalty; T7 Wavefinder; T8 Grainer |
| 133 HYBRID BULLET WAVE | worked on | 2026-12-15 14:53 | 1.4 | A01 | 54 | 253 | 0 | - | - | T1 Subtracks: Hybrid Bullet; T2 Subtracks: Hybrid Bullet; T3 Subtracks: Hybrid Bullet; T4 Subtracks: Hybrid Bullet; T5 Subtracks: Hybrid Bullet; T6 Subtracks: Hybrid Bullet; T7 Wavefinder |
| 137 LATIN PERC | worked on | 2026-12-15 14:53 | 1.4 | A01 | 29 | 212 | 0 | - | - | T1 Subtracks: Latin Perc; T4 Subtracks: Latin Perc; T8 Multi: Latin Perc |
| 128 DELUXE BOX PERC | worked on | 2026-12-15 14:53 | 1.4 | A01 | 52 | 166 | 0 | - | - | T1 Subtracks: Deluxe Box; T2 Subtracks: Deluxe Box; T4 Subtracks: Deluxe Box; T5 Subtracks: Deluxe Box |
| 120 DRY HATS | worked on | 2026-12-15 14:53 | 1.5 | A01 | 16 | 154 | 0 | - | - | T4 Subtracks: Dry Accurate |
| 131 DYNAMIC DRUM 2PAT | worked on | 2026-12-15 14:53 | 1.4 | A01, A04 | 84 | 153 | 0 | - | - | T1 Subtracks: Dynamic Drum; T2 Single: BD Vanilla; T3 Subtracks: Dynamic Drum; T4 Subtracks: Dynamic Drum |
| 126 DRY KIT CHORD WAVE | worked on | 2026-12-15 14:53 | 1.5 | A01 | 64 | 129 | 0 | - | - | T1 Subtracks: Dry Accurate; T2 Subtracks: Dry Accurate; T3 Subtracks: Dry Accurate; T4 Subtracks: Dry Accurate; T7 Wavefinder; T8 Subtracks: New |
| 111 KICK HATS | worked on | 2026-12-15 14:53 | 1.5 | A01 | 13 | 63 | 1 | - | - | T1 Subtracks: New; T4 Subtracks: New |
| 132 DYNAMIC DRUM 64ST | worked on | 2026-12-15 14:53 | 1.4 | A01 | 95 | 63 | 0 | - | - | T1 Subtracks: Dynamic Drum; T4 Subtracks: Dynamic Drum; T7 Multi: Dynamic Drum; T8 Multi: Dynamic Drum |
| 126 DRY KIT SOUNDS | check | 2026-12-15 14:53 | 1.4 | A01 | 6 | 108 | 0 | - | - | T1 Subtracks: Dry Accurate; T2 Subtracks: Dry Accurate |
| Factory | factory demo | 2026-12-15 14:53 | 1.4 | A01, A02, A03, A04, A05, A06 (+27) | 10278 | 5241 | 0 | - | - | T1 Single: FX Unstable Stomach; T2 Subtracks: Baffoon; T3 Multi: Baffoon; T4 Single: Fizzy mass C-ish; T5 Multi: Baffoon; T6 Single: Violin Ponticello; T7 Multi: Baffoon; T8 Multi: Baffoon |
