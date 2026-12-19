"""Explore: check the positional index rules on numeric keys (agent P, 2026-11-02).
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_P_explore.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode_P_common import *

nodes, presets = load()
for machine in (0, 1, 2):
    prs = pair_nodes(nodes, presets, machine)
    print("machine", machine, "paired nodes", len(prs), "presets", len({p["preset"] for p in prs}))
    if not prs:
        continue
    # key order of the first preset of this class
    name0 = prs[0]["preset"]
    keys = [k for k, _ in presets[name0]["kv"]]
    print("  keys sample:", [k for k in keys if k.startswith(("gen_oneshot", "gen_multi", "gen_drum_voice0"))][:5])
