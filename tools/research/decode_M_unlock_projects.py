import glob,os,re,sys
sys.path.insert(0,'/mnt/Storage/tonverk-ai/tools/research')
from decode_M_parse import load,f32,u16
from collections import Counter
UNL=re.compile(r"^data/plock_([a-z_]+)/some/data/unlock_condition/data/tag$")
rows=[]
for p in sorted(glob.glob('/tmp/claude-1000/decode-M/dumps/*.pkl')):
    if 'kits' in p: continue
    name=os.path.basename(p)[:-4]; c=Counter(); mism=0
    for s,r in load(p).items():
        for pid,rec in r['pitch_mod'].items():
            for k,v in rec.items():
                m=UNL.match(k)
                if m: c[(m[1],v.decode(errors='replace'))]+=1
    print(name, dict(c.most_common(4)) if c else 'none', sum(c.values()))
