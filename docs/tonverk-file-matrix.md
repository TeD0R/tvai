# Tonverk file-type and machine matrix

Agent A, research draft, 2026-11-01. Read-only research: no card writes, no installs, no generation.

Page numbers are printed footers of `references/manual/tonverk-manual-os1.4.0.txt`. Where the brief and the manual differ, the footer is used and the difference is noted in section 6.

Status key: VERIFIED (manual page or code line given), CARD (needs the card, not seen today), UNCONFIRMED (no evidence yet), UNKNOWN (not documented anywhere available).

## 0. Card state today

- `lsusb` shows no device with vendor 1935 and `/run/media/USER` is empty, so the Tonverk is not in USB DISK MODE. Nothing was mounted.
- Every card path below is therefore CARD or UNCONFIRMED until the user puts the Tonverk in disk mode (SETTINGS > USB DISK MODE, p.74) and runs `lsblk` and `find`.
- The factory library is not on disk either (`/mnt/Storage/tonverk` holds only the manual, handbooks and `backups/`). The factory content inventory is therefore UNKNOWN.

## 1. Matrix

Machines: SP = Single Player (p.86-87), MP = Multi Player (p.88), SUB = Subtracks (p.88-89), GRN = Grainer (p.89-92), WF = Wavefinder (p.93-94), MIDI = MIDI track (p.97-98).

Size arithmetic is for 48 kHz, 24-bit PCM, WAV (3 bytes per sample per channel). "Project pool" limits are from p.19, p.25 and p.86: 1023 samples, 4 GB of samples per project, 45 minutes per sample on a track (p.19).

