# Card clean-up (2026-12-15)

The user asked for a clean start: every project backed up on this PC, the worked-on ones renamed so the name says
what is in them, everything else deleted from the card (user, 2026-12-15: "delete all u decide").

Backup of the whole `User/` folder before any change: `backups/card/User-full-20261215-1451` (6,868 files, 2.3 GB,
rsync checksum compare: 0 differences). The 17 renamed folders were compared with it afterwards: identical.

Name scheme: `<BPM of A01> <main kit or sounds>`, plus `<n>PAT` when the project has several patterns with trigs
(`64ST` = a 64-step pattern). Device names are at most 24 characters here; the device sorts by name, so the list
is grouped by tempo.

## Renamed (kept)

| New name | Old name | What is in it |
|---|---|---|
| 127 ZOO JAM 8PAT | PRESUMABLE EQUIPB MFIX | Zoo and Royalty kits; A01 to A06, B01, B02 at 117 to 127 BPM; 66 own samples. Newer of the two PRESUMABLE EQUIPMENT versions. |
| 111 LAYERED KIT 5PAT | USABLE ADDITION | Layered kit and a second drum set, Single Player claps and percussion, own recording REC0003; 5 patterns. |
| 133 CHEAP TOY WAVES 4PAT | CHARGING GREATCOAT MFIX | Cheap Toy kit plus own drum sets, three Wavefinder tracks; A01, A02, G01, H01. |
| 133 DRY KIT DIGI GRAINER | RESTORED MALNUTR MFIX | Dry Accurate kick, hats and percussion, Complex Digital multi-sample, Grainer. |
| 129 KICK LAYERS 2PAT | THEORETICAL TRANQUILLITY | Own drum sets with layered kicks, conga, dirty closed hat; 2 patterns. |
| 126 DRY KIT SOUNDS | RICH EMPLOY MFIX | Dry Accurate kit with shaped sounds, only a kick and snare programmed. |
| 127 ROYALTY RIMS WAVES | INCREASING AMULET MFIX | Royalty kit (rims, hats, snare), Wavefinder, Grainer. |
| 136 HATS CYMBAL GRAINER | GRAINY GLORIFICATION | Own drum sets: kick, snare, clap, hats with 16th cymbal, Lunchlåda percussion, Grainer. |
| 126 CHEAP TOY PERC | INHOSPITABLE HINT | Cheap Toy kit over four tracks. |
| 111 KICK HATS | RESOLUTE EPIC | Kick and T4 hats (closed and open), own drum sets. |
| 120 DRY HATS | MUTTERING GIGGLE MFIX | Dry Accurate closed hats on T4, 16ths. |
| 133 HYBRID BULLET WAVE | IMMINENT ECHELON MFIX | Hybrid Bullet kit over six tracks, Wavefinder. |
| 128 DELUXE BOX PERC | SCHOLARLY TUITION | Deluxe Box kit: kicks, hats, percussion. |
| 137 LATIN PERC | DISTANT EXPRESSIONISM | Latin Perc kit and multi-sample, 32 steps. |
| 131 DYNAMIC DRUM 2PAT | DEXTEROUS IMPROV MFIX | Dynamic Drum kit (A01), BD Vanilla and Royalty hats (A04). |
| 126 DRY KIT CHORD WAVE | CONFIDENT TRANSITION | Dry Accurate kit, Wavefinder, chord drum set on T8: the pattern CONFIDENT SONG and the ARR builds came from. |
| 132 DYNAMIC DRUM 64ST | IMAGINARY WOODCARV MFIX | Dynamic Drum kit and multi-samples, 64-step hats. |

Kept as is: Factory (the factory demo).

## Deleted from the card (all in the backup above)

- The originals with broken subtrack mutes (their MFIX copies were kept or deleted as below); tvai builds and tests (AI TECHNO 01, AI_TECHNO_DEMO,
  AI WRITE TEST, FITTING SILICA, DUB TECHNO 01 and its V2 and SOUND, CONFIDENT SONG, CONFIDENT TRANSITION ARR, GEOLOGIC
  SOUFFLE, DELICATE PLAIN, INTEGRAL AREOSOL); Edewuuy (factory demo plus C02 to C04); PRESUMABLE EQUIPMENT (older
  version); hat attempts made while subtrack mutes were broken (SMASHING PINE, HONEST PEG, SINGLE SCRAP, IDEALISTIC
  QUARTZ); small sketches (GRINNING PHOTOCATHODE, INDIFFERENT VERGE, INTERMITTENT COMPLEX).

Full list (40): AI TECHNO 01, AI WRITE TEST, AI_TECHNO_DEMO, AI_TECHNO_DEMO MFIX, CHARGING GREATCOAT, CONFIDENT SONG, CONFIDENT TRANSITION ARR, DELICATE PLAIN, DEXTEROUS IMPROVISER, DUB TECHNO 01, DUB TECHNO 01 MFIX, DUB TECHNO 01 SOUND, DUB TECHNO 01 SOUND MFIX, DUB TECHNO 01 V2, DUB TECHNO 01 V2 MFIX, Edewuuy, FITTING SILICA, GEOLOGIC SOUFFLE, GRINNING PHOTOCATHODE, HONEST PEG, HONEST PEG MFIX, IDEALISTIC QUARTZ, IDEALISTIC QUARTZ MFIX, IMAGINARY WOODCARVER, IMMINENT ECHELON, INCREASING AMULET, INDIFFERENT VERGE, INDIFFERENT VERGE MFIX, INTEGRAL AREOSOL, INTERMITTENT COMPLEX, MUTTERING GIGGLE, PRESUMABLE EQUIP MFIX, PRESUMABLE EQUIPMENT, PRESUMABLE EQUIPMENTB, RESTORED MALNUTRITIOS, RICH EMPLOY, SINGLE SCRAP, SINGLE SCRAP MFIX, SMASHING PINE, SMASHING PINE MFIX.

## Restore one

Disk mode, then copy the folder back as a new folder (never over a project the device has loaded):

```
cp -r "backups/card/User-full-20261215-1451/Projects/<NAME>" "/run/media/USER/Tonverk/User/Projects/<NAME>"
```
