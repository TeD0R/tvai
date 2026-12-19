# Why our AI songs sound AI, and why they mix badly (research, 2026-11-05)

Status: RESEARCH, measured on today's 20 ACE-Step 1.5 takes (ARABIAN DREAMS v2, ANCIENT ECHO, BULGARIAN DREAMS, all
`--eval`, unmastered) against the three house references in `references/house/` and the user's AI reference
(`references/ai_songs/videoplayback.webm`, a Suno-style song). Nothing here has been auditioned: every "sounds like"
is a prediction from the numbers until the user listens.

The user's question (2026-11-05): what makes AI songs sound AI and not organic, and how to prevent it in future
projects; and why the deep house songs start very gently, after which the vocal and the bass hit much harder than
they should.

Scripts (both new today, standalone, report only): `tools/research/ai_tells.py` (level arc, low-end arc, high-band
flicker, stereo of the top band, spectral comb, vocal-to-music level from stems) and `tools/research/vocal_tells.py`
(pitch flutter, sibilance share, breath or room between phrases). Raw output: section 6.

## 1. What the literature says

Two kinds of tell. The first kind is in the sound itself and comes from the decoder; the second is in the music and
the mix, and comes from how the model plans a song. Detectors use both; listeners mostly hear the second kind plus the
audible part of the first.

**Sound (decoder) tells**
- Every current generator (Suno, Udio, Stable Audio, ACE-Step 1.5) makes a compressed latent and decodes it to audio
  with a neural decoder. Upsampling layers in that decoder put small, fixed spectral peaks into every output; the
  peaks depend on the architecture, not on the training data or the seed, and a simple classifier finds them with
  over 99 % accuracy (Afchar et al., Deezer, ISMIR 2025, "A Fourier Explanation of AI-music Artifacts",
  arXiv 2506.19108). They are a fingerprint, small and narrow, not the main thing people hear.
- What people describe hearing (producer and tool-maker write-ups, not peer reviewed, and the band edges differ
  between them): a metallic or glassy shimmer between about 5 and 16 kHz, a top end that is "dull one bar and fizzy
  the next", a smeared reverb sheen across the stereo image, ringing around transients, brittle 2 to 4.5 kHz, and mud
  in the low mids. Limiting and brightening make the shimmer louder, because a mastering chain treats it as music.
- ACE-Step's own paper (v1, arXiv 2506.00045) names the autoencoder as the quality ceiling and reports that 1D VAEs
  "exhibited persistent high-frequency artifacts in the generated vocals". ACE-Step 1.5 uses such a 1D VAE
  (Oobleck, 48 kHz stereo). Its repo now offers a drop-in community VAE (`scragvae`, `docs/en/ALT_VAE.md`) for
  comparing "timbre, transient handling, and vocal grain", and a sampler correction (DCW, `docs/en/DCW.md`).

**Vocal tells** (The Vocal Market, 2026; producer practice, not measured studies)
- A fast, shallow pitch flutter on held notes over about 1.5 s, unlike a singer's 5 to 7 Hz vibrato.
- No breaths between phrases; phrasing exactly on the grid (singers sit 5 to 30 ms off it); soft consonant attacks.
- Long vowels whose formants do not move ("formant plateau"), the hardest to fix.
- Metallic sibilance at 5 to 8 kHz; a sterile tone with no mic colour, saturation or compression.

**Music and structure tells**
- Detectors that look at the whole song (SONICS, arXiv 2408.14080) do better the longer the excerpt: the giveaway is
  partly in long-range form (how verses repeat, how energy develops), not only in the sound. Newer work (Sofia,
  arXiv 2606.16612) gets its generalisation from three music-level cues: the singing (expression and timbre), the
  audio effects and space, and the global structure.
- Producers who flag suspected AI tracks point to vocals and melodic parts that "stutter at the exact same moment"
  and a sharp background hiss.

**How deep house is normally mixed** (Attack Magazine, Weapon Sounds, Unison, Beatkey; practice, not standards)
- DJ intro: 16 to 32 bars of drums from bar 1, then bass and a pad come in; the outro mirrors it. The kick is there
  from the first bar so a DJ can mix in.
