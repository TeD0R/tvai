# Kick detection on the Techno roll references (agent AB)

**Main session follow-up (2026-12-11):** a rule that compares the attack with the 60 ms *before* it (not the tail
after it) passes all three test cases and leaves 3 of 36 flagged (Delicate Senses, Anthrax, Braindance, the three
this report found no kick in). Origin by the half-rise of the fold smoothed over 20 ms; at 5 ms smoothing the walk
back stopped in a ripple trough of the rectified sub (Jehol +98 ms, 5 %). Shipped in `tools/arrangement.py`
(`kick_envelope`, `kick_origin`), JSONs rewritten; details in `docs/findings.md` (2026-12-11). Section 1's
"Midnight Menace: kick_phase 115 ms before the grid" does not hold for the fold: its attack is at +60 ms.


Status: NO FIX SHIPPED. tools/arrangement.py is unchanged from HEAD, and the 36 JSON files in
docs/data/ref-arrangements/ are not rewritten. The 10 flagged references stay flagged. Reason: every rule
change I measured either broke the existing synthetic regression test (tests/check_arrangement.py case 1) or
made a kickless track (Delicate Senses) look like it has a kick. Details below.

## Still to do

- Decide between the two candidate rules (section 4) with the user, or find a third measure.
- If one is chosen: implement it in tools/arrangement.py, make tests/check_arrangement.py pass (case 3 is the
  failing case on HEAD), re-run analyse on all 36, and recheck the cue check (6 of 9 is the floor).
- Braindance, Delicate Senses and Anthrax need a listening check by the user: the low-band measurement says
  no kick at any beat phase for Delicate Senses and Braindance (section 2).

## 1. Cause per flagged track (measured)

Method: Beat This beats (tvai_ref.beat_this), tempo (tvai_ref.tempo), kick phase from tvai.kick_phase
(percussive 30 to 150 Hz fold), and the old per-beat rule (30 to 120 Hz energy, 0 to 50 ms over 120 to 220 ms).
Scratch scripts are in /tmp/claude-1000/-mnt-Storage-tonverk-ai/5c2ce1ce-21f9-4d0f-a892-805acc3c25f2/scratchpad/AB/.

Grid is right on every flagged track. tempo() agrees with the autocorrelation of the 30 to 120 Hz envelope at
ratio 0.97 to 1.01 on 8 of 10 (Braindance, Delicate Senses and Orion show a 0.24 s peak, which is not a beat
period, so no half-time grid is shown). The grid is not half or double time.

| Track | Old kick share | Measured cause |
|---|---|---|
| Queen of Demons | 1 % | Long sub tail: on/off at 120 to 220 ms -0.8 dB, at 250 to 450 ms +4.0 dB. Kick 37 ms late on the grid. |
| Genesis Domain | 22 % | Same tail pattern (on/off 0.5 dB at 120 to 220 ms, 2.9 dB at 250 to 450 ms). Kick 41 ms late. |
| ANNE Heart Rate | 22 % | Same tail pattern (0.4 dB vs 2.6 dB). Kick 45 ms late. |
| JOKESONYOU | 6 % | Same tail pattern (-0.9 dB vs 1.0 dB). Kick 40 ms late. |
| Midnight Menace | 5 % | Kick_phase sits 115 ms before the grid (outside the 0.25 beat limit of the first candidate). Old window misses it. |
| Konduku | 7 % | Kick 20 ms late. Weak 30 to 120 Hz peak (peak/median 1.5). Old on/off near 0 dB. Ambiguous: see section 4. |
| Orion | 18 % | Kick 37 ms late, tail (on/off -0.2 dB vs 2.1 dB at 250 to 450 ms). |
| Anthrax | 33 % | Kick_phase at grid (-2 ms). Breaky: many 4 to 24 bar breaks in the old parts. Share 30 to 39 % under every candidate. |
| Braindance | 38 % | No kick at any of four beat phases (on/off -0.6 to 0.7 dB at 0, 0.25, 0.5, 0.75 beat; on energy flat at -11 to -12 dB). Kick phase -4 ms. Measured absent in the 30 to 120 Hz band. |
| Delicate Senses | 2 % | No kick at any beat phase (on/off -1.9 to 0.9 dB). Kick_phase -198 ms (no clear fold). Measured absent in the 30 to 120 Hz band. |

Summary: 4 to 6 of the 10 are a long-decay kick measured with a 120 to 220 ms reference that sits on its tail,
with the kick 37 to 45 ms after the Beat This beat; 1 (Midnight Menace) is a kick about 0.28 beat off the grid;
2 (Braindance, Delicate Senses) show no kick in the 30 to 120 Hz band at any phase.

Evidence paths: tools/arrangement.py:97 to 110 (old window), tvai.py:412 (kick_phase), tvai_ref.py:126
(beat_this). Measurement output in scratchpad AB/diag2.out.

## 2. Kick origin from kick_phase (measured on all 36)

