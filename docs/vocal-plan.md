# Vocal plan: how an AI a cappella goes into a Tonverk project (2026-11-01)

Sources, each checked against its text by the main session: `docs/data/agent-G-vocal-stems.md` (measurements of the two existing vocal stems), `docs/data/agent-H-vocal-device.md` (what the device offers, manual OS 1.4.1 and handbook), `docs/data/agent-I-acestep-acapella.md` (what ACE-Step can generate), `docs/data/agent-E-manual-params.md` (track types and sidechain). Manual line numbers refer to `references/manual/tonverk-manual-os1.4.1.txt`.

## What limits the choice

- The Tonverk has no time-stretch: a phrase must already be at the project tempo. TUNE changes pitch and speed together.
- A Single Player sample in FORWARD mode plays once per trig (4714 to 4725). With ENVELOPE MODE AHD and a fixed HOLD, the trig length is ignored, so a long phrase plays out (3249 to 3268).
- SAMPLE SLOT can be locked per trig, so one track can play many phrase files (4745 to 4749). Pool: 1023 samples, 4 GB per project (1054, 1381).
- Patterns in our projects are 16 steps. A 2 to 4 bar phrase therefore needs either a longer track length on the vocal track (PER TRACK mode, 10.9) or one trig every N passes. A trig every bar would restart the phrase.
- Sidechain (SCS) exists only on compressors on bus and mix tracks. A bus compressor can listen to BUS IN 1 to 4 (5661 to 5676), so the music bus can duck under the vocal bus.
- Reverbs cannot be inserts on tracks 1 to 8 (handbook p. 100); vocal reverb goes through a send.

## Options

| Option | How | Pros | Cons |
|---|---|---|---|
| A. Phrase one-shots from the existing stems | `tvai` stretches each stem to 128 BPM with Rubber Band (ratios 1.04031 and 1.04918; pitch moved under 2 cents on the tests), cuts phrases on the bar grid with their pickup, pads them to whole bars, and writes mono 48 kHz files. One Single Player vocal track, FORWARD, AHD with a fixed HOLD, track length 32 or 64 steps, one trig per phrase with a sample lock | No generation; 48 phrases measured already, about 88% of sung time on A minor notes; full control over where each phrase falls | The stems carry some separator bleed; phrases were sung for a 122 to 123 BPM deep house song, not for this track; the tonic is weak (fits D minor and E minor about as well) |
| B. New a cappella over our own backing (ACE-Step `lego`, track `vocals`) | Render a rough 128 BPM backing offline from the same card samples, run `lego` on the base model with the backing as source audio, then treat the result as in A | Sung for this track, key and length; base model already on disk | Not tried: the docs disagree on whether lego returns the vocal alone or a mix; base takes about 50 steps (slow on 8 GB); BPM still drifts and needs a check and stretch. Generates a vocal, so only when you ask |
| C. Grainer pad from held notes | Load a held note (2 to 3.7 s in the stems) on a Grainer track, MODE OSC, low SCAN, long release (manual example 5089 to 5100) | Turns the voice into a sustained, tonal texture; hides bleed; works in breaks | Not words; a texture role, not a lead |
| D. Whole section on one trig | A 16 to 32 bar vocal file triggered once | Least writing | Breaks on any pattern change or reset; what a FORWARD voice does across a pattern change is not stated in the manual |
| E. Resample on the device | Play the vocal through the sends and record MAIN with the Recorder (max 6:06), then assign to a Single Player track (3981 to 4066) | Bakes the reverb and delay in; frees the send tracks | Manual step on the device; recordings only go to Single Player tracks |

## Recommendation

1. **A first**, with C as an optional second layer in breaks. It needs no generation and uses what we have.
2. **B as an experiment** when you ask for a new vocal: one short `lego` test, measured (vocal alone or mix, BPM, key) before it goes into a project.
3. D is not used. E stays a manual option for you.

## Routing proposal (fits your four-bus rule)

| Bus or track | Purpose |
|---|---|
| T1 | kick alone (sidechain source for every bus) |
| BUS 1 | percussion Subtracks glue |
| BUS 2 | bass, compressor with SCS TRK1 (the kick ducks the bass) |
| BUS 3 | music (chord, pad, texture), compressor with SCS BUS IN 4 (the vocal ducks the music a little) |
| BUS 4 | vocal, insert EQ or filter only |
| T13 SND1 | reverb (vocal and claps) |
| T14 SND2 | delay (vocal throws) |
| T15 SND3 | spare, or a second reverb for the rumble if used |
| T16 MIX | compressor in the mix FX slot (your default) |

## Work before the first vocal project

1. `tvai vocal-chops <vocal stem> --bpm 128 --key Am`: stretch, cut phrases on the bar grid, pad to whole bars, master to the one-shot level, name `128_Am_vox_<song>_pNN_<L>b.wav`, list them in the library. Push to `User/Single Samples/AI/vocals/`. You listen to the phrases first and pick.
2. Decode from one device-made project: a sample lock on a trig, the vocal track's own length (PER TRACK), ENVELOPE MODE AHD with a HOLD value, a send level, a bus assignment and a compressor SCS setting. Agent F's parameter map may already cover part of this.
3. Then write the project: vocal on a Single Player track, one trig per phrase with sample locks, routed as above.

## Open, checked only by ear or on the device

- Whether the stretched phrases sound natural (Rubber Band `-3` once dulled 1 to 4 kHz on loops).
- Separator bleed in the phrases.
- How a long FORWARD voice behaves at a pattern change or reset (not stated in the manual).