- Kick and bass: kick fundamental about 45 to 60 Hz; bass ducked by the kick (1 to 3 dB of gain reduction, fast
  attack, release timed to the tempo); everything under 100 to 120 Hz mono.
- Vocal: high-pass 100 to 250 Hz, a cut at 200 to 400 Hz, a lift at 2 to 5 kHz, reverb on a send with 20 to 60 ms
  pre-delay and the return ducked; compressed so it sits at a steady level. Opinions differ on how loud: a vocal
  house record puts the vocal in front, a deep tech record treats it as texture behind the groove.
- Loudness range: electronic music usually measures 4 to 8 LU LRA (fadelab.net). R128 sets no maximum for music.

## 2. What today's takes measure

Twenty takes, 122 BPM, 3 to 4 minutes, ACE-Step's raw output (16-bit WAV, peak-normalised to -1 dBFS). References:
HAFT (Hrag Mikkel and Pambouk remix), PAAX, Notre Dame (an MP3), and the user's AI reference (Suno-style, mastered).
Stems (BS-RoFormer vocal and instrumental) for three takes, one from each song, and for all four references; the
least-squares refit gave gains of 1.00 to 1.33, so the stems are close to the mix balance.

| Measure | 20 AI takes | 3 house references | AI reference | What it means |
|---|---|---|---|---|
| Vocal minus instrumental, median per 8-bar block | -2.5, -2.4, +1.3 dB (3 takes) | -17.2, -14.0, -8.9 dB | -2.8 dB | the AI vocal is 6 to 18 dB louder against the music than in the references |
| Vocal 5-8 kHz share (sibilance) | -14.7 to -21.1 dB (3 takes) | -27.5, -28.0, -23.2 dB | -18.5 dB | the AI vocal carries 5 to 13 dB more upper presence and S energy |
| Vocal pitch deviation on held notes (MAD) | 4.1 to 6.7 cents | 7.5 and 8.9 cents (HAFT too little vocal to count) | 2.7 cents | AI pitch is steadier than a singer's, "frozen" rather than wobbly |
| First 8 bars: 30-120 Hz share | under -10 dB in 17 of 20 (down to -45 dB: no kick, no bass) | -6.2, -0.4, -0.7 dB | -2.0 dB | the AI intro has no low end; the references have the kick from bar 1 (HAFT from bar 9) |
| Step when the low end arrives | up to 6.9 LU in one 8-bar block | 0 to 0.5 LU | 0 LU | the AI song "lands" at once instead of building |
| First 16 bars against the song median | -1.4 to -9.9 LU (median -3.5) | -4.9, -0.2, -3.6 LU | -1.3 LU | not unusual by itself: the gentle start is the missing low end, not the level |
| 8-16 kHz flicker per beat (std, dB) | 3.1 to 6.7, median 5.2 | 2.5, 2.5, 3.1 | 3.4 | the top end changes from beat to beat ("dull one bar, fizzy the next") |
| 8-16 kHz side over mid | sft median -15.6 dB (to -29), turbo -4.4 dB | -5.0, -6.0, +5.3 dB | -9.6 dB | the sft takes have an almost mono top: no air or room around the sound |
| Narrow spectral lines 5-16 kHz | 10 to 17 dB over the local spectrum, at the same frequencies in every take (11 500, 13 066, 15 250 Hz) | 6 to 12 dB, at song-specific frequencies | 4 dB | the decoder fingerprint of section 1; 40 to 55 dB under the mix, so most likely inaudible |
| Loudness range (LRA) | 4.4 to 10.2 LU, median 6.5 | 5.8, 2.2, 6.1 | 2.1 | normal for electronic music; unmastered |

## 3. Answers

**Why "gentle start, then the vocal and bass hit too hard"** (strongest first):
1. **The vocal is mixed like a pop song, not a deep house record.** It sits within about 2 dB of the whole
   instrumental, and above it in parts of the Bulgarian take; in the three references it is 9 to 17 dB under. The
   AI reference does the same as our takes (-2.8 dB), so this is how these models mix, not a fault of our captions.
2. **The intro has no kick and no bass.** ACE-Step reads `[Intro]` as "establish atmosphere" (its Tutorial.md
   table), so 17 of 20 takes open with pad or voice and no low end, and the kick and bass arrive together in one
   block, up to 6.9 LU louder. A DJ intro has the kick from bar 1 and adds the bass later.
