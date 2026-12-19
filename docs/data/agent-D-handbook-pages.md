# Tonverk handbook: track pages (TRIG, SRC, FLTR, AMP, MOD) per role, and buses, sends, mix

Source: `docs/handbook/tonverk-handbook.html` (converted to text for reading; quotes are from that text).
Status: sections are marked verified when read against the handbook text. The unread list at the end says what was not read.

## Kick (verified)

Handbook section: `## Kick` (the "Kick" chapter, not the "All drums" list entry). Sub-sections cited below.

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG 1 | Steps | 1, 5, 9, 13 (four on the floor) | the default and reference every other lane is measured against | Kick > Four on the floor |
| TRIG 1 | VEL | 118, same on every hit | an accent on a kick reads as a mistake | Kick > Build it in order > Start clean |
| TRIG 1 | PROB | 100 | the kick is the one thing that never skips | Kick > Build it in order > Start clean |
| TRIG 1 | RTRG | OFF | single hits; lock it on one trig for a roll | Kick > Build it in order > Start clean |
| TRIG 1 | COND | none | every trig plays every pass | Kick > Build it in order > Start clean |
| TRIG 1 | µTime, swing | 0, never touched | the kick is the clock everything else is timed against | Kick (intro table) and Kick > Watch out |
| TRIG 2 | PORT | OFF | a glide only works in MONO or MONO LEG; a drum should land on its pitch | Kick > Build it in order > Start clean |
| SRC | STRT | just past the silence at the head of the sample | removes dead air so the kick lands on the beat | Kick > Build it in order > Start and pitch |
| SRC | TUNE | the track's root note | the body must sit on the bassline root; TUNE moves pitch in semitones | Kick > Build it in order > Start and pitch |
| TRIG | NOTE | leave alone | NOTE also moves pitch, so tuning with both moves it twice | Kick > Build it in order > Start and pitch |
| AMP | ENVELOPE MODE | AHD | every hit the same length; LEN is ignored in AHD with a fixed HOLD | Kick > Build it in order > Set the length |
| AMP | ATK | 0 | any attack makes the kick sound late | Kick > Build it in order > Set the length |
| AMP | HOLD | 0 | raise only for a flat-topped boom | Kick > Build it in order > Set the length |
| AMP | DEC | 40 for tool; 65 for dub | DEC sets the tail; 65 so the tail sings | Kick > Build it in order > Set the length |
| AMP | SUS | 0 | ADSR only; a drum has nothing to hold | Kick > Build it in order > Set the length |
| AMP | REL | 40 | ADSR only; same as DEC so a short LEN does not cut the hit off | Kick > Build it in order > Set the length |
| AMP | PAN | 0 | dead centre | Kick > Build it in order > Set the length |
| AMP | VOL | 108 | leaves room above it | Kick > Build it in order > Set the length |
| FLTR 1 | TYPE | low-pass | the low-pass end of the morph | Kick > Build it in order > Put the click on |
| FLTR 1 | FREQ | 100 | nearly open; the filter is for the sweep, not to darken | Kick > Build it in order > Put the click on |
| FLTR 1 | RESO | 0 | more and the cutoff whistles | Kick > Build it in order > Put the click on |
| FLTR 1 | ENV | +20 | positive lifts the cutoff above FREQ; at 0 the filter rows do nothing | Kick > Build it in order > Put the click on |
| FLTR 1 | ATK | 0 | or the sweep arrives after the hit | Kick > Build it in order > Put the click on |
| FLTR 1 | DEC | 16 | the sweep itself, the click | Kick > Build it in order > Put the click on |
| FLTR 1 | SUS, REL | 0 | falls back to FREQ and stays there | Kick > Build it in order > Put the click on |
| FLTR 2 | DEL | 0 | above 0 the click lands after the hit | Kick > Build it in order > Put the click on |
| FLTR 2 | RSET | ON | restarts the sweep on every kick, so every hit matches | Kick > Build it in order > Put the click on |
| FLTR 2 | BASE | just off 0, raised only until the room stops booming | with WDTH 127 it is a plain high-pass | Kick > Build it in order > Clean the bottom |
| FLTR 2 | WDTH | 127 | lower narrows it into a band-pass and the kick goes hollow | Kick > Build it in order > Clean the bottom |
| FLTR 2 | SPRD | 0 | a kick stays in the middle | Kick > Build it in order > Clean the bottom |
| FLTR 2 | KEY.T | 0 | NOTE does not move the cutoff | Kick > Build it in order > Clean the bottom |
| FX 1 | Dirtshaper | DRV 15, RECT 0, HPF 3, LPF 95, NOIS 0, N.FRQ 28, N.RES 0, MIX 70 | weight and grit without raising the peak; RECT above 0 adds an octave-up fuzz | Kick > Build it in order > Add weight |
| FX 2 | Compressor | THR 45, ATK 25, REL 30, MUP 6, RAT 4.00, MIX 100 | the slow attack lets the click through before it grabs the body | Kick > Build it in order > Add weight |
| AMP | OVER | 20 | harmonics for small speakers, before adding level | Kick > Build it in order > Add weight |
| ROUTING | ROUT | MIX AB | never a bus, so no bus compressor can duck it | Kick > Build it in order > Start clean; Kick > Why it is built this way |

Notes from the same section:
- Kick is built alone first, with its mutes on everything else (Kick > Build it in order > Start clean).
- Inserts: FX1 Dirtshaper and FX2 Compressor are loaded with MIX 0 until the step that uses them.
- Its own compressor has no sidechain, because SCS only exists on Bus and Mix tracks (Kick > Why it is built this way).
- Playback is 22 dB down for headroom; a quiet-looking kick is normal (Kick > Watch out, p. 19).
- Kick is its own track, always: T1 Single Player to MIX AB (Kick > Lives on, Shares with).

Gaps in this section: no MOD-page advice for the kick. The kick chapter names no LFO or mod envelope. Velocity alone is used. Sample choice is the user's (the chapter says the sound decides the style, "short and dry is a DJ tool, long and tuned is dub").

Quote (one line): "Techno's clock. It carries most of the low end, and every other hit on the sheet is timed against it."


## Rumble (kick treatment on Bus 1, verified)

