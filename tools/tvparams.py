"""Named Tonverk parameters: page and key to (node suffix, index, scale, status), with encode and decode.

Pure Python (no rocksdict), so the writer (tools/tvproj.py), the builder and the readback share one table.
Sources: docs/tonverk-project-format.md, section "Parameter map and records, decode waves 1 and 2 (2026-11-02)",
docs/data/param-map-presets.md and agent-P (enumerations). Values are screen values; `encode` turns them into the
stored float, `decode` turns a stored float back.

Status of each key:
- "device": written by us, loaded on the Tonverk and the screen value checked.
- "index":  index confirmed from device saves against the factory presets; the screen scale is inferred
            (from preset strings such as AMP DEC 64/127, or from the stored defaults) and NOT checked on the screen.
A spec may write "index" keys only with `unchecked = true` (docs/project-spec.md). DECODE TEST
(docs/device-tests.md, part B) moves keys to "device".

Scales (screen value -> stored float):
- u127:   0 to 127 -> v / 127 (AMP DEC 64 is 0.503937 in presets).
- bi128:  -64 to 63 -> (v + 64) / 128 (LFO SPD default 32 is stored 0.75; FADE, DEP and filter env depth sit at 0.5).
- scf:    -64 to 63 -> (v + 64) / 127 (compressor SCF, as tools/tvproj.py comp_value).
- tune:   -60 to 60 semitones -> (v + 60) / 120 (manual p. 86: +/- 5 octaves; stored 0.4 and 0.6 are -12 and +12).
- frac:   fraction of the sample 0 to 1 -> rounded to the 1/12000 grid (STRT, END, loop points).
- d99:    0 to 99 -> v / 99 (Saturator Delay feedback 20/99 in presets).
- time128: 1 to 128 (128th notes, fractions allowed: 2.67, 5.33) -> (v - 1) / 127 (Saturator Delay TIME, manual
          p. 111; TIME 24 = 1/8 dotted stored 23/127, DECODE TEST B6, 2026-11-02).
- ratio:  one of RATIOS -> n / 7.
- enum:   a name from the key's list -> its stored float (lists below).
- raw:    stored unchanged (machine ids, LFO destination ids, amp mode and filter type preset numbers).
"""

RATIOS = [1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 16.0, 20.0]  # manual p. 103

# Enumerations: name -> stored float. Agent P (CONFIRMED unless noted). Waveform is n / 6, trig mode n / 4.
LFO_WAVE = {"triangle": 0.0, "sine": 1 / 6, "square": 1 / 3, "sawtooth": 0.5, "exponential": 2 / 3,
            "ramp": 5 / 6, "random": 1.0}  # exponential one preset; ramp inferred from the n / 6 grid
LFO_TRIG = {"free": 0.0, "trig": 0.25, "hold": 0.5, "one": 0.75, "half": 1.0}  # trig device; one inferred; half one preset
# AMP envelope mode (TRACK SETUP > ENVELOPE MODE, manual p. 52): AHD stored 1 (DECODE TEST B1, the user set AHD).
# ADSR is the default; its stored value is not known (25 factory presets store 2, which is neither seen), so a spec
# leaves ADSR by not writing the mode.
AMP_MODE = {"ahd": 1.0}
ENUMS = {"lfo_wave": LFO_WAVE, "lfo_trig": LFO_TRIG, "amp_mode": AMP_MODE}

# Source machines, node X04 index 0 (tools/tvproj.py SINGLE_PLAYER etc.; MIDI, Grainer, Wavefinder from DECODE TEST B7).
SRC_MACHINES = {"single": 0, "multi": 1, "subtracks": 2, "midi": 3, "grainer": 4, "wavefinder": 5}

# Choke groups (manual p. 50: two groups, A and B, per subtrack of a Subtracks machine). Node X04 of the Subtracks
# track, index CHOKE_INDEX + subtrack - 1; 0 none, 1 A, 2 B (DECODE TEST B5: subtracks 2 and 3 in A, 6 in B).
# Stored per kit, so per pattern: a pattern whose kit lacks the values has no choke.
CHOKE_INDEX = 160
CHOKE_GROUP = {"none": 0.0, "a": 1.0, "b": 2.0}
# Subtracks voice of subtrack 1: Single Player index + 160 (END 174, AMP HOLD 192, DEC 193 seen, DECODE TEST B4).
# Not written by name yet: the stride to subtracks 2 to 8 is not confirmed.

INDEX, DEVICE = "index", "device"


def _lfo(first):
    return {"spd": (first, "bi128"), "mult": (first + 1, "raw"), "fade": (first + 2, "bi128"),
            "wave": (first + 3, "lfo_wave"), "sph": (first + 4, "u127"), "smooth": (first + 5, "u127"),
            "mode": (first + 6, "lfo_trig"), "dest": (first + 7, "raw"), "dep": (first + 8, "bi128")}


