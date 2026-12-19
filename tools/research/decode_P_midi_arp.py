"""Agent P: where are arp_* and MIDI (aftertouch/modwheel/pitchbend) fields stored? (2026-11-02)

Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_P_midi_arp.py
For each preset with a non-default arp or MIDI field, look for its stored value in every node of the
same (copy, kit, track) as its paired X04 node. Prints where the value sits (suffix, index) and how often.
Only distinctive values (not 0, 1, 0.5, -1, 13, 14) are searched, so a hit is a strong location hint."""
import sys, os
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode_P_common import load, f32, preset_class
from decode_P_enums import pair_all

nodes, presets = load()
pairs, by_machine = pair_all(nodes, presets)
fields = {"arp_note_length": None, "arp_range": None, "arp_mode": None, "arp_speed": None,
          "aftertouch_mod1_depth": None, "modwheel_mod1_depth": None, "pitchbend_mod1_depth": None}
hits = defaultdict(Counter)
tested = Counter()
for p in pairs:
    d = dict(by_machine[p["machine"]][p["preset"]])
    for field in fields:
        val = d.get(field)
        if val is None or f32(val) is None:
            continue
        v = f32(val)
        if v in (0.0, 1.0, 0.5, -1.0, 13.0, 14.0, 2.0, 3.0):
            continue
        tested[field] += 1
        for suffix_node, par in nodes[p["copy"]].items():
            if suffix_node[0] != p["kit"] or suffix_node[1] // 100 != p["track"]:
                continue
            for idx, x in par.items():
                if x == v:
                    hits[field][(suffix_node[1] % 100, idx)] += 1
for f in fields:
    print(f, "tested", tested[f], "location hits (suffix, index): ", hits[f].most_common(6))
