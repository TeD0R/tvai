#!/usr/bin/env python3
"""tools/research/stem_remix.py: plan mode and the legacy bass-only form. Synthetic audio only.

    python3 tests/check_stem_remix.py

Checks (48 kHz, 20 s stems written with tvai.save into a temporary folder, the tool run through its command line):
  - zero phase: a kick's attack in the output is within 1 sample of the input's (argmax of |x| in a window);
  - cut depth: a peak of -6 dB at 1 kHz, and a high-pass and a low-pass each -6 dB at the corner (power ratio of
    narrow bands, white noise);
  - side gain: mono sum unchanged, side power above 500 Hz +2 dB, below 125 Hz unchanged;
  - residual "keep" with a no-op plan returns the mix; residual "drop" returns the sum of the --stems-out files;
  - gain_db on its own;
  - refusal: an unknown stem name and an unknown key stop the run with a non-zero exit code and a message;
  - legacy: the old script (git show 221e2f8, the bass-only commit; env TVAI_LEGACY_REV overrides) and the new one give
    byte-identical WAV files and printed lines, with and without the legacy options.
Outputs print one PASS or FAIL line per check and a total. Exit 0 only if all pass.
"""
import os, subprocess, sys, tempfile
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
import tvai  # noqa: E402

TOOL = REPO / "tools/research/stem_remix.py"
SR = 48000
SECONDS = 20
results = []


def check(name, good, detail=""):
    results.append(good)
    print(("PASS" if good else "FAIL") + f" {name}" + (f": {detail}" if detail else ""))


def run(args, cwd=None):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, cwd=cwd)


def band_power(x, lo, hi):
    """Power of x (n, ch) between lo and hi Hz, summed over channels, Hann window over the whole length."""
    n = len(x)
    w = np.hanning(n)[:, None]
    X = np.fft.rfft(x * w, axis=0)
    f = np.fft.rfftfreq(n, 1 / SR)
    m = (f >= lo) & (f <= hi)
    return float(np.sum(np.abs(X[m]) ** 2))


def db_ratio(out, inp, lo, hi):
    return 10 * np.log10(band_power(out, lo, hi) / band_power(inp, lo, hi))


def asymmetry(h, c, k):
    """Energy of h(c+k) - h(c-k) over the energy of both sides, 0 for a symmetric (zero-phase) response."""
    a, b = h[c + k], h[c - k]
    return float(np.sum((a - b) ** 2) / max(np.sum(a ** 2 + b ** 2), 1e-30))


def make_stems(rng):
    n = SECONDS * SR
    t = np.arange(n) / SR
    kick = np.zeros(n)
    hat = np.zeros(n)
    kick_onsets = []
    for k in range(SECONDS * 4):
        i0 = int(round(k * 0.25 * SR))
        kick_onsets.append(i0)
        tau = np.arange(int(0.2 * SR)) / SR
        kick[i0:i0 + len(tau)] += 0.35 * np.cos(2 * np.pi * 50 * tau) * np.exp(-tau / 0.08)
        j0 = i0 + int(0.125 * SR)
        tauh = np.arange(int(0.02 * SR)) / SR
        hat[j0:j0 + len(tauh)] += 0.02 * rng.standard_normal(len(tauh)) * np.exp(-tauh / 0.004)
    drums = np.stack([kick + hat, kick + hat], 1)
    bass = 0.3 * np.sin(2 * np.pi * 55 * t) + 0.1 * np.sin(2 * np.pi * 165 * t)
    bass = np.stack([bass, bass], 1)
    other = np.zeros((n, 2))
    for f, a, ph in [(250, 0.05, 0.1), (500, 0.05, 1.0), (1200, 0.04, 2.0), (2500, 0.03, 0.3), (3900, 0.02, 1.7)]:
        other[:, 0] += a * np.sin(2 * np.pi * f * t + ph)
        other[:, 1] += 0.6 * a * np.sin(2 * np.pi * f * t + ph + 0.8)
    vocals = 0.2 * np.sin(2 * np.pi * 330 * t + 0.6 * np.sin(2 * np.pi * 5 * t))
    vocals = np.stack([vocals, vocals], 1)
    mix = drums + bass + other + vocals + 0.002 * rng.standard_normal((n, 2))
    return {"drums": drums, "bass": bass, "other": other, "vocals": vocals, "mix": mix, "kick_onsets": kick_onsets}


