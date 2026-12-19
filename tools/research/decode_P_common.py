"""Shared loading and pairing for agent P (enum decode, 2026-11-02).

Reads the agent K pickle (kit node values per project copy, factory presets from the card).
Read only: no project is opened with rocksdict here.
Usage from other decode_P scripts: sys.path.insert(0, <tools/research dir>); from decode_P_common import *
"""
import pickle, struct, re
from collections import Counter, defaultdict

PKL = "/tmp/claude-1000/decode-K/data.pkl"


def f32(s):
    try:
        return struct.unpack("<f", struct.pack("<f", float(s)))[0]
    except (ValueError, TypeError):
        return None


def distinct(v):
    return v not in (0.0, 1.0, 0.5, -1.0)


def load():
    d = pickle.load(open(PKL, "rb"))
    return d["nodes"], d["presets"]


def preset_class(kv):
    """Machine class from gen_machine: 0 Single Player, 1 Multi Player, 2 Subtracks."""
    for k, v in kv:
        if k == "gen_machine":
            return int(v)
    return None


def preset_values(kv):
    """Map of key -> string, and the ordered list of keys (file order)."""
    return dict(kv), [k for k, _ in kv]


def pair_nodes(nodes, presets, machine, suffix=4, threshold=0.7):
    """Pair each kit node (suffix 04 with index 0 == machine) with the best preset of that machine.

    Returns list of dicts: {copy, kit, track, node, preset, score, par}.
    Score = share of the preset's distinctive numeric values found in the node (same rule as param_vote_sp.py).
    """
    cands = {}
    for name, kv in presets.items():
        if preset_class(kv["kv"]) != machine:
            continue
        vals = {f32(v) for _, v in kv["kv"] if f32(v) is not None and distinct(f32(v))}
        cands[name] = vals
    out = []
    for copy, kn in nodes.items():
        for (kit, node), par in kn.items():
            if node % 100 != suffix or node // 100 > 8:
                continue
            if par.get(0) != float(machine):
                continue
            pv = {v for v in par.values() if distinct(v)}
            if len(pv) < 6:
                continue
            best = None
            for name, vv in cands.items():
                if not vv:
                    continue
                sc = len(pv & vv) / len(vv)
                if best is None or sc > best[0]:
                    best = (sc, name)
            if best and best[0] >= threshold:
                out.append({"copy": copy, "kit": kit, "track": node // 100, "node": node,
                            "preset": best[1], "score": best[0], "par": par})
    return out
