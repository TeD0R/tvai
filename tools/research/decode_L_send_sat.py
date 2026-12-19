"""Decode L, step 6: does a send with machine id 5 (send X04, T13-15) store a saturator delay block at 31-37?
Compares the stored values at 31-37 with the most common value of each saturator parameter in the 175 factory presets
(insert saturator block 31 time, 32 mode, 33 width, 34 feedback, 35 HP, 36 LP, 37 mix). Also the same for bus X05 id 5.
Usage: vendor/rocksdb/.venv/bin/python tools/research/decode_L_send_sat.py /tmp/claude-1000/decode-L/nodes.json
Needs the card mounted."""
import os
import sys, json, glob, re, struct
from collections import Counter, defaultdict
PRE = os.path.expandvars("/run/media/$USER/Tonverk/Elektron/Tonverk Factory Library/4-Presets")
def f32(s): return round(struct.unpack("<f", struct.pack("<f", float(s)))[0], 4)
mode = defaultdict(Counter)
for p in glob.glob(PRE + "/*.tvpst"):
    t = open(p, encoding="utf-8").read()
    for s in "12":
        if not re.search(r"^fx%s_machine = '5'" % s, t, re.M): continue
        for k, v in re.findall(r"^fx%s_(saturator_delay_[a-z]+) = '([^']*)'" % s, t, re.M):
            mode[k][f32(v)] += 1
order = ["saturator_delay_time", "saturator_delay_mode", "saturator_delay_width", "saturator_delay_feedback",
         "saturator_delay_hp", "saturator_delay_lp", "saturator_delay_mix"]
print("factory preset mode per parameter:", {k: mode[k].most_common(1)[0][0] for k in order})
d = json.load(open(sys.argv[1]))["projects"]
SKIP = {"d-FITTING_SILICA", "f-Factory-pipe"}
for label, tracks, suffix in (("send X04 id 5", range(13, 16), 4), ("bus X05 id 5", range(9, 13), 5)):
    recs = []
    for p in sorted(d):
        if p in SKIP: continue
        for kit, nodes in d[p]["kits"].items():
            for node, par in nodes.items():
                t, s = divmod(int(node), 100)
                if t in tracks and s == suffix and round(par.get("0", -9), 4) == 5.0: recs.append((p, kit, node, par))
    print(f"{label}: {len(recs)} records in {len({r[0] for r in recs})} projects")
    for r in recs:
        pv = {i: round(r[3][str(i)], 4) for i in range(31, 38) if str(i) in r[3]}
        hits = sum(1 for i, v in pv.items() if v in mode[order[i - 31]])
        print(f"   {r[0][:18]:18s} k{int(r[1]):03d} node {r[2]}: " + " ".join(f"{i}:{v}" for i, v in pv.items()) + f"  | equal to preset mode: {hits}/{len(pv)}")
