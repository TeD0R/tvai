# Saved scale: ARABIAN DREAMS advox-sft_02, 1:18 to 1:33 (user, 2026-11-05)

The user asked to keep the scale of this passage for future songs ("fire"). Source: `out/raw/advox-best/122_Gm_advox-sft_02_full.wav` (mastered by `prep song`, bar 1 = file start, 122 BPM). Saved next to it (git-ignored): `chorus_1m18-1m33_mix.wav`, `chorus_1m18-1m33_lead-other-stem.wav`, `chorus_1m18-1m33_bass-stem.wav` and `chorus_1m18-1m33_lead.mid` (the lead line below, 122 BPM, 1/16 grid).

## What plays there

- The voice is silent from 1:16 to 1:46 (BS-RoFormer vocal stem under -90 dB). The passage is the instrumental hook: one lead instrument (htdemucs "other" stem, D4 to F#4 range, median 296 Hz) over a bass that stays on D the whole time (100 % of bass frames).
- So the "chorus scale" is the lead's scale over a D pedal.

## The scale

Hijaz on D (Maqam Hijaz, D Phrygian dominant, the fifth mode of G harmonic minor), as the ARABIAN DREAMS caption asked (`docs/arabian-dreams-plan.md` D1, D8):

| Note | Interval over D | Share of lead frames | Measured |
|---|---|---|---|
| D | 1 | about 19 % | tonic, return point of every figure |
| Eb | b2 | about 7 % | +113 cents over D |
| E | 2 | about 21 % | +220 cents; a passing note, outside Hijaz |
| F# | 3 | about 10 % | +395 cents; the augmented second Eb to F# |
| Bb | b6 | about 7 % | +790 cents |
| C | b7 | about 33 % | +1000 cents |

G and A (Hijaz's 4th and 5th) are almost absent from the lead here (under 1 %). The whole lead sits about 10 cents sharp of 12-TET, so all steps are read from its own D. No quarter tones: the steps are 12-TET, which the Tonverk plays as is.

## The line (quantised, bars of the mastered file)

- Bars 40 to 43, lower figure: D (pickup), then per bar `Eb D F# D` (Eb on step 3, D on 6, F# held 4 steps on 9, D on 13), with an E grace on step 1 in bars 43 and 44. It circles the tonic and leaps the augmented second.
- Bars 44 to 48, answer a whole tone lower: per bar `Bb C C E C` (Bb on step 1, C on 3 and 6, E held on 9, C on 13), so it hangs on the flat 7th and touches E, the 9th over the D bass.
- Note lengths are 1/16 to 1/4; the longest single note is 0.73 s. The figure repeats each bar (orphic repetition) with small changes.
- The tracker timing drifts by up to a 1/16 in bars 46 to 48; check the MIDI against the clip before using it on the device.

## How to reuse it

- ACE-Step: keyscale `"G minor"` and the caption words of the advox run: "Maqam Hijaz on D (D, E-flat, F-sharp, G, A, B-flat, C) over a D drone", "Deep rolling sub bass on D", "oud riff, breathy ney flute". sft model, LM caption rewrite left on (no `--own-caption`), as the take was made (`docs/ai-sound-and-mix-research.md` section 8).
- Tonverk: bass and drone on D (D1 37 Hz, D2 73 Hz), lead line from `chorus_1m18-1m33_lead.mid` or retyped from the bar list above; stab Cm9 (C Eb G Bb D) fits the scale (`docs/arabian-dreams-plan.md` D2). Keep pads without an F (it clashes with the F#).
- Gate for new takes (vocal or lead stem, `tools/research/pitch_profile.py ... mono`): D first or second; Eb and F# each at least 5 %; at least 85 % of frames inside D Eb E F# G A Bb C.

Measured with `tools/research/pitch_profile.py` (mono and poly) and a 10-cent histogram of the lead stem's f0 (autocorrelation, 200 to 900 Hz), 2026-11-05.
