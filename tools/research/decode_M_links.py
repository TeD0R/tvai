import sys, glob, os, re, struct
from collections import Counter, defaultdict
sys.path.insert(0,'/mnt/Storage/tonverk-ai/tools/research')
from decode_M_parse import *
FAM = re.compile(r"^data/plock_([a-z_]+)/some/")
UNL = re.compile(r"^data/plock_([a-z_]+)/some/data/unlock_condition/data/data$")
UTAG = re.compile(r"^data/plock_([a-z_]+)/some/data/unlock_condition/data/tag$")
C = Counter()
for path in sorted(glob.glob('/tmp/claude-1000/decode-M/dumps/*.pkl')):
    if path.endswith('kits.pkl'): continue
    name = os.path.basename(path)[:-4]
    seqs = load(path)
    for s, r in seqs.items():
        ev = r['events']
        bygroup = defaultdict(list)
        for e, f in ev.items():
            bygroup[u16(f.get('data/group/some'))].append(e)
        # group-level families on steps with notes / lock-only steps
        for g, rec in r['group_mod'].items():
            kinds = set(ev[e].get('data/data/data/tag', b'').decode(errors='replace') for e in bygroup.get(g, []))
            where = '+'.join(sorted(kinds)) or 'no events'
            fams = set(m[1] for k in rec for m in [FAM.match(k)] if m)
            for f_ in fams:
                C[('group_mod', f_, where)] += 1
            if 'velocity' in fams and any(ev[e].get('data/data/data/data/data/velocity/some') for e in bygroup.get(g, [])):
                C[('group_mod velocity lock AND event velocity field on same step',)] += 1
        for p, rec in r['pitch_mod'].items():
            for k, v in rec.items():
                m = UNL.match(k)
                if m:
                    C[('pitch_mod unlock byte == key', m[1], v[0] == p)] += 1
                m2 = UTAG.match(k)
        for e, rec in r['event_mod'].items():
            if e not in ev: continue
            ep = ev[e].get('data/data/data/data/data/pitch/some')
            ep = ep[0] if ep and len(ep)==1 else None
            for k, v in rec.items():
                m = UNL.match(k)
                if m and m[1] in ('chance',):
                    C[('event_mod unlock byte == event pitch', v[0] == ep)] += 1
                if m and len(v)==1: C[('event_mod data-only unlock', m[1], 'pitch byte matches event' if ep is not None and v[0]==ep else 'no match')] += 1
        for g, rec in r['group_mod'].items():
            pass
        # event_mod plocks on events: count family per record
        for e, rec in r['event_mod'].items():
            fams = set(m[1] for k in rec for m in [FAM.match(k)] if m)
            for f_ in fams:
                C[('event_mod', f_, 'event exists' if e in ev else 'no event')] += 1
        # unlock tags for pitch_mod
        for p, rec in r['pitch_mod'].items():
            for k, v in rec.items():
                m = re.match(r"^data/plock_([a-z_]+)/some/data/unlock_condition/data/tag$", k)
                if m: C[('pitch_mod unlock variant', v.decode())] += 1
for k in sorted(C, key=str): print(f"{C[k]:6d} {k}")