3. **The vocal is bright.** 5 to 13 dB more 5 to 8 kHz than the references makes a loud vocal sound louder still
   and harsh; with the steady pitch, this is the "AI vocal" sound the write-ups describe.
4. Not the cause: the level of the intro alone (references start 0 to 5 LU under their body as well), clipping (none),
   or our mastering (these are `--eval` files with no mastering).

**Why the songs sound AI rather than organic**, in the order the user is most likely to hear it:
1. The vocal: too loud, too bright, pitch too steady (all three measured above).
2. The top end flickers from beat to beat (5.2 dB against 2.5 to 3.1) and, in sft takes, has almost no stereo width.
   That is the decoder "shimmer" of section 1 heard as an unsteady, glassy hi-hat and reverb tail.
3. The form: an ambient intro, then everything at once; the short dropouts measured in earlier songs (CLAUDE.md,
   ACE-Step section). Real deep house develops by adding and removing one part at a time.
4. The fingerprint peaks: measurable, but not something to chase by ear.

## 4. Prevention for future projects

Ordered by what gets a better result onto the Tonverk soonest. Nothing below is built yet; each item says how to
check it with the scripts above.

1. **Remix from stems instead of using the AI mix** (fits the project's direction: factory samples first, AI for the
   vocal). After the user picks a take: `tvai stems`, then on the Tonverk (or in a remix step) set the vocal 9 to
   15 dB under the music bus, high-pass it at 100 to 150 Hz, cut 5 to 8 kHz by 4 to 8 dB (a de-esser or a static
   shelf), and duck the bass by the kick (1 to 3 dB). Build the intro from the drum stem or from factory drums so the
   kick plays from bar 1. Check: `ai_tells.py --vocal --inst` median between -8 and -15 dB; `vocal_tells.py`
   sib5-8k under -22 dB; first-block low share above -6 dB.
2. **Replace the AI hats and cymbals with factory ones** where the top end flickers. The flicker and the mono top
   are in the 8 to 16 kHz band, where hats, shakers and reverb live; the Tonverk's own samples and Supervoid or the
   send reverb give a steady, wide top. Check: shimmer under 3.5 dB on the rebuilt mix.
3. **Ask ACE-Step for a DJ intro and a quieter vocal** (cheap, but caption words did not move the treble before,
   `docs/findings.md` 2026-11-05, so treat it as a test): intro tag `[Intro - kick and hi-hats]`, caption words such
   as "four-on-the-floor kick from the first bar, vocal sits back in the mix behind the groove". If the intro still
   comes out empty, repaint bars 1 to 16 (ACE-Step `repaint`, sft or base model). Check: the first-block columns.
4. **Prefer turbo for width, sft for the vocal, and say so per take.** sft takes measure an almost mono top
   (-15.6 dB side median) against turbo's -4.4 dB; the sft vocals passed more pitch checks (ARABIAN DREAMS D10).
   A stem remix can take the vocal from one and the music from the other only if they share tempo and key.
5. **Do not limit or brighten the raw AI mix.** A limiter lifts the shimmer and the vocal's S energy with
   everything else; the user's clean-vocal rule already excludes it for listening files.
6. **Test, with the user's approval, settings that may reduce the decoder sound:** `audio_format = "wav32"` (today's
   files are 16-bit), `use_adg = true` on sft, DCW (`docs/en/DCW.md`), and the community VAE `scragvae`
   (`docs/en/ALT_VAE.md`; a download, so it needs approval). Check each with the shimmer and side columns on the
   same seed.
7. **Add these numbers to every eval table**: vocal minus instrumental, sibilance, first-block low share, shimmer
   and 8-16 kHz side, next to the `song_balance.py` columns. A take outside the ranges in item 1 and 2 gets a note
   before the user listens.

## 5. Limits

- Three takes have stems; the vocal numbers are three AI points against three references, so they show a direction,
  not a distribution. The AI reference agrees with our takes on every vocal measure.
- Separation leaks: in HAFT the vocal stem holds only 12 s of held notes, so its flutter value is not used.
- The flicker measure also rises when hats play only on some beats; the references are full grooves, and some AI
  blocks are sparse. A drum-stem version would separate the two.
