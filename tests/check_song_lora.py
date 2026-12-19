#!/usr/bin/env python3
"""`tvai song --lora DIR [--lora-scale S]` hands a LoRA to the DiT through tools/ace_cli_codes.py (2026-11-06).

    python3 tests/check_song_lora.py

B9 in docs/song-generation-reference.md. The launcher loads the adapter when TVAI_LORA is set
(tests/check_ace_lora_hook.py). Here: the flag sets TVAI_LORA and TVAI_LORA_SCALE for that run only, a stray
TVAI_LORA in the caller's environment never reaches a run without --lora, a folder without an adapter is refused
before ACE-Step starts, the log row names the LoRA and scale, and --codes still accepts the earlier run's codes
(a LoRA changes the DiT only, so it is the A/B the codes are for). ACE-Step is a stub; no model runs.
"""
import json, os, sys, tempfile, types
from pathlib import Path

import needs

needs.paths("vendor/ACE-Step-1.5/.venv", "vendor/ACE-Step-1.5/cli.py")

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tvai  # noqa: E402

results = []


def check(name, good, detail=""):
    results.append(good)
    print(("PASS" if good else "FAIL") + f" {name}" + (f": {detail}" if detail else ""))


with tempfile.TemporaryDirectory() as d:
    tvai.OUT = Path(d) / "out"
    lora = Path(d) / "epoch_50"
    lora.mkdir()
    (lora / "adapter_config.json").write_text("{}")
    (lora / "adapter_model.safetensors").write_bytes(b"x")
    empty = Path(d) / "empty"
    empty.mkdir()
    runs = []

    def fake_run(cmd, **kw):
        runs.append((cmd, kw.get("env") or {}))
        text = Path(cmd[-1]).read_text()
        save_dir = Path(json.loads(next(l.split("=", 1)[1] for l in text.splitlines() if l.startswith("save_dir"))))
        tvai.save(save_dir / "take.wav", 0.1 * np.ones((4800, 2)))
        if "audio_codes" not in text:
            Path(cmd[-3]).write_text(json.dumps({"audio_codes": "<|audio_code_1|>"}))
        return types.SimpleNamespace(returncode=0)

    tvai.subprocess = types.SimpleNamespace(run=fake_run)

    def song(**kw):
        base = dict(seed=5, key="A minor", name="lora", caption="cap", instrumental=True, lyrics=None, lang="en",
                    bpm=122.0, min=1, n=1, lm="acestep-5Hz-lm-0.6B", model="sft", cut=8, eval=True,
                    own_caption=False, ace=None, vae=None, codes=None, codes_caption=False, lora=None,
                    lora_scale=None)
        base.update(kw)
        tvai.cmd_song(types.SimpleNamespace(**base))

    def last_row():
        return json.loads((tvai.OUT / "log.jsonl").read_text().splitlines()[-1])

    os.environ["TVAI_LORA"], os.environ["TVAI_LORA_SCALE"] = "/stray/lora", "0.3"
    song()
    env = runs[-1][1]
    check("without --lora no TVAI_LORA reaches ACE-Step, even when the caller's shell has one",
          "TVAI_LORA" not in env and "TVAI_LORA_SCALE" not in env, str({k: env.get(k) for k in env if "LORA" in k}))
    row = last_row()
    check("a run without --lora logs lora as null", row.get("lora") is None and "lora" in row, str(row.get("lora")))
    codes = Path(runs[-1][0][6])

    song(name="lora-a", lora=str(lora), lora_scale=0.5, codes=str(codes))
    env = runs[-1][1]
    check("--lora sets TVAI_LORA to the absolute adapter folder", env.get("TVAI_LORA") == str(lora.resolve()),
          str(env.get("TVAI_LORA")))
    check("--lora-scale sets TVAI_LORA_SCALE", env.get("TVAI_LORA_SCALE") == "0.5", str(env.get("TVAI_LORA_SCALE")))
    row = last_row()
    check("the log row names the LoRA and its scale, and the codes it reused",
          row.get("lora") == str(lora.resolve()) and row.get("lora_scale") == 0.5
          and row.get("codes_from") == str(codes), str({k: row.get(k) for k in ("lora", "lora_scale", "codes_from")}))

    song(name="lora-b", lora=str(lora), codes=str(codes))
    check("the scale defaults to 1.0", runs[-1][1].get("TVAI_LORA_SCALE") == "1.0" and last_row()["lora_scale"] == 1.0)

    for label, kw in (("a folder without adapter_model.safetensors", dict(lora=str(empty))),
                      ("a missing folder", dict(lora=str(Path(d) / "nope"))),
                      ("--lora-scale without --lora", dict(lora_scale=0.5)),
                      ("a negative scale", dict(lora=str(lora), lora_scale=-1.0))):
        n = len(runs)
        try:
            song(name="bad", **kw)
            refused = False
        except SystemExit:
            refused = True
        check(f"{label} is refused before ACE-Step runs", refused and len(runs) == n)


import argparse  # noqa: E402

captured = {}
real = argparse.ArgumentParser.parse_args


def fake_parse(self, *x, **k):
    return captured.setdefault("a", real(self, ["song", "c", "--bpm", "122", "--key", "A minor", "--lora", "/l",
                                                "--lora-scale", "0.7"]))


argparse.ArgumentParser.parse_args = fake_parse
tvai.cmd_song = lambda a: None
try:
    tvai.main()
except SystemExit:
    pass
a = captured.get("a")
check("parser: --lora and --lora-scale parse", a is not None and a.lora == "/l" and a.lora_scale == 0.7,
      str(a and (a.lora, a.lora_scale)))

n = sum(results)
print(f"total: {n} PASS, {len(results) - n} FAIL")
sys.exit(0 if n == len(results) else 1)