def noise(rng, amp=0.1):
    return amp * rng.standard_normal((SECONDS * SR, 2))


def write_plan(d, text, name="plan.toml"):
    p = d / name
    p.write_text(text)
    return p


def main():
    rng = np.random.default_rng(7)
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        S = make_stems(rng)
        for k in ("drums", "bass", "other", "vocals", "mix"):
            tvai.save(d / f"{k}.wav", S[k])
        mix_p = d / "mix.wav"
        stems_p = {k: d / f"{k}.wav" for k in ("drums", "bass", "other", "vocals")}
        mix_loaded = tvai.load(mix_p)
        loaded = {k: tvai.load(stems_p[k]) for k in stems_p}

        # 1. zero phase: kick attacks
        plan = write_plan(d, 'residual = "drop"\n[stems.drums]\npath = "drums.wav"\nhighpass = 120\n')
        r = run([TOOL, mix_p, d / "zp.wav", "--plan", plan, "--stems-out", d / "zp_stems"])
        ok_run = r.returncode == 0
        if ok_run:
            zp = tvai.load(d / "zp.wav")
            inp = loaded["drums"]
            offs = []
            for i0 in S["kick_onsets"][:-1]:
                w = slice(max(0, i0 - int(0.01 * SR)), i0 + int(0.03 * SR))
                a = int(np.argmax(np.abs(inp[w, 0]))) + w.start
                b = int(np.argmax(np.abs(zp[w, 0]))) + w.start
                offs.append(b - a)
            offs = np.array(offs)
            # control: a forward-only pass of the same high-pass must fail the symmetry check below
            import importlib.util
            spec = importlib.util.spec_from_file_location("stem_remix_tool", TOOL)
            tool = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(tool)
            fwd = tool.ff(inp, tool.highpass_af(120))
            foffs = []
            for i0 in S["kick_onsets"][:-1]:
                w = slice(max(0, i0 - int(0.01 * SR)), i0 + int(0.03 * SR))
                a = int(np.argmax(np.abs(inp[w, 0]))) + w.start
                b = int(np.argmax(np.abs(fwd[w, 0]))) + w.start
                foffs.append(b - a)
            check("kick peak: argmax |x| within 1 sample of the input (drums, highpass 120)",
                  int(np.max(np.abs(offs))) <= 1 and int(np.max(np.abs(foffs))) <= 1,
                  f"zero phase {offs.min()} to {offs.max()} samples, forward-only {min(foffs)} to {max(foffs)}; "
                  "a step-like kick cannot tell the two apart, so the symmetry check below carries the claim")

            # zero phase proper: the impulse response of the high-pass is symmetric about the click
            c = 24000
            imp = np.zeros((SECONDS * SR, 2), np.float32)
            imp[c, :] = 1.0
            imp_p = d / "impulse.wav"
            tvai.save(imp_p, imp)
            p = write_plan(d, 'residual = "drop"\n[stems.other]\npath = "impulse.wav"\nhighpass = 120\n', "imp.toml")
            r = run([TOOL, imp_p, d / "imp_out.wav", "--plan", p])
            if r.returncode == 0:
                h = tvai.load(d / "imp_out.wav")[:, 0]
                k = np.arange(1, 400)
                asym = asymmetry(h, c, k)
                check("zero phase: high-pass impulse response symmetric about the click", asym < 1e-3,
                      f"energy asymmetry sum (h(c+k)-h(c-k))^2 / sum (h(c+k)^2+h(c-k)^2), k < 400: {asym:.2e} "
                      "(tolerance 1e-3)")
                hf = tool.ff(imp, tool.highpass_af(120))[:, 0]
                asym_f = asymmetry(hf, c, k)
                check("control: forward-only high-pass is not symmetric", asym_f > 0.5,
                      f"same measure on the forward-only pass: {asym_f:.2f} (must exceed 0.5)")
            else:
                check("zero phase: high-pass impulse response symmetric about the click", False,
                      r.stderr.strip()[-300:])
        else:
            check("zero phase: kick attack within 1 sample", False, r.stderr.strip()[-300:])

        # 2. cut depth on white noise (drop residual, so the output is the new stem)
        noise_p = d / "noise.wav"
        wn = noise(rng)
        tvai.save(noise_p, wn)
        wn_l = tvai.load(noise_p)
        for label, plan_text, lo, hi in [
            ("peak -6 dB at 1 kHz", 'residual = "drop"\n[stems.other]\npath = "noise.wav"\n'
             '[[stems.other.peak]]\nhz = 1000\ndb = -6.0\nq = 1.0\n', 995, 1005),
            ("high-pass 120 Hz -6 dB at corner", 'residual = "drop"\n[stems.other]\npath = "noise.wav"\n'
             'highpass = 120\n', 118, 122),
            ("low-pass 150 Hz -6 dB at corner", 'residual = "drop"\n[stems.other]\npath = "noise.wav"\n'
             'lowpass = 150\n', 148, 152),
        ]:
            p = write_plan(d, plan_text, "cut.toml")
            out_p = d / "cut.wav"
            r = run([TOOL, noise_p, out_p, "--plan", p])
            if r.returncode != 0:
                check(f"cut depth: {label}", False, r.stderr.strip()[-300:])
                continue
            g = db_ratio(tvai.load(out_p), wn_l, lo, hi)
            check(f"cut depth: {label}", abs(g + 6) <= 0.5, f"band {lo}-{hi} Hz power ratio {g:+.2f} dB (want -6)")

        # 3. side gain on stereo white noise
        p = write_plan(d, 'residual = "drop"\n[stems.other]\npath = "noise.wav"\nside_db = 2.0\nside_above = 250\n',
                       "side.toml")
        r = run([TOOL, noise_p, d / "side.wav", "--plan", p])
        if r.returncode != 0:
            check("side gain: stem mono sum unchanged", False, r.stderr.strip()[-300:])
        else:
            so = tvai.load(d / "side.wav")
            mono_d = float(np.max(np.abs((so[:, 0] + so[:, 1]) - (wn_l[:, 0] + wn_l[:, 1]))))
            check("side gain: mono sum unchanged", mono_d < 1e-5, f"max abs difference {mono_d:.2e} (tolerance 1e-5)")
            side_in = (wn_l[:, 0] - wn_l[:, 1])[:, None] / 2
            side_in = np.concatenate([side_in, side_in], 1)
            side_out = (so[:, 0] - so[:, 1])[:, None] / 2
            side_out = np.concatenate([side_out, side_out], 1)
            hi = db_ratio(side_out, side_in, 500, 20000)
            lo_r = db_ratio(side_out, side_in, 20, 125)
            check("side gain: side power above 500 Hz +2 dB", abs(hi - 2) <= 0.5,
                  f"500-20000 Hz {hi:+.2f} dB (want +2)")
            check("side gain: side power below 125 Hz unchanged", abs(lo_r) <= 0.5,
                  f"20-125 Hz {lo_r:+.2f} dB (want 0)")

        # 4. no-op plan, residual keep: output equals the mix
        names = ["drums", "bass", "other", "vocals"]
        plan_text = 'residual = "keep"\n' + "".join(f'[stems.{k}]\npath = "{k}.wav"\n' for k in names)
        p = write_plan(d, plan_text, "noop.toml")
        r = run([TOOL, mix_p, d / "noop.wav", "--plan", p])
        if r.returncode != 0:
            check("no-op plan returns the mix", False, r.stderr.strip()[-300:])
        else:
            diff = float(np.max(np.abs(tvai.load(d / "noop.wav") - mix_loaded)))
            check("no-op plan returns the mix", diff < 1e-6, f"max abs difference {diff:.2e} (tolerance 1e-6)")

        # 5. residual drop: output equals the sum of the --stems-out files
        plan_text = ('residual = "drop"\n[stems.drums]\npath = "drums.wav"\nhighpass = 120\n'
                     '[stems.bass]\npath = "bass.wav"\ngain_db = -3\n'
                     '[stems.other]\npath = "other.wav"\nside_db = 2\n')
        p = write_plan(d, plan_text, "drop.toml")
        r = run([TOOL, mix_p, d / "drop.wav", "--plan", p, "--stems-out", d / "drop_stems"])
        if r.returncode != 0:
            check("residual drop equals the sum of new stems", False, r.stderr.strip()[-300:])
        else:
            total = sum(tvai.load(d / "drop_stems" / f"{k}.wav") for k in ("drums", "bass", "other"))
            diff = float(np.max(np.abs(tvai.load(d / "drop.wav") - total)))
            check("residual drop equals the sum of new stems", diff < 1e-6,
                  f"max abs difference {diff:.2e} over {len(total)} samples (tolerance 1e-6)")

        # 6. gain_db on its own: bass at -6 dB, residual drop
        p = write_plan(d, 'residual = "drop"\n[stems.bass]\npath = "bass.wav"\ngain_db = -6\n', "gain.toml")
        r = run([TOOL, mix_p, d / "gain.wav", "--plan", p])
        if r.returncode != 0:
            check("gain_db -6 on bass", False, r.stderr.strip()[-300:])
        else:
            g = tvai.db(np.sqrt(np.mean(tvai.load(d / "gain.wav") ** 2))) - tvai.db(np.sqrt(np.mean(loaded["bass"] ** 2)))
            check("gain_db -6 on bass", abs(g + 6) <= 0.05, f"RMS change {g:+.3f} dB (want -6)")

        # 7. refusal
        for label, text, needle in [
            ("unknown stem name", '[stems.lead]\npath = "bass.wav"\n', "unknown stem name"),
            ("unknown key", '[stems.bass]\npath = "bass.wav"\nlowpas = 150\n', "unknown key"),
        ]:
            p = write_plan(d, text, "bad.toml")
            r = run([TOOL, mix_p, d / "bad.wav", "--plan", p])
            ok = r.returncode != 0 and needle in r.stderr and "Traceback" not in r.stderr
            last = (r.stderr.strip().splitlines() or [""])[-1][:160]
            check(f"refusal: {label}", ok, f"exit {r.returncode}, message: {last}")

        # 8. legacy: the old script (from git) and the new tool give identical bytes
        rev = os.environ.get("TVAI_LEGACY_REV", "221e2f8:tools/research/stem_remix.py")
        try:
            old_src = subprocess.run(["git", "-C", str(REPO), "show", rev], capture_output=True, text=True,
                                     check=True).stdout
        except (FileNotFoundError, subprocess.CalledProcessError) as e:
            print(f"SKIP legacy bit for bit: git show {rev} failed ({e})")
            old_src = None
        if old_src is not None:
            farm = d / "farm"
            (farm / "a" / "b").mkdir(parents=True)
            (farm / "tvai.py").symlink_to(REPO / "tvai.py")
            old = farm / "a" / "b" / "stem_remix_old.py"
            old.write_text(old_src)
            cases = {
                "default": [],
                "bass-db-lowpass": ["--bass-db", "-1.5", "--lowpass", "150"],
            }
            for label, extra in cases.items():
                res = {}
                for who, script in (("old", old), ("new", TOOL)):
                    sub = d / f"legacy_{label}_{who}"
                    sub.mkdir()
                    args = [script, mix_p, stems_p["bass"], sub / "out.wav", *extra, "--bass-out", sub / "bass.wav"]
                    rr = run(args)
                    res[who] = (rr, sub)
                ro, so_ = res["old"]
                rn, sn = res["new"]
                if ro.returncode != 0 or rn.returncode != 0:
                    check(f"legacy bit for bit ({label})", False,
                          f"exit old {ro.returncode} new {rn.returncode}: {(ro.stderr + rn.stderr)[-200:]}")
                    continue
                same_out = (so_ / "out.wav").read_bytes() == (sn / "out.wav").read_bytes()
                same_bass = (so_ / "bass.wav").read_bytes() == (sn / "bass.wav").read_bytes()
                same_line = ro.stdout == rn.stdout
                check(f"legacy bit for bit ({label})", same_out and same_bass and same_line,
                      f"out.wav {'same' if same_out else 'DIFF'}, bass.wav {'same' if same_bass else 'DIFF'}, "
                      f"printed line {'same' if same_line else 'DIFF'} ({rn.stdout.strip()[:90]})")

    n = sum(results)
    print(f"total: {n} PASS, {len(results) - n} FAIL")
    sys.exit(0 if n == len(results) else 1)


if __name__ == "__main__":
    main()