- Notre Dame is an MP3, so its top band and comb values are affected by the codec.
- The blog and vendor sources in section 1 are practice, not studies; the Deezer and SONICS papers are peer
  reviewed; the Sofia paper is a 2026 preprint.

## 6. Sources

- Afchar, Meseguer-Brocal, Akesbi, Hennequin, "A Fourier Explanation of AI-music Artifacts", ISMIR 2025,
  https://arxiv.org/abs/2506.19108 (code: github.com/deezer/ismir25-ai-music-detector)
- Rahman et al., "SONICS: Synthetic Or Not, Identifying Counterfeit Songs", https://arxiv.org/abs/2408.14080
- Han et al., "Beyond Artifacts: Towards Generalizable Synthetic Song Detection via Music-Intrinsic Features",
  https://arxiv.org/abs/2606.16612
- Gong et al., "ACE-Step: A Step Towards Music Generation Foundation Model", https://arxiv.org/abs/2506.00045
- ACE-Step 1.5 repo docs: `vendor/ACE-Step-1.5/docs/en/INFERENCE.md`, `Tutorial.md`, `ALT_VAE.md`, `DCW.md`
- The Vocal Market, "How to Humanize AI Vocals", https://thevocalmarket.com/blogs/how-to/how-to-humanize-ai-vocals-suno-udio-2026
- Intrect, "How to fix AI music artifacts", https://intrect.io/blog/how-to-fix-ai-music-artifacts/
- TrackGleam, "Why your Suno song sounds off", https://trackgleam.com/learn/suno-sounds-bad
- Replayed Studio, "Suno artifacts and mastering", https://replayedstudio.com/blog/why-suno-song-sounds-bad/
- Attack Magazine, "Mixing Deep House", https://www.attackmagazine.com/technique/tutorials/mixing-deep-house/
- Weapon Sounds, "How to Mix Vocals in House Music", https://www.weaponsounds.com/blogs/production-tips/how-to-mix-vocals-house-music
- Unison, "How to Make Deep House", https://unison.audio/how-to-make-deep-house/
- Beatkey, "How to Make Deep House Music", https://beatkey.app/how-to-make-deep-house-music
- fadelab.net, "EBU R128 Loudness Explained", https://fadelab.net/blog/ebu-r128-loudness-explained

## 7. Raw output

Command: `python3 tools/research/ai_tells.py <file> --bpm <bpm> --blocks` (refs at 117.01, 118, 120, 123 BPM,
from their profiles); with `--vocal --inst` for the stem rows; `python3 tools/research/vocal_tells.py <vocal stem>`.
Stems were made with BS-RoFormer ep317 into the session scratchpad (not kept).

