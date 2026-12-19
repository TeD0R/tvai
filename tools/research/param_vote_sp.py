"""Vote Single Player (gen_oneshot_*) parameter names onto kit node X04 indices, from factory presets and device project copies.
Read only: projects are copied to a temp dir first. Usage: vendor/rocksdb/.venv/bin/python tools/research/param_vote_sp.py <project copy> ...
Needs the card mounted (factory presets). Findings: docs/findings.md, 2026-11-02 "Parameter map from factory presets"."""
import sys, os, glob, struct, shutil, tempfile, re, tomllib
from rocksdict import Rdict, Options, AccessType
PRE = os.path.expandvars("/run/media/$USER/Tonverk/Elektron/Tonverk Factory Library/4-Presets")
def f32(s):
    try: return struct.unpack('<f', struct.pack('<f', float(s)))[0]
    except ValueError: return None
# presets: Single Player param order
presets = {}
for p in sorted(glob.glob(PRE + "/*.tvpst")):
    txt = open(p, encoding="utf-8").read()
    if "gen_machine = '0'" not in txt: continue
    names = re.findall(r"^(gen_oneshot_[a-z0-9_]+) = '([^']*)'", txt, re.M)
    fx = {s: re.findall(r"^(fx%s_[a-z0-9_]+) = '([^']*)'" % s, txt, re.M) for s in "12"}
    presets[os.path.basename(p)] = (names, fx)
order = [n for n, _ in next(iter(presets.values()))[0]]
print(len(presets), "SP presets;", len(order), "gen_oneshot names")
same = all([n for n, _ in v[0]] == order for v in presets.values()); print("same order in all:", same)
projs = sys.argv[1:]
nodes = []
for pr in projs:
    tmp = tempfile.mkdtemp(); shutil.copytree(pr, tmp + "/p")
    db = Rdict(tmp + "/p", options=Options(raw_mode=True), access_type=AccessType.read_only())
    pat = re.compile(rb"/project/data/kits/(\d+)/data/presets/(\d+)/data/parameters/(\d+)/data/data$")
    d = {}
    for k in db.keys(from_key=b"/project/data/kits/"):
        if not k.startswith(b"/project/data/kits/"): break
        m = pat.match(k)
        if not m: continue
        v = db[k]
        if len(v) != 4: continue
        kit, node, idx = map(int, m.groups())
        d.setdefault((kit, node), {})[idx] = struct.unpack('<f', v)[0]
    db.close(); shutil.rmtree(tmp)
    for (kit, node), par in d.items():
        nodes.append((os.path.basename(pr), kit, node, par))
print(len(nodes), "nodes")
def distinct(v): return v not in (0.0, 1.0, 0.5, -1.0)
# Hypothesis: X04 index = 1 + position
best = []
for (pn, kit, node, par) in nodes:
    if node % 100 != 4 or node // 100 > 8 or par.get(0) != 0.0: continue
    for name, (vals, fx) in presets.items():
        hit = tot = 0
        for i, (n, s) in enumerate(vals):
            v = f32(s)
            if v is None or not distinct(v): continue
            if i + 1 in par:
                tot += 1; hit += par[i + 1] == v
        if tot >= 5 and hit / tot >= 0.8: best.append((hit, tot, pn, kit, node, name))
best.sort(reverse=True)
print("SP node matches (hit/tot >= 0.8, tot >= 5):", len(best))
for b in best[:15]: print(b)
# what indices exist on SP X04 nodes
from collections import Counter
c = Counter(i for (pn, kit, node, par) in nodes if node % 100 == 4 and node // 100 <= 8 and par.get(0) == 0.0 for i in par)
print("SP X04 indices seen:", sorted(c.items())[:80])
print("---- pairing by shared distinctive values")
from collections import defaultdict
votes = defaultdict(Counter)
pairs = 0
for (pn, kit, node, par) in nodes:
    if node % 100 != 4 or node // 100 > 8 or par.get(0) != 0.0: continue
    pv = {v for v in par.values() if distinct(v)}
    if len(pv) < 6: continue
    bestp = None
    for name, (vals, fx) in presets.items():
        vv = {f32(s) for n, s in vals if f32(s) is not None and distinct(f32(s))}
        sc = len(pv & vv) / max(1, len(vv))
        if bestp is None or sc > bestp[0]: bestp = (sc, name, vals)
    if bestp[0] < 0.7: continue
    pairs += 1
    for n, s in bestp[2]:
        v = f32(s)
        if v is None or not distinct(v): continue
        for i, x in par.items():
            if x == v: votes[n][i] += 1
print("pairs", pairs)
for n in order:
    if votes[n]:
        (i, c), = votes[n].most_common(1); tot = sum(votes[n].values())
        print(f"{n:40s} idx {i:3d}  {c}/{tot}")
    else: print(f"{n:40s} --")
