import sys,struct,pickle
sys.path.insert(0,'/mnt/Storage/tonverk-ai/tools/research')
from decode_M_parse import load,f32
r=load('/tmp/claude-1000/decode-M/dumps/Factory.pkl')
for s,x in r.items():
    for g,rec in x['group_mod'].items():
        for k,v in rec.items():
            if k.startswith('data/plocks_by_destination') and len(v)==4 and abs(f32(v)-0.79527557)<1e-6: print('seq',s,'group',g,k)
            if k.startswith('data/plocks_by_destination') and len(v)==4 and s==355 and g==21: print('355/21', k, f32(v))