```
HAFT, Hrag Mikkel, Pambouk - The S I  -14.3 LRA  5.8 | intro-body  -4.9 maxjump  5.6 | low30-120 range 24.7 | shimmer 2.53 side8-16k  -5.0 | top  20.8k | comb  8.8 dB @ 9029 (med 1.98)
PAAX (Tulum) - Ilusiones Paralelas I  -10.3 LRA  2.2 | intro-body  -0.2 maxjump  1.5 | low30-120 range  1.7 | shimmer 2.50 side8-16k  -6.0 | top  19.9k | comb 12.3 dB @ 8780 (med 1.78)
Notre Dame - Inception             I  -11.0 LRA  6.1 | intro-body  -3.6 maxjump  4.6 | low30-120 range 22.3 | shimmer 3.11 side8-16k   5.3 | top  19.9k | comb  6.0 dB @ 5429 (med 1.19)
videoplayback                      I  -11.2 LRA  2.1 | intro-body  -1.3 maxjump  1.2 | low30-120 range 15.1 | shimmer 3.35 side8-16k  -9.6 | top  20.1k | comb  4.0 dB @ 13592 (med 0.48)
echo-a-sft_01               I  -16.0 LRA  7.5 | intro-body  -2.1 maxjump  5.4 | low30-120 range 32.8 | shimmer 6.70 side8-16k -17.8 | top  24.0k | comb 13.5 dB @ 11500 (med 1.30)
echo-a-sft_02               I  -15.5 LRA  6.4 | intro-body  -4.1 maxjump  3.0 | low30-120 range 42.8 | shimmer 5.43 side8-16k -23.4 | top  24.0k | comb 10.2 dB @ 12583 (med 1.13)
echo-a-turbo_01             I  -16.1 LRA  6.0 | intro-body  -3.5 maxjump  4.7 | low30-120 range 44.4 | shimmer 5.49 side8-16k  -5.2 | top  24.0k | comb 12.3 dB @ 15250 (med 1.07)
echo-a-turbo_02             I  -15.5 LRA  8.7 | intro-body  -5.6 maxjump  4.8 | low30-120 range 43.8 | shimmer 5.82 side8-16k  -4.5 | top  24.0k | comb 13.6 dB @ 15250 (med 1.16)
echo-b-sft_01               I  -15.7 LRA  7.2 | intro-body  -2.5 maxjump  4.9 | low30-120 range 41.8 | shimmer 5.04 side8-16k -13.4 | top  24.0k | comb 13.8 dB @ 11500 (med 1.33)
echo-b-sft_02               I  -16.1 LRA 10.2 | intro-body  -9.9 maxjump  7.8 | low30-120 range 17.7 | shimmer 6.28 side8-16k -14.8 | top  24.0k | comb 11.7 dB @ 14000 (med 1.28)
echo-b-turbo_01             I  -15.6 LRA  7.3 | intro-body  -6.1 maxjump  4.3 | low30-120 range 17.7 | shimmer 5.67 side8-16k  -3.7 | top  24.0k | comb 14.0 dB @ 15250 (med 1.20)
echo-b-turbo_02             I  -16.7 LRA  7.6 | intro-body  -4.4 maxjump  6.9 | low30-120 range 41.7 | shimmer 4.85 side8-16k  -5.0 | top  24.0k | comb 12.9 dB @ 15250 (med 1.15)
adlove-a-sft_01             I  -15.0 LRA  5.9 | intro-body  -3.4 maxjump 11.0 | low30-120 range 40.1 | shimmer 5.75 side8-16k -29.1 | top  24.0k | comb 13.4 dB @ 11500 (med 1.35)
adlove-a-sft_02             I  -14.6 LRA  5.8 | intro-body  -1.7 maxjump  2.8 | low30-120 range 32.0 | shimmer 4.50 side8-16k -15.9 | top  24.0k | comb 16.3 dB @ 13066 (med 1.53)
adlove-a-turbo_01           I  -14.4 LRA  6.6 | intro-body  -2.6 maxjump  6.4 | low30-120 range 31.9 | shimmer 4.46 side8-16k  -4.5 | top  24.0k | comb 16.7 dB @ 15250 (med 1.33)
adlove-a-turbo_02           I  -14.7 LRA  6.2 | intro-body  -5.0 maxjump  4.8 | low30-120 range 28.4 | shimmer 3.97 side8-16k  -3.6 | top  24.0k | comb 14.7 dB @ 15250 (med 1.20)
adlove-b-sft_01             I  -16.1 LRA  7.0 | intro-body  -3.5 maxjump  6.4 | low30-120 range 42.9 | shimmer 5.15 side8-16k -15.3 | top  24.0k | comb 15.3 dB @ 10583 (med 1.43)
adlove-b-sft_02             I  -15.7 LRA  4.4 | intro-body  -4.3 maxjump  5.3 | low30-120 range  8.9 | shimmer 3.16 side8-16k  -7.7 | top  24.0k | comb 14.2 dB @ 11561 (med 1.28)
adlove-b-turbo_01           I  -15.8 LRA  7.9 | intro-body  -5.4 maxjump  5.6 | low30-120 range 44.4 | shimmer 4.12 side8-16k  -4.2 | top  24.0k | comb 15.0 dB @ 15250 (med 1.36)
adlove-b-turbo_02           I  -15.3 LRA  5.6 | intro-body  -6.2 maxjump 11.3 | low30-120 range  9.8 | shimmer 3.08 side8-16k  -2.1 | top  24.0k | comb 12.1 dB @ 15250 (med 1.22)
bgdream-a-sft_01            I  -16.6 LRA  5.4 | intro-body  -1.4 maxjump  1.4 | low30-120 range 35.8 | shimmer 5.53 side8-16k -22.6 | top  24.0k | comb 11.6 dB @ 12583 (med 1.21)
bgdream-a-sft_02            I  -16.9 LRA  6.0 | intro-body  -2.4 maxjump  4.9 | low30-120 range 31.5 | shimmer 5.25 side8-16k -13.3 | top  24.0k | comb  9.9 dB @ 9700 (med 1.16)
bgdream-b-sft_01            I  -15.7 LRA  6.5 | intro-body  -3.3 maxjump  3.4 | low30-120 range 30.3 | shimmer 5.07 side8-16k -14.3 | top  24.0k | comb 16.3 dB @ 11500 (med 1.47)
bgdream-b-sft_02            I  -17.1 LRA  7.7 | intro-body  -3.2 maxjump  4.7 | low30-120 range 18.6 | shimmer 6.39 side8-16k -24.8 | top  24.0k | comb 12.1 dB @ 12583 (med 1.21)

vocal minus instrumental, median per 8-bar block (min, max):
echo-b-sft_01      -2.4 (-9.5 .. +52.8; block 1 is a cappella)    adlove-b-turbo_01  -2.5 (-6.8 .. +2.5)
bgdream-b-sft_01   +1.3 (-14.4 .. +7.3)                           AI reference       -2.8 (-17.1 .. +2.4)
HAFT              -17.2 (-32.8 .. -12.8)   PAAX -14.0 (-21.0 .. -0.8)   Notre Dame -8.9 (-13.0 .. -0.6)

vocal stems (vocal_tells.py): held s, flutter cents, fast-warble share, sib5-8k dB, breath/room share
echo-b-sft_01        60.5  5.5  21%  -16.6  83%
adlove-b-turbo_01    61.0  6.7   6%  -21.1  79%
bgdream-b-sft_01     92.8  4.1  20%  -14.7  93%
AI reference        177.0  2.7  19%  -18.5  90%
HAFT                 12.3 23.3  77%  -27.5  92%   (too little vocal: flutter not used)
PAAX                 74.3  7.5  24%  -28.0 100%
Notre Dame          188.8  8.9  18%  -23.2  89%
```