# Single Player, node X04. Index map CONFIRMED (agent K reran the vote); scales as the docstring says.
SINGLE = {
    "src": {"tune": (8, "tune"), "play": (9, "raw"), "xfade": (10, "u127"), "strt": (11, "frac"),
            "lstr": (12, "frac"), "lend": (13, "frac"), "end": (14, "frac")},
    "fltr": {"base": (16, "u127"), "wdth": (17, "u127"), "type": (18, "raw"), "freq": (19, "u127"),
             "reso": (20, "u127"), "dly": (21, "u127"), "atk": (22, "u127"), "dec": (23, "u127"),
             "sus": (24, "u127"), "rel": (25, "u127"), "env": (26, "bi128"), "rset": (27, "raw"),
             "spread": (28, "u127"), "ktrk": (29, "u127")},
    "amp": {"over": (15, "u127"), "mode": (30, "amp_mode"), "atk": (31, "u127"), "hold": (32, "u127"),
            "dec": (33, "u127"), "sus": (34, "u127"), "rel": (35, "u127"), "rset": (36, "raw"),
            "vol": (37, "u127"), "pan": (38, "bi128")},
    "lfo1": _lfo(39),
    "lfo2": _lfo(48),
}

# Insert FX machines (nodes X05 = fx1, X06 = fx2 on tracks 1 to 8): name -> machine id (index 0), screen names.
# Ids 1 to 7 and 13 from the preset key families (exact). DECODE TEST (GEOLOGIC SOUFFLE, 2026-11-02, B6) named
# 12, 14, 15, 16 and showed that the preset families `stege_fyra` (8) and `fazer` (9) are the screen's Low-pass
# Filter and Phase 98. Ids 10 and 11 are not insert machines (all 15 of the manual's insert list are placed;
# Bypass is the absent node). The manual's list order is not the id order.
FX_IDS = {"degrader": 1, "compressor": 2, "comb": 3, "panoramic chorus": 4, "saturator delay": 5,
          "filterbank": 6, "infinite flanger": 7, "low-pass filter": 8, "phase 98": 9, "chrono pitch": 12,
          "dirtshaper": 13, "daisy delay": 14, "frequency warper": 15, "filter folder": 16}
# Parameters per machine, in one flat index space (docs/data/param-map-presets.md). Only named indices.
FX = {
    "compressor": {"scf": (10, "scf"), "thr": (11, "u127"), "rat": (12, "ratio"), "atk": (13, "u127"),
                   "rel": (14, "u127"), "mup": (15, "u127"), "mix": (16, "u127")},
    "comb": {"freq": (18, "u127"), "fdbk": (19, "u127"), "damp": (20, "u127"), "sph": (21, "u127"),
             "detune": (22, "u127"), "rate": (23, "u127"), "depth": (24, "u127"), "mix": (25, "u127")},
    "panoramic chorus": {"speed": (27, "u127"), "width": (29, "u127"), "mix": (30, "u127")},
    "saturator delay": {"time": (31, "time128"), "mode": (32, "raw"), "width": (33, "u127"), "fdbk": (34, "d99"),
                        "hpf": (35, "u127"), "lpf": (36, "u127"), "mix": (37, "u127")},
    "filterbank": {f"band_{c}": (38 + i, "u127") for i, c in enumerate("abcdefgh")},
    "infinite flanger": {"speed": (46, "u127"), "depth": (47, "u127"), "tune": (48, "u127"),
                         "fdbk": (49, "u127"), "fdbk_cutoff": (50, "u127")},
    "low-pass filter": {"cutoff": (51, "u127"), "reso": (52, "u127"), "speed": (54, "u127"), "sph": (57, "u127")},
    "phase 98": {"cutoff": (58, "u127"), "fdbk": (59, "u127"), "spread": (60, "u127"), "speed": (61, "u127"),
              "depth": (62, "u127"), "shape": (63, "u127"), "stage_mix": (64, "u127"), "mix": (65, "u127")},
    "dirtshaper": {"drive": (90, "u127"), "rectify": (91, "u127"), "hpf": (92, "u127"), "lpf": (93, "u127"),
                   "xnoise": (94, "u127"), "noise_freq": (95, "u127"), "noise_reso": (96, "u127"),
                   "mix": (97, "u127")},
    "degrader": {},  # block 1 to 8, names not voted
    "chrono pitch": {},  # block 82 to 89 (index 89 stored 0.49 on a fresh pick)
    "daisy delay": {},
    "frequency warper": {},
    "filter folder": {},
}