kick_phase minus the Beat This phase, per reference (ms): most are +10 to +50 (median about +25). Outliers: Midnight
Menace -115, Delicate Senses -198, Unmoved -94, Sonic Rain -27. The late offset is the same on the flagged tracks
that have a tail, so the origin alone is not the fix.

## 3. Candidates tried (per-bar kick share %, old -> candidate)

Kick share is the fraction of bars with kick presence (the reliability() number). Old values from the committed JSON.

| Track | Old | A: origin from kick_phase, old window | B: origin + window 0.6 to 0.9 beat | C: origin + min of the two windows |
|---|---|---|---|---|
| ANNE Heart Rate | 22 | 25 | 72 | 75 |
| JOKESONYOU | 6 | 5 | 67 | 69 |
| Konduku | 7 | 7 | 85 | 85 |
| Midnight Menace | 5 | 4 | 85 | 83 |
| Genesis Domain | 22 | 28 | 73 | 89 |
| Queen of Demons | 1 | 8 | 77 | 78 |
| Orion | 18 | 20 | 64 | 19 |
| Braindance | 38 | 33 | 15 | 35 |
| Delicate Senses | 2 | 10 | 8 | 79 (wrong, see below) |
| Anthrax | 33 | 32 | 36 | 39 |

Shares for the 26 that were fine under B (all stay at or above 40 %): A.Morgan 92, A.Paul 89, ANNE Gentle Loop 84,
Bliss Carousel 74, Die Maschine 84, Marcal 90, Phil Berg 93, Planetary Assault 94, SERA J Ceiling 74, SERA J Echo
77, Night Sentinel 84, Two Letters 95, Unmoved 93, Fool's Ovation 92, Planet Lonely 94, SERA J Unmanned 77, Arma
77, Sonic Rain 71, Banyan 68, Dance of Tandava 59, Jehol 87, Nacre 91, Sky Dancer 80, Swamp Spirit 84, Boris Brejcha
85, Karish 49 (old 57). Old values for these are in docs/data/ref-arrangements/*.json.

Why neither B nor C can ship:
- B (window 0.6 to 0.9 beat, origin from kick_phase when it improves the median): clears 7 of 10 and leaves
  Delicate Senses at 8 %, but tests/check_arrangement.py case 1 fails (groove kick 1.2 to 1.7 dB against a 1.5 dB
  threshold, because the synthetic offbeat bass falls in the 0.6 to 0.9 beat window). Offbeat bass in real
  references does the same (Sonic Rain 87 to 71, Karish 57 to 49, Wormhole 90 to 85).
- C (quieter of the 120 to 220 ms and 0.6 to 0.9 beat windows): passes all three test cases, but it clears
  Delicate Senses (79 % with a 3 dB floor, 88 % with 1.5 dB). The minimum of two noisy means is biased low, so the
  ratio is biased high. A kickless track therefore gets a kick at about 3.5 dB, the same level as Konduku
  (median 3.4 dB, p75 4.3 dB on the raw per-bar values). Konduku's 85 % is probably this bias too.
- Averaging the two windows (rule D) clears almost nothing (Queen 68, Genesis 84, ANNE 46, JOKESONYOU 9).

## 4. Regression test added (tests/check_arrangement.py, case 3)

Synthetic 128 BPM, 24 bars, 40 Hz sub kick with an 0.8 s decay, kick 40 ms after the grid, no bass. Requirement:
kick in at least 80 % of bars and bpm within 0.5. HEAD result: kick in 0 % of bars, so case 3 FAILS on the current
code (which is the old code). Case 1 and case 2 pass on HEAD.

Output on HEAD (python3 tests/check_arrangement.py):
  PASS 1 analyse
  FAIL 3 analyse late kick: kick in 0% of bars, bpm 128.0
  PASS 2 suggest
  2 of 3 PASS; failed: 3 analyse late kick

Candidate C passes all three cases; candidate B fails case 1. Only C was run with case 3 in place.

## 5. Cue check (Nacre and Swamp Spirit)

Cues from ~/Music/dee-jay/data/scan.jsonl (read only), converted to bars from first_downbeat_s and bpm.
HEAD JSON: 6 of 9 within 2 bars (Nacre 51+ 77- 89+ 121- 129+; Swamp Spirit 33+ 49+ 137+ 145-). Candidate B's parts:
same 6 of 9. Floor kept.

## 6. Hindsight

mcp__hindsight__hindsight_ingest_document returned ECONNREFUSED 127.0.0.1:8890 (twice, plus sync status).
Nothing was recorded there. Hindsight is unavailable.

## 7. Found, not fixed

- Braindance, Delicate Senses: no kick in the 30 to 120 Hz band at any beat phase. Not confirmed by ear.
- Anthrax: 33 % old, 30 to 39 % under every candidate. Not confirmed.
- The offbeat-bass collision with the 0.6 to 0.9 beat window (candidate B) needs a bass-aware reference, not a
  later window.
- Commit 227a66e ("wip: agent AB kick detection report, in progress") is not mine. It holds an earlier version of
  this file; the working tree has the version above. Not amended.