## 8. ARABIAN DREAMS advox-sft_02, the user's favourite (2026-11-05)

The user: "advox-sft_02 full is fire", "only the vocal sounds a bit rough at times". It was made in wave 2 with the sft model, seed 3302, keyscale "G minor", lyrics `lyrics/arabian-dreams.txt`, the caption draft of `docs/arabian-dreams-plan.md` (Generation), the LM caption rewrite on (no `--own-caption`), no keyword prefix, and mastered by `prep song`.

Measured (mastered file): I -13.4 LUFS, LRA 5.4, body blocks steady at -12.4 to -13.1; kick against bass -7.5 dB (target -6 to -7); low-mid -8.4, mid -14.9, high -17.2 dB; top flicker 5.2; side -14.3 dB. The first block has no low end, like 17 of 20 other takes.

Why it came out best (hypothesis, not a controlled test): the caption is concrete (genre, maqam with its notes, instruments, rhythm) and the LM rewrote it in the model's own style (correction 2026-11-06: most likely not; with all four metas given the LM skips the rewrite and the DiT reads the caption word for word, `docs/findings.md` 2026-11-06; its own logs are deleted); the chant-like lyrics give few words and room for the instruments; `prep song` mastering kept the body steady; it has less low-mid mud than the other takes. The rough vocal moments may come from the decoder (the same fixed lines at 11.5, 13.1 and 15.3 kHz) or from the limiter; not separated yet.

The user's ear overrides section 3 on the vocal level: on echo-b-sft_01 and adlove-b-turbo_01 the vocal level is fine; the bass is 2 to 3 dB too loud and sounds clipped, although no sample reaches full scale. `tools/research/bass_tells.py` measured it on the htdemucs_ft bass and drum stems (2026-11-05):

| Song | bass-rest dB | bass-drums dB | crest dB | fizz dB | odd3 dB |
|---|---|---|---|---|---|
| echo-b-sft_01 (user: bass too hot, clipped) | -8.7 | -6.7 | 15.5 | -43.7 | -16.9 |
| adlove-b-turbo_01 (same) | -7.4 | -3.7 | 13.5 | -36.7 | -13.3 |
| advox-sft_02 (favourite) | -9.2 | -6.6 | 14.0 | -31.1 | -25.1 |
| ref HAFT remix | -7.5 | -6.2 | 12.2 | -51.1 | -35.8 |
| ref Notre Dame | -12.3 | -8.7 | 14.9 | -36.9 | -21.8 |
| ref PAAX | -9.9 | -6.6 | 13.0 | -35.6 | -25.5 |

