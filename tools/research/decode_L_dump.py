"""Decode L, helper: print the parameters of one node (or all nodes of a track suffix) for each evidence record.
Usage: python3 tools/research/decode_L_dump.py /tmp/claude-1000/decode-L/nodes.json <node> [<node> ...]
Prints one line per (project, kit) that holds the node: index:value pairs, values rounded to 4 places."""
import sys, json
d = json.load(open(sys.argv[1]))["projects"]
SKIP = {"d-FITTING_SILICA", "f-Factory-pipe"}
for want in sys.argv[2:]:
    print("== node", want)
    for p in sorted(d):
        if p in SKIP: continue
        for kit in sorted(d[p]["kits"], key=int):
            par = d[p]["kits"][kit].get(want)
            if par is None: continue
            items = sorted(par.items(), key=lambda kv: int(kv[0]))
            print(f"{p[:22]:22s} k{int(kit):03d} " + " ".join(f"{i}:{v if isinstance(v,list) else round(v,4)}" for i, v in items))
