# The Tonverk as the centre of a DAWless setup (research, 2026-12-11)

Why: the user found that arranging by copying one pattern into a pattern per section
(`tvai arrange-pattern`) creates work. Every copy holds its own sounds, so changing the kick later means
changing it in every pattern or rebuilding (user, 2026-12-11). The setup is the Tonverk alone plus a Korg
monologue that will be sampled into it; no DAW.

Sources: the OS 1.4.1 manual (`references/manual/tonverk-manual-os1.4.1.txt`; no OS 1.5.0 manual exists here),
the OS 1.5.0 and 1.5.1 release notes (elektron.se), and the Elektronauts thread "Arrangement on the Tonverk"
(January 2026).

## What the manual says, and what it means for the problem

- A pattern holds its own copy of every track preset: "A pattern contains: All the presets used on the pattern's
  tracks" (section 9, p. 33), and an imported preset "becomes an independent copy" (p. 33). So the problem the
  user hit is built into the device. Every new pattern copies its sounds, whether the copy is made by us or on the
  device (pattern copy and paste, section 10.10).
- Song mode (10.11, p. 47 to 49) is Elektron's arrangement tool. A song has up to 99 rows, and a project up to 16
  songs. Each row has its own:
  - PTN: the pattern. Several rows can name the same pattern.
  - ROW PLAY COUNT and ROW LENGTH (2 to 1024 steps, so a row can play 64 bars of a 16-step pattern).
  - ROW TEMPO.
  - ROW MUTE: "mute the tracks of the pattern on the selected row ... Use the [TRIG]/[SUBTRACKS] keys", so single
    Subtracks voices can be muted too (the kick alone, the open hat alone).
  - LABEL (Verse, Chorus and so on).
- So a whole arrangement can be one pattern with many rows. Each row names A01, sets its length, and mutes what
  should not play. A change to the kick in A01 is heard in every row at once. This is the answer to the user's
  problem, and it is the device's own design.
- The Elektronauts thread (January 2026, OS 1.1 to 1.2) says song mode "can't lock mutes". The OS 1.4.1 manual
  has ROW MUTE, so that claim is out of date.
- CREATE ROWS FROM CHAIN (10.11.2) turns a chain into rows. Rows survive SAVE and power-off; chains do not
  (10.1.3).
- Extra patterns are worth it only where the trigs differ: a fill, or a break with a different hat line. Copy A01
  on the device only for those. A sound change then has to be repeated there, so keep such patterns few.
- PERFORM mode (10.12) and the memorize and recall keys (10.10.6; per pattern since OS 1.5.0) are for live tweaks
  that should not be saved. They do not solve the arrangement problem.
- Patterns across a song need not differ in sound. Gradual change comes from live knob moves recorded while the
  song plays, or from LFOs. The Elektronauts thread suggests performance macros so that parameters do not jump at
  a pattern change.

## The monologue

- Sequencing: the Tonverk's MIDI OUT (5-pin) goes to the monologue's MIDI IN; a track with the MIDI machine
  sequences it (MIDI tracks 1 to 12, section 5.3.6; OS 1.5.0 adds MIDI on the send tracks, 15 in all). OS 1.5.0
  also makes the Tonverk a USB MIDI host. The release notes say it supplies up to 500 mA at 5 V to a controller.
  Whether the monologue's USB port is class compliant and whether it can run from that has not been checked.
- Sampling: the monologue's output goes to IN A/B. The AUTO SAMPLER (16.3, p. 73) plays notes over MIDI and builds
  a multi-sampled instrument itself, and it measures latency and release. The single-note Recorder (16.2) is for
  one-shots and loops. A sampled monologue then plays on a Multi Player track like any other sound, so it follows
  the same song rows.

## Proposed workflow

1. Sound and groove: the user perfects one pattern (A01) on the device, as now. When it has the monologue, it
   records it with the AUTO SAMPLER first.
2. Arrangement: a song over A01. Rows like the Banyan draft (`specs/arrange/confident-transition-banyan.toml`):
   each section becomes one row with PTN A01, ROW LENGTH = bars x 16 steps (or a play count) and ROW MUTE for the
   tracks and voices that rest. No pattern copies.
3. Later changes: edit A01; every row follows. Edit the rows to change the arrangement.
4. Tool support: `tvai` writes the rows from a plan, which needs the song storage decoded. No backup holds a song
   yet (all of `backups/card` searched, 2026-12-11). One song saved on the device is the sample to decode, and
   the device refuses a project with key shapes it never wrote (AI TECHNO 01 V3), so the format cannot be
   guessed.

## Online search for a project with songs (2026-12-11)

- I found no public Tonverk project that holds songs, and no public spec of the project format.
  - Free project downloads: only Bejensed TV01 (Gumroad, free with an email at checkout). It has demo patterns,
    no songs are mentioned, and no OS version is stated.
  - Overlook (brkbeats.dev, paid, closed source) reads and writes OS 1.5 projects. Its author wrote that song
    mode was still unmapped, but a later update says it writes songs; its format is not published.
  - Tontools (Elektronauts) has a read-only parser; its source is not linked.
- Elektron has announced a browser-based editor (Elektron Labb). It may expose songs later.
- Conclusion: one song saved on the device is still the only source for the song format.
