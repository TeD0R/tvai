#!/usr/bin/env python3
"""`tvai song --eval` writes the full takes for listening only, and `prep song` takes them afterwards.

    python3 tests/check_song_eval.py

User rule (2026-11-05): a new song is generated in full first; the user evaluates it by ear; only then come
stems, sections and kits. So with --eval (and --own-caption, which keeps the user's prompt words for the DiT):
  1. each ACE-Step take is copied byte for byte to out/eval/<bpm>_<key>_<name>_NN.wav (no tempo lock,
     loudness gain, limiter or cut: prep_song must not run);
  2. the log row is kind "song-eval", so `tvai stems` refuses the take until it has been prepped;
  3. `tvai prep song` on that file names the song <bpm>_<key>_<name>-NN, not <bpm>_<key>_<bpm>-<key>-...
ACE-Step and prep_song are stubs; no model runs; everything goes to a temporary folder.
"""
import json, sys, tempfile, types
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
    tvai.OUT = Path(d)
    rng = np.random.default_rng(1)

    envs = []

    def fake_run(cmd, **kw):                      # stands in for ACE-Step's cli.py: two takes
        envs.append(kw.get("env") or {})
        conf = Path(cmd[-1])
        save_dir = Path(json.loads(next(l.split("=", 1)[1] for l in conf.read_text().splitlines()
                                        if l.startswith("save_dir"))))
        for k in range(2):
            tvai.save(save_dir / f"take{k}.wav", 0.1 * rng.standard_normal((4800, 2)))
        return types.SimpleNamespace(returncode=0)

    called = []

    def fake_prep_song(src, folder, stem, bpm, bars, key=None):
        called.append(stem)
        return folder / f"{stem}_full.wav", [], {"sections": 0}

    tvai.subprocess = types.SimpleNamespace(run=fake_run)
    tvai.prep_song = fake_prep_song
    a = types.SimpleNamespace(seed=7, key="G minor", name="evaltest", caption="test", instrumental=False,
                              lyrics=None, lang="ar", bpm=122.0, min=1, n=2, lm="acestep-5Hz-lm-0.6B",
                              model="sft", cut=8, eval=True, own_caption=True,
                              ace=["use_adg=true", "audio_format=wav", "dcw_scaler=0.05"], vae="scragvae")
    tvai.cmd_song(a)
    conf = next((Path(d) / "raw").rglob("config.toml")).read_text()
    check("--own-caption turns off the LM caption rewrite", "use_cot_caption = false" in conf.splitlines())
    lines = conf.splitlines()
    check("--ace keys reach the ACE-Step config with JSON types",
          "use_adg = true" in lines and 'audio_format = "wav"' in lines and "dcw_scaler = 0.05" in lines
          and sum(l.startswith("audio_format") for l in lines) == 1,
          str([l for l in lines if l.split(" ")[0] in ("use_adg", "audio_format", "dcw_scaler")]))
    check("DCW is off by default (user's ear, 2026-11-05)", "dcw_enabled = false" in lines)
    check("--vae sets ACESTEP_VAE_CHECKPOINT for cli.py", envs and envs[0].get("ACESTEP_VAE_CHECKPOINT") == "scragvae")
    outs = sorted((Path(d) / "eval").glob("*.wav"))
    check("two eval takes, named <bpm>_<key>_<name>_NN", [p.name for p in outs] ==
          ["122_Gm_evaltest_01.wav", "122_Gm_evaltest_02.wav"], str([p.name for p in outs]))
    raws = sorted((Path(d) / "raw").rglob("take*.wav"))
    check("each take is a byte copy of ACE-Step's file", len(raws) == 2 and
          all(o.read_bytes() == r.read_bytes() for o, r in zip(outs, raws)))
    check("prep_song did not run, no songs/ folder", not called and not (Path(d) / "songs").exists(), str(called))
    rows = [json.loads(l) for l in (Path(d) / "log.jsonl").read_text().splitlines()]
    check("log rows are kind song-eval with seeds 7 and 8",
          [r["kind"] for r in rows] == ["song-eval"] * 2 and [r["seed"] for r in rows] == [7, 8])
    try:
        tvai.cmd_stems(types.SimpleNamespace(song=str(outs[0])))
        refused = False
    except SystemExit:
        refused = True
    check("tvai stems refuses an unprepped eval take", refused)
    tvai.cmd_prep(types.SimpleNamespace(kind="song", files=[str(outs[0])], key="G minor", bpm=122.0, cut=8,
                                        bars=None, whole=False))
    check("prep song names the approved take without a second prefix", called == ["122_Gm_evaltest-01"], str(called))