# Keys whose stored form a device save proves: "page.key" (Single Player), "fx.machine" (machine id) or
# "fx:machine.key". Source: DECODE TEST, project GEOLOGIC SOUFFLE (backup
# backups/card/GEOLOGIC SOUFFLE-device-20261102-1843), set by the user on the device, SAVEd, read back
# with tools/decode_test_readback.py. Add a key only with the readback that proves it.
CHECKED = {
    "amp.atk", "amp.hold", "amp.dec",  # B1: ATK 10, HOLD 20, DEC 64 stored 10/127, 20/127, 64/127
    "amp.mode",                        # B1: AHD stored 1 (only AHD is in AMP_MODE)
    "amp.vol",                         # B12: VOL lock 101 stored 101/127 (index 37 as a p-lock)
    "src.strt", "src.end",             # B2: stored 1096/12000 and 6340/12000, on the 1/12000 grid
    "lfo1.wave",                       # B3: SQUARE stored 1/3
    "lfo1.dest",                       # B3: FLTR FREQ stored 9 (raw id)
    "lfo1.mode",                       # B3: TRIG stored 0.25 (the user set TRIG; the other modes from the n / 4 grid)
    "fx.chrono pitch", "fx.daisy delay", "fx.filter folder", "fx.frequency warper",  # B6 machine ids
    "fx.low-pass filter", "fx.phase 98", "fx.saturator delay",
    "fx:saturator delay.time",         # B6: TIME 24 (screen 1/8 dotted) stored 23/127, scale time128
}
LFO_DEST = {"fltr freq": 9}  # B3; other destination ids not read yet


def status(page, key):
    return DEVICE if f"{page}.{key}" in CHECKED else INDEX


def encode(scale, v):
    if scale in ENUMS:
        if v not in ENUMS[scale]:
            raise ValueError(f"{v!r} not one of {sorted(ENUMS[scale])}")
        return ENUMS[scale][v]
    if scale == "u127":
        _range(v, 0, 127)
        return v / 127
    if scale == "bi128":
        _range(v, -64, 63)
        return (v + 64) / 128
    if scale == "scf":
        _range(v, -64, 63)
        return (v + 64) / 127
    if scale == "tune":
        _range(v, -60, 60)
        return (v + 60) / 120
    if scale == "frac":
        _range(v, 0, 1)
        return round(v * 12000) / 12000
    if scale == "d99":
        _range(v, 0, 99)
        return v / 99
    if scale == "time128":
        _range(v, 1, 128)
        return (v - 1) / 127
    if scale == "ratio":
        if float(v) not in RATIOS:
            raise ValueError(f"RAT {v} not one of {RATIOS}")
        return RATIOS.index(float(v)) / 7
    if scale == "raw":
        return v
    raise ValueError(f"unknown scale {scale}")


def decode(scale, x):
    if scale in ENUMS:
        best = min(ENUMS[scale], key=lambda n: abs(ENUMS[scale][n] - x))
        return best if abs(ENUMS[scale][best] - x) < 1e-3 else f"?{x:g}"
    return {"u127": lambda: round(x * 127), "bi128": lambda: round(x * 128 - 64), "scf": lambda: round(x * 127 - 64),
            "tune": lambda: round(x * 120 - 60, 2), "frac": lambda: round(x, 5), "d99": lambda: round(x * 99), "time128": lambda: round(x * 127 + 1, 2),
            "ratio": lambda: RATIOS[round(x * 7)], "raw": lambda: round(x, 5)}[scale]()


def _range(v, lo, hi):
    if not lo <= v <= hi:
        raise ValueError(f"{v} outside {lo} to {hi}")


def single_key(page, key):
    """(index, scale) of a Single Player key, or ValueError naming the known keys."""
    if page not in SINGLE:
        raise ValueError(f"page {page!r}: one of {sorted(SINGLE)}")
    if key not in SINGLE[page]:
        raise ValueError(f"{page}.{key}: one of {sorted(SINGLE[page])}")
    return SINGLE[page][key]


def fx_key(machine, key):
    if machine not in FX_IDS:
        raise ValueError(f"FX machine {machine!r}: one of {sorted(FX_IDS)}")
    if key not in FX[machine]:
        raise ValueError(f"{machine}.{key}: one of {sorted(FX[machine])}")
    return FX[machine][key]


def decode_single(params):
    """Named screen values of one Single Player node ({index: float}), page by page; indices not in the table
    are left out."""
    out = {}
    for page, keys in SINGLE.items():
        for key, (i, scale) in keys.items():
            if i in params:
                out[f"{page}.{key}"] = decode(scale, params[i])
    return out


def decode_fx(params):
    """(machine name or 'id N', {key: screen value}) of one insert FX node."""
    mid = int(params.get(0, 0))
    name = next((n for n, i in FX_IDS.items() if i == mid), f"id {mid}")
    vals = {}
    for key, (i, scale) in FX.get(name, {}).items():
        if i in params:
            vals[key] = decode(scale, params[i])
    return name, vals
