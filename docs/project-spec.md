# Project spec: the input of `tvai project`

A project spec is a TOML file that describes a whole Tonverk project: tracks, buses, patterns and trigs. `tvai project <spec> <template copy> <new local dir>` writes it into a new local folder (never the card), starting from a LOCAL copy of a device-made project. `tools/tvproj_check.py` must PASS before the folder goes to the card as a new project (CLAUDE.md, "Direction").

The trig notation is the one `tools/tvproj_readback.py` prints, so a read-back can be turned into a spec by hand and a written project can be compared with its spec.

Status (2026-11-02): format v2, written for `tools/tvproj_build.py`. Everything here is decoded and used in AI_TECHNO_DEMO. Choke groups are decoded and in the format (`choke`, 2026-11-02). Song rows, p-locks and bus FX2 are not decoded, so the format has no place for them yet.

## Top level

| Key | Type | Default | Meaning |
|---|---|---|---|
| `name` | string | required | Project name (the folder name on the card). |
| `bpm` | number | 128 | Tempo of every pattern. |
| `change` | int | 64 | CHANGE in steps for every pattern (user default, 2026-11-01). |
| `reset` | string | `"Infinite"` | RESET; only `Infinite` is supported. |
| `page_mode` | string | `"Track"` | Page mode of every pattern. |
| `transition` | string | `"Sequential"` | Pattern transition. Chains work only in Sequential (manual p. 38 to 39). |
| `mix_compressor` | table or `"default"` | `"default"` | T16 compressor in every kit; see "Compressors". `"default"` is the user's A06 setting. |
| `chain` | list of strings | none | Play order, for example `["A01", "A02", "A03", "A03"]`. Written to the `.plan.json` beside the project, not into the project (the device does not store chains). |
| `sound_from` | string | fullest pattern | `--stage sound` only: the pattern whose trigs, lengths, LEV and sends make the sound sheet. Default: the pattern where the most tracks play. A track that does not play there takes the pattern where it has the most trigs. |
| `override` | bool | false | `tvai arrange` only: write every per-section `sample`, `lev`, `snd1` to `snd3`, named pages (`[src]` to `[lfo2]`), insert FX (`[fx1]`, `[fx2]`) and pattern `mix_compressor` over the user's saved kit. Without it they are skipped and listed. |

## `[tracks.N]`, N = 1 to 8

| Key | Type | Meaning |
|---|---|---|
| `machine` | `"single"` or `"subtracks"` | Single Player or Subtracks. |
| `sample` | string | Single Player: card-relative path, no `/mnt/sdcard` prefix, for example `"Elektron/Tonverk Factory Library/3-Single Samples/..."`. Must be in `docs/data/factory-catalogue.csv`. |
| `note` | int | Default note for trigs on this track (60 if missing). |
| `vel` | int | Default screen VEL (1 to 127) for trigs on this track that carry no `vVEL` byte; missing means the device default VEL 100 (byte 201). Stored as byte round(VEL x 255 / 127), so 116 is byte 233. |
| `trim` | string | Single Player only, `"auto"`: `tvai project` measures the sample (`tools/hit_envelope.py`, needs the card mounted) and writes STRT and END (SRC page, device-checked) into kit 0, so every pattern and every arranged section has it. END is the shortest end any trig of the track needs in any pattern: the role's tail level or cap (kick 250 ms, closed hat one 16th), or 5 ms before the next hit that replaces it (the next trig, or the next bass note for a kick). A track with per-pattern `sample` swaps is refused. An explicit `[tracks.N.src]` `strt` or `end` wins. The values go into the `.plan.json` (`trims`); a cut louder than -29 dB is reported, because END alone may click there (AMP DEC has no ms scale yet). |
| `choke` | table | Subtracks only: choke groups (manual p. 50), `{ a = [2, 3], b = [6] }` with subtracks 1 to 8, each in one group. All 8 subtracks are written (listed ones in their group, the rest none) into kit 0, so every pattern chokes. Device-checked (DECODE TEST B5). |
| `rout` | string | `"MIX AB"` (default), `"OUT CD"`, `"OUT EF"`, `"BUS 1"` to `"BUS 4"`. |
| `drumset` | table | Subtracks only: `name` (string) and `slots`, a list of 8 card-relative paths for keys 60 62 64 65 67 69 71 72 (subtracks 1 to 8). |

Tracks not listed are left as the template has them, except that tracks 1 to 8 lose their trigs in every written pattern.

## `[buses.N]`, N = 1 to 4 (tracks T9 to T12)