| File type and extension | Machines that accept it | Card folder | Naming | Size limits | What tvai makes today | Effort to make | Pros | Cons | Best use for the techno set |
|---|---|---|---|---|---|---|---|---|---|
| One-shot WAV (`.wav`, mono or stereo) | SP (SAMPLE SLOT, p.86-87); SUB (one per subtrack, p.88-89, FUNC + SUBTRACKS opens the sample browser); MP only inside an instrument; GRN as a source (p.89-90) | CARD: `User/Single Samples/AI/<date>/oneshots/` (`push`, `tvai.py` line 935-) | tvai: `<slug>_NN.wav` (seen in `out/2026-11-01/oneshots/`) | Project pool 1023 samples and 4 GB (p.19, p.25); up to 45 min per sample (p.19); minimum 96 samples (p.19) | `sfx`, `prep oneshot`, `kit` slots (`tvai.py` lines 634, 852-881) | Done | Simple; sample locks switch them per step (p.87); plays at full project length | Each one takes a pool slot; the AI hits need trimming (CLAUDE.md: repeats and noise under 3 s) | Kick, snare, clap, rim, hats, one-shot FX. Keep the count low: the handbook puts one sound per track role |
| Texture WAV (long one-shot, `--texture`) | SP; GRN (best, see the next row) | CARD: `.../textures/` by the same `push` rule | As one-shot; `tvai sfx --texture` keeps the full clip | Same pool limits; a 10 s mono 24-bit file is about 1.4 MB | `sfx --texture`, `prep --whole` | Done | Long beds without a loop | Plays 22 dB quieter (p.19); a bed with no fixed length needs a loop point on SP (p.87) | Dub beds, vinyl and room tone, the "bed" layer of the atmosphere (handbook `#a-layers`) |
| Loop WAV, bar-exact at project tempo | SP with FORWARD LOOP or FORWARD (p.86-87); GRN in SYNC mode (p.91) | CARD: `.../loops/` (same `push` rule, `tvai.py` line 935-) | tvai: `<bpm>_<bars>b_<name>_NN.wav` (seen in `out/2026-11-01/loops/`) | 16 bars at 122 BPM is 1,510,800 samples: 4.5 MB mono, 9.1 MB stereo | `loop`, `prep loop`, `prep oneshot --whole` | Done | Stays on the grid if the length is exact; the Tonverk has no time-stretch (CLAUDE.md, handbook) | Any tempo error drifts; pitch changes with TUNE (p.86); "patterns of up to 16 bars" only | Drum and bass loops at 122, 126, 133 BPM; hats and percussion loops; chop sources |
| Full song or stem WAV (stereo full mix, or stem per role) | SP per stem track; GRN for a stem as a pad or vocal stretch (p.92, "stretch out a vocal sample"); SUB no (8 samples, not a mix) | CARD: `User/Single Samples/AI/<date>/songs/` and `.../stems/` (pushed 2026-11-01, CLAUDE.md "Card state") | tvai: `<bpm>_<key>_<name>_full.wav`, `_sNN_barBBB_<L>b.wav`, stems `<song>_<stem>_sNN_barBBB_<L>b.wav` | A 4 min stereo full mix is 69.1 MB (measured: `out/2026-11-01/songs/122_Am_ya-leil_01_full.wav` is 69.6 MB); 6 min is about 104 MB stereo. Pool 4 GB per project | `song`, `prep song`, `stems` (`tvai.py` `cmd_stems`) | Done (quality open: HANDOVER fix plan) | Sections are ready to lay on the Tonverk song rows; a stem lets the user EQ and compress each role on the machine | A full mix on one SP track cannot be balanced against the Tonverk's own drums without summing it. The separator residue sits about 11 dB under the mix (CLAUDE.md). Clipping on sum (HANDOVER causes 1) | Reference and sketch first; then stems on separate tracks (CLAUDE.md, handbook `#a-arrange`). Grainer for one pad stem |
| Grainer source WAV (any loop, pad or vocal phrase used as material) | GRN (p.89-92): SIZE 10 ms to 2 s (p.90); DENS, SCAN, POS, SPRD (p.90-91) | CARD: same `push` folder as its role | The source name is free; keep the BPM and key in the name | Same as its type. Manual examples only: a sample with an evolving synth note or chord (p.92); a vocal sample (p.92) | None specific. A pad or vocal from `sfx`, `loop` or a stem can be pointed at GRN | Effort low; choice of source is the work | Turns one held sound into a long pad (p.92 "stretch out a vocal sample", SCAN 0.25 pad recipe in handbook `#a-recipes`) | Grain sources with transients come out as clicks at SHAPE 0 (p.91); length of the source to use is UNKNOWN (no manual figure); test on the device | Evolving pads (handbook: SIZE 64 to 96, SCAN 0.25, RAND, ATK 70, SUS 110, REL 90), vocal stretches, drones under a breakdown |
| Drum set `.eldrum` plus 8 WAVs (one per subtrack) | SUB (p.88-89): eight samples on eight subtracks, keys SUBTRACKS 1-8, plus a supertrack for FX and LFO locks | CARD: `User/Drum Sets/AI/<name>/` (`push` writes it, `tvai.py` line 935-; folder name from CLAUDE.md, not in the manual) | tvai: `<n>_<Slot>_<tag>.wav` and `<tag>.eldrum`, `n` 1-8 in factory slot order (`KIT_SLOTS`, `tvai.py` lines 829-837) | 8 zones, one velocity layer each (`eldrum()`, lines 843-849). Pool limits as above | `kit` (`tvai.py` lines 852-881) and `eldrum()` | Done in code. Load on the Tonverk: UNCONFIRMED | The one route to a multi-sample kit with per-subtrack sequencing and FX locks (p.88-89) | `.eldrum` format is not in the manual (only Appendix E says it is native, p.125). The format was copied from the factory files in CLAUDE.md, which are not on disk. Load not confirmed on the device | Drums per role: one kit per style (dub, warehouse, acid, funk) with 8 subtrack roles from the handbook table |
| Multi-sample `.elmulti` (instrument for Multi Player) | MP (p.88): polyphonic, 8 voices, mono or stereo; SUB uses the same instrument type | CARD: `USER/MULTI-SAMPLED INSTRUMENTS` (manual p.74, the Auto Sampler output) | Written by the Auto Sampler; name chosen on the naming screen (p.23) | 8 voices (p.88). Each instrument is sampled notes plus velocity layers (p.73-74) | None. No `.elmulti` writer in `tvai.py` (grep: none) | High: format undocumented; reverse-engineering only (`elmconv` ISC, `ELMULTI_FORMAT_SPEC.md`, in CLAUDE.md "Open-source tools", not installed) | Real key zones: one AI note becomes a playable instrument across the keyboard | Format UNKNOWN for hand-writing. Writing one risks a broken instrument. The safe route is to make one on the Tonverk and export it (p.36) to compare | Pitched material over a long range: a bass or chord set (handbook `#d-bass`, `#d-chords`) |
| SFZ subset (`.sfz`, Appendix E) | MP and SUB as the "sample sets" route (p.125). Headers `<control>`, `<global>`, `<master>`, `<group>`, `<region>` only; `<effect>`, `<midi>`, `<sample>` fail to load (E.1, p.125) | UNKNOWN where the Tonverk looks for `.sfz` (the manual does not say). Candidate, UNCONFIRMED: `USER/MULTI-SAMPLED INSTRUMENTS` | Free; `sample=` paths relative to the file, forward slashes, spaces allowed, no `=` or `< >` in names (E.3.1, p.125) | Each region needs `sample=` and `key=` or `pitch_keycenter=` (E.3.1). Up to 128 velocity layers per zone (E.3.2, p.125-126) | None | Medium: text file. Easy to write from `tvai` with the 8 zones of `eldrum()` | Plain text, easy to diff; supports velocity layers, round robin (`seq_length`, `seq_position`, E.3.2 p.126), `loop_start` and `loop_end` (E.3.3 p.126), `offset` and `end` | Load path and whether MP loads it are UNKNOWN; `default_path` is the only path control (E.2 p.125); no effects or MIDI (E.1). Not tested on the device | A test kit or chord set to check the load path before any `.elmulti` work |
| Pitched instrument (multi-sampled notes, round robin, loop points) | MP (instrument); SUB (eight subtracks); SP for a single note by TUNE (p.86: +/-5 octaves) | As `.elmulti` above, or the SP sample folder | Auto Sampler: START, END, SAMPLE EVERY (semitone step), VEL LAYERS, LENGTH, release set by test note (p.73-74) | Number of notes: range divided by SAMPLE EVERY, times velocity layers (p.73-74). The Auto Sampler also writes one `.wav` with all notes in a row for SP (p.74) | None | Medium if sampled from an external synth with the Auto Sampler (needs a MIDI synth, which the user may not have). High if built by hand | Real multi-sampling. The Auto Sampler does it on the Tonverk itself | Round robin in an `.elmulti` is UNKNOWN. Loop points: SP has LSTR and LEND (p.87); MP has only TUNE, VIBR, SPD, FADE (p.88), so loop points inside an MP instrument are UNKNOWN. A pitched sample on SP is simpler | Bass and chord notes at fixed pitch. For a techno bass, one note on SP and TUNE is enough (handbook `#d-bass`) |
| Wavetable WAV (`_wt<size>` suffix, optional `r`) | WF (p.93-94): osc 1 and osc 2, SLOT, POS, SPD, ANIM | CARD: UNKNOWN folder (the manual says "the SD card", p.94; no folder given). Candidate: `User/Single Samples/AI/<date>/wavetables/`, UNCONFIRMED | Filename: `name_wt<N>.wav`, `N` a power of two: 64, 128, 256, 512, 1024, 2048 or 4096 (p.19-20). No suffix means 2048. `r` at the end turns off interpolation (p.20). Up to 64 waves per file; more than 64 gives evenly spaced waves (p.20). Pool of 127 wavetables per project (p.20) | None | Medium: write a resampler that cuts one period into exactly `N` samples, stacks periods, and keeps the file at 48 kHz | Sample-accurate waves; `ANIM` sweeps the wave (p.94); a stack of AI cycles over time makes a morphing timbre | The manual states only the wave size and count rules. Whether a single-cycle file must have a whole cycle with no tail is UNKNOWN (only the size rule is documented). Test on device | Stab and pad sounds (handbook: "Multi Player or Wavefinder" for chords, `#d-chords`). A sustained AI tone, cut to one cycle, is the test |
| MIDI track (note data to external gear) | MIDI machine on tracks 1-12 (p.20, p.97-98). Not a sound source | None on the card. Notes live in the project's patterns (p.20) | Not a file | Up to 16 notes per step (p.20); 16 freely assignable CCs (p.20, p.97-98) | None. AI cannot write MIDI into a Tonverk project: no MIDI file import is in the manual (search: none) | Not feasible today for AI | Keeps a note line on the Tonverk while the sound comes from an external synth | No MIDI file import in the manual. Notes come in only by recording or entering them on the device (AUTO channel, p.76-77) | Plainly: AI cannot help with MIDI tracks now. A possible route is a note-idea generator that outputs notes the user types in, which needs a new tool and approval (not built) |
| Recorder WAV (USB IN, internal source, up to 6:06) | Any SP destination after recording (p.73: only tracks with SP can take the sample) | `USER/RECORDINGS` (p.73) | Named on the naming page (p.73) | Maximum 6:06 minutes with the SAMPLING menu (p.72) | None (no-disk-mode route, not built) | Low: play the AI file from a computer into USB IN, record | No card write, no disk mode, no SD reader needed (p.72-73, 79 for USB AUDIO/MIDI setting) | Passes through the Tonverk's A/D at 48 kHz 24-bit (p.84 lists converters). Bit depth and any loss in the USB path are UNKNOWN; a level check is needed (THR, MON, p.72-73) | Quick audition of a song or loop without touching the card |

