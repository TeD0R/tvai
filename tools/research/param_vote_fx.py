"""Vote insert FX parameter names (fx1_*/fx2_*) onto nodes X05/X06 indices. Same inputs as param_vote_sp.py."""
exec(open(__import__('os').path.join(__import__('os').path.dirname(__file__), 'param_vote_sp.py')).read().split('print(len(nodes), "nodes")')[0])
import re, glob, os
from collections import Counter, defaultdict
allp = []
for p in sorted(glob.glob(PRE + "/*.tvpst")):
    txt = open(p, encoding="utf-8").read()
    for s in "12":
        m = re.search(r"^fx%s_machine = '(\d+)'" % s, txt, re.M)
        kv = re.findall(r"^fx%s_((?!machine)[a-z0-9_]+) = '([^']*)'" % s, txt, re.M)
        allp.append((int(m.group(1)), kv))
def distinct(v): return v is not None and v not in (0.0, 1.0, 0.5, -1.0)
fams = defaultdict(list)
for mach, kv in allp: fams[mach].append(kv)
for mach in sorted(fams):
    order = [k for k, _ in fams[mach][0]]
    votes = defaultdict(Counter); pairs = 0
    for (pn, kit, node, par) in nodes:
        if node % 100 not in (5, 6) or node // 100 > 8 or par.get(0) != float(mach): continue
        pv = {v for v in par.values() if distinct(v)}
        if len(pv) < 3: continue
        best = max(fams[mach], key=lambda kv: len(pv & {f32(s) for _, s in kv if distinct(f32(s))}))
        vv = {f32(s) for _, s in best if distinct(f32(s))}
        if not vv or len(pv & vv) / len(vv) < 0.7: continue
        pairs += 1
        for k, s in best:
            v = f32(s)
            if not distinct(v): continue
            for i, x in par.items():
                if x == v and i: votes[k][i] += 1
    print(f"machine {mach}: {len(fams[mach])} preset slots, {pairs} node pairs")
    for k in order:
        if votes[k]:
            (i, c), = votes[k].most_common(1); print(f"   {k:34s} idx {i:3d} {c}/{sum(votes[k].values())}")
        else: print(f"   {k:34s} --")
