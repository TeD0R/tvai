"""Remix an ACE-Step take from its separated stems. Bass-only form written 2026-11-05 (research doc section 8); plan
mode added 2026-11-06 (agent C, wave 2).

Two command lines:

  Legacy (bass only, unchanged output):
    python3 tools/research/stem_remix.py <mix> <bass stem> <out.wav> [--bass-db -2.5] [--lowpass 150] [--bass-out B.wav]

  Plan mode (a filter plan per stem):
    python3 tools/research/stem_remix.py <mix> <out.wav> --plan plan.toml [--stems-out DIR]

Legacy: the bass stem is refitted to the mix by least squares, turned down by --bass-db and, with --lowpass HZ,
low-passed zero-phase. Result: out = mix - bass + new_bass. The mix stays bit for bit everywhere else.

Plan format (TOML). Paths are relative to the plan file unless absolute. Any subset of vocals, drums, bass and other:

    residual = "keep"        # "keep" (default): out = mix - sum(refit stems) + sum(new stems). A plan that changes
                             # nothing returns the mix. "drop": out = sum(new stems) only.
    [stems.bass]
    path = "bass.wav"
    gain_db = -1.5           # optional, default 0
    lowpass = 150            # optional, Hz
    [stems.other]
    path = "other.wav"
    highpass = 120           # optional, Hz
    side_db = 2.0            # optional: the side signal above side_above Hz gains this many dB; the mid is untouched
    side_above = 250         # optional, default 250 Hz
    [[stems.other.peak]]     # optional, repeatable
    hz = 350
    db = -3.0                # total gain at the centre after both passes
    q = 1.0

Each stem is refitted to the mix first (tvai.rebalance, over the named stems only; the gains are printed). Then, in
this order: high-pass, low-pass, peaks, side gain, gain. Unknown stem names and unknown keys stop the run with a
SystemExit message.

Zero-phase method: every filter runs through ffmpeg forward, then again on the reversed signal, then reversed back.
The phase cancels, so there is no delay and no smear, and the magnitude response is squared. For high-pass and
low-pass that gives 2 poles per pass, 4 poles in total: -6 dB at the corner and a 24 dB per octave slope (not
Butterworth 2-pole at -3 dB). A peak's `db` is the total gain at its centre, so each pass uses db / 2.

Side gain: M = (L + R) / 2, S = (L - R) / 2. S_hi is the zero-phase high-pass of S at side_above. S' = S + (g - 1) S_hi,
L = M + S', R = M - S'. The mono sum L + R = 2M does not change. Above about 2 x side_above the side gain is
about side_db; below side_above it fades out.

--stems-out DIR also writes each new stem as DIR/<name>.wav (bass_tells.py takes the bass and drum stems this way).
The printed line gives the stem gains, the steps per stem, the peak in and out (dBFS) and a warning above -1 dBFS.
"""
import argparse, subprocess, sys, tomllib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import tvai  # noqa: E402

STEM_NAMES = ("vocals", "drums", "bass", "other")
STEM_KEYS = {"path", "gain_db", "lowpass", "highpass", "side_db", "side_above", "peak"}
PEAK_KEYS = {"hz", "db", "q"}
RESIDUALS = ("keep", "drop")


