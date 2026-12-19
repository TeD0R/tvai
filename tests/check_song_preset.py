#!/usr/bin/env python3
"""`tvai song --preset` (2026-11-06): song presets in specs/song/*.toml.

    python3 tests/check_song_preset.py

Checks, with ACE-Step stubbed (no model runs, temporary folder):
  1. the shipped presets load and their [ace] keys are all keys ACE-Step's cli.py reads;
  2. a preset sets model, vae and lm and its [ace] keys reach config.toml;
  3. flags on the command line (--model, --vae, --ace) win over the preset;
  4. a key cli.py drops (sampler_mode) is refused, from --ace and from a preset;
  5. bad presets (unknown table, unknown [tvai] key, bad model) are refused;
  6. the log row records the preset path and the settings it applied;
  7. no preset keeps the old defaults (turbo, 0.6B LM, no VAE variable).
"""
import json, sys, tempfile, types
from pathlib import Path

import needs

needs.paths("vendor/ACE-Step-1.5/.venv", "vendor/ACE-Step-1.5/cli.py")

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import tvai  # noqa: E402

results = []


def check(name, good, detail=""):
    results.append(good)
    print(("PASS" if good else "FAIL") + f" {name}" + (f": {detail}" if detail else ""))


def refused(fn):
    try:
        fn()
    except SystemExit as e:
        return str(e)
    return None


keys = tvai.ace_cli_keys()
for p in sorted((ROOT / "specs" / "song").glob("*.toml")):
    pr = tvai.load_song_preset(p)
    bad = sorted(set(pr["ace"]) - keys)
    check(f"{p.name} loads and every [ace] key is read by cli.py", not bad, ", ".join(bad))

with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    tvai.OUT = d / "out"
    rng = np.random.default_rng(1)
    runs = []

    def fake_run(cmd, **kw):
        conf = Path(cmd[-1])
        runs.append({"env": kw.get("env") or {}, "conf": conf.read_text()})
        save_dir = Path(json.loads(next(l.split("=", 1)[1] for l in conf.read_text().splitlines()
                                        if l.startswith("save_dir"))))
        tvai.save(save_dir / "take0.wav", 0.1 * rng.standard_normal((4800, 2)))
        return types.SimpleNamespace(returncode=0)

    tvai.subprocess = types.SimpleNamespace(run=fake_run)

    def args(**kw):
        base = dict(seed=7, key="D major", name="presettest", caption="test", instrumental=False, lyrics=None,
                    lang="ar", bpm=122.0, min=1, n=1, lm=None, model=None, cut=8, eval=True, own_caption=False,
                    ace=None, vae=None, preset=None)
        base.update(kw)
        return types.SimpleNamespace(**base)

    def lines():
        return runs[-1]["conf"].splitlines()

    ref = ROOT / "specs" / "song" / "reference-sft.toml"
    tvai.cmd_song(args(preset=str(ref)))
    check("preset sets the sft model", 'config_path = "acestep-v15-sft"' in lines())
    check("preset sets the VAE", runs[-1]["env"].get("ACESTEP_VAE_CHECKPOINT") == "official")
    check("preset [ace] keys reach config.toml",
          {"guidance_scale = 7.0", "dcw_enabled = false", "lm_temperature = 0.85"} <= set(lines()))
    row = json.loads((tvai.OUT / "log.jsonl").read_text().splitlines()[-1])
    check("log row has the preset and its settings", row.get("preset") == str(ref)
          and row.get("settings", {}).get("guidance_scale") == 7.0 and row["model"] == "ace-step-1.5-sft")

    tvai.cmd_song(args(preset=str(ref), model="turbo", vae="scragvae", ace=["guidance_scale=5.0"]))
    check("--model wins over the preset", not any(l.startswith("config_path") for l in lines()))
    check("--vae wins over the preset", runs[-1]["env"].get("ACESTEP_VAE_CHECKPOINT") == "scragvae")
    check("--ace wins over the preset", "guidance_scale = 5.0" in lines() and "guidance_scale = 7.0" not in lines())

    n = len(runs)
    msg = refused(lambda: tvai.cmd_song(args(ace=["sampler_mode=\"heun\""])))
    check("a key cli.py drops is refused (--ace)", msg is not None and "sampler_mode" in msg and len(runs) == n, msg)
    bad = d / "bad1.toml"
    bad.write_text('[ace]\nvelocity_norm_threshold = 2.0\n')
    msg = refused(lambda: tvai.cmd_song(args(preset=str(bad))))
    check("a key cli.py drops is refused (preset)", msg is not None and "velocity_norm_threshold" in msg, msg)
    for text, what in (('[ace]\nsave_dir = "/tmp/elsewhere"\n', "save_dir"), ('[ace]\ncaption = "other"\n', "caption")):
        bad.write_text(text)
        msg = refused(lambda: tvai.cmd_song(args(preset=str(bad))))
        check(f"a preset may not set tvai's own key {what}", msg is not None and what in msg, msg)
    msg = refused(lambda: tvai.cmd_song(args(ace=["seeds=[1]"])))
    check("--ace may not set tvai's own key seeds", msg is not None and "seeds" in msg, msg)
    for text, what in (('[mix]\na = 1\n', "unknown table"), ('[tvai]\nsteps = 8\n', "unknown [tvai] key"),
                       ('[tvai]\nmodel = "xl"\n', "bad model"), ('[ace\n', "broken TOML")):
        bad.write_text(text)
        check(f"preset with {what} is refused", refused(lambda: tvai.load_song_preset(bad)) is not None)

    tvai.cmd_song(args())
    check("no preset keeps the defaults", not any(l.startswith("config_path") for l in lines())
          and 'lm_model_path = "acestep-5Hz-lm-0.6B"' in lines()
          and "ACESTEP_VAE_CHECKPOINT" not in runs[-1]["env"])

print(f"{sum(results)} of {len(results)} PASS")
sys.exit(0 if all(results) else 1)