| Key | Type | Meaning |
|---|---|---|
| `compressor` | table | See "Compressors". Written on FX1 of the bus. |
| `scs` | string | Sidechain source: `"MAIN"` or `"TRK1"` to `"TRK8"`. |

## Compressors

A table with `scf` (-64 to 63, bipolar), `thr`, `rat` (one of 1.5, 2, 3, 4, 6, 8, 16, 20; manual p. 103), `atk`, `rel`, `mup` (raw 0 to 127) and `mix` (0 to 127). Missing keys take the device default. A bus compressor's MIX defaults to 0, so give `mix` or it does nothing.

SCF and MUP are stored raw: SCF as `(scf + 64) / 127`, MUP as `mup / 127`. The screen values of both are still to be confirmed on the device (`docs/ai-techno-demo.md`, "Defaults").

## `[[patterns]]`

| Key | Type | Default | Meaning |
|---|---|---|---|
| `id` | string | required | `"A01"` to `"H16"`. |
| `label` | string | `""` | Section name (plan file only). |
| `steps` | int | 16 | Pattern length in steps. |
| `bars` | int | none | Bars to play in the chain (plan file only). |
| `change` | int | top-level `change` | CHANGE for this pattern. |
| `mix_compressor` | table | top level | Override for this pattern's kit. |

### `[patterns.tracks.N]` (N = 1 to 8)

| Key | Type | Meaning |
|---|---|---|
| `trigs` | string | Space-separated trigs: `step`, `step:note`, `step:notevVEL`, as the read-back prints them. `5` is step 5 at the track's note; `3:62` is step 3, note 62; `3:67v161` adds a velocity byte (0 to 255; screen VEL = byte x 127 / 255; the device default 201 shows as VEL 100). |
| `length` | int | Track length in steps, when it differs from the pattern (long samples, polymeter). |
| `sample` | string | A different sample on this track in this pattern only (the kit of this pattern). |
| `snd1`, `snd2`, `snd3` | int | Send levels 0 to 127 in this pattern's kit. |
| `lev` | int | Track level 0 to 127 in this pattern's kit (node X07 index 0). Also allowed on `[tracks.N]` for every kit. |
| `override` | bool | `tvai arrange` only: write this entry's `sample`, `lev`, sends, named pages and insert FX over the user's saved kit (see top-level `override`). |
| `sheet` | bool | `tvai arrange` only, default true: this section's trigs are a difference from the sheet's part, applied to the user's saved A01 track (see "Two stages"). `false` writes the spec's `trigs` exactly, ignoring A01's trigs on this track. |

A track with neither `trigs` nor any other key in a pattern stays silent there.

## Named sound parameters and insert FX (spec format v2, 2026-11-02)