def ff(x, af):
    """One ffmpeg pass of the filter chain af over x (n, channels), float32."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(tvai.SR), "-ac", str(x.shape[1]),
                          "-i", "-", "-af", af, "-f", "f32le", "-"],
                         input=np.ascontiguousarray(x, np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, x.shape[1])


def zp(x, af):
    """Zero-phase: af forward, then af on the reversed signal, then reversed back (see the docstring)."""
    y = ff(x, af)[::-1]
    return np.ascontiguousarray(ff(np.ascontiguousarray(y), af)[::-1])


def lowpass(x, hz):
    """Zero-phase 4th-order Butterworth low-pass through ffmpeg (two 2nd-order passes, forward and reversed)."""
    return zp(x, f"lowpass=f={hz}:poles=2:width_type=q:width=0.7071")


def highpass_af(hz):
    return f"highpass=f={hz}:poles=2:width_type=q:width=0.7071"


def peak_af(hz, db, q):
    """Peaking EQ with half the total dB per pass (zp runs it twice)."""
    return f"equalizer=f={hz}:width_type=q:width={q}:g={db / 2:.6f}"


def shape(x, spec, name):
    """Apply one stem's filter plan. Returns the new stem and a list of step labels for the printed line."""
    steps = []
    if "highpass" in spec:
        hz = float(spec["highpass"])
        x = zp(x, highpass_af(hz))
        steps.append(f"high-pass {hz:g} Hz")
    if "lowpass" in spec:
        hz = float(spec["lowpass"])
        x = lowpass(x, hz)
        steps.append(f"low-pass {hz:g} Hz")
    for p in spec.get("peak", []):
        x = zp(x, peak_af(float(p["hz"]), float(p["db"]), float(p.get("q", 1.0))))
        steps.append(f"peak {float(p['hz']):g} Hz {float(p['db']):+g} dB q {float(p.get('q', 1.0)):g}")
    if "side_db" in spec:
        g = 10 ** (float(spec["side_db"]) / 20)
        above = float(spec.get("side_above", 250))
        m = (x[:, 0] + x[:, 1]) / 2
        s = (x[:, 0] - x[:, 1]) / 2
        s_hi = zp(s[:, None], highpass_af(above))[:, 0]
        s2 = s + (g - 1) * s_hi
        x = np.stack([m + s2, m - s2], 1).astype(np.float32)
        steps.append(f"side {float(spec['side_db']):+g} dB above {above:g} Hz")
    if "gain_db" in spec:
        gd = float(spec["gain_db"])
        x = x * np.float32(10 ** (gd / 20))
        steps.append(f"gain {gd:+g} dB")
    return x, steps


def check_plan(plan, path):
    """Refuse unknown names and keys with a clear message (SystemExit)."""
    if not isinstance(plan, dict):
        raise SystemExit(f"{path}: the plan must be a TOML table")
    unknown_top = set(plan) - {"residual", "stems"}
    if unknown_top:
        raise SystemExit(f"{path}: unknown key(s) {sorted(unknown_top)}; allowed: residual, stems")
    if plan.get("residual", "keep") not in RESIDUALS:
        raise SystemExit(f"{path}: residual must be \"keep\" or \"drop\", not {plan.get('residual')!r}")
    stems = plan.get("stems", {})
    for name, spec in stems.items():
        if name not in STEM_NAMES:
            raise SystemExit(f"{path}: unknown stem name {name!r}; allowed: {', '.join(STEM_NAMES)}")
        if not isinstance(spec, dict) or "path" not in spec:
            raise SystemExit(f"{path}: stem {name!r} needs a path")
        bad = set(spec) - STEM_KEYS
        if bad:
            raise SystemExit(f"{path}: stem {name!r} has unknown key(s) {sorted(bad)}; allowed: {sorted(STEM_KEYS)}")
        for p in spec.get("peak", []):
            badp = set(p) - PEAK_KEYS
            if badp or not {"hz", "db"} <= set(p):
                raise SystemExit(f"{path}: stem {name!r} peak needs hz and db; unknown key(s) {sorted(badp)}")
    return stems


def legacy(a):
    """The bass-only remix, unchanged from the 2026-11-05 version (same arithmetic, same print)."""
    mix, b = tvai.load(a.mix), tvai.load(a.bass)
    n = min(len(mix), len(b))
    mix, b = mix[:n], b[:n]
    g = float(np.dot(b.ravel(), mix.ravel()) / np.dot(b.ravel(), b.ravel()))
    b = b * g
    nb = b * 10 ** (a.bass_db / 20)
    if a.lowpass:
        nb = lowpass(nb, a.lowpass)
    out = mix - b + nb
    tvai.save(Path(a.out), out)
    if a.bass_out:
        tvai.save(Path(a.bass_out), nb)
    print(f"{Path(a.out).name}: stem gain {g:.2f}, bass {a.bass_db:+.1f} dB"
          f"{f', low-pass {a.lowpass:g} Hz' if a.lowpass else ''}; peak {tvai.db(np.abs(mix).max()):+.2f} -> "
          f"{tvai.db(np.abs(out).max()):+.2f} dBFS")


