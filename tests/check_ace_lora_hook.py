#!/usr/bin/env python3
"""tools/ace_cli_codes.py loads a LoRA into the DiT when TVAI_LORA is set, and stops the run when ACE-Step refuses.

    python3 tests/check_ace_lora_hook.py

B9 in docs/song-generation-reference.md (2026-11-06). ACE-Step is a stub here: a temporary folder with a fake
`acestep` package and a fake cli.py that builds the handler the way the real cli.py does (cli.py:1348, 1441). No
model runs. The launcher is run with the system python3 and cwd = that folder, as tvai.py runs it.
"""
import os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAUNCHER = ROOT / "tools" / "ace_cli_codes.py"
results = []


def check(name, good, detail=""):
    results.append(good)
    print(("PASS" if good else "FAIL") + f" {name}" + (f": {detail}" if detail else ""))


STUB_LLM = "class LLMHandler:\n    def generate_with_stop_condition(self, *a, **k):\n        return {}\n"
STUB_HANDLER = '''import os
class AceStepHandler:
    def initialize_service(self, **kw):
        print("STUB init", flush=True)
        return ("ok", True)
    def load_lora(self, path):
        print(f"STUB load_lora {path}", flush=True)
        return os.environ.get("STUB_LOAD_MSG", "\\u2705 LoRA loaded")
    def set_lora_scale(self, scale):
        print(f"STUB scale {scale}", flush=True)
        return os.environ.get("STUB_SCALE_MSG", "\\u2705 scale set")
'''
STUB_CLI = '''from acestep.handler import AceStepHandler
h = AceStepHandler()
h.initialize_service(project_root=".", config_path="acestep-v15-sft")
print("STUB generate", flush=True)
'''

with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    (d / "acestep").mkdir()
    (d / "acestep" / "__init__.py").write_text("")
    (d / "acestep" / "llm_inference.py").write_text(STUB_LLM)
    (d / "acestep" / "handler.py").write_text(STUB_HANDLER)
    (d / "cli.py").write_text(STUB_CLI)

    def run(**env):
        e = {k: v for k, v in os.environ.items() if not k.startswith(("TVAI_LORA", "STUB_"))}
        e.update(env)
        p = subprocess.run([sys.executable, str(LAUNCHER), str(d / "codes.json"), "--config", "x.toml"],
                           cwd=d, env=e, capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr

    rc, out = run()
    check("without TVAI_LORA no LoRA is loaded and the run goes on",
          rc == 0 and "load_lora" not in out and "STUB generate" in out, out.strip())

    rc, out = run(TVAI_LORA="/loras/house", TVAI_LORA_SCALE="0.7")
    lines = out.splitlines()
    check("TVAI_LORA loads that adapter after the model and before generation",
          rc == 0 and all(s in lines for s in ("STUB init", "STUB load_lora /loras/house", "STUB generate"))
          and lines.index("STUB init") < lines.index("STUB load_lora /loras/house") < lines.index("STUB generate"),
          out.strip())
    check("TVAI_LORA_SCALE sets the scale", "STUB scale 0.7" in out, out.strip())

    rc, out = run(TVAI_LORA="/loras/house")
    check("the scale defaults to 1.0", rc == 0 and "STUB scale 1.0" in out, out.strip())

    rc, out = run(TVAI_LORA="/loras/house", STUB_LOAD_MSG="❌ LoRA loading is not supported on quantized models.")
    check("a refused LoRA stops the run before generation",
          rc != 0 and "STUB generate" not in out and "run stopped" in out, out.strip())

    rc, out = run(TVAI_LORA="/loras/house", STUB_SCALE_MSG="⚠️ Scale set to 1.00 (partial)")
    check("a partial scale stops the run too", rc != 0 and "STUB generate" not in out, out.strip())

n = sum(results)
print(f"total: {n} PASS, {len(results) - n} FAIL")
sys.exit(0 if n == len(results) else 1)