Single Player pages and insert FX by name, in screen values, on `[tracks.N]` (every kit) or `[patterns.tracks.N]`
(that pattern's kit only, written after the copy from kit 0). The table, scales and status of every key live in
`tools/tvparams.py`; the writer is `Project.set_single` and `Project.set_insert_fx` in `tools/tvproj.py`.

In `tvai arrange` (2026-11-03) only the `[patterns.tracks.N]` entries count, and only with `override = true`
(on the entry or at the top of the spec); without it they are skipped and listed. Named pages need a Single
Player on that track in the saved kit, or arrange stops. An `[fxN]` naming the machine already in the slot
changes only the keys given and keeps the user's other values; a different machine empties the slot first, as
`tvai project` writes it, so values of the old machine never carry over. Every value is read back by name.

```toml
unchecked = true          # top level: needed while a key is not yet checked on the device screen

[tracks.1]
machine = "single"
sample = "..."
amp = { atk = 0, hold = 20, dec = 40 }
src = { strt = 0.0, end = 0.35 }                       # fractions of the sample (1/12000 grid)
lfo1 = { spd = 16, wave = "square", mode = "trig", dep = 30, dest = 9 }   # dest 9 = FLTR FREQ
fx1 = { machine = "saturator delay", time = 24, fdbk = 40, hpf = 30, lpf = 90, mix = 30 }

[patterns.tracks.1]       # in one pattern only
fx2 = { machine = "dirtshaper", drive = 30, mix = 64 }
```

Status: a key marked `device` in the tables below is in `tvparams.CHECKED`: a device save proved its stored form
(DECODE TEST, project GEOLOGIC SOUFFLE, `docs/device-tests.md`, "Results of part B"). Every other key is `index`
(index confirmed from device saves, screen scale inferred), and without `unchecked = true` the builder refuses it
before writing anything. Only Single Player tracks take pages (the Subtracks voices are decoded for subtrack 1 only).
Not in `tvai arrange` yet: there the user's saved kit wins.

Scales: u127 0 to 127; bi128 -64 to 63; tune -60 to 60 semitones; frac 0 to 1; d99 0 to 99; time128 1 to 128
(Saturator Delay TIME in 128th notes, manual p. 111: 8 = 1/16, 16 = 1/8, 24 = 1/8 dotted, 32 = 1/4); raw the stored
number (LFO destination ids, filter type, play mode); enumerations by name (`wave`: triangle, sine, square,
sawtooth, exponential, ramp, random; `mode` of an LFO: free, trig, hold, one, half; `mode` of the AMP page: ahd only,
ADSR is the default and is left by not writing `mode`). LFO destination FLTR FREQ is 9; other ids are not read yet.

| Page | Keys (scale) |
|---|---|
| `src` | `tune` (tune), `play` (raw), `xfade` (u127), `strt` (frac, device), `lstr` (frac), `lend` (frac), `end` (frac, device) |
| `fltr` | `base` (u127), `wdth` (u127), `type` (raw), `freq` (u127), `reso` (u127), `dly` (u127), `atk` (u127), `dec` (u127), `sus` (u127), `rel` (u127), `env` (bi128), `rset` (raw), `spread` (u127), `ktrk` (u127) |
| `amp` | `over` (u127), `mode` (amp_mode, device), `atk` (u127, device), `hold` (u127, device), `dec` (u127, device), `sus` (u127), `rel` (u127), `rset` (raw), `vol` (u127, device), `pan` (bi128) |
| `lfo1` | `spd` (bi128), `mult` (raw), `fade` (bi128), `wave` (lfo_wave, device), `sph` (u127), `smooth` (u127), `mode` (lfo_trig, device), `dest` (raw, device), `dep` (bi128) |
| `lfo2` | `spd` (bi128), `mult` (raw), `fade` (bi128), `wave` (lfo_wave), `sph` (u127), `smooth` (u127), `mode` (lfo_trig), `dest` (raw), `dep` (bi128) |

`fx1` and `fx2` (`machine` plus its keys); Bypass is the absence of `fx1` or `fx2`:

| Machine | Id | Keys (scale) |
|---|---|---|
| `"degrader"` | 1 | machine only |
| `"compressor"` | 2 | `scf` (scf), `thr` (u127), `rat` (ratio), `atk` (u127), `rel` (u127), `mup` (u127), `mix` (u127) |
| `"comb"` | 3 | `freq` (u127), `fdbk` (u127), `damp` (u127), `sph` (u127), `detune` (u127), `rate` (u127), `depth` (u127), `mix` (u127) |
| `"panoramic chorus"` | 4 | `speed` (u127), `width` (u127), `mix` (u127) |
| `"saturator delay"` | 5 (device) | `time` (time128, device), `mode` (raw), `width` (u127), `fdbk` (d99), `hpf` (u127), `lpf` (u127), `mix` (u127) |
| `"filterbank"` | 6 | `band_a` (u127), `band_b` (u127), `band_c` (u127), `band_d` (u127), `band_e` (u127), `band_f` (u127), `band_g` (u127), `band_h` (u127) |
| `"infinite flanger"` | 7 | `speed` (u127), `depth` (u127), `tune` (u127), `fdbk` (u127), `fdbk_cutoff` (u127) |
| `"low-pass filter"` | 8 (device) | `cutoff` (u127), `reso` (u127), `speed` (u127), `sph` (u127) |
| `"phase 98"` | 9 (device) | `cutoff` (u127), `fdbk` (u127), `spread` (u127), `speed` (u127), `depth` (u127), `shape` (u127), `stage_mix` (u127), `mix` (u127) |
| `"chrono pitch"` | 12 (device) | machine only |
| `"dirtshaper"` | 13 | `drive` (u127), `rectify` (u127), `hpf` (u127), `lpf` (u127), `xnoise` (u127), `noise_freq` (u127), `noise_reso` (u127), `mix` (u127) |
| `"daisy delay"` | 14 (device) | machine only |
| `"frequency warper"` | 15 (device) | machine only |
| `"filter folder"` | 16 (device) | machine only |

Machines with "machine only" can be placed; their knobs are not mapped yet. Send, bus FX2 and send machines are not
covered.

## Two stages (2026-11-02)

The same spec drives both stages of "Sound first, then arrange" (`docs/arrangement-plan.md`):

1. `tvai project <spec>` (the default since 2026-11-03; `--stage sound`) writes `<name> SOUND`: one pattern, A01, where every track of the spec plays. The user shapes the sounds on the device and saves.
2. `tvai arrange <backup of the saved sheet> <spec>` writes `<name> ARR`: one pattern per `[[patterns]]` entry, each with the saved A01 kit unchanged. A section track that plays the same trigs and length as the sheet takes the saved A01 track (your pattern edits, locks and length). A section variant is read as a difference from the sheet's part and applied to the saved A01 track (2026-11-03):
   - a trig (step and note) the variant drops is deleted, if you still have it;
   - a trig the variant adds is written with the spec's velocity, unless you already added it;
   - a trig the variant keeps at another velocity moves by the spec's difference from your velocity (spec 180 to 170 on a trig you set to 140 gives 130), in your velocity lock if the trig has one;
   - everything else stays as you left it in A01: trigs you added, trigs you deleted, locks, conditions, micro timing; a note you changed on a step counts as the same trig;
   - the length is the variant's when it differs from the sheet's, else yours.

   `sheet = false` on a pattern track entry takes the spec's trigs exactly for that section (`--trigs spec`: for all). The plan file lists each merge (`trigs_merged`: removed, added, velocity, user_kept, user_deleted). Sound values in the pattern entries apply only with `override`.

## Example

```toml
name = "MY TECHNO"
bpm = 128
chain = ["A01", "A02"]

[tracks.1]
machine = "single"
sample = "Elektron/Tonverk Factory Library/3-Single Samples/1-Drum hits/1-Bass drums/2-Synthetic/BD Hybrid Bullet.wav"

[tracks.5]
machine = "single"
sample = "Elektron/Tonverk Factory Library/3-Single Samples/2-Tonal/Basses/1-Hit/Polaroid Pulse.wav"
note = 57
rout = "BUS 2"

[buses.2]
scs = "TRK1"
compressor = { scf = -6, thr = 46, rat = 1.5, atk = 5, rel = 11, mup = 9, mix = 60 }

[[patterns]]
id = "A01"
label = "Intro"
[patterns.tracks.1]
trigs = "1 5 9 13"

[[patterns]]
id = "A02"
label = "Groove"
[patterns.tracks.1]
trigs = "1 5 9 13"
[patterns.tracks.5]
trigs = "3 7 11 15"
```

## Song rows from one pattern

`tvai song-rows <backup> <plan.toml>` takes the same plan as below (without `pattern`) and writes song 1: one row
per section over the source pattern, PLAY COUNT = bars, muted tracks and subtrack notes per row, END LOOP. The
pattern is not copied, so a later sound change reaches every section. OS 1.5.0 projects only. Test:
`tests/check_tvsong.py`.

## Arrangement plan from one pattern (2026-12-11)

For a pattern built and perfected on the device, with no spec behind it. `tvai arrange-pattern <backup> <plan.toml>`
(`tools/tvproj_arrange_pattern.py`, test `tests/check_tvproj_arrange_pattern.py`) writes one new pattern per
section, each a full copy of the source pattern (settings, kit, every track's trigs, locks and lengths), then
silences the tracks that do not play in that section. The source pattern is never changed. `tvai pattern <backup>`
prints what the pattern holds (tracks, sounds, roles, rhythm, trigs) so the plan can name tracks by number.

```toml
name = "MY SONG ARR"        # the new project folder (keep it to 24 characters)
source = "A01"              # the perfected pattern (default A01)
replace = false             # true: allow section patterns that already hold trigs to be rebuilt

[[sections]]
label = "INTRO"             # free text, for the plan file and the page
bars = 16                   # section length; above 16 bars use a multiple of 16 (played as repeats)
play = [1, 2]               # tracks 1 to 16 that play; every other track is silent in this section
drop = { 2 = [64, 67] }     # optional: notes (Subtracks voices) silenced on a track that plays
pattern = "A02"             # optional: where this section goes (default: the next pattern after the
                            # source, and after the previous section)
note = "kick and hats only" # optional free text
```

Timing. CHANGE is set to the section length, at most 256 steps (the largest seen in a device save); longer sections
repeat their pattern in the chain. A finite RESET shorter than CHANGE would end the pattern early in a chain
(manual 10.9): when every track length divides it, the section patterns get RESET INF, which sounds the same; when
not, RESET stays and the section repeats every RESET steps. The plan file `<folder>.plan.json` lists the chain.

When song rows are decoded (HANDOVER item 25), the same plan is meant to become song rows over the one source
pattern: `play` becomes ROW MUTE, `bars` ROW LENGTH, and no copies are needed.