## 2. Pool and format facts (VERIFIED)

- Samples: WAV and AIFF of 16, 24 or 32 bit (floating and fixed), and M4A, CAF, FLAC. Preferred rate 48 kHz, mono or stereo. Other rates load but degrade on playback (p.19).
- Samples on a track play 22 dB down, the files are unchanged (p.19). This is the headroom rule behind CLAUDE.md "raise LEV and VOL, not the files".
- Playback is at a maximum of 32-bit float and 48 kHz (p.74).
- Project pool: 1023 samples, 127 wavetables, up to 4 GB of samples in RAM (p.19-20, p.25). Samples are loaded into the project before a track can use them (p.86).
- Wavetables use the same file formats as samples (p.20).
- Warning: deleting or moving a file on the card changes every project that uses it (p.74). The write-protect switch must be OFF to write (p.74). CLAUDE.md cites p.75 for this rule; the bullet is on p.74.

## 3. Card paths in the manual and in use

- Manual: samples are loaded from the card's `User` tree (p.74 says `User/Samples`, which the OS 1.4.1 card does not have).
- Manual: Recorder saves to `USER/RECORDINGS` (p.73). Auto Sampler saves instruments to `USER/MULTI-SAMPLED INSTRUMENTS` (p.74). Projects go to `USER/PROJECTS` (p.34). Presets go to `USER/PRESETS` (p.35).
- In use (CLAUDE.md, CARD): `User/Single Samples`, `User/Drum Sets`, `User/Multi-sampled Instruments`, `User/Recordings`, `User/Downloaded Samples`. Only `Single Samples` and `Drum Sets` have been written by `tvai` (`tvai.py` lines 911-933 and 935-).
- `find_card()` matches exFAT and vendor 1935 (`tvai.py` line 911 onwards). `samples_dir()` accepts `User/Samples` or `User/Single Samples`. It does not accept any other folder name for samples.

