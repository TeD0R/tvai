# Dub techno musicology: targets for production work

Read this before any production work (HANDOVER item 17). It merges four research reports written on 2026-11-02 by haiku agents and checked by the main session. The detail, every source and every measurement script are in the reports:

| Topic | Report |
|---|---|
| 1 Noise as a spectre, 3 Organic sound | `docs/data/musicology-A-noise-organic.md` |
| 2 Orphic experience, 4 Repetition | `docs/data/musicology-B-orphic-repetition.md` |
| 5 The kick drum, 6 Timbre design | `docs/data/musicology-C-kick-timbre.md` |
| 7 Atmosphere | `docs/data/musicology-D-atmosphere.md` |

Status labels: **measured** (by script, on the user's library or the card), **sourced** (a named article, paper or the manual), **inference** (ours, not sourced). Every section is UNCONFIRMED until the user auditions a project built from it. Nobody has listened; the user does.

Main-session checks (2026-11-02):
- Agent C: BD Hybrid Bullet body 52.5 Hz (report 53), decay to -30 dB 180 ms in 10 ms frames (report 210 ms), CHORD Ken 929 ms (report 929). Holds.
- Agent B: Dax J "Celestial Dub" is 326.9 s, which is 189 bars at 138.9 BPM (report 189). Holds.
- Agent A: swing range 50 to 80 %, default 50 % (manual line 1547). Holds.
- Agent D: **corrected.** It read the send FX list as Bypass, Compressor, Daisy Delay and Filter Folder only. The manual list continues on p. 101 with Panoramic Chorus, Rumsklang Reverb, Saturator Delay, Steel Box Reverb and Supervoid Reverb before the MIX EFFECTS heading. Sends can hold reverbs; Rumsklang is send-only. Fixed in the report; Hindsight correction filed.

Sources read in full across the four reports include Attack Magazine ("Basic Channel-style dub techno", "dub techno synth chords"), Sound on Sound ("Dub Mixing", "Using Reverb & Delay"), Garcia 2005 and Butler 2001 (Music Theory Online), The Quietus on Basic Channel, Gridface (Stephen Hitchell), Headphone Commute (Robert Henke), the Michael Veal interview (Afropop) and the Red Bull Music Academy 2008 lecture. Many others were search snippets only and are marked so in the reports.

## 1. Noise as a spectre

- Literature: hiss and crackle as a ghost of the medium (Fisher on hauntology, through secondary copies; Finlayson on Basic Channel). No source gives a level. (A, 1a)
- Targets (inference from 5 measured library tracks): a continuous bed 30 to 40 dB under the mix in the 8 to 16 kHz band; it stays audible in breaks (about -10 dB against the loud sections); wide (correlation 0.3 or lower) or a centred mono ghost. (A, 1b)
- Tonverk: a Single Player track with a long noisy texture, at low LEV, a little Send 2 so the noise sits in the echo; crackle one-shots on a Subtracks slot. Warble N.LEV adds noise that MIX does not scale (manual A.3.20). (A, 1c)
- Measured candidates (main session): `3-Textures/Field/Blöta Dagar.wav` (rain) is the most noise-like factory texture: centroid 7.7 kHz, flatness 0.012, level range 11.6 dB over 12 s. `Recordcrackles_7.wav` (0.76 s) for crackle hits.

## 2. Dub techno as Orphic experience

- Literature: no source applies the Orpheus frame to dub techno; the descent and backward glance are our reading (inference). Sources describe depth by removal: elements drop away, the echo carries what is gone. (B, 1.2)
- Targets (measured, 3 library tracks): the first deep break falls 30 to 60 % into the track; it lasts 8 or 16 bars; low band drops 3 to 6 dB, full mix 2 to 4 dB; the full mix returns within 0.2 dB after the break; the end thins over 8 to 16 bars (mid or high down 2 to 5 dB). (B, 1.3)
- Tonverk: breaks and thinning are patterns without kick and bass; the return is the full pattern; chain order sets where the break falls. (B, 1.4)

## 3. Organic sound

- Literature: analogue gear and hand mixing as method (Hitchell: no computer; von Oswald mixing by hand on faders); saturation on the drum bus (Attack). No source gives drift in cents or ms. (A, 2a)
- Targets: velocity variation on ghost hits 16 to 40 units below the main hits (inference); hat timing offsets of 5 to 15 ms (inference); swing 50 to 80 % (manual). (A, 2b)
- Tonverk: velocity per trig (spec `v` bytes), micro timing and swing on the device (manual p. 29, p. 42); Degrader or Dirtshaper on a chord or hat. The user's own A06 kick chain in AI TECHNO 01 (Dirtshaper, then a parallel compressor at MIX 45) is this kind of choice (`docs/findings.md`, 2026-11-02).

## 4. Repetition

- Literature: Garcia (pleasure of repetition), Butler (layering and change by addition and removal). (B, 2.1)
- Targets (measured): track 180 to 190 bars (5.5 to 5.8 min); main changes every 16 or 32 bars (median 24); small changes every 4 to 8 bars at 2 to 5 dB; no big change at 4 or 8 bars. Tempo measured 128 to 139 BPM in the user's library; Wikipedia gives 110 to 125 (not verified). (B, 2.2)
- Tonverk: CHANGE is in steps (16 per bar: CHANGE 64 is 4 bars); per-track length gives polymeter drift; filter and feedback moves need LFOs or p-locks on the device. (B, 2.3)

## 5. The kick drum

- Literature: soft, deep, rounded, often filtered; sits under the chord echo. (C, 1a)
- Targets: body about 50 to 55 Hz, decay to -30 dB 150 to 250 ms, soft attack, dry (no send). (C, 1b)
- Tonverk: `BD Hybrid Bullet.wav` fits every target (body 53 Hz, decay 180 to 210 ms, centroid 97 Hz over 500 ms). Alternative `BD Sahara.wav` (decay 470 ms). The manual gives no ms scale for DEC, so shortening is done by ear. (C, 1c)

## 6. Timbre design

- Literature: minor 7th, 9th or 11th chord, short stab, low-pass or band-pass filtered, feeding a dotted-eighth delay (Attack, sourced). (C, 2a)
- Targets: stab 0.5 to 1 s, decay to -30 dB about 0.5 s, centroid under about 1 kHz. (C, 2b)
- Tonverk: `User/Elektron Site/Twin Shot Sound Pack/CHORD Ken.wav` (Am9 spread A2 E3 A3 C4 E4 G4 B4, 929 ms, centroid 939 Hz); alternative `CHORD Bibblan.wav` (C minor 11th type). No factory chord is a short stab (all ring over 3.7 s). Pad that matches the Am9: `2-Tonal/Pads/Washed Away Am9.wav` (centroid 243 Hz, main-session measurement). (C, 2c)

## 7. Atmosphere

- Literature: reverb as glue and space, echo as a rhythmic device (Veal); filter the delay return; send effects 100 % wet (Sound on Sound). (D, a)
- Targets: echo 1/8 dotted (346 ms at 130 BPM, 360 ms at 125); 4 or 5 audible repeats (feedback about 55 to 60 %, inference); return high-pass 200 to 300 Hz and low-pass 5 to 8 kHz (inference); reverb decay 1.2 to 2.5 s (inference); kick and bass dry; chords 30 to 60 % wet, pad 60 to 80 % (inference). The reference is mono below 120 Hz (side 30 dB under mid, measured). (D, b)
- Tonverk: Send 2 is Saturator Delay (TIME 24 = 1/8 dotted, manual A.3.17); a reverb (Supervoid, Steel Box or Rumsklang) on Send 3 is set on the device, because the spec format has no send machine keys. (D, c, corrected)

## Applied in

| Spec | Findings applied | Not applied, and why |
|---|---|---|
| `specs/dub_techno_01.toml` (2026-11-02) | 1 rain bed and crackle; 2 break at 50 to 59 %, 16 bars, no kick, sparse bass (offline render: full mix -5.2 dB, below 120 Hz -6.0 dB against the groove; return within 0.1 dB), thinning outro; 3 velocity variation on shaker and hats; 4 sections of 8, 16 and 32 bars, 176 bars; 5 BD Hybrid Bullet dry; 6 CHORD Ken with Washed Away Am9; 7 Send 2 delay on chord and hats, Send 3 on pad and chord | swing, micro timing, filter moves, delay feedback and send machines are device settings the spec format cannot write (listed in the spec header) |
