"""Run ACE-Step's cli.py and keep the LM audio codes it generates. Written 2026-11-06.

Why: ACE-Step's LM samples its audio codes from the global RNG, which is not seeded when batch_size is 1
(acestep/llm_inference.py, sampling and the per-item seeding only for batches), so the same seed gives a different
song on every run, and nothing a cli.py run writes keeps the codes (docs/data/agent-X-acestep-code-reuse.md, Q1 and
Q2). With the codes saved, a second run can take them as `audio_codes` and skip the LM, so two runs that differ only
in the VAE decode the same song (`tvai song --codes`).

How: wrap LLMHandler.generate_with_stop_condition (cli.py imports the same class at module level, cli.py:66 and
calls it for the codes, cli.py:1807) so its result's "audio_codes" go to <codes.json>, then run cli.py as __main__.
Nothing in vendor/ is changed.

LoRA (2026-11-06, B9 in docs/song-generation-reference.md): cli.py has no LoRA option, so when TVAI_LORA names an
adapter folder (PEFT, with adapter_config.json, or a LoKr file), the DiT handler's initialize_service is wrapped to
call its own load_lora and set_lora_scale (TVAI_LORA_SCALE, default 1.0) right after the model loads
(acestep/core/generation/handler/lora/lifecycle.py add_lora, controls.py set_lora_scale). ACE-Step refuses LoRA on a
quantised DiT; cli.py never passes `quantization`, so its DiT is not quantised. Any refusal stops the run: a take
made without the asked-for LoRA must never look like a LoRA take.

Usage, with cwd = vendor/ACE-Step-1.5 and its venv (tvai.py cmd_song does this):
    python /path/to/tools/ace_cli_codes.py <codes.json> --config <config.toml>
"""
import json, os, runpy, sys
from pathlib import Path

out = Path(sys.argv[1])
sys.argv = ["cli.py", *sys.argv[2:]]
sys.path.insert(0, str(Path.cwd()))          # the ACE-Step repo, so `acestep` and cli.py's own imports resolve

from acestep.llm_inference import LLMHandler  # noqa: E402

_generate = LLMHandler.generate_with_stop_condition


def _keep_codes(self, *args, **kwargs):
    result = _generate(self, *args, **kwargs)
    codes = result.get("audio_codes") if isinstance(result, dict) else None
    if codes:
        out.write_text(json.dumps({"audio_codes": codes}, ensure_ascii=False))
        print(f"tvai: kept the LM audio codes in {out}", flush=True)
    return result


LLMHandler.generate_with_stop_condition = _keep_codes

LORA = os.environ.get("TVAI_LORA", "").strip()
if LORA:
    from acestep.handler import AceStepHandler  # noqa: E402

    _init = AceStepHandler.initialize_service

    def _init_with_lora(self, *args, **kwargs):
        result = _init(self, *args, **kwargs)
        msg = self.load_lora(LORA)
        print(f"tvai: {msg}", flush=True)
        if not str(msg).startswith("\u2705"):
            raise SystemExit(f"tvai: LoRA not loaded, run stopped: {msg}")
        scale = float(os.environ.get("TVAI_LORA_SCALE", "1.0"))
        msg = self.set_lora_scale(scale)
        print(f"tvai: {msg}", flush=True)
        if not str(msg).startswith("\u2705"):
            raise SystemExit(f"tvai: LoRA scale {scale} not set, run stopped: {msg}")
        return result

    AceStepHandler.initialize_service = _init_with_lora

runpy.run_path("cli.py", run_name="__main__")