## 4. Factory library gap analysis

Sources: the manual (p.28, factory patterns A01 onwards; p.85 credits list the factory library artists), and the user's handbook (`/mnt/Storage/tonverk/tonverk-handbook.html`, read through `docs/handbook-notes-tonverk.md`). The factory sample inventory is UNKNOWN: no copy is on disk and the card is not visible.

| Role | Factory library | User's own card (ElevenLabs downloads) | Handbook role for this | Starting guess (to test, not a finding) |
|---|---|---|---|---|
| Drums (kick, snare, clap, hats, rim) | UNKNOWN (inventory not on disk). The manual does not list drum sets by name; `User/Drum Sets` is a card folder seen earlier (CLAUDE.md), not a manual fact | CARD: `User/Downloaded Samples/AI` (not touched) | T1 to T8 drum roles, handbook section 2 | Covered likely. Do not generate kicks. Generate a dub set only if the factory set lacks a round kick |
| Basslines | UNKNOWN | CARD, UNCONFIRMED | Bass T4 or T8 on Single Player (handbook `#d-bass`) | Covered by TUNE of one note (p.86). AI bass adds little |
| Chords and stabs | UNKNOWN | CARD, UNCONFIRMED | T6 on Multi Player or Wavefinder (handbook) | Likely a gap for Arabic and minor-7th stabs in A minor. Test |
| Textures and atmospheres | UNKNOWN | CARD, UNCONFIRMED | Bed and atmosphere (handbook `#a-layers`, `#a-recipes`) | Candidate gap: long textures for Grainer (see the matrix). Test |
| Evolving pads | UNKNOWN | CARD, UNCONFIRMED | Pad on Grainer (handbook `#a-recipes`) | Candidate gap. The Grainer recipe needs a source with an evolving note (p.92) |
| Vocal phrases | UNKNOWN | CARD, UNCONFIRMED | The handbook has no vocal guidance (handbook notes, section 5) | Candidate gap, and the user's main interest. Test |
| Arabic melodic material (maqam, scale) | UNKNOWN | CARD, UNCONFIRMED | Not in the handbook (handbook notes, section 1) | Candidate gap. Test against the factory chords first |

