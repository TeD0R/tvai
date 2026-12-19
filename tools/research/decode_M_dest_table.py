import sys, glob, os, re, struct
from collections import Counter, defaultdict
sys.path.insert(0,'/mnt/Storage/tonverk-ai/tools/research')
from decode_M_parse import *
PB = re.compile(rb"^/project/data/kits/(\d+)/data/presets/(\d+)/data/parameters/(\d+)/data/data$")
DEST = re.compile(r"^data/plocks_by_destination/(\d+)/data/node_plocks/(\d+)/data/value/data/data$")
agg = defaultdict(list)   # (suffix, machine, I) -> values
src_c = Counter()
for path in sorted(glob.glob('/tmp/claude-1000/decode-M/dumps/*.kits.pkl')):
    d = pickle.load(open(path,'rb'))
    kitp = {}
    for k, v in d.items():
        m = PB.match(k)
        if m: kitp[(int(m[1]), int(m[2]), int(m[3]))] = struct.unpack('<f', v)[0]
    seqs = load(path)
    for s, r in seqs.items():
        pat = s // 16
        for src in ('event_mod','group_mod'):
            for rid, rec in r[src].items():
                for k, v in rec.items():
                    m = DEST.match(k)
                    if not m: continue
                    D, I = int(m[1]), int(m[2]); f = struct.unpack('<f', v)[0]
                    mach = kitp.get((pat, D, 0))
                    mk = -1 if mach is None else int(mach)
                    suf = D % 100
                    key = (suf, mk if suf in (4,5,6) else -2, I)
                    agg[key].append(f)
                    src_c[(src, suf)] += 1
print('suffix counts by source', sorted(src_c.items()))
for key in sorted(agg):
    vs = agg[key]
    print(f"suffix {key[0]:02d} mach {key[1]:3d} I {key[2]:4d} n {len(vs):4d} min {min(vs):.6g} max {max(vs):.6g} distinct {len(set(vs))}")
