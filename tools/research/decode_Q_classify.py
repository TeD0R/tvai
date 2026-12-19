"""Agent Q: classify each voice-block name over the accepted pairs written by decode_Q_voice.py.

Read only (uses /tmp/claude-1000/decode-Q/pairs.pkl and data.pkl, built from scratch copies).
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_Q_classify.py
Per name, over accepted pairs, non-default numeric preset values only, predicted index = 139 + p + 54 k:
  n_nd     non-default entries (voice k) in accepted pairs
  equal    node value at predicted index == preset value
  moved    differs there, and the preset value sits at another index of that voice block (index conflict)
  edited   differs there, and the preset value is nowhere in that voice block (value changed on device)
  absent   no stored value at the predicted index
Status rule (decision, see docs/data/agent-Q-subtracks-voice.md):
  CONFIRMED   equal >= 3 in >= 3 distinct pairs, >= 2 voices with equal, moved == 0
  UNCONFIRMED equal > 0 but not CONFIRMED, or position rule only (no non-default evidence)
  UNKNOWN     no non-default evidence and no index test possible
"""
import sys, pickle
sys.path.insert(0, "/mnt/Storage/tonverk-ai/tools/research")
from collections import defaultdict
import decode_Q_voice as Q

data = pickle.load(open(Q.PKL, "rb"))
pk = pickle.load(open(Q.SCRATCH + "/pairs.pkl", "rb"))
pairs, v0, dflt = pk["pairs"], pk["v0_order"], pk["dflt"]
presets = data["presets"]
pres = {p: dict(kv) for p, kv in presets.items()}

rows = []
for p_, name in enumerate(v0):
    n_nd = equal = moved = edited = absent = 0
    eq_pairs, eq_voices = set(), set()
    for pr in pairs:
        par = data["nodes"][pr["copy"]][(pr["kit"], pr["node"])]
        block = {i: x for i, x in par.items() if Q.VOICE0_RULE <= i < Q.VOICE0_RULE + 54 * 8}
        for k in range(8):
            key = "gen_drum_voice%d_%s" % (k, name)
            v = pres[pr["preset"]][key]
            if v == dflt[key] or Q.numeric(v) is None:
                continue
            fv = Q.numeric(v)
            n_nd += 1
            idx = Q.VOICE0_RULE + p_ + Q.STRIDE * k
            if idx not in par:
                absent += 1
            elif par[idx] == fv:
                equal += 1
                eq_pairs.add((pr["copy"], pr["kit"], pr["node"]))
                eq_voices.add(k)
            else:
                elsewhere = any(x == fv for i, x in block.items() if Q.VOICE0_RULE + Q.STRIDE * k <= i < Q.VOICE0_RULE + Q.STRIDE * (k + 1) and i != idx)
                if elsewhere:
                    moved += 1
                else:
                    edited += 1
    if n_nd == 0:
        status = "UNCONFIRMED (position rule only, no non-default evidence)"
    elif equal >= 3 and len(eq_pairs) >= 3 and len(eq_voices) >= 2 and moved == 0:
        status = "CONFIRMED"
    elif equal > 0:
        status = "UNCONFIRMED"
    else:
        status = "UNKNOWN"
    rows.append((name, Q.VOICE0_RULE + p_, n_nd, equal, moved, edited, absent, len(eq_pairs), len(eq_voices), status))
    print("%-18s idx %3d  n_nd %3d  equal %3d  moved %d  edited %3d  absent %3d  pairs %2d  voices %d  %s"
          % (name, Q.VOICE0_RULE + p_, n_nd, equal, moved, edited, absent, len(eq_pairs), len(eq_voices), status))
pickle.dump(rows, open(Q.SCRATCH + "/classify_rows.pkl", "wb"))