Rule for the next step: before any AI target is made for a role, the factory inventory for that role must be checked on the card (`find` on `Drum Sets` and `Single Samples`, read-only) and the result put in this table.

## 5. Checks for the user on the real Tonverk (not done by me)

1. Put the Tonverk in USB DISK MODE and tell me. Then run `lsblk` and `find` on the card (read-only) to fill the CARD rows and the factory inventory.
2. Load one `.eldrum` from `User/Drum Sets/AI/AI Dub Kit 1/` on a Subtracks track. Say whether it loads and whether all eight subtracks play. This confirms or breaks the whole `.eldrum` route.
3. Make one small instrument in the Auto Sampler or with `EXPORT` (p.36) and tell me the file names it writes. Those files are the only reference for the `.elmulti` and `.eldrum` formats on the user's firmware (OS 1.4.1).
4. Try one `.sfz` file in the sample browser: is it listed, and does it load? Tell me the folder it was in.
5. Load a `_wt<N>` wavetable on a Wavefinder track: does it play, and does the size match the file name?

## 6. Corrections to the brief and to CLAUDE.md

- The SFZ appendix is on p.125 (Appendix E starts there and runs to p.126), not p.124 as the brief says. The TOC also says 125.
- The Multi Player and Subtracks pages are p.88 and p.88-89, not p.88 alone. Grainer is p.89-92, Wavefinder p.93-94 and MIDI p.97-98.
- The disk-mode steps are p.74 (16.4), and the "do not delete or move" bullet is p.74, not p.75. The USB DISK MODE section 17.1 is p.75.
- The manual's own card path is `User/Samples` (p.74). The OS 1.4.1 card has `User/Single Samples` (CLAUDE.md). `samples_dir()` accepts both.
- The manual's page 74 says "any bit depth and sample rate" (playback at 32-bit float, 48 kHz max). Page 19 says "16/24/32-bit, preferred 48 kHz". Both are consistent.

## 7. Still unread or not checked

- Manual sections not read in full: 6.12 Sample browser (p.25-26) beyond the pool rules; 9 Presets, 9.1.5 Instrument (p.35-36) read only at the EXPORT line; 10 Sequencer (p.38-); the MIDI pages 97-98 read only for the first trig, CC and channel lines.
- Appendix E beyond E.3.3 (p.126-127): the `.sfz` opcode list for loops and velocity was read to E.3.3 only.
- The handbook was used for role names and genre roles only, through `docs/handbook-notes-tonverk.md`, not re-read for the full factory-set mentions.
- No file on the card was read. No `.eldrum` from the factory library was compared, because none is on disk.
- No audio was made or checked. The "Pros" and "Cons" on sound quality are design reasoning, not listening results.
- Wavetable sizes and the single-cycle rule: the manual gives sizes and counts only.

## 8. Hindsight

Four draft documents were ingested in Hindsight, titled "draft: Tonverk file matrix - ...": machines, file formats and pools, recorder, auto sampler and SFZ, and tvai output and card. The factory gap analysis (section 4) was not ingested because it is mostly UNKNOWN or UNCONFIRMED.
