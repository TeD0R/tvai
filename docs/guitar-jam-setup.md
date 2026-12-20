# Guitar jam: what to set by hand on the Tonverk (124 TECHNO GUITAR)

Do this once, before the day. No guitar needed: a phone playing music into IN A is enough to test.
Button names and page numbers: OS 1.4.1 manual; a name may look slightly different on 1.5.x. The numbers for BUS 1
are starting points, not measured with a guitar.

## 1. Load and listen

1. **Save what is open now**, if you changed anything ([FUNC] + [SETTINGS]): LOAD replaces it (p. 33).
2. [FUNC] + [PRESET], PROJECT, LOAD, `124 TECHNO GUITAR`. Press [PLAY].
3. You should hear kick, rumble, hats, clap and bass. Two quick extra kicks come once every four bars. If they come in
   **every** bar, tell me: then I read the FILL setting the wrong way round.
4. Hold [FILL]: the extra kicks now come in every bar, with a snare.
5. The bass was muted in your AQUATIC SUBSPACE, so this mix is new: turn track 6 down if it is too loud.

## 2. Guitar input (track 16)

1. Speakers down. Guitar straight into **IN A** (or the Xone:96, see the last section).
2. [SETTINGS], AUDIO ROUTING: EXT AUDIO IN = **PATTERN**. Turn EXT INPUT GAIN up until your hardest strum is just
   still clean (p. 77).
3. [TRK] + [TRIG 16], then [SRC]. IN A level is at 50: leave it. IN B: **0**. ROUT of A: **BUS 1** (p. 70); it
   is on MIX AB now.

## 3. BUS 1, the guitar's effects (track 9)

1. [TRK] + [TRIG 9], then [FUNC] + [SRC]: choose **SHAPE**, [YES]. It seems to be on MIDI now, which hides the tone
   controls.
2. [FLTR]: LO.G about **-20** (less boom), HI.G about **+20** (brings back some of the brightness a guitar loses
   without an amp) (p. 96).
3. [FUNC] + [FX]: first effect **COMPRESSOR**, second effect **SATURATOR DELAY**, [YES] after each.
4. [FX], page 2, Compressor: SCS **TRK1**, THR **29**, RAT **4.00**, ATK **3**, REL **44**, MIX **90**. The guitar now
   breathes with the kick. These are the values of your own BUS 2 compressor, a little gentler. MIX starts at 0: without
   turning it up, nothing happens.
5. [FX], page 3, Saturator Delay: TIME **24** (an echo of a dotted 8th), FDBK **30**, MIX **35**.
6. [FX], page 1: SND3 about **20** for a little reverb. Leave SND2 at 0: Send 2 is muted in this project.

## 4. Track 7, for a recorded chord

Track 7 still has the settings of an old sound (tuned down 6 semitones, slow fade-in). Clear it first:

1. [TRK] + [PLAY] with track 7 selected ([TRK] + [TRIG 7]): resets the preset (p. 46). This cannot be undone, which is
   fine here.
2. [FUNC] + [SRC]: **SINGLE PLAYER**, [YES]. Only this machine accepts a recording (p. 73).
3. [FUNC] + [FX]: both effects **BYPASS**.
4. Check: [SRC] TUNE **0**, [AMP] ATK **0**. Set the track level to about **90**: it is at the maximum now, and a
   recording made loud with [UP] would jump out.

Test it: [SAMPLING], RECORDER, SRC = BUS.1, THR just above the noise, [YES] to arm, play one sound, [YES] to stop. Trim,
[UP] to make it loud, [YES], give it a name, [YES], then press [TRACK 7]. Put a trig on step 1 of track 7: the chord plays
once a bar, always in time. For a recorded four-bar loop, set the length of track 7 to 64 steps ([FUNC] + [PAGE], p. 43)
and keep only the trig on step 1. Making a track longer can copy its trigs to the new bars, so clear steps 17, 33 and
49.

## 5. Save

If a guitar is at hand, let the open A string ring over the beat: the bass should sound in tune with it. If not, tell me.

[FUNC] + [SETTINGS] saves the project. Then put the card back in the reader (or turn on USB DISK MODE) and tell me: I
back it up and build `103 NU METAL GUITAR` from your save, so you do all this only once.

## With the Xone:96

Follow "Way A" in `docs/guitar-jam-plan.md`, section 4: guitar into RTN A with the switch on Hi-Z, MST 2 left into IN A.
Everything above stays the same; only lower EXT INPUT GAIN again and set HI.G back to 0, because the Xone does the work of
an amp. Do not plug the Tonverk back into the Xone in this set-up: it makes a feedback loop.