def plan_mode(a):
    plan_path = Path(a.plan)
    with open(plan_path, "rb") as fh:
        plan = tomllib.load(fh)
    stems_spec = check_plan(plan, plan_path)
    residual = plan.get("residual", "keep")
    mix = tvai.load(a.mix)
    loaded = {}
    for name, spec in stems_spec.items():
        p = Path(spec["path"])
        p = p if p.is_absolute() else plan_path.parent / p
        if not p.is_file():
            raise SystemExit(f"{plan_path}: stem {name!r} file not found: {p}")
        loaded[name] = tvai.load(p)
    n = min([len(mix)] + [len(v) for v in loaded.values()])
    mix = mix[:n]
    refit, gains = {}, {}
    if loaded:
        refit, gains = tvai.rebalance(mix, loaded)
    new, steps = {}, {}
    for name, x in refit.items():
        new[name], steps[name] = shape(x, stems_spec[name], name)
    if residual == "keep":
        out = mix.copy()
        for name in refit:
            out = out - refit[name]
        for name in new:
            out = out + new[name]
    else:
        out = np.zeros_like(mix)
        for name in new:
            out = out + new[name]
    out = np.ascontiguousarray(out, np.float32)
    tvai.save(Path(a.out), out)
    if a.stems_out:
        d = Path(a.stems_out)
        d.mkdir(parents=True, exist_ok=True)
        for name, x in new.items():
            tvai.save(d / f"{name}.wav", x)
    parts = [f"{k} {gains[k]:.2f}" for k in gains] or ["none"]
    detail = "; ".join(f"{k}: {', '.join(v) if v else 'no change'}" for k, v in steps.items()) or "no stems"
    pin, pout = tvai.db(np.abs(mix).max()), tvai.db(np.abs(out).max())
    print(f"{Path(a.out).name}: residual {residual}; stem gains {', '.join(parts)}; steps {detail}; "
          f"peak {pin:+.2f} -> {pout:+.2f} dBFS")
    if pout > -1.0:
        print(f"warning: {Path(a.out).name} peaks at {pout:+.2f} dBFS, over -1 dBFS", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser(description="Legacy: <mix> <bass stem> <out.wav>. Plan: <mix> <out.wav> --plan P.toml.")
    ap.add_argument("files", nargs="*", help="legacy: mix bass out; plan mode: mix out")
    ap.add_argument("--plan", help="TOML filter plan (plan mode)")
    ap.add_argument("--stems-out", help="plan mode: also write each new stem as DIR/<name>.wav")
    ap.add_argument("--bass-db", type=float, help="legacy only (default -2.5)")
    ap.add_argument("--lowpass", type=float, help="legacy only")
    ap.add_argument("--bass-out", help="legacy only: also write the new bass stem (for bass_tells.py)")
    a = ap.parse_args()
    if a.plan:
        if len(a.files) != 2:
            ap.error("plan mode takes <mix> <out.wav> --plan plan.toml")
        if a.bass_db is not None or a.lowpass is not None or a.bass_out:
            ap.error("--bass-db, --lowpass and --bass-out belong to the legacy form; put them in the plan")
        a.mix, a.out = a.files
        plan_mode(a)
        return
    if a.stems_out:
        ap.error("--stems-out needs --plan")
    if len(a.files) != 3:
        ap.error("legacy form takes <mix> <bass stem> <out.wav>")
    a.mix, a.bass, a.out = a.files
    if a.bass_db is None:
        a.bass_db = -2.5
    legacy(a)


if __name__ == "__main__":
    main()