Handbook section: `## Rumble` (the "Rumble" chapter; the bus chain is also in `### The rumble bus` and `## Six reference chains`). The handbook calls it "not a drum but a treatment": a lower copy of the kick into a long reverb, ducked by a compressor listening to the kick.

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (T2) | Steps | 1, 5, 9, 13, with the kick | plays with the kick so its dry hit hides under it | Rumble > On the beats |
| TRIG (T2) | VEL | 100 | under the kick's 118, so the kick stays the louder hit | Rumble > Build it in order > Start clean |
| TRIG (T2) | PROB | 100 | every kick gets its cloud | Rumble > Build it in order > Start clean |
| TRIG (T2) | RTRG, COND | OFF, none | single hits; no variation needed | Rumble > Build it in order > Start clean |
| TRIG (T2) | µTime | 0 | leave it at 0 | Rumble (intro table) |
| ROUTING (T2) | ROUT | BUS 1 | the rumble's reverb and pump live on Bus 1 | Rumble > Start clean; Rumble > Lives on |
| SRC (T2) | TUNE | -5 (or -7 if it fights the bassline, or the track's root) | a lower body under the kick; NOTE stays as the kick's | Rumble > Drop the pitch; Rumble > Sounds wrong? |
| AMP (T2) | ENVELOPE MODE | AHD | every hit the same length | Rumble > Drop the pitch |
| AMP (T2) | ATK, HOLD, SUS | 0, 0, 0 | the kick covers the front; the decay does the work | Rumble > Drop the pitch |
| AMP (T2) | DEC, REL | 100, 100 | long enough to feed the reverb | Rumble > Drop the pitch |
| AMP (T2) | OVER | 0 (about 20 only if it vanishes on phone speakers) | grit is added later if needed | Rumble > Drop the pitch; Rumble > Sounds wrong? |
| FLTR 1 (T2) | TYPE | low-pass, all the way to the low-pass end | a dark thump with no click | Rumble > Take the click off |
| FLTR 1 (T2) | FREQ | 45 (lower if a click remains) | removes the click | Rumble > Take the click off |
| FLTR 1 (T2) | RESO | 0 | a resonance becomes a whistle once the reverb stretches it | Rumble > Take the click off |
| FLTR 1 (T2) | ENV | 0 | the reverb would smear the filter envelope anyway | Rumble > Take the click off |
| FLTR 2 (T2) | WDTH | 127, always | at 127 the filter is a plain high-pass; lower gives a hollow band-pass | Rumble > Fit it under the kick |
| FLTR 2 (T2) | BASE | 0, raised slowly only if the kick sounds small | stop when its weight comes back | Rumble > Fit it under the kick |
| FLTR 2 (T2) | SPRD, KEY.T | 0, 0 | the low end stays the same on both sides; NOTE does not move the cutoff | Rumble > Fit it under the kick |
| FX 1 (Bus 1) | Supervoid Reverb: MIX | 127 | all wet; anything lower lets the dry hit through as a second kick | Rumble > Make the cloud |
| FX 1 (Bus 1) | DEC | 95 | long: the tail must reach the next kick | Rumble > Make the cloud |
| FX 1 (Bus 1) | FREQ, GAIN | 45, 40 | where the damping starts; lower GAIN is darker | Rumble > Make the cloud |
| FX 1 (Bus 1) | HPF, LPF | 35, 70 | trims the deepest sub and the top on the way in | Rumble > Make the cloud |
| FX 2 (Bus 1) | Compressor: SCS | TRK1 | listen to the kick, not the rumble | Rumble > Make it breathe |
| FX 2 (Bus 1) | SCF | -40 | negative is a low-pass, so it reacts to the kick's bass | Rumble > Make it breathe |
| FX 2 (Bus 1) | THR, RAT | 30 (lower ducks harder), 6.00 | the duck | Rumble > Make it breathe |
| FX 2 (Bus 1) | ATK, REL | 2, 35 | fast so the duck lands with the kick; REL about one step | Rumble > Make it breathe |
| FX 2 (Bus 1) | MUP, MIX | 8, 127 | makeup gain; fully compressed | Rumble > Make it breathe |
| Bus 1 | Level | up until felt more than heard, then back a notch | the rumble is a fill, not a second kick | Rumble > Fit it under the kick |

Other points from the section:
- Bus 1 has two insert slots only; the handbook gives no third effect for it (Rumble > Watch out).
- Reverbs cannot be inserts on tracks 1 to 8; they live on buses, sends and the mix track (Rumble > Why it is built this way).
- The compressor needs a bus: a send cannot pump, because SCS only exists on Bus and Mix tracks (Rumble > Why it is built this way).
- A bus routes only to MIX AB or the outputs, never to another bus (Rumble > Why it is built this way).
- "Swap it for" when the track has no bus: a longer kick decay and a little SND3; the pump is lost (Rumble > Swap it for).
- The handbook's pattern options: On the beats (start here), Offbeat 16ths, Offbeat 8ths, One hit long tail, Continuous pulse (Rumble > On the beats and following).
- MOD page: no advice in this section.

Quote (one line): "Not a drum but a treatment. A lower copy of the kick plays with the kick, straight into a long reverb."

## Clap (verified)

Handbook section: `## Clap` (lane S1 of the T4 Subtracks track; optional second clap on S8).

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (S1) | Steps | 5 and 13 (beats two and four) | the backbeat | Clap > Build it in order > Start clean, and set up the kit |
| TRIG (S1) | VEL | 110 (110 to 115 in the handbook's table) | second loudest thing in the pattern after the kick | Clap > Length and pan; Clap (intro table) |
| TRIG (S1) | µTime | 0 to +8.3% (dub and funk setting); -4.2% (warehouse "pushed") | a few ms late loosens a stiff groove; early is urgent | Clap > Dragged; Clap > Pushed; Clap > Place it |
| TRIG (S1) | SWING | odd steps, so swing misses it | the backbeat stays on the grid | Clap (intro table) |
| TRIG (S1) | Ghost (optional) | step before a backbeat, VEL 50, PROB 60 on that trig only | a ghost that comes and goes | Clap > With an anticipation |
| TRIG (S1) | Roll (optional) | step 15: RTRG ON, RTIM 1/32, RVEL -0.5, COND 4:4 | a fill that fades out at the end of each four-bar phrase | Clap > Roll into the fill; Clap > Build it in order > Place it |
| AMP (S1) | ENVELOPE MODE | AHD (one setting for the whole kit) | set in the track setup menu | Clap > Length and pan |
| AMP (S1) | ATK | 0 | the spread of hands is in the sample | Clap > Length and pan |
| AMP (S1) | HOLD | 5 | keeps the body before the decay (AHD only) | Clap > Length and pan |
| AMP (S1) | DEC, REL | 55, 55 | long enough to hear the room, short enough to clear the next hat (REL only matters in ADSR) | Clap > Length and pan |
| AMP (S1) | OVER | 0 | claps distort badly | Clap > Length and pan |
| AMP (S1) | PAN | 0 (off centre only for a second clap going the other way) | centre | Clap > Length and pan |
| AMP (S1) | VOL | 105 | second loudest thing in the pattern | Clap > Length and pan |
| FLTR 1 (S1) | TYPE | a third of the way toward band-pass | keeps the noise in the hand range | Clap > Tone |
| FLTR 1 (S1) | FREQ | 82 (lower pushes it behind the kick) | placement in the mix | Clap > Tone |
| FLTR 1 (S1) | RESO | 15 | a small peak gives the clap a pitch of its own | Clap > Tone |
| FLTR 1 (S1) | ENV | +12 | the first burst is the brightest | Clap > Tone |
| FLTR 1 (S1) | ATK | 0 | or the brightest moment arrives after the hit | Clap > Tone |
| FLTR 1 (S1) | DEC | 32 | roughly the length of the clap | Clap > Tone |
| FLTR 2 (S1) | BASE | 20 (with WDTH 127) | out of the kick's way | Clap > Tone |
| FLTR 2 (S1) | WDTH | 127 | keeps BASE a plain high-pass; lower gives a hollow band-pass | Clap > Tone |
| FLTR 2 (S1) | SPRD | 10 | a little wider than centre | Clap > Tone |
| FLTR 2 (S1) | DEL | 0 | or the sweep starts after the hit | Clap > Tone |
| FLTR 2 (S1) | RSET | ON | each hit of the roll sweeps again | Clap > Tone |
| FLTR 2 (S1) | KEY.T | not available on a lane | Single Player and Multi Player only | Clap > Tone |
| TRIG page 2 | PTIM, PORT | not available | portamento is not available for the Subtracks machine | Clap > Place it |
| TRIG (S1) | NOTE | not available | subtracks have no NOTE; per-step pitch is a TUNE lock | Clap > Place it |
| SRC | (not given) | no advice in this section | the clap's source is the user's sample on S1 | Clap > Build it in order > Start clean |
| ROUTING (T4 supertrack FX page 1) | ROUT | BUS 2 | every lane on T4 goes to Bus 2 | Clap > Build it in order > Start clean, and set up the kit |
| ROUTING (T4 supertrack) | Inserts | both left free | they would change every drum on T4 at once | Clap > Build it in order > Start clean, and set up the kit |
| BUS 2 | Dirtshaper, then Compressor | set once in the drum glue card, for both kits | shared drum glue | Clap > Build it in order > Start clean, and set up the kit |
| SENDS (T4 supertrack) | SND1 | 30 | the room, one level for every drum on T4 | Clap > Room and glue |
| SENDS (T4 supertrack) | SND2 | lock a throw on one step only | dotted echo on one step; anything else on T4 at that step echoes too | Clap > Room and glue |
| S8 (optional second clap) | VEL, µTime, PAN | 62; +25%; +8 here, -8 on S1 | a wider, looser clap; about 19 ms behind the first | Clap > A second clap for width |

Other points from the section:
- Mutes: [MUTE] + [SUBTRACKS] for lanes (Clap > Build it in order > Start clean).
- Changing T4's inserts, SND1 or ROUT changes every drum on T4 at once (Clap > Watch out).
- Clap, snare, rim, congas, tom and cowbell share T4 because they want the same bus and room, and rarely play on the same step (Clap > Why it is built this way).
- Swap: "Snare for house, rim for dub, a distorted snare for warehouse" (Clap > Swap it for).
- A lane is one voice, so a retrig cuts the previous hit (Clap > Why it is built this way).
- Dub setting is +8.3% (dragged); warehouse setting is -4.2% (pushed). Both "Clap > Dragged" and "Clap > Pushed".

Gaps: no mod (MOD) page advice for the clap.

Quote (one line): "A burst of noise on beats two and four. It is the hand in the room."

## Snare (verified)

Handbook section: `## Snare` (lane S2 of the T4 Subtracks track).

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (S2) | Steps | 5 and 13 (lead); ghosts on the skips | backbeat, with quiet ghosts between | Snare (intro table); Snare > Ghosts on the skips |
| TRIG (S2) | VEL | 90 lead; 30 to 50 ghosts (36 in the build) | layered under the clap at lower velocity; ghosts below about 30 vanish on club systems | Snare > Layered under the clap; Snare > Layer it with the clap |
| TRIG (S2) | µTime | +4.2% under a clap | one notch behind the clap | Snare (intro table); Snare > Layer it with the clap |
| TRIG (S2) | PROB | 100 lead; 60 ghosts | ghosts come and go | Snare > Layer it with the clap |
| TRIG (S2) | Build roll (step 15) | RTRG ON, RTIM 1/32, RVEL +0.5, COND FILL | a roll that rises, only while FILL is held | Snare > Build roll; Snare > The build roll |
| TRIG (S2) | Build roll, last bar | RTIM 1/64 | finer roll into the drop | Snare > Sounds wrong? |
| TRIG (S2) | NOTE | not available | lanes have no NOTE; TUNE is the pitch control | Snare > Pitch; Snare > Why it is built this way |
| SRC (S2) | TUNE | a semitone up often clears a clash with the bass; move a semitone at a time | the ring should sit with the bass note | Snare > Pitch |
| AMP (S2) | ENVELOPE MODE | AHD (one setting for the whole kit) | set in the track setup menu | Snare > Length |
| AMP (S2) | ATK, HOLD, SUS | 0, 0, 0 | AHD only; a drum has nothing to hold | Snare > Length |
| AMP (S2) | DEC, REL | 45, 45 (lock to 18 on ghost notes) | a short body that ends before the clap's room does | Snare > Length |
| AMP (S2) | OVER | 10 | snares take drive better than claps | Snare > Length |
| AMP (S2) | PAN | 0 | a backbeat is centred | Snare > Length |
| AMP (S2) | VOL | 92 (110 when it is the backbeat on its own) | level against the clap | Snare > Length |
| FLTR 1 (S2) | TYPE | low-pass | the crack | Snare > The crack |
| FLTR 1 (S2) | FREQ, RESO | 88, 10 | the crack and body | Snare > The crack |
| FLTR 1 (S2) | ENV | +20 | the sweep is most of what you hear as the crack | Snare > The crack |
| FLTR 1 (S2) | ATK | 0 | or the crack arrives after the hit | Snare > The crack |
| FLTR 1 (S2) | DEC | 24 | short; a slow filter decay makes a snare sound like a cymbal | Snare > The crack |
| FLTR 1 (S2) | SUS, REL | 0 | falls back to FREQ and stays there | Snare > The crack |
| FLTR 2 (S2) | BASE, WDTH | 15, 127 | out of the way; WDTH 127 keeps it a high-pass | Snare > The crack |
| FLTR 2 (S2) | SPRD, DEL | 0, 0 | a backbeat stays in the middle; no delay | Snare > The crack |
| FLTR 2 (S2) | RSET | ON | each roll hit sweeps again | Snare > The crack |
| FLTR 2 (S2) | KEY.T | not available on a lane | Single Player and Multi Player only | Snare > The crack |
| TRIG page 2 | PTIM, PORT | not available | portamento is not available on Subtracks | Snare > Layer it with the clap |
| ROUTING (T4 supertrack) | ROUT, inserts, SND1 | from the T4 kit (set up with the clap) | the snare shares the bus and room | Snare > Build it in order > Start clean |
| SENDS | SND1 | from the T4 kit | the room is shared across the kit | Snare > Build it in order (routing note) |

Other points from the section:
- Snare shares T4 with the clap and rim; if the snare must be dirty and the congas clean, they cannot share a track (Snare > Watch out).
- A Degrader on T4 changes the whole kit (Snare > Watch out).
- Swap: "The clap on its own. The snare is the first lane to go when you run short" (Snare > Swap it for).
- Backbeat on its own with no clap reads as house or breakbeat, not techno (Snare > Backbeat on its own).
- Half time: one snare in the middle of the bar (Snare > Half time).

Gaps: the handbook's snare section gives no MOD-page setting by name, only VELOCITY MOD to AMP decay and filter frequency, set through [FUNC] + [TRIG] (Snare > Layer it with the clap). No LFO advice.

Quote (one line): "Drier and harder than a clap, and pitched. On its own it says house, electro or breakbeat."

## Rim and click (verified)

Handbook section: `## Rim and click` (lane S3 of the T4 Subtracks track).

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (S3) | Steps | 1, 4, 7, 9, 12, 15 (three, three, two); or 11 for a pulled offbeat | the syncopation sits against the kick's four | Rim > Three, three, two; Rim > One syncopation |
| TRIG (S3) | VEL | 78, 70, 74 (vary it) | varied velocity stops the figure sounding typed in; range 60 to 85 | Rim > Feel; Rim (intro table) |
| TRIG (S3) | µTime | 0, or +16.7% for a dub drag (about 19 ms late at 130 BPM); range -4.2% to +16.7% | late enough to sound deliberate | Rim > Dub drag; Rim > Feel |
| TRIG (S3) | COND | 2:2 and !2:2 as a pair | two placements that alternate every pass | Rim > Swapping placement; Rim > Feel |
| TRIG (S3) | PROB | 100, 75 on the busy hits | locked per trig | Rim > Feel |
| TRIG (S3) | RTRG, RTIM, RVEL | OFF | single hits | Rim > Feel |
| TRIG (S3) | NOTE | not available | subtracks have no NOTE; pitch per step is a TUNE lock | Rim > Feel |
| SRC (S3) | TUNE | to the key | a rim is woodier than it sounds; snap to semitones | Rim > Pitch |
| AMP (S3) | ENVELOPE MODE | AHD (one setting for the whole kit) | set in the track setup menu | Rim > Length and pan |
| AMP (S3) | ATK, HOLD, SUS | 0, 0, 0 | AHD only | Rim > Length and pan |
| AMP (S3) | DEC, REL | 18, 18 | a rim is over almost at once | Rim > Length and pan |
| AMP (S3) | OVER | 0 | no drive listed | Rim > Length and pan |
| AMP (S3) | PAN | +15 | off centre keeps it clear of the kick | Rim > Length and pan |
| AMP (S3) | VOL | 92 | cuts without being loud; above 105 means the sample is wrong | Rim > Length and pan; Rim > You should hear |
| FLTR 1 (S3) | TYPE | band-pass (middle of the morph) | a rim is a click in the hat-to-clap range | Rim > Tone |
| FLTR 1 (S3) | FREQ, RESO | 92, 28 | between the hats and the clap; resonance makes it woody | Rim > Tone |
| FLTR 1 (S3) | ENV | +10 | a short sweep | Rim > Tone |
| FLTR 1 (S3) | ATK | 0 | or the click arrives after the hit | Rim > Tone |
| FLTR 1 (S3) | DEC | 11 | very short | Rim > Tone |
| FLTR 1 (S3) | SUS, REL | 0 | falls back to FREQ | Rim > Tone |
| FLTR 2 (S3) | BASE, WDTH | 32, 127 | a rim needs nothing down low; WDTH 127 keeps it a high-pass | Rim > Tone |
| FLTR 2 (S3) | SPRD, DEL | 0, 0 | PAN already puts it off centre; no delay | Rim > Tone |
| FLTR 2 (S3) | RSET | ON | every hit gets the whole sweep | Rim > Tone |
| FLTR 2 (S3) | KEY.T | not available on a lane | Single Player and Multi Player only | Rim > Tone |
| TRIG page 2 | PTIM, PORT | not available | portamento is not available on Subtracks | Rim > Feel |
| SENDS (T4 supertrack) | SND2 | lock on one rim step per bar | the dotted 1/8 echo as a hook | Rim > An echo throw |
| ROUTING (T4 supertrack) | ROUT | BUS 2 with the T4 kit | shares the room and bus with clap, snare, hand drums | Rim > Build it in order > Start clean; Rim > Why it is built this way |
| TRACK | Comb ± Filter | put the rim on its own track if the ring is wanted | a Comb on T4 would tune the whole kit | Rim > Watch out |

Other points from the section:
- Swing only moves the even steps, so a rim on step 11 does not move with the swing knob; give it µTime (Rim > Sounds wrong?).
- Rim shares T4 with clap and snare, and congas (Rim (intro table): "Shares with").
- The handbook names its roles: "the syncopation instrument of choice in dub techno, where a clap would be too heavy and a hat too small" (Rim, intro).
- Swap: "Cowbell for a hook, a closed hat accent for a tool" (Rim (intro table)).
- Mutes: [MUTE] + [SUBTRACKS] for lanes (Rim > Build it in order > Start clean).
- Lost in the mix: raise BASE, do not raise VOL (Rim > Sounds wrong?).

Gaps: no MOD-page advice for the rim.

Quote (one line): "A rimshot is nearly all attack and no body, so it can sit quietly in a busy mix and still be heard clearly."

## Closed hat (verified)

Handbook section: `## Closed hat` (lane S1 of the T3 Subtracks hats kit, choke group A).

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (S1) | Steps | every 16th, or every other one (eighths: on the beat and offbeat only) | the hat sets how busy the track feels | Closed hat (intro); Closed hat > Eighths |
| TRIG (S1) | VEL | 40 to 95 in a shape; 40, 64, 92, 64 per beat as a starting point | loudness shape, not notes, makes the groove | Closed hat > The shape; Closed hat (intro table) |
| TRIG (S1) | VELOCITY MOD | to AMP DEC | quiet hits come out shorter as well as quieter | Closed hat > The shape |
| TRIG (S1) | µTime | 0, or -4.2% on the last 16th of each beat (leaning early) | tension without extra notes | Closed hat > Leaning early; Closed hat (intro table) |
| TRIG (S1) | PROB | 100, or 80 on two steps | lets the pattern breathe | Closed hat > The shape |
| TRIG (S1) | RTRG, RTIM, RVEL, COND | OFF; COND none | single hits; PROB already varies it | Closed hat > The shape |
| TRIG (S1) | NOTE, PTIM, PORT | not available | subtracks have no NOTE; portamento is not available | Closed hat > The shape |
| TRIG (S1) | Gaps | leave the last 16th of each beat empty where wanted | room for a clap tail or conga | Closed hat > Gapped |
| TRACK (T3) | SWING | 50 to 80% (set in [TEMPO], knob D) | half the hats sit on the steps swing moves; it is most audible here | Closed hat > The shape |
| AMP (S1) | ENVELOPE MODE | AHD (one setting for the kit) | set in the track setup menu | Closed hat > Length |
| AMP (S1) | ATK, HOLD, SUS | 0, 0, 0 | AHD only | Closed hat > Length |
| AMP (S1) | DEC, REL | 14, 14 (shorter than feels right, then a little shorter) | the hats do not overlap at 16ths | Closed hat > Length |
| AMP (S1) | OVER | 0 | drive on a hat turns into hiss | Closed hat > Length |
| AMP (S1) | PAN | -8 | off centre, leaving room for the ride | Closed hat > Length |
| AMP (S1) | VOL | 88 | hats read louder than they measure | Closed hat > Length |
| FLTR 1 (S1) | TYPE | two thirds toward high-pass | the tick without thud | Closed hat > Tone |
| FLTR 1 (S1) | FREQ | 70 | "the single most useful knob on a hat" | Closed hat > Tone |
| FLTR 1 (S1) | RESO | 0 | no resonance | Closed hat > Tone |
| FLTR 1 (S1) | ENV | 0 | hats rarely need a sweep | Closed hat > Tone |
| FLTR 2 (S1) | BASE, WDTH | 38, 127 | lower BASE a little if thin; WDTH 127 keeps it a high-pass | Closed hat > Tone |
| FLTR 2 (S1) | SPRD | 12 | free width | Closed hat > Tone |
| FLTR 2 (S1) | KEY.T | not available on a lane | Single Player and Multi Player only | Closed hat > Tone |
| CHOKE | Choke group | S1 and S2 in group A (with the open hat) | a closed hat cuts an open hat only inside one Subtracks track | Closed hat > Start clean, and set up the kit; Closed hat > Why it is built this way |
| ROUTING (T3 supertrack) | ROUT | BUS 2 (set in the drum glue card) | hats share the drum bus | Closed hat > Start clean, and set up the kit |
| ROUTING (T3 supertrack) | Inserts | FX1 Degrader (Bypass until step 4); FX2 Compressor (MIX 0 until step 4) | the hats kit's inserts; Degrader has no MIX, so it waits as Bypass | Closed hat > Start clean, and set up the kit |
| SENDS (T3 supertrack) | SND1 | 0 at first; lower it if the hats hiss | reverb on 16ths turns into a hiss that never stops | Closed hat > Start clean; Closed hat > Treat the kit |
| FX 1 (T3 supertrack) | Degrader | BR about 12 bits, OVER 8, SRR 14, DROP 0, RATE 0, DEP 0, FREZ 0 | SRR does more for a hat than BR, so move SRR first | Closed hat > Treat the kit |
| FX 2 (T3 supertrack) | Compressor | THR 60, ATK 3, REL 25, MUP 3, RAT 2.00, MIX 70 | levels the accents so the quiet 16ths stay audible | Closed hat > Treat the kit |

Other points from the section:
- The hats kit (closed, open, shaker, tambourine) shares T3; its inserts apply to all of them (Closed hat > Watch out).
- Swap: "Shaker 16ths for funk. Nothing, usually: the hats are the clock." (Closed hat (intro table)).
- Closed hat and open hat must share T3 to cut each other, because choke groups exist only inside one Subtracks track (Closed hat > Why it is built this way).
- Mutes: [MUTE] + [TRIG] for tracks; lanes use [MUTE] + [SUBTRACKS] (Closed hat > Start clean).

Gaps: no MOD-page setting beyond VELOCITY MOD to AMP DEC; no LFO advice for the hats.

Quote (one line): "The hat decides how busy a track feels. Eighth notes are patient, sixteenths are urgent."

## Open hat (verified)

Handbook section: `## Open hat` (lane S2 of the T3 Subtracks hats kit, choke group A).

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (S2) | Steps | 3, 7, 11, 15 (offbeat) | halfway between the kicks, the lift | Open hat (intro); Open hat > Offbeat |
| TRIG (S2) | VEL | 104 (range 95 to 110) | clearly above the closed hats | Open hat (intro table); Open hat > The cut is a rhythm |
| TRIG (S2) | µTime | 0 in most styles | leave it on the grid | Open hat (intro table) |
| TRIG (S2) | Extra on step 16 | PROB 50, VEL as the offbeat | rings over the barline on some bars only | Open hat > Over the barline; Open hat > The cut is a rhythm |
| TRIG (S2) | PROB | 100 (50 on the step 16 extra) | the extra plays on some bars only | Open hat > The cut is a rhythm |
| TRIG (S2) | RTRG, RTIM, RVEL, COND | OFF; COND none | single hits | Open hat > The cut is a rhythm |
| TRIG (S2) | NOTE, PTIM, PORT | not available | subtracks have no NOTE; portamento is not available | Open hat > The cut is a rhythm |
| AMP (S2) | ENVELOPE MODE | AHD (one setting for the kit) | set in the track setup menu | Open hat > Length |
| AMP (S2) | ATK, HOLD | 0, 10 | HOLD holds the body before the ring (AHD only) | Open hat > Length |
| AMP (S2) | DEC, REL | 75, 75 | long; the choke decides the real length | Open hat > Length |
| AMP (S2) | SUS | 0 | ADSR only | Open hat > Length |
| AMP (S2) | OVER | 0 | no drive listed | Open hat > Length |
| AMP (S2) | PAN | 0 | a lift, kept central | Open hat > Length |
| AMP (S2) | VOL | 104 | clearly above the closed hats | Open hat > Length |
| FLTR 1 (S2) | TYPE | as the closed hat | two instruments would otherwise sound like one | Open hat > Tone |
| FLTR 1 (S2) | FREQ | 60 | slightly darker than the closed hat reads as further away | Open hat > Tone |
| FLTR 1 (S2) | RESO | 0 | as the closed hat | Open hat > Tone |
| FLTR 1 (S2) | ENV | +15 | bright on the hit, darkening back to FREQ as it rings (negative makes it brighten as it rings) | Open hat > Tone; Open hat > Sounds wrong? |
| FLTR 1 (S2) | ATK | 0 | or the brightest moment comes after the hit | Open hat > Tone |
| FLTR 1 (S2) | DEC | 55 | follows the amp decay | Open hat > Tone |
| FLTR 1 (S2) | SUS, REL | 0 | falls back to FREQ | Open hat > Tone |
| FLTR 2 (S2) | BASE, WDTH, SPRD | 38, 127, 12 (as the closed hat) | a plain high-pass | Open hat > Tone |
| FLTR 2 (S2) | DEL | 0 | or the splash lands after the hit | Open hat > Tone |
| FLTR 2 (S2) | RSET | ON | every offbeat gets the whole sweep | Open hat > Tone |
| FLTR 2 (S2) | KEY.T | not available on a lane | Single Player and Multi Player only | Open hat > Tone |
| CHOKE | Choke group | S1 and S2 both in group A | the open hat is cut by the next closed hat; the choke skips the normal release | Open hat > Build it in order > Start clean; Open hat > Why it is built this way |
| SENDS (T3 supertrack) | SND1 | locked to 25 on steps 3, 7, 11, 15 | a wider offbeat; anything else on T3 at those steps gets the room too | Open hat > A little room |
| ROUTING (T3 supertrack) | Inserts, ROUT | the hats kit's FX1 Degrader and FX2 Compressor; BUS 2 | shared with the closed hat | Open hat > Build it in order (intro note) |

Other points from the section:
- Closed hat cuts the open hat only inside one Subtracks track (Open hat > Why it is built this way).
- Choke sends a note off and skips the normal release, so REL does not shape the cut (Open hat > You should hear).
- Swap: "A ride on the offbeats for warehouse, or a longer shaker hit for something softer" (Open hat (intro table)).
- T3 uses both insert slots, so a second cymbal effect has no room (Open hat > Watch out).
- Turning the open hat down to stop it drowning the hats loses the lift; shorten it instead (Open hat > Watch out).

Gaps: no MOD-page advice for the open hat beyond the ENV setting.

Quote (one line): "One ringing cymbal, almost always on the offbeat. It marks the halfway point between kicks."

## Ride (verified)

Handbook section: `## Ride` (its own track T5 when it gets Phase 98; otherwise a hats kit lane).

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (T5) | Steps | eighths, alternating weight; or every 16th at the peak | a ride carries energy without a transient on every hit | Ride (intro); Ride > Eighths, alternating weight; Ride > All sixteenths |
| TRIG (T5) | VEL | 60 and 96 alternating | the weight change is what makes eighths swing; range 55 to 100 | Ride > Eighths, alternating weight; Ride (intro table) |
| TRIG (T5) | µTime | -4.2% (pushed) for urgency; 0 otherwise | every hit early; the track sounds like it is trying to get somewhere | Ride > Pushed; Ride (intro table) |
| TRIG (T5) | PROB | 100 | a ride is a pulse; a missing hit sounds like a mistake | Ride > Build it in order > Start clean |
| TRIG (T5) | RTRG, RTIM, RVEL, COND | OFF; COND none | single hits | Ride > Build it in order > Start clean |
| TRIG (T5) | NOTE | leave it | TUNE on SRC sets pitch; NOTE moves it too | Ride > Build it in order > Start clean |
| TRIG (T5) | PORT, PTIM | OFF; any | portamento only in MONO or MONO LEG | Ride > Build it in order > Start clean |
| AMP (T5) | ENVELOPE MODE | AHD | every hit the same length | Ride > Length and pan |
| AMP (T5) | ATK | 2 | more turns a ride into a swell | Ride > Length and pan |
| AMP (T5) | HOLD, SUS | 0, 0 | AHD only; a drum has nothing to hold | Ride > Length and pan |
| AMP (T5) | DEC, REL | 90, 90 | still ringing at the next hit | Ride > Length and pan |
| AMP (T5) | OVER | 0 | no drive listed | Ride > Length and pan |
| AMP (T5) | PAN | +15 | opposite side to the hats | Ride > Length and pan |
| AMP (T5) | VOL | 80 | under everything, felt more than heard | Ride > Length and pan |
| FLTR 1 (T5) | TYPE | band-pass, high side | the ride's shimmer | Ride > Tone |
| FLTR 1 (T5) | FREQ | 70 | where the ring settles | Ride > Tone |
| FLTR 1 (T5) | RESO | 0 | a cymbal brings its own ring | Ride > Tone |
| FLTR 1 (T5) | ENV | +15 | bright on the hit, dulling as it rings, like a real cymbal | Ride > Tone; Ride > Sounds wrong? |
| FLTR 1 (T5) | ATK | 10 | a little filter attack makes the ride bloom instead of tick | Ride > Tone |
| FLTR 1 (T5) | DEC | 90 | follows the amp decay | Ride > Tone |
| FLTR 1 (T5) | SUS, REL | 0 | falls back to FREQ | Ride > Tone |
| FLTR 2 (T5) | BASE, WDTH, SPRD | 30, 127, 20 | WDTH 127 keeps it a high-pass; SPRD opposite the hats | Ride > Tone |
| FLTR 2 (T5) | DEL | 0 | or the bloom starts late | Ride > Tone |
| FLTR 2 (T5) | RSET | ON | every hit blooms from the start | Ride > Tone |
| FLTR 2 (T5) | KEY.T | 0 | NOTE does not move the cutoff | Ride > Tone |
| FX 1 (T5) | Phase 98 | SPD 8, DEP 55, SHP 64, LAG 40, FREQ 70, FDBK 45, STG 64, MIX 40 | slow movement across a long cymbal; LAG is the width | Ride > Movement and room |
| FX 2 (T5) | Chrono Pitch | TUNE -12, WIN 55, FDBK 10, DEP 6, HPF 50, LPF 95, SPD 12, MIX 22 | an octave below at low mix: a bigger cymbal | Ride > Movement and room |
| SENDS (T5) | SND1 | 15 | a little room; completely dry sounds stuck to the speaker | Ride > Movement and room |
| SENDS (T5) | SND3 | 10 | the long tail; keep low | Ride > Movement and room |
| ROUTING (T5) | ROUT | MIX AB | own track, straight to the mix | Ride > Build it in order > Start clean |
| BALANCE | Level vs hats | thin the hats to 8ths and let the ride carry the 16ths, or the reverse | one of the two must be the busy one | Ride > Balance against the hats |

Other points from the section:
- The ride gets its own track when it wants its own effects, because insert slots belong to a whole track (Ride > Why it is built this way).
- Without its own effects it can be a hats kit lane (Ride > Why it is built this way).
- Swap: "The open hat with a longer decay. You lose the shimmer, keep the lift." (Ride (intro table)).
- Ride and busy hats fight for the same frequencies (Ride > Watch out).
- Test: mute the ride; the hats should sound as loud as before it arrived (Ride > Balance against the hats).

Gaps: no MOD-page advice for the ride.

Quote (one line): "A ride carries energy without adding a sharp transient on every hit."

## Shaker and tambourine (verified)

Handbook section: `## Shaker and tambourine` (lane S4 shaker, lane S5 tambourine, both on the T3 hats kit).

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (S4) | Steps | all sixteen, with shaped velocity | hand percussion fills the gaps with noise | Shaker and tambourine (intro) |
| TRIG (S4) | VEL | 70, 40, 96, 52 per beat (range 40 to 96) | identical velocities sound like a fax machine | Shaker and tambourine > Shape and swing |
| TRIG (S4) | µTime | none; let the swing do the work | the pattern swing already moves every even step | Shaker and tambourine > Shape and swing; Shaker > Why it is built this way |
| TRIG (S4) | PROB | 100, or 70 on two steps | every bar slightly different | Shaker and tambourine > With holes; Shape and swing |
| TRIG (S4) | RTRG, RTIM, RVEL, COND | OFF; COND none | single hits | Shaker and tambourine > Shape and swing |
| TRIG (S4) | NOTE, PTIM, PORT | not available | subtracks have no NOTE; portamento is not available | Shaker and tambourine > Shape and swing |
| SWING (T3) | Swing | 50 to 80% (set in [TEMPO], knob D, with the shaker looping) | the shaker lane is where swing is easiest to hear | Shaker and tambourine > Shape and swing |
| AMP (S4) | ENVELOPE MODE | AHD (one setting for the kit) | set in the track setup menu | Shaker and tambourine > Length and pan |
| AMP (S4) | ATK, HOLD, SUS | 0, 0, 0 | AHD only | Shaker and tambourine > Length and pan |
| AMP (S4) | DEC, REL | 16, 16 | shorter than a hat: it is air, not metal | Shaker and tambourine > Length and pan |
| AMP (S4) | PAN | +18 | opposite the closed hat | Shaker and tambourine > Length and pan |
| AMP (S4) | VOL | 80 | if it is noticed on its own, it is too loud | Shaker and tambourine > Length and pan |
| AMP (S4) | OVER | 0 | no drive listed | Shaker and tambourine > Length and pan |
| FLTR 1 (S4) | TYPE | high-pass | nothing low at all | Shaker and tambourine > Tone |
| FLTR 1 (S4) | FREQ | 80 | high enough that it never meets the kick | Shaker and tambourine > Tone |
| FLTR 1 (S4) | RESO | 0 | resonance on noise sounds like a kettle | Shaker and tambourine > Tone |
| FLTR 1 (S4) | ENV | 0 | the velocity shape is the movement here | Shaker and tambourine > Tone |
| FLTR 2 (S4) | BASE, WDTH, SPRD | 48, 127, 18 | wide, out of everything else's way | Shaker and tambourine > Tone |
| FLTR 2 (S4) | KEY.T | not available on a lane | Single Player and Multi Player only | Shaker and tambourine > Tone |
| FX (T3 supertrack, optional) | Panoramic Chorus | FX2 instead of the Compressor: DEP 22, SPD 16, HPF 85, WDTH 100, MIX 40 | widens the whole hats kit; the high HPF keeps it above the drums | Shaker and tambourine > Width, if you want it |
| SENDS (T3 supertrack, optional) | SND1 | 20 on a few steps | a small bright room | Shaker and tambourine > Width, if you want it |
| TAMBOURINE (S5) | Backbeat | four hits, not sixteen, on the backbeat | reinforces the clap and leaves the 16ths to the hats | Shaker and tambourine > Tambourine on the backbeat |
| ROUTING (T3 supertrack) | Inserts, ROUT | the hats kit's FX1 Degrader and FX2 Compressor; BUS 2 | air shares the hats' bus and inserts | Shaker and tambourine > Build it in order (intro note) |

Other points from the section:
- Swapping T3's Compressor for a chorus changes the closed and open hats too (Shaker and tambourine > Watch out).
- Shaker and hats are one family, so sharing them costs nothing (Shaker and tambourine > Build it in order).
- Swap: "Closed hat 16ths with a strong velocity shape" (Shaker and tambourine (intro table)).
- Muting the shaker changes nothing when it is doing the hat's job; thin one of the two (Shaker and tambourine > Sounds wrong?).

Gaps: no MOD-page advice for the shaker or tambourine.

Quote (one line): "Hand percussion fills the gaps between the hats with noise instead of pitch."

## Conga and bongo (verified)

Handbook section: `## Conga and bongo` (lanes S4 high conga and S5 low conga on T4, choke group B).

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (S4) | Steps | 7 (slap); the rest per the pattern | high slap in the middle of the bar | Conga and bongo > Slap and tone |
| TRIG (S5) | Steps | 15 and 16 (open tone rolls over the barline, PROB 75 on the last hit) | low open tone at the end | Conga and bongo > Slap and tone; Conga and bongo > Feel |
| TRIG (S4, S5) | VEL | slaps 96, tones 72 (range 60 to 100) | slaps loud, tones quieter, always | Conga and bongo > Feel; Conga and bongo (intro) |
| TRIG (S4, S5) | µTime | -4.2% on the slap; -8.3% on the tone pattern | ahead of the hats so both hits read | Conga and bongo (intro); Conga and bongo > Feel |
| TRIG (S4, S5) | PROB | 100; 75 on the last hit | rolls over the barline some bars only | Conga and bongo > Feel |
| TRIG (S4, S5) | PITCH | TUNE locks per trig (NOTE is not available) | a melody from two pitched drums | Conga and bongo > Pitch |
| TRIG (S4, S5) | RTRG, RTIM, RVEL, COND | OFF; COND none | single hits | Conga and bongo > Feel |
| SRC (S4) | TUNE | to the key | the slap must not clash with the bass | Conga and bongo > Pitch; Conga and bongo > Sounds wrong? |
| SRC (S5) | TUNE | to the key | as S4 | Conga and bongo > Pitch |
| AMP (S4) | ENVELOPE MODE | AHD (one setting for the kit) | set in the track setup menu | Conga and bongo > Length and pan |
| AMP (S4) | DEC, REL | 42 (slap) | the slap is short | Conga and bongo > Length and pan |
| AMP (S5) | DEC, REL | 75 (tone) | the difference is the instrument | Conga and bongo > Length and pan |
| AMP (S4, S5) | ATK, HOLD, SUS | 0, 0, 0 | AHD only | Conga and bongo > Length and pan |
| AMP (S4) | OVER | 8 | a little drive reads as a harder hand | Conga and bongo > Length and pan |
| AMP (S4, S5) | VOL | 92 | level | Conga and bongo > Length and pan |
| AMP (S4, S5) | PAN | -12 (slap), +12 (tone) | high one side, low the other | Conga and bongo > Length and pan |
| FLTR 1 (S4) | TYPE, FREQ, RESO | low-pass, 82, 15 | a small peak gives the hand drum its pitch | Conga and bongo > Tone |
| FLTR 1 (S4) | ENV | +15 | the slap is a sweep | Conga and bongo > Tone |
| FLTR 1 (S4) | DEC | 28 | the length of the slap's sweep | Conga and bongo > Tone |
| FLTR 1 (S5) | FREQ, ENV | 72, 0 | the tone is not a sweep | Conga and bongo > Tone |
| FLTR 2 (S4, S5) | BASE, WDTH | 25, 127 | raise BASE on the low conga if it gets muddy; WDTH 127 keeps it a high-pass | Conga and bongo > Tone; Conga and bongo > Sounds wrong? |
| FLTR 2 (S4, S5) | SPRD | 0 | PAN already splits the slap and the tone | Conga and bongo > Tone |
| FLTR 2 (S4, S5) | RSET | ON | every slap gets the whole sweep | Conga and bongo > Tone |
| CHOKE | Choke group | S4 and S5 in group B, optional | makes them behave like one drum | Conga and bongo > Start clean |
| ROUTING (T4 supertrack) | ROUT, inserts, SND1 | BUS 2, from the T4 kit | shares the room and bus with the clap | Conga and bongo > Build it in order (intro note) |

Other points from the section:
- Congas share T4 with the clap, rim and tom: same room, same bus, all tuned with TUNE (Conga and bongo > Why it is built this way).
- Pan the pair apart before reaching for any effect (Conga and bongo > Build it in order, intro note).
- Tuned percussion clashes with the music faster than drums do; check the congas against the bass before committing (Conga and bongo > Watch out).
- A Comb ± Filter on T4 tunes the whole kit, not just the congas (Conga and bongo > Watch out).
- Swap: "Rim on the same rhythm, or a low tom for the open tone" (Conga and bongo (intro table)).

Gaps: no MOD-page advice for the congas.

Quote (one line): "Hand drums give you two voices from one instrument: a sharp slap and a round open tone."

## Tom (verified)

Handbook section: `## Tom` (lane S6 of T4).

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (S6) | Steps | 13, 15, 16 (descending fill) | the fall at the end of the bar | Tom > Descending fill; Tom > Start clean |
| TRIG (S6) | TUNE locks | step 13: 0; step 15: -3; step 16: -5 (keep steps by thirds or fifths) | a falling phrase, not random drums | Tom > Tune the fall; Tom > Descending fill |
| TRIG (S6) | VEL | 70, 84, 100 (a ramp up) | a fill that gets louder; TRANSFORM, VELOCITY RAMP UP does it in one move | Tom > Make it a fill; Tom > Sounds wrong? |
| TRIG (S6) | PROB | 100 | a fill should arrive every time its condition says so | Tom > Make it a fill |
| TRIG (S6) | COND | 4:4 on all three, or FILL | fourth, eighth, twelfth pass; FILL plays only while [FILL] is held | Tom > Make it a fill; Tom > Watch out |
| TRIG (S6) | RTRG, RTIM, RVEL | ON, 1/32, 0 on the last hit (flat roll; positive makes it rise) | two hits per step on the last hit | Tom > Make it a fill; Tom > Roll to the drop |
| TRIG (S6) | µTime | 0 | toms are not pushed | Tom (intro table) |
| AMP (S6) | ENVELOPE MODE | AHD | one setting for the kit | Tom > Length and pan |
| AMP (S6) | DEC, REL | 60, 60 | long enough to be a note, short enough to clear the next | Tom > Length and pan |
| AMP (S6) | OVER | 12 | drive for the fill | Tom > Length and pan |
| AMP (S6) | PAN | locked: -15 low, +15 high | follows the pitch | Tom > Length and pan |
| AMP (S6) | VOL | 100 | a fill should arrive, not creep in | Tom > Length and pan |
| FLTR 1 (S6) | TYPE, FREQ, RESO, ENV | low-pass, 72, 10, +10 | dark enough that the fill does not get brighter as it falls | Tom > Tone |
| FLTR 1 (S6) | ATK | 0 | or the attack goes soft | Tom > Tone |
| FLTR 1 (S6) | DEC | 38 | roughly the length of the tom | Tom > Tone |
| FLTR 2 (S6) | BASE, WDTH | 12, 127 | if the kick disappears outside a fill, raise BASE | Tom > Tone; Tom > Sounds wrong? |
| FLTR 2 (S6) | SPRD, DEL | 0, 0 | PAN locks do the moving | Tom > Tone |
| FLTR 2 (S6) | RSET | ON | the retrig on the last hit sweeps each time | Tom > Tone |
| SENDS (T4 supertrack) | SND1 | 60 on steps 13, 15, 16 | a big room on the fill only; the room is shared across T4 | Tom > Room for the fill |
| ROUTING (T4 supertrack) | ROUT, inserts | BUS 2 (its Dirtshaper already drives the toms); no extra Dirtshaper on T4 | the toms get grit from Bus 2 | Tom > Build it in order (intro note); Tom > Watch out |

Other points from the section:
- Tom shares T4 with congas and cowbell (Tom (intro table)).
- Almost every tom sits behind a condition; a fill that plays every bar is no longer a fill (Tom > Why it is built this way).
- Swap: "The low conga with TUNE locks, if you need the lane" (Tom (intro table)).
- Lock the sends up on the fill trigs only, so the toms are dry the rest of the time (Tom > Build it in order, intro note).

Gaps: no MOD-page advice for the toms.

Quote (one line): "A descending tom figure is the oldest way to announce that a section is about to change."

## Cowbell and metal (verified)

Handbook section: `## Cowbell and metal` (lane S7 of T4, or its own track T5 when it needs tuning).

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (S7) | Steps | 1, 4, 7, 11, 13 (clave 3-2) | five hits; only the last shares a step with the clap | Cowbell and metal > Clave, 3-2; Cowbell > Start clean |
| TRIG (S7) | VEL | 88 on the first hit, 76 on the rest (range 70 to 95) | accent the start of the figure | Cowbell and metal > Keep it a hook; Cowbell (intro table) |
| TRIG (S7) | COND | 2:2 and !2:2 | alternating placements keep it fresh | Cowbell and metal > Keep it a hook; Cowbell > Alternating bars |
| TRIG (S7) | PROB | 90 | now and then a hit drops out | Cowbell and metal > Keep it a hook |
| TRIG (S7) | µTime | -4.2% to sit ahead of a hat | range -4.2% to 0 | Cowbell and metal (intro table) |
| TRIG (S7) | RTRG, RTIM, RVEL | OFF | single hits | Cowbell and metal > Keep it a hook |
| SRC (S7) | TUNE | to the key | metal is pitched whether you meant it or not | Cowbell and metal > Pitch; Cowbell > Watch out |
| AMP (S7) | ENVELOPE MODE | AHD | one setting for the kit | Cowbell and metal > Length and pan |
| AMP (S7) | DEC, REL | 32, 32 | long enough to ring, short enough to stay a hook | Cowbell and metal > Length and pan |
| AMP (S7) | OVER | 5 | a little drive | Cowbell and metal > Length and pan |
| AMP (S7) | PAN | +22 | a hook wants its own place | Cowbell and metal > Length and pan |
| AMP (S7) | VOL | 85 | loud enough to follow, quiet enough to live with | Cowbell and metal > Length and pan |
| FLTR 1 (S7) | TYPE | band-pass | the morph is the tone control for metal | Cowbell and metal > Tone |
| FLTR 1 (S7) | FREQ, RESO | 92, 32 | resonance turns a clank into a pitch | Cowbell and metal > Tone |
| FLTR 1 (S7) | ENV | 0 | a hook should sound the same every time | Cowbell and metal > Tone |
| FLTR 2 (S7) | BASE, WDTH | 42, 127 | WDTH 127 keeps it a high-pass | Cowbell and metal > Tone |
| SENDS (T4 supertrack) | SND2 | 15 on one step | the dotted 1/8 echo in the sends card | Cowbell and metal > Its own track, if it needs tuning |
| ROUTING (T4 supertrack) | ROUT | BUS 2 with the kit | shares the kit's room and bus | Cowbell and metal > Why it is built this way |
| OWN TRACK (T5, optional) | FX1 Comb ± Filter | SPD 0, DEP 0, SPH OFF, DTUN 14, FREQ to the key, FDBK 45, LPF 75, MIX 55; FDBK is bipolar, try both signs | tunes clanking metal; a comb on T4 would tune every drum | Cowbell and metal > Its own track, if it needs tuning; Cowbell > Why it is built this way |
| OWN TRACK (T5, optional) | FX2 Filterbank | F and G up, C and D down | a narrow band that cuts without volume | Cowbell and metal > Its own track, if it needs tuning |

Other points from the section:
- Swing moves the offbeat 16ths of a metal filler under the hats (Cowbell > Offbeat 16ths).
- Comedy: use it too often and it becomes comedy; four or five notes a bar at most (Cowbell (intro)).
- Swap: "Rim on the same clave, or a conga slap" (Cowbell (intro table)).
- A sudden loud ring means FDBK is too high (Cowbell > You should hear, Sounds wrong?).

Gaps: no MOD-page advice for the cowbell.

Quote (one line): "It is the percussion equivalent of a riff: one short syncopated figure the listener can hold onto."


## Crash and noise, including the FX riser (verified)

Handbook section: `## Crash and noise` (track T7, Single Player; the riser is "A riser instead" and the reverse swell is "A reverse swell" in the same chapter).

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (T7) | Steps | step 1, or the step before it; COND 8:8 on the crash | once every eight bars marks the top of the phrase | Crash and noise (intro); Crash > Top of the phrase; Crash > Build it in order > Start clean |
| TRIG (T7) | VEL | 110 (range 90 to 120) | it marks the phrase, so it can be loud | Crash > Build it in order > Start clean; Crash (intro table) |
| TRIG (T7) | µTime | 0 | a phrase marker must land | Crash (intro table) |
| TRIG (T7) | PROB | 100 | a phrase marker has to land | Crash > Build it in order > Start clean |
| TRIG (T7) | COND | 8:8 (once every eight bars); 4:4 for every four bars | a crash used more than once every four bars stops meaning anything | Crash > Top of the phrase; Crash > Every four bars |
| TRIG (T7) | RTRG, RTIM, RVEL | OFF | single hits | Crash > Build it in order > Start clean |
| TRIG (T7) | NOTE, PORT, PTIM | leave NOTE; PORT OFF | TUNE on SRC sets pitch; a drum should land on its pitch | Crash > Build it in order > Start clean |
| AMP (T7) | ENVELOPE MODE | AHD | every hit the same length | Crash > Length |
| AMP (T7) | ATK, HOLD, SUS | 0, 0, 0 | AHD only | Crash > Length |
| AMP (T7) | DEC, REL | 115, 115 | it should run into the new section | Crash > Length |
| AMP (T7) | PAN | 0 | a boundary marker belongs in the middle | Crash > Length |
| AMP (T7) | VOL | 80 | it will feel loud because nothing else does this | Crash > Length |
| FLTR 1 (T7) | TYPE, FREQ, RESO, ENV | low-pass, 110, 0, 0 | open; a crash wants its top | Crash > Tone |
| FLTR 2 (T7) | BASE, WDTH | 30, 127 | nothing of a crash belongs under the kick | Crash > Tone |
| FLTR 2 (T7) | SPRD, KEY.T | 0, 0 | middle; NOTE does not move the cutoff | Crash > Tone |
| SENDS (T7) | SND3 | 50 | most of a crash is its tail; Send 3 is the long Supervoid | Crash > The tail |
| ROUTING (T7) | ROUT | MIX AB; both inserts BYPASS | a crash needs no insert | Crash > Build it in order > Start clean |
| RISER (T7, trig) | SAMPLE SLOT | a noise sample on that trig only | a riser is a noise sample plus a filter envelope plus time | Crash > A riser instead |
| RISER (T7, trig) | COND | 4:4 | every fourth pass | Crash > A riser instead |
| RISER (T7, trig) | MODE | ADSR if the riser must last a set time: SUS 127, REL 30, trig LEN is its length; or AHD with HOLD | a riser that lasts the build | Crash > A riser instead |
| RISER AMP | ATK | 75 | the swell | Crash > A riser instead |
| RISER FLTR 1 | FREQ, RESO, ENV | 30, 22, +50 | the riser starts closed; resonance makes it climb; positive ENV opens the filter | Crash > A riser instead |
| RISER FLTR 1 | ATK | 70 (the handbook prints "F. ATK70"; read as the filter attack); DEC 100, SUS 90, REL 60 | the attack phase is the riser | Crash > A riser instead |
| REVERSE SWELL (T7, SRC) | PLAY MODE | REVERSE, on the swell trig only | a reversed sample still starts at its trig | Crash > A reverse swell |
| REVERSE SWELL (T7, SRC) | END / STRT | trim to fit; in REVERSE, END sets where playback starts and STRT where it ends | the peak lands on beat one | Crash > A reverse swell |
| FX (T7 optional) | Track FX | none for a crash; the handbook says duck it on the mix track's compressor, not by hand | a long crash eats the top of the first bar | Crash > Watch out |

Other points from the section:
- A crash, risers and noise hits share one Single Player with SAMPLE SLOT locks (Crash > Why it is built this way).
- Envelope mode is per track: if crash and riser share T7, pick the mode for the riser and give the crash SUS 0 and REL 115 (Crash > Watch out).
- Swap: "An open hat with long decay and a big SND3 on the downbeat" (Crash (intro table)).
- Riser recipe, from the handbook: "Noise riser: one long noise sample held across the bar with an LFO opening a filter. SPD 8 and MULT 8 is one cycle per 32 steps" (Crash > Noise riser). That is an LFO on the MOD page, which the handbook names; see the MOD note below.

MOD page: the noise riser uses an LFO opening a filter (SPD 8, MULT 8). The page name is given only in that text; the crash section does not set other MOD values.

Quote (one line): "A crash, a reverse swell or a noise sweep exists to mark a boundary: the top of a phrase."

## Chord stab (verified)

Handbook section: `## Chords and stabs` (track T6, Multi Player or Wavefinder, routed to BUS 3; chord mode and arpeggiator are in the same chapter).

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (T6) | Steps | 3, 7, 11, 15 (offbeats); two stabs a bar in dub | the whole harmonic content of most dub techno records | Chords and stabs (intro); Chords and stabs > Dub offbeat stab |
| TRIG (T6) | VEL | 100 (lower, 76 to 92, on answering stabs); range 70 to 100 | with VELOCITY MOD to FREQ, quieter stabs come out darker | Chords and stabs (intro table); Chords and stabs > Place it |
| TRIG (T6) | µTime | -4.2%, a notch ahead of the offbeat hat; -8.3% for a push | the two hits read separately | Chords and stabs (intro table); Chords and stabs > Pushed, against the grid |
| TRIG (T6) | COND | 2:2 and !2:2 | two chords alternating every pass | Chords and stabs > Two chords, alternating |
| TRIG (T6) | PROB | 100; 50 on an answering stab | the answer comes and goes | Chords and stabs > Place it |
| TRIG (T6) | RTRG, RTIM, RVEL | OFF | a chord roll is a stutter | Chords and stabs > Place it |
| TRIG (T6) | PORT, PTIM | OFF | the chord needs PLAY MODE POLY; portamento only in MONO or MONO LEG | Chords and stabs > Place it |
| TRIG (T6) | LEN | 1 step for a stab; 16 steps for a pad | in ADSR the trig LEN is how long the chord sounds | Chords and stabs > Stab or pad |
| TRIG (T6) | NOTE | as recorded | each trig keeps the notes played in step 1 | Chords and stabs > Place it |
| TRACK (T6) | PLAY MODE | POLY | so the whole voicing sounds | Chords and stabs > Start clean |
| CHORD | Voicing | lowest note at or above middle C; lower fights the kick | keeps the chord off the kick's range | Chords and stabs > Write the chord |
| CHORD | SHAPE | 1-3-5 or 1-3-5-7 with a scale chosen | diatonic chords from one key press | Chords and stabs > Three ways to make the chord |
| AMP (T6) | ENVELOPE MODE | ADSR (stab and pad) | the trig LEN decides how long it sounds | Chords and stabs > Stab or pad |
| AMP (T6) | ATK | 2 (stab); 55 (pad) | the one parameter that decides which it is | Chords and stabs > Stab or pad |
| AMP (T6) | DEC | 35 (stab); 90 (pad) | decay | Chords and stabs > Stab or pad |
| AMP (T6) | SUS | 0 (stab); 100 (pad) | a pad holds while the trig lasts | Chords and stabs > Stab or pad |
| AMP (T6) | REL | 20 (stab); 70 (pad) | runs after the trig ends | Chords and stabs > Stab or pad |
| AMP (T6) | OVER | 0 | chords distort badly | Chords and stabs > Stab or pad |
| AMP (T6) | VOL | 92 | under the drums | Chords and stabs > Stab or pad |
| FLTR 1 (T6) | TYPE | low-pass | harmonic sounds stay at the low-pass end | Chords and stabs > Tone |
| FLTR 1 (T6) | FREQ | 65 | the main expression control; ride it by hand | Chords and stabs > Tone |
| FLTR 1 (T6) | RESO | 20 | enough to hear the sweep, not to whistle | Chords and stabs > Tone |
| FLTR 1 (T6) | ENV | +25 | each stab opens, then closes | Chords and stabs > Tone |
| FLTR 1 (T6) | ATK | 0 | or each stab opens late | Chords and stabs > Tone |
| FLTR 1 (T6) | DEC, SUS, REL | 45; 0 stab / 10 pad; 20 | roughly the stab's length; a pad stays a little open | Chords and stabs > Tone |
| FLTR 2 (T6) | BASE, WDTH, SPRD | 32, 127, 15 | out of the kick's way; wider than the drums | Chords and stabs > Tone |
| FLTR 2 (T6) | DEL | 0 | or each stab opens late | Chords and stabs > Tone |
| FLTR 2 (T6) | RSET | ON | every stab opens from the start | Chords and stabs > Tone |
| FLTR 2 (T6) | KEY.T | 0 (raise if high chords sound dull next to low ones) | every chord gets the same cutoff | Chords and stabs > Tone |
| MOD (T6) | VELOCITY MOD | velocity to filter FREQ | quiet stabs come out darker | Chords and stabs > Tone |
| FX 1 (T6) | Panoramic Chorus | DEP 20, SPD 14, HPF 55, WDTH 100, MIX 45 | width for the chord without touching the drums | Chords and stabs > Duck, width and echo |
| FX 2 (BUS 3) | Compressor | THR 40, ATK 5, REL 40, MUP 5, RAT 4.00, SCS TRK1, SCF -30, MIX 110 | the duck that makes room for the kick | Chords and stabs > Duck, width and echo; Chords and stabs > Build it in order |
| SENDS (T6) | SND2 | 20, locked up on one stab to throw it | one stab a bar echoes into the gaps | Chords and stabs > Duck, width and echo |
| ROUTING | ROUT | BUS 3 | the compressor keyed from TRK1 can duck it | Chords and stabs > Build it in order; Chords and stabs > Why it is built this way |
| ARPEGGIATOR (optional) | MODE, SPEED, RANGE, ARP LENGTH | UP, 16th, 2, 8 | an arpeggio from two trigs | Chords and stabs > Arpeggiated |

Other points from the section:
- Chords need NOTE, polyphony and their own inserts, none of which a Subtracks lane has, so the chord gets its own track (Chords and stabs > Why it is built this way).
- Sources (three ways): CHORD mode; Multi Player; Wavefinder (Chords and stabs > Three ways to make the chord).
- Wavefinder: "A.POS with a looping ANIM shape makes the chord move while it is held, which is how a stab becomes a pad" (Chords and stabs > Three ways to make the chord).
- The handbook says the Wavefinder's FLTR page names are not described, so check names on screen (Chords and stabs > Tone).
- Arpeggiator belongs to the preset, not the pattern (Chords and stabs > Watch out).
- Send 2 feedback is shared by every track that uses it; use three or four repeats (Chords and stabs > Watch out).
- Swap: "The bassline, if the midrange is full. One of the two has to go, and the bass usually wins." (Chords and stabs (intro table)).

MOD page: only VELOCITY MOD to FREQ is named. No LFO advice for stabs.

Quote (one line): "Most techno has exactly one harmonic idea, and this is it: a chord, usually minor, usually short, usually off the beat."

## Bass and bassline (verified)

Handbook section: `## Bassline` (track T8, Single Player or Wavefinder, routed to BUS 3 with the chords; the acid line is a separate chapter, `## Acid line`).

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (T8) | Steps | between the kicks: 2 to 4, 6 to 8, 10 to 12, 14 to 16 | the bass moves between the kicks; never on a kick step | Bassline (intro); Bassline > Why it is built this way |
| TRIG (T8) | VEL | 64 to 100, accents on the shape (100 on the line's shaping notes, 64 on the rest) | accents make a line out of notes | Bassline (intro table); Bassline > Write the line |
| TRIG (T8) | µTime | 0; +8.3% for dub | late and full of space | Bassline (intro table); Bassline > Dub push |
| TRIG (T8) | LEN | 1 step; 2 on long notes | with ADSR, LEN is how long each note holds | Bassline > Write the line; Bassline > Dub push |
| TRIG (T8) | PROB | 100; 60 on funk ghost notes | ghosts come and go | Bassline > Funk octaves; Bassline > Write the line |
| TRIG (T8) | COND | 2:2 and !2:2 for a two-bar hook | call and answer from one pattern | Bassline > Call and answer; Bassline > Write the line |
| TRIG (T8) | RTRG, RTIM, RVEL | OFF | a roll in a bassline is a stutter | Bassline > Write the line |
| TRIG (T8) | PORT, PTIM | OFF | slides belong to the acid line (MONO LEG, overlapping notes) | Bassline > Write the line |
| TRIG (T8) | NOTE | the line as written; A plain letter is one octave, + is the octave above | the line is the tune | Bassline > Write the line |
| TRACK (T8) | PLAY MODE | MONO, set in track setup; every new note restarts the envelopes | one note at a time, like a bass synth | Bassline > Start clean |
| TRACK (T8) | OCTAVE | up one if the line sits low (track setup) | moves the whole preset by octaves | Bassline > The source (Wavefinder) |
| SRC (T8, Single Player) | TUNE | to the key (check against the kick or a tuner) | the key you play as A sounds as an A | Bassline > The source |
| SRC (T8, Single Player) | PLAY MODE | FORWARD | the note plays once per trig | Bassline > The source |
| SRC (T8, Single Player) | STRT | just past the silence | or every note sounds late | Bassline > The source |
| SRC (T8, Single Player) | END | the end of the note; pull in if the tail rings over the next | trims the tail | Bassline > The source |
| SRC (T8, Wavefinder option) | SLOT, POS, ANIM, A.POS, SPD, A.LEV | a wavetable; POS 20; ANIM Exp Down, one shot; A.POS +30; SPD by ear; A.LEV 0 | a pluck made of tone rather than filter | Bassline > The source |
| SRC (T8, Wavefinder page 2) | DETUNE, LEV | DETUNE a little, LEV 40 (0 if the low end turns vague) | oscillator 2 thickens the note | Bassline > The source |
| AMP (T8) | ENVELOPE MODE | ADSR | the trig LEN becomes the note length | Bassline > Length |
| AMP (T8) | ATK, HOLD | 0, 0 | a bass note starts on its step; HOLD is AHD only | Bassline > Length |
| AMP (T8) | DEC | 45 | how fast the note falls to SUS | Bassline > Length |
| AMP (T8) | SUS | 60 (lower for a plucked line; higher for an organ-like hold) | ADSR only | Bassline > Length; Bassline > Sounds wrong? |
| AMP (T8) | REL | 12 | short, so notes stay separate | Bassline > Length |
| AMP (T8) | OVER | 12 | harmonics a small speaker can play, before the filter | Bassline > Length |
| AMP (T8) | PAN, VOL | 0, 100 | a bass stays in the middle; the level against the kick is set on BUS 3 | Bassline > Length |
| FLTR 1 (T8) | TYPE | low-pass | round, with the harmonics trimmed | Bassline > Tone |
| FLTR 1 (T8) | FREQ | 55 | lower is rounder and further back; higher brings it forward | Bassline > Tone |
| FLTR 1 (T8) | RESO | 20 | a small peak makes each note speak | Bassline > Tone |
| FLTR 1 (T8) | ENV | +30 | every note starts bright and closes: the pluck | Bassline > Tone |
| FLTR 1 (T8) | ATK | 0 | or the pluck arrives after the note | Bassline > Tone |
| FLTR 1 (T8) | DEC | 30 | the length of the pluck; longer turns it into a wah | Bassline > Tone |
| FLTR 2 (T8) | BASE, WDTH | 20, 127 | clears the very bottom for the kick and rumble; raise BASE until the kick's weight comes back | Bassline > Tone |
| FLTR 2 (T8) | SPRD, DEL | 0, 0 | a bass stays mono; no delay | Bassline > Tone |
| FLTR 2 (T8) | RSET | ON | every note plucks from the top | Bassline > Tone |
| FLTR 2 (T8) | KEY.T | 20 (back to 0 if the octave notes poke out) | higher notes open the filter a little more | Bassline > Tone |
| MOD (T8) | VELOCITY MOD | velocity to filter ENV (track setup) | accented notes pluck harder than quiet ones | Bassline > Tone |
| MOD (T8) | (in ARP) | OFFSET, rotate, chance (per-step semitones) | a riff from one note | Bassline > A riff from one note |
| FX 1 (T8) | Dirtshaper | DRV 20, RECT 0, HPF 3, LPF 90, NOIS 0, N.FRQ 28, N.RES 0, MIX 45 | harmonics so the line reads on small speakers; MIX below 127 keeps the body | Bassline > Grit, duck and a throw |
| FX 2 (T8, BUS 3 compressor) | Compressor | SCS TRK1, set once in the chords step 4 | the bass and chords breathe together around the kick | Bassline > Grit, duck and a throw; Bassline > Build it in order |
| SENDS (T8) | SND2 | 0, locked to 50 on one high note | a dotted 1/8 echo on one note; on every note it is mud | Bassline > Grit, duck and a throw |
| ARPEGGIATOR (T8, optional) | MODE, SPEED, RANGE, N.LEN, ARP LENGTH, OFFSET | UP; 16th; lowest; short; 6; 0, 0, +12, 0, +7, +10 | a six-note riff from one held note | Bassline > A riff from one note |
| ROUTING (T8) | ROUT | BUS 3 | ducked under the kick through the BUS 3 compressor | Bassline > Start clean; Bassline > Why it is built this way |
| ROUTING (T8) | Inserts | FX1 Dirtshaper at MIX 0 (on from step 6), FX2 Bypass | off until the step that uses it | Bassline > Start clean |

Other points from the section:
- Bass needs NOTE, PLAY MODE MONO and its own inserts, none of which a Subtracks lane has, so it lives on T8 (Bassline > Why it is built this way).
- Swap: "The acid line, on the same track, when the style is acid" (Bassline (intro table)).
- Pattern examples in the handbook: Offbeat octave; Rolling sixteenths (warehouse); Dub push (dub); Funk octaves; Call and answer; Riff from one note (Bassline > ...).
- Clashes with the chord: the note is outside the key; move it to the nearest lit key (Bassline > Sounds wrong?).
- A high bass and a chord in the same register fight; keep the chord's lowest note above the bass (Bassline > Watch out).
- The arpeggiator belongs to the preset, so a riff set here plays in every pattern that uses the preset (Bassline > Watch out).
- Kick and bass tuning: tune the kick to the same root, then the bass to the kick (Bassline > Sounds wrong?).

Gaps: no LFO page advice for the bass. The Wavefinder FLTR page names are not described in the manual (Bassline > The source).

Quote (one line): "The rumble is felt; the bassline is heard."

## Acid line (bass variant, verified)

Handbook section: `## Acid line` (T8, in place of the bassline; the handbook's own acid style chapter is `## Acid techno`, not yet read in detail; see the unread list). Use only if the style is acid.

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (T8) | Steps | all sixteen, with a few rests (octave jumper: rests on 3, 8, 11, 16) | the rests are where the resonance rings | Acid line (intro table); Acid line > Octave jumper |
| TRIG (T8) | VEL | 90; accents 127 (2 to 4 a bar) | with VELOCITY MOD, 127 is the accent | Acid line > Accents and slides |
| TRIG (T8) | LEN | 1 step; 2 on a note that slides into the next | MONO LEG slides into a note still held at the next trig | Acid line > Accents and slides |
| TRIG (T8) | µTime | 0 | leave on the grid | Acid line (intro table) |
| TRIG (T8) | PROB | 100 | acid repeats like a machine; variation comes from the hand on FREQ | Acid line > Accents and slides |
| TRIG (T8) | RTRG, RTIM, RVEL | OFF (one 1/32 stutter a bar at most) | a roll is a stutter | Acid line > Accents and slides |
| TRIG (T8) | COND | none; 2:2 on one note when it needs a turn | the filter changes, the line repeats | Acid line > Accents and slides |
| TRIG (T8) | PORT, PTIM | PORT ON; PTIM 20 (longer for a sparse line) | glides between overlapping notes only | Acid line > Accents and slides |
| TRIG (T8) | NOTE | in A minor by default; ~ marks a slide | the line stays simple | Acid line (intro); Acid line > Accents and slides |
| TRACK (T8) | PLAY MODE | MONO LEG | a note that starts while the last is held keeps the envelopes running | Acid line > Start clean |
| TRACK (T8) | PORTAMENTO | MONO LEG | glide only between overlapping notes | Acid line > Start clean |
| TRACK (T8) | LOOP MODE | CONT | the cycle keeps looping through the release | Acid line > Start clean |
| SRC (T8) | PLAY MODE | FORWARD LOOP; STRT, LSTR 0; LEND, END at the end of the cycle; LOOP CROSSFADE 0 | a clean single cycle loops on its own | Acid line > Tune the wave |
| SRC (T8) | SAMPLE SLOT | a single-cycle saw (a square is the other shape) | the raw 303 tone | Acid line > Start clean; Acid line > Tune the wave |
| SRC (T8) | TUNE | to the key, checked against the kick or a tuner (hold [FUNC] and turn for octaves) | a single cycle's pitch depends on its length | Acid line > Tune the wave |
| AMP (T8) | ENVELOPE MODE | ADSR | LEN decides how long each note holds | Acid line > Length and drive |
| AMP (T8) | ATK | 0 | acid is sharp at the front | Acid line > Length and drive |
| AMP (T8) | DEC, SUS, REL | 60, 90, 8 | the notes settle, held notes do not dip, short release keeps notes separate | Acid line > Length and drive |
| AMP (T8) | OVER | 24 | drives the wave into the filter, where the bite comes from | Acid line > Length and drive; Acid line > Why it is built this way |
| AMP (T8) | PAN, VOL | 0, 90 | mono; leave room for the resonance | Acid line > Length and drive |
| FLTR 1 (T8) | TYPE | low-pass | acid is a low-pass sound | Acid line > The squelch |
| FLTR 1 (T8) | FREQ | 35 (the knob you ride) | the envelope does the opening | Acid line > The squelch |
| FLTR 1 (T8) | RESO | 90 (back off a notch if it whistles) | the cutoff sings | Acid line > The squelch |
| FLTR 1 (T8) | ENV | +45 | every note opens, then closes | Acid line > The squelch |
| FLTR 1 (T8) | ATK | 0 | or the squelch arrives late | Acid line > The squelch |
| FLTR 1 (T8) | DEC | 40 | the squelch itself; longer is wetter | Acid line > The squelch |
| FLTR 2 (T8) | BASE, WDTH | 15, 127 | keeps the lowest harmonics off the kick | Acid line > The squelch |
| FLTR 2 (T8) | SPRD, DEL | 0, 0 | mono | Acid line > The squelch |
| FLTR 2 (T8) | RSET | ON | every new note sweeps from the top | Acid line > The squelch |
| FLTR 2 (T8) | KEY.T | 30 (0 for a flatter line) | octave jumps scream a little | Acid line > The squelch |
| MOD (T8) | VELOCITY MOD | velocity to filter FREQ and AMP DEC | the accent | Acid line > The squelch |
| MOD (T8) | Voice LFO 1 | DEST filter FREQ, WAVE TRI, SPD 3, MULT 4, MODE FREE, DEP +10 | slow drift for when the hands are busy | Acid line > Ride it |
| FX 1 (T8) | Dirtshaper | DRV 35, RECT 0, HPF 3, LPF 85, NOIS 0, N.FRQ 28, N.RES 0, MIX 60 | distortion after the filter turns the squelch into a scream | Acid line > Ride it |
| FX (T8) | Compressor | on BUS 3, SCS TRK1 (set once in the chords step) | ducked under the kick | Acid line > Build it in order |
| SENDS (T8) | SND2 | 15 | a little dotted 1/8 echo widens a mono line | Acid line > Ride it |

Other points from the section:
- Save before a ride: [FUNC] + [KEYBOARD D#1] memorises the pattern; [FUNC] + [KEYBOARD C#1] brings it back (Acid line > Ride it).
- Phrygian gives the darkest colour; Aeolian (minor) is the safer choice (Acid line > Accents and slides).
- Resonance adds level quickly; check against the kick after every RESO change (Acid line > Watch out).
- A run of slides does not reopen the filter, because slid notes do not restart envelopes; break a long run with a LEN 1 note (Acid line > Watch out).
- Swap: "An outboard 303 through IN A/B, as on the Genre acid page" (Acid line (intro table)).

Gaps: the Wavefinder alternative's FLTR pages are not in the manual (Acid line > Tune the wave).

Quote (one line): "One saw wave, a resonant low-pass filter, and sixteenths where some notes slide into the next."

## Pad and atmosphere (verified; the riser is under Crash and noise)

Handbook sections: `## Atmosphere and noise` (T7, Single Player or Grainer, straight to MIX AB; the atmosphere chapter is `# Making atmosphere` and `## Where each effect can go`, read in part, see below). The pad that holds a breakdown is also described under `## Chords and stabs` ("Held chord", "Stab or pad"), and the handbook's "Pad or drone" bed is in `# Making atmosphere` > `## Four layers, four speeds` (read in part: moves every 4 or 8 bars, lives on T5).

| page | parameter | recommended value or range | why | handbook section |
|---|---|---|---|---|
| TRIG (T7) | Pattern | one long trig: LEN 16 steps, a loop that never restarts inside the bar | the default, usually right | Atmosphere and noise > One long trig; Atmosphere > Make it arrangement |
| TRIG (T7) | Two trigs per bar | refreshes the filter envelope and any LFO with SPH set | an alternative if the bed should reset mid-bar | Atmosphere > Refreshed twice a bar |
| TRIG (T7) | VEL | leave (level is VOL on AMP) | the bed's level is set on the AMP page | Atmosphere > Make it arrangement |
| TRIG (T7) | µTime | irrelevant | a bed has no hits | Atmosphere (intro table) |
| TRIG (T7) | PROB | 100 for the bed; 45 on event trigs | a creak or a voice never in the same place twice | Atmosphere > Make it arrangement; Atmosphere > Events, not a bed |
| TRIG (T7) | COND | 1ST for an intro (plays first pass only); 4:4 for a riser | an intro without a second pattern | Atmosphere > First loop only; Atmosphere > Make it arrangement |
| TRIG (T7) | RTRG, RTIM, RVEL, PORT | OFF; PORT OFF | a bed has no hits to repeat | Atmosphere > Make it arrangement |
| SRC (T7) | PLAY MODE | FORWARD LOOP; LOOP MODE CONT in track setup | loops for as long as the trig LEN and amp envelope allow; the fade-out does not stop dead | Atmosphere > Two machines built for this; Atmosphere > Start clean |
| SRC (T7) | SAMPLE SLOT | locked per trig, so the bed is never quite the same bar twice | avoids a loop sound | Atmosphere > Make it arrangement |
| SRC (T7) | TUNE | to the key on the SRC page | a bed is not played in pitch | Atmosphere > Make it arrangement |
| SRC (T7) | LOOP CROSSFADE | up (knob C) if there is a click at the loop point | hard loop edges | Atmosphere > Sounds wrong? |
| AMP (T7) | ENVELOPE MODE | ADSR | the trig LEN is the bed's length; REL is its fade | Atmosphere > Fade in, hold, fade out |
| AMP (T7) | ATK, DEC, SUS, REL | 40, 100, 110, 80 | a bed arrives, holds all bar, and fades after the trig | Atmosphere > Fade in, hold, fade out |
| AMP (T7) | AHD alternative | HOLD NOTE, DEC 110 | the same job in AHD mode | Atmosphere > Fade in, hold, fade out |
| AMP (T7) | OVER | 0 | drive on noise is just more noise | Atmosphere > Fade in, hold, fade out |
| AMP (T7) | VOL | 68 | if it is clearly audible, it is doing the wrong job | Atmosphere > Fade in, hold, fade out |
| FLTR 1 (T7) | TYPE, FREQ, RESO, ENV | low-pass, 60, 12, 0 | low enough that the bed sits behind the hats; no sweep | Atmosphere > Tone |
| FLTR 2 (T7) | BASE, WDTH, SPRD, KEY.T | 38, 127, 28, 0 | WDTH 127 keeps it a high-pass; SPRD for free width on a static sound | Atmosphere > Tone |
| MOD (T7) | LFO 1 | SPD 8, MULT 8, DEST filter FREQ, DEP small | one cycle per 32 steps | Atmosphere > Slow movement |
| FX (T7) | FX1 Low-pass Filter | SPD 32, DEP 55, SPH OFF, LAG 25, FREQ 55, RESO 25, SPRD 30 | a two-bar LFO that runs free | Atmosphere > Slow movement |
| FX (T7) | FX2 Degrader | BR about 11, OVER 6, SRR 18, DROP 4, RATE 0, DEP 0, FREZ 0 | a touch of DROP reads as tape | Atmosphere > Age and room |
| SENDS (T7) | SND3 | 25 | the same long reverb as the drums, so they share a room | Atmosphere > Age and room |
| ROUTING (T7) | ROUT | MIX AB; inserts Bypass for now | a bed has no transients to duck, so no bus | Atmosphere > Build it in order; Atmosphere > Why it is built this way |
| GRAINER (alternative) | Evolving pad | MODE RAND, AMNT 8, FADE 127, SHAPE 63, DIR 50% forward, DENS 64 to 127, SPRD about 20, PAN about 30, SCAN 0.25, SIZE 64 to 96, a long amp release | the manual's own starting point | Atmosphere > Two machines built for this |
| T5 Grainer (recipe) | SRC 1: TUNE 0, DENS 96, SIZE 80, POS 30, SCAN 0.25, SPRD 20, PAN 30; SRC 2: AMNT 8, DIR 50% forward, FADE 127, SHAPE 63, MODE RAND; AMP ADSR, ATK 70, DEC 80, SUS 110, REL 90; LFO 1 DEST POS, WAVE RND, SPD 2, MULT 4, DEP +12; LFO 2 DEST FREQ, WAVE SINE, SPD 5, MULT 4, DEP +8; one trig per chord, LEN as long as the chord; to BUS 4 | a held chord from two seconds of any recording that keeps shifting under the fingers | Six recipes > A pad out of any recording |
| GRAINER (alternative) | Clocked stutters | MODE SYNC, AMNT 1 to 4, FADE 127, SHAPE 5, DIR 100% forward, DENS about 16, SIZE about 16, SPRD about 20, PAN about 20, amp release 15 to 20 | the manual's own starting point | Atmosphere > Two machines built for this |
| GRAINER (alternative) | Filter | LO.G, LO.F, HI.F, HI.G, FREQ, RESO, TYPE, SPRD; no FLTR page 2 | the same shelving pair as the Shape machine | Atmosphere > Two machines built for this; Atmosphere > Tone |
| ROUTING (T7 when tape is wanted) | Warble on a bus | add Warble on a bus (offered on buses and the mix track, not on tracks 1 to 8) | tape character | Atmosphere > Why it is built this way |

Other points from the section:
- Riser into the drop: one long noise trig every fourth pass, with the Low-pass Filter LFO at SPD 32 opening across two bars (Atmosphere > Riser into the drop).
- Crash, risers and atmosphere share T7, so they share the envelope mode and the inserts too (Atmosphere > Watch out).
- Deleting or moving a sample on the SD card breaks every project that used it (Atmosphere > Watch out, p. 26).
- Swap: "The long reverb on Send 3, fed a little harder from the drums, when you need the track back" (Atmosphere (intro table)).
- Sounds pasted on: send to the drums' reverb with SND3 (Atmosphere > Sounds wrong?).

Gaps: the pad that is a sustained chord is on the chord track (see Chord stab). The rest of the "Making atmosphere" chapter is on the unread list.

Quote (one line): "Everything that is not a hit and not a note: vinyl crackle, room tone, a held drone."


## Buses, sends and mix tracks (verified)

Handbook sections: `## Routing and the mixer` (the overview and the routing key), `## Six reference chains` (`### The rumble bus`, `### The drum glue bus`, `### The three sends, in parallel`, `### The music bus`, `### The master`), `## Machine by machine`, `## Where each effect can go`, `# Making atmosphere` > `## Space, and when a bus beats a send`, and `## What the manual pins down`.

### What each track kind is for

| track | what the handbook says | handbook section |
|---|---|---|
| Tracks 1 to 8 | audio or MIDI; 2 insert FX each; 3 send levels each | the overview table at the top of the sequencer chapter (`## The shape of it`) |
| Tracks 9 to 12 (buses) | "A track other tracks are routed into, so one chain of effects treats them together" | `## The words, in plain English` (glossary, Bus) |
| Tracks 13 to 15 (sends) | "A track that takes a copy of other tracks through one effect and returns it" | glossary (Send) |
| Track 16 (mix) | "levels, the main effect and the audio input routing"; one main FX machine | glossary (Mix track); `### The master` |
| Routing | an audio track goes to the mix, a pair of outputs, or any of the four buses; buses and sends cannot feed another bus, so a chain ends at the mix track | `## The shape of it` (intro paragraph) |

### Routing and sidechain setup (steps the handbook gives)

1. FUNC + MUTE opens ROUTING. Send the drum tracks to BUS 1 (`## Routing and the mixer`).
2. On the bus, put a Compressor on FX2 and set SCS to TRK1, so the kick ducks the group (`## Routing and the mixer`; SCS only exists on Bus and Mix tracks).
3. Compressor values for the duck, when the bus is the rumble: SCS TRK1, SCF -40 (negative is a low-pass, so it reacts to the kick's bass), THR 30, RAT 6.00, ATK 2, REL 35, MUP 8, MIX 127 (`## Rumble`, step "Make it breathe").
4. The music bus: BUS 3 with FX1 Filter Folder and FX2 Compressor, SCS TRK1, SCF negative "so the music breathes around the kick" (`### The music bus`).
5. The Subtracks supertrack owns the FX pages for all eight lanes; a whole kit goes to a bus with one ROUT setting (`## Clap`, step "Start clean, and set up the kit").

Sidechain limit: "The Compressor only offers SCS on Bus and Mix tracks, so a compressor sitting on track 1-8 cannot be ducked by the kick" (`## What will bite you`). Its SCS can also read BUS 1 to 4 (`### The master`).

### Each bus and send, as the handbook sets them

| unit | effect and values | what it is for | handbook section |
|---|---|---|---|
| BUS 1 (rumble) | FX1 Supervoid Reverb (DEC 95, GAIN 40, HPF 35, LPF 70, MIX 127); FX2 Compressor (SCS TRK1) | the kick's low treatment and its pump | `### The rumble bus`; `## Rumble` |
| BUS 2 (drum glue) | FX1 Dirtshaper (DRV 10, RECT 6, HPF 10, LPF 90, NOIS 0, MIX 45); FX2 Compressor (THR 50, ATK 6, REL 35, MUP 4, RAT 3.00, MIX 90) | one glue for the hats and percussion kits; "SCS TRK1 only if you want the whole kit to pump with the kick" | `### The drum glue bus` |
| BUS 2 (drum glue, tilt) | LO.G -16, LO.F low, HI.G +16, HI.F high, WDTH 63, ENV 0 (Shape machine) | a gentle tilt across the kit: less mud, more air, no insert slot used | `## Machine by machine` > `#### The drum glue bus, BUS 2` |
| BUS 3 (music) | FX1 Filter Folder (ILEV up, HP to keep the fold out of the low end, FOLD to taste, TYPE low-pass 4, DIST low); FX2 Compressor (SCS TRK1, SCF negative) | chords and bass ducked together under the kick | `### The music bus` |
| BUS 3, duck on the chord | Compressor FX2: THR 40, ATK 5, REL 40, MUP 5, RAT 4.00, SCS TRK1, SCF -30, MIX 110 | the duck that makes room for the kick | `## Chord stab` (Duck, width and echo) |
| BUS 4 | free in the one-project layout; used for a pad from any recording (Grainer, OUT to MIX AB) | the handbook's pad recipe | `## Six recipes` > `### A pad out of any recording`; `# Making atmosphere` > `## Where it lives` |
| SEND 1 (room) | Steel Box Reverb: SIZE 40, FDBK 55, BRIT 80, PRE 8, WDTH 90, DIFF 70, LOWC 45 | the room for claps, snare, congas; the room on the drums | `### The three sends, in parallel` |
| SEND 2 (echo) | Saturator Delay: TIME 24 (a dotted 1/8), X ON, WID 40, FDBK 45, HPF 40, LPF 75 | a dotted 1/8 ping-pong with three or four repeats; one throw per step, not every hit | `### The three sends, in parallel`; `## Rim and click` |
| SEND 3 (tail) | Supervoid Reverb: PRE 15, DEC 110, FREQ 55, GAIN 70, HPF 45, LPF 85 | crashes, rides, atmosphere | `### The three sends, in parallel`; `### Send 3, the long tail` (PRE 20, DEC 118, FREQ 45, GAIN 50, HPF 50, LPF 75) |
| SEND 3 alternative | Rumsklang Reverb (PRE 30, EARLY 25, DAMP 70, SIZE 110), send-only | large spaces | `### Send 3, the other way` |
| MIX track (master) | Compressor: high THR, RAT 1.50 to 2.00, slow ATK, so the gain reduction bar barely twitches; "1 to 2 dB of reduction" in dub | the master glue; SCS can read BUS 1 to 4 | `### The master`; `## Dub techno` (Routing and FX) |
| MIX track, filter | Multimode Filter exists only on the mix track | performance filter | `### The master`; `## Where each effect can go` |

Sends have no MIX: "A send has no MIX: the SND level on each track is the mix" (`### The three sends, in parallel`). Each send is one effect for the whole project. On a Subtracks track SND1 to SND3 belong to the supertrack, one level for the whole kit; lock them per step for exceptions (`## Clap` > Room and glue; `### The three sends, in parallel`).

### Which effect can go where (handbook table, `## Where each effect can go`)

Columns: tracks 1 to 8 (2 insert slots), bus (2 slots), send (1 slot), mix (1 slot). Filled dot means offered. The handbook's own table, read from the HTML:

- Offered on all four: Bypass, Compressor, Daisy Delay, Panoramic Chorus, Saturator Delay.
- Offered on tracks, buses and mix, not send: Chrono Pitch, Comb ± Filter, Degrader, Dirtshaper, Filterbank, Frequency Warper, Infinite Flanger, Low-pass Filter, Phase 98.
- Not on tracks 1 to 8, but on bus, send and mix: Steel Box Reverb, Supervoid Reverb.
- Bus and mix only: Warble.
- Send only: Rumsklang Reverb.
- Filter Folder is offered on tracks, buses and sends, not the mix.
- Mix only: Multimode Filter (the only filter missing from tracks 1 to 8, which have their own FLTR page).

Reverbs are on buses, sends and the mix only: "Reverbs cannot be inserts on tracks 1-8" (`## Rumble`, Why it is built this way).

### When a bus beats a send (handbook)

- "Sends run side by side and route only to the outputs, so Send 2's echoes never reach Send 3's reverb." For repeats that dissolve into a tail, put both on a bus (`### Echo into reverb needs a bus`).
- A bed has no transients to duck, so it goes straight to MIX AB and saves a bus (`## Atmosphere and noise`, Why it is built this way).
- Gating a bus: with ENV off zero and ATK 0, each trig on the bus track moves the level, so a bus can be gated or ducked from its own sequence (`### A bus you want to gate`).

### Style notes (dub techno, read in this pass)

From `## Dub techno` (the chapter sits at about line 5858 of the converted text): tempo 126 to 128, start at 126; swing 57%; offbeat hat T3 S2 at +8.3% (left out of the choke group so the tail washes under the shaker); shaker T3 S1 PROB 70 on steps 6 and 14, no µTime; rim T4 S1 +16.7%; chord stab T6 at -4.2% and hat at +8.3% (a 14 ms pocket on step 3); send 2 TIME 24, FDBK 60 to 70; send 3 Supervoid with a long DEC; mix track Compressor with slow ATK and 1 to 2 dB of reduction. The style chapter is one example of the roles above, not a separate rule set.

Quote (one line): "Clean the reverb before it exists" is the handbook's advice for a send with the Shape machine in front (`# Making atmosphere` > `### A halo without a shimmer reverb`).


## Not found in the handbook (verified against the handbook text read)

Read as: the handbook gives no advice for these, so the output says "no advice" rather than a value.

- MOD page, per role. The handbook names VELOCITY MOD in these places only: closed hat (to AMP DEC), snare (to AMP DEC and FLTR FREQ), bass (to FLTR ENV), chord stab (to FLTR FREQ), acid line (to FLTR FREQ and AMP DEC), shaker (to AMP DEC and FLTR FREQ, in the dub style). For kick, rumble, clap, rim, open hat, ride, tom, cowbell, congas, crash and the bed: no MOD-page advice in the sections read.
- Loop and chop: not in the role list, and the section (`## Loop and chop`, about line 4100 of the converted text) was not read in this pass.
- Mix track levels: no numeric level target for the mix track or for the buses. Only per-role VOL values are given (for example kick 108, clap 105, closed hat 88). The handbook does say samples play 22 dB down for headroom (`## What the manual pins down`).
- Subtracks sidechain: no advice to sidechain a single lane. SCS only exists on Bus and Mix tracks (`## What will bite you`), so the duck has to be a bus compressor.
- Wavefinder FLTR pages: "The manual does not describe the FLTR pages of Wavefinder, so check the names on the screen" (`## Chords and stabs`, `## Bassline`).
- Acid line on the Wavefinder: the FLTR page names are not in the manual (`## Acid line`).
- Pad: no pad chapter as such. Pad advice is in `## Chords and stabs` (Stab or pad), `## Atmosphere and noise`, and the "Pad or drone" bed in `# Making atmosphere` (moves every 4 or 8 bars, lives on T5). The "A pad out of any recording" recipe (`## Six recipes`) is read; its values are the row "T5 Grainer (recipe)" in the table.
- Texture or soundscape: `## Atmosphere and noise` and `# Making atmosphere` > `### Bed` (moves every 6 to 13 bars, lives on T7) and `### Events`.
- FX riser: `## Crash and noise`, "A riser instead" (ADSR, ATK 75, ENV +50, filter ATK 70). The riser's LFO is in `### Noise riser`.
- Two gaps in the riser text: the handbook prints "F. ATK70" for the filter attack (read as the filter attack). The LFO riser is described in words only.
- Trig conditions and retrig: the handbook never says what ends a roll ("The manual documents RTRG, RTIM and RVEL but never says what ends a roll", `## What will bite you`). The clap, snare and tom sections repeat that note.

Not read in this pass (the list at the end has the details): the style chapters for warehouse, acid techno, funk techno and the one-project four-style layout; the LFO page and mod envelope chapter; "Under the drums, not on top" and "Atmosphere as arrangement"; the detail of the Degrader, Filterbank and other machines in `## Machine by machine`.

## Still unread (running list)

Not read in this pass, so no claim is made for them:

1. `## Loop and chop` (about lines 4100 to 4351 of the converted text). Not in the role list.
2. `## Funk techno` (about 6284 to 6432) and its per-role values.
3. `## Warehouse techno` (about 5972 to 6130) and `## Acid techno` (about 6131 to 6283). The acid line section (`## Acid line`) is read.
4. `## µTime in numbers`, `## Swing in numbers`, `## Tempo map`, `## One project, four styles` (about 5764 to 5857). Swing and µTime values for the roles are in the role sections, but the numbers chapter was not read.
5. `## Machine by machine`, after the Dirtshaper and Compressor entries: Degrader (about line 5660), Saturator Delay, Daisy Delay, Comb ± Filter, Filterbank, Filter Folder, Low-pass Filter and the reverbs (about lines 5660 to 5757).
6. `## Movement that never repeats` (about 6878), with `### The LFO page, set for slow work` and `### The mod envelope`.
7. `# Making atmosphere`: `## Four layers, four speeds` (read in part), `## Where it lives` (about 6788 to 6870) and `## Six recipes` other than "A pad out of any recording" (about 7007 to 7115).
8. `## Under the drums, not on top` (about 7115), `## Atmosphere as arrangement` (about 7140), `## What bites` (about 7163) and `## The words` (about 7205).
9. The TRIG pages, knob by knob (`## The TRIG pages, knob by knob`, about line 5536). The handbook sections for each role were read, but this reference page was not.
