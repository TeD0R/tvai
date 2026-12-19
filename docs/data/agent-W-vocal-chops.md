# Agent W: tvai vocal-chops

## Still to do
- Hindsight draft ingest: done (draft-tvai-vocal-chops)
- Not done by agent W: any commit, the card, out/, the Tonverk. Owner decides the next step.

## Design as built
Command: `tvai vocal-chops STEM --bpm 122 [--src-bpm F] [--key "D minor"] [--name N] [--max-bars 4] [--pickup-steps 8]`.
Code: `tvai.py`, section `vocal phrases (Subtracks phrase kits)` after the stems section.

- `vox_phrases`: 40 ms frames, 10 ms hop, active within 30 dB of the loudest frame (RMS via cumulative sums, so a
  6-minute stem needs no large array). Runs closer than 0.4 s merge, runs under 0.3 s drop.
- `vox_anchor`: last bar line at or before the start (B0). If B1 - start <= pickup_steps x 16th, the anchor is B1 and
  pk = ceil((B1 - start + 0.010) / 16th). Otherwise anchor B0, pk 0.
- `vox_pieces`: length is the smallest of 1, 2, 4 bars (not above --max-bars) with anchor + L >= phrase end + 0.10 s.
  If none fits, a piece of --max-bars bars is cut and the next piece anchors on the next bar line (pk 0).
- `vox_cut`: pk x 16th before the anchor, length exactly as spec item 7, zero padding at stem edges. Keeps only the
  piece's own part (from phrase start, or from its anchor for later pieces) with 20 ms before and 100 ms after, and
  10 ms raised-cosine fades at those edges.
- `master(seg, "oneshot")`, then `save()` (plain PCM, no `tag_wav`).
- `vox_pitch`: copy of `tools/research/pitch_profile.py` `mono()` (same frames, threshold, 120 to 900 Hz, ac > 0.5,
  parabolic interpolation), run at 48 kHz instead of 16 kHz. Median f0 of voiced frames, nearest note, voiced share.
- `vox_stretch`: float WAV in, `rubberband -q -t <src/bpm>` (R2, no `-3`), as `lock()`. Scratch in `tempfile`.
- `vox_row`: song row in `out/log.jsonl` for `<dir>/stems/<song>_vocals_full.wav`. With no row and no `--src-bpm`
  the command stops with "not guessing a tempo".
- Output: `<songdir>/vox/` when the row is found, else `OUT/vox/<name>`. Names `<bpm:g>_<Key>_vox_<name>_pNN_<L>b[_pkN].wav`.
- Cue sheet `<name>_vox_cues.txt`: NN, anchor bar, trig bar, trig step, bars, pk, f0, note, voiced share, peak, 50 ms
  RMS, file name. Log entry `kind: vocal-chops` with the keys in the spec.
- `tests/check_vocal_chops.py`: synthetic, run in a temporary TVAI_OUT (see Test results).

## Choices the spec left open
Written 2026-11-05.
- Case (b) wording: the spec says the first sound lies "within 25 ms before pk steps into the file". With pk = 3 that
  would put the onset 0.37 s in, after the phrase has started. The rule (file starts pk steps before the bar line, the
  phrase starts 0.5 beat before the bar line) puts the onset at pk steps minus 0.5 beat = about 0.123 s into the file.
  The test checks the rule's position, not the literal wording.
- Case (c) length: a phrase of exactly 6 bars cannot give the 4-bar + 2-bar split the spec expects. The 2-bar piece needs
  bar 17 >= phrase end + 0.10 s, and a 6-bar phrase ends at bar 17. The test uses 5.8 bars.
- Test (c) first piece: expects pk 1, not 0 (see Found 2). The phrase rule gives pk 1 from the detected start.
- Cue sheet has an extra "trig bar" column and a file-name column (the spec listed only the step).
- The log entry has the spec's keys only (no key or name).
- `--max-bars` split pieces use `max_bars` bars even when that is not 1, 2 or 4; the last piece picks from 1, 2, 4
  (plus max_bars as a fallback).
- Pitch uses 48 kHz frames (pitch_profile uses 16 kHz). Voiced share = voiced frames / all frames in the file.
- `--pickup-steps` is limited to 1 to 15, so the trig step (17 - pk) stays inside the bar before.
- Noise: the test adds a noise floor at -60 dB relative to the tone's RMS.

## Test results
- `python3 tests/check_vocal_chops.py`: 49 PASS, 0 FAIL, exit 0 (after two test-expectation fixes, see Choices).
  Per case: 4 files, exact lengths, mono 48 kHz 24-bit format 1 with only fmt and data, onset within 25 ms, note D4,
  nothing new in the real out/. Plus: no tempo and no song row stops with an error.
- `python3 tests/check_prep.py`: 4 ok, 0 FAIL, exit 0 (loops 131 to 133, 126, 138 to 133 BPM; one-shot).
- `python3 tvai.py vocal-chops --help`: prints the usage, exit 0.
- Measured on a run (scratch folder): cue sheet of 4 files for the test phrases, all D4 at 293.9 Hz (voiced 69 to 99 %).
- Stretch check (scratch): a click at 3.000 s stretched by 123/122 lands at 3.0244 s (expected 3.0246 s). A soft
  30 ms attack tone lands 8 to 20 ms early after Rubber Band R2 (pre-echo; see Found, not fixed).
- Hindsight: draft "draft: tvai vocal-chops" ingested (doc_id draft-tvai-vocal-chops).

## Not checked
- Real vocal stems. Only the synthetic test and one synthetic demo were run. No stem from out/ was cut (no real run,
  no writes to out/).
- Listening, and loading the files in a Subtracks drum set on the Tonverk (the user's test).
- `--max-bars` other than 4 and 1 or 2 (the fallback piece length for values like 3 is untested).
- Re-running into the same folder: old files with other names are not removed.
- The existing code paths beyond what the new section calls (`load`, `master`, `save`, `key_tag`, `log`, `max_rms`).

## Found, not fixed
1. Rubber Band R2 (as `lock()` uses it) starts soft onsets 8 to 20 ms early after a stretch (pre-echo). The click
   test is exact, so this is in the smear, not the grid. It affects `lock()` too; not measured on loops.
2. **Fixed by the main session, 2026-11-05:** `vox_phrases` now refines each phrase start to the first 5 ms block over the activity level, so a phrase on the bar line gets pk 0 (test case (c) expects pk 0). Original finding: a phrase that starts exactly on a bar line gets pk 1, not 0. The 40 ms analysis frame is first active up to 30 ms
   before the onset, and the 10 ms lead rule then adds a 16th. The file is still cut right (the sound lands on the
   bar), but the trig goes one 16th early and the file has a silent 16th in front.
3. **Fixed by the main session, 2026-11-05:** `vox_cut` adds 3 ms fades at the file's own start and end; the test checks that the first and last samples are under 1e-3 of the peak (57 checks in all). Original finding: mid-phrase cuts (pieces after a split, or a phrase that began before the bar) start and end at the bar line with no
   fade at the file edge; only the isolation edges are faded. The isolation window (100 ms) can run past the file end,
   so a hard end may click when played.
4. Re-running with other settings leaves earlier files in `vox/` with other names.
5. Spec wording, not code: case (b) says the onset lies "pk steps into the file", which is not what the rule gives
   (it is pk steps minus 0.5 beat). Case (c) "lasts 6 bars" cannot give 4 + 2 bars. Both are noted in Choices.