# --codes (2026-11-06): run 1 keeps the LM codes, run 2 reuses them so only the VAE differs.
with tempfile.TemporaryDirectory() as d:
    tvai.OUT = Path(d)
    cmds = []

    def fake_run_codes(cmd, **kw):                # cli.py through tools/ace_cli_codes.py: one take, codes kept
        cmds.append((cmd, kw.get("env") or {}))
        conf = Path(cmd[-1])
        text = conf.read_text()
        save_dir = Path(json.loads(next(l.split("=", 1)[1] for l in text.splitlines() if l.startswith("save_dir"))))
        tvai.save(save_dir / "take.wav", 0.1 * np.ones((4800, 2)))
        if "audio_codes" not in text:             # the LM ran: the launcher writes the codes
            Path(cmd[-3]).write_text(json.dumps({"audio_codes": "<|audio_code_1|><|audio_code_2|>"}))
        return types.SimpleNamespace(returncode=0)

    tvai.subprocess = types.SimpleNamespace(run=fake_run_codes)

    def song(**kw):
        base = dict(seed=11, key="D major", name="pair", caption="cap", instrumental=False, lyrics=None, lang="ar",
                    bpm=122.0, min=1, n=1, lm="acestep-5Hz-lm-0.6B", model="sft", cut=8, eval=True,
                    own_caption=False, ace=None, vae="official", codes=None, codes_caption=False)
        base.update(kw)
        tvai.cmd_song(types.SimpleNamespace(**base))

    song()
    cmd = cmds[0][0]
    check("cli.py runs through tools/ace_cli_codes.py with the codes path, --config last",
          cmd[5].endswith("tools/ace_cli_codes.py") and cmd[6].endswith("codes.json") and cmd[-2] == "--config",
          str(cmd))
    kept_path = Path(cmd[6])
    kept = json.loads(kept_path.read_text())
    check("codes.json gets the request that made the song",
          kept.get("audio_codes", "").startswith("<|audio_code_1|>") and kept.get("request", {}).get("seed") == 11
          and kept["request"].get("key") == "D major")
    rows = [json.loads(l) for l in (Path(d) / "log.jsonl").read_text().splitlines()]
    check("the log row names the codes file", rows[-1].get("codes") == str(kept_path), str(rows[-1].get("codes")))

    song(name="pair-scrag", vae="scragvae", codes=str(kept_path))
    lines = Path(cmds[1][0][-1]).read_text().splitlines()
    check("--codes passes the codes and keeps the LM out",
          'audio_codes = "<|audio_code_1|><|audio_code_2|>"' in lines and "thinking = false" in lines
          and "use_cot_metas = false" in lines and "use_cot_caption = false" in lines
          and "use_cot_language = false" in lines, str([l for l in lines if "cot" in l or "think" in l]))
    check("--codes run uses its own VAE and logs where the codes came from",
          cmds[1][1].get("ACESTEP_VAE_CHECKPOINT") == "scragvae"
          and json.loads((Path(d) / "log.jsonl").read_text().splitlines()[-1]).get("codes_from") == str(kept_path))
    check("--codes run writes no new codes.json of its own",
          not Path(cmds[1][0][6]).exists(), cmds[1][0][6])

    for label, kw in (("another caption", dict(caption="other")), ("another seed", dict(seed=12)),
                      ("-n 2", dict(n=2))):
        try:
            song(name="bad", codes=str(kept_path), **kw)
            refused = False
        except SystemExit:
            refused = True
        check(f"--codes refuses {label}", refused)

    # --codes-caption (2026-11-06, caption A/B (a), docs/data/agent-Z-mix-clarity.md section 5): the caption may
    # differ, nothing else may; the DiT gets the new caption and the log keeps the old one.
    song(name="ab-caption", codes=str(kept_path), caption="cap B", codes_caption=True)
    lines = Path(cmds[-1][0][-1]).read_text().splitlines()
    check("--codes-caption writes the new caption with the kept codes",
          'caption = "cap B"' in lines and 'audio_codes = "<|audio_code_1|><|audio_code_2|>"' in lines,
          str([l for l in lines if l.startswith(("caption", "audio_codes"))]))
    row = json.loads((Path(d) / "log.jsonl").read_text().splitlines()[-1])
    check("--codes-caption logs caption_from and codes_from",
          row.get("caption") == "cap B" and row.get("caption_from") == "cap"
          and row.get("codes_from") == str(kept_path), str({k: row.get(k) for k in ("caption", "caption_from")}))
    for label, kw in (("another seed with --codes-caption", dict(codes=str(kept_path), seed=12)),
                      ("--codes-caption without --codes", dict())):
        try:
            song(name="bad", caption="cap B", codes_caption=True, **kw)
            refused = False
        except SystemExit:
            refused = True
        check(f"refuses {label}", refused)

    # --codes-model (2026-11-06, B4 in docs/song-generation-reference.md): the codes of an sft run decoded by turbo
    # (or the other way round); every other request key must still match.
    song(name="ab-model", codes=str(kept_path), model="turbo", codes_model=True)
    conf = cmds[-1][0][-1]
    text = Path(conf).read_text()
    check("--codes-model decodes the kept codes with the other model",
          "audio_codes" in text and "acestep-v15-sft" not in text)
    row = json.loads((tvai.OUT / "log.jsonl").read_text().splitlines()[-1])
    check("--codes-model logs model_from", row.get("model") == "ace-step-1.5-turbo"
          and row.get("model_from") == "sft", str({k: row.get(k) for k in ("model", "model_from")}))
    for label, kw in (("another model without --codes-model", dict(codes=str(kept_path), model="turbo")),
                      ("another caption with --codes-model only", dict(codes=str(kept_path), model="turbo",
                                                                      codes_model=True, caption="cap B")),
                      ("--codes-model without --codes", dict(model="turbo", codes_model=True))):
        try:
            song(name="bad", **kw)
            refused = False
        except SystemExit:
            refused = True
        check(f"refuses {label}", refused)

n = sum(results)
print(f"total: {n} PASS, {len(results) - n} FAIL")
sys.exit(0 if n == len(results) else 1)
