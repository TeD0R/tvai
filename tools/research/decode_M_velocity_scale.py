import glob,re,sys
sys.path.insert(0,'/mnt/Storage/tonverk-ai/tools/research')
from decode_M_parse import load,f32
from collections import Counter
R=re.compile(r"^data/plock_velocity/some/data/value/data/data$")
c=Counter()
for p in sorted(glob.glob('/tmp/claude-1000/decode-M/dumps/*.pkl')):
    if 'kits' in p: continue
    for s,r in load(p).items():
        for rid,rec in r['group_mod'].items():
            for k,v in rec.items():
                if R.match(k) and len(v)==4:
                    x=f32(v)
                    for name,sc in (('255',255),('256',256),('127',127),('128',128)):
                        c[(name,abs(x*sc-round(x*sc))<1e-3)]+=1
print(sorted(c.items()))