Reading: the two disliked takes have a bass 1 to 2.5 dB above the reference median against the rest (-9.9) and above the favourite (-9.2); adlove's bass is 3 dB hot against its drums. The "clipping" is not clipping: crest stays 13.5 to 15.5 dB. It is a strong 3rd harmonic: -13 to -17 dB against -22 to -36 in the references and -25 in the favourite, so the AI bass is saturated or square-like, which the ear reads as clipped. Fix in a remix: bass stem down 2 to 3 dB and, where odd3 is above -20 dB, a low-pass on the bass stem near 150 Hz or a factory sine sub on the Tonverk instead; caption words for new songs: "clean round sine sub bass, soft and deep". Gate for new takes: bass-rest at or below -9 dB and odd3 at or below -20 dB.

### Settings test (2026-11-05, user approved; `out/raw/ai-tells-test/eval/`, on the Mac in `Music/AI SETTINGS TEST 2026-11-05`, md5-checked)

Same seed and caption as the two disliked takes, one setting changed per run, all `audio_format=wav32`, `--own-caption`. The same seed does not give the same song: the loudness envelopes of base against the original correlate only 0.21 (echo) and 0.44 (love), and base against ADG 0.30. The LM codes change between runs, so these are not controlled A/B pairs; only large differences say something about a setting.

| Take | LUFS | crest | sub | bass | lowmid | mid | high | k/b | LRA | side8-16k | comb line |
|---|---|---|---|---|---|---|---|---|---|---|---|
| echo-sft-base | -13.7 | 13.9 | -3.4 | -4.8 | -7.5 | -17.2 | -19.8 | -8.28 | 9.1 | -21.1 | 11500 |
| echo-sft-adg | -14.9 | 16.0 | -5.5 | -6.4 | -3.6 | -13.6 | -19.7 | -6.12 | 5.5 | -17.0 | 7642 |
| echo-sft-dcw | -13.1 | 13.0 | -5.3 | -3.5 | -5.9 | -24.2 | -33.5 | -5.38 | 1.5 | -0.7 | 14101 |
| echo-sft-scrag | -14.7 | 14.6 | -3.5 | -4.8 | -7.1 | -17.7 | -18.8 | -5.91 | 6.7 | -23.0 | 11750 |
| love-turbo-base (DCW on, default) | -14.8 | 15.2 | -5.3 | -3.5 | -6.2 | -18.6 | -20.1 | -6.21 | 4.8 | -4.1 | 15250 |
| love-turbo-nodcw | -14.4 | 14.9 | -4.8 | -3.4 | -6.9 | -24.2 | -24.8 | -6.06 | 11.1 | -10.2 | 11534 |
| love-turbo-scrag | -16.1 | 16.6 | -6.3 | -3.1 | -5.9 | -18.0 | -19.6 | -7.76 | 5.6 | -5.5 | 11750 |

Reading:
- DCW on sft is broken for this use: mid -24, high -33.5 dB (10 to 14 dB duller than any other take), LRA 1.5 and a near-flat low band. Do not use `dcw_enabled=true` with sft.
- Turbo without DCW loses 5 to 6 dB of mid and high and doubles the LRA: keep turbo's default DCW on.
- scragvae moves the decoder line from 11500 or 15250 to 11750 Hz in both models, so the fingerprint is the VAE's, as expected; otherwise its numbers sit with the base takes. Whether it sounds less AI needs the user's ear.
- ADG on sft: more low-mid (-3.6, the muddiest) and a wider top; no clear gain.
- None clips; all are near the -6 to -7 dB kick/bass target except echo-sft-base (-8.3).

Its instrumental hook at 1:18 to 1:33 is saved as the scale for future songs: `docs/data/scale-advox-sft02-chorus.md`.

Reverb: every song caption now asks for a dry close mix with a short subtle room (user, 2026-11-05; CLAUDE.md, ACE-Step section).
