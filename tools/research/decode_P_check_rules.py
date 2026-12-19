"""Agent P: check the positional index rules on numeric keys before trusting enum indices (2026-11-02).

Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_P_check_rules.py
For every paired X04 node (decode_P_enums.pair_all), each numeric preset key with its rule index is compared
with the stored float32 value. Prints per class: keys checked, equal, differ, absent (not stored, read as default),
over distinct (unit) node signatures, so backup copies of one project count once."""
import sys, os
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode_P_common import load, f32, distinct, preset_class
from decode_P_enums import pair_all, sp_map, multi_map, drum_map, sig

nodes, presets = load()
pairs, by = pair_all(nodes, presets)
res = {"SP": Counter(), "Multi": Counter(), "Sub": Counter()}
seen = set()
for p in pairs:
    m = p["machine"]
    kv = by[m][p["preset"]]
    d = dict(kv)
    par = p["par"]
    key0 = (sig(par), p["preset"])
    if key0 in seen:
        continue
    seen.add(key0)
    if m == 0:
        maps, _ = sp_map(kv)
        items = [(k[len("gen_oneshot_"):], v) for k, v in kv if k.startswith("gen_oneshot_")]
        cls = "SP"
        idxmap = {s: maps[s] for s, _ in items if s in maps}
    elif m == 1:
        maps, _ = multi_map(kv)
        items = [(k[len("gen_multi_"):], v) for k, v in kv if k.startswith("gen_multi_")]
        cls = "Multi"
        idxmap = {s: maps[s] for s, _ in items if s in maps}
    else:
        cls = "Sub"
        idxmap = {}
        items = []
        for voice in range(8):
            mm, _ = drum_map(kv, voice)
            for k, v in kv:
                pre = "gen_drum_voice%d_" % voice
                if k.startswith(pre) and k[len(pre):] in mm:
                    items.append(("%d:%s" % (voice, k[len(pre):]), v))
                    idxmap["%d:%s" % (voice, k[len(pre):])] = mm[k[len(pre):]]
    for s, v in items:
        if s not in idxmap or f32(v) is None or not distinct(f32(v)):
            continue
        base = s.split(":")[-1]
        if base in {"lfo1_wave", "lfo2_wave", "lfo1_trig_mode", "lfo2_trig_mode", "lfo1_destination",
                    "lfo2_destination", "filter_type", "amp_mode", "mod_env_destination", "play_mode", "playmode"}:
            continue
        x = par.get(idxmap[s])
        if x is None:
            res[cls]["absent"] += 1
        elif x == f32(v):
            res[cls]["equal"] += 1
        else:
            res[cls]["differ"] += 1
            res[cls]["differ-" + base] += 1
for cls, c in res.items():
    print(cls, "equal", c["equal"], "differ", c["differ"], "absent", c["absent"])
    top = sorted(((k[7:], n) for k, n in c.items() if k.startswith("differ-")), key=lambda x: -x[1])[:6]
    print("   most differing keys:", top)
