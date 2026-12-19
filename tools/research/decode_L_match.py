"""Decode L, step 4: name the bus, send and mix machines by value matching against the factory presets.
A factory preset stores each insert machine's parameters as fx1_<machine>_<param> = '<float32 string>' (the same
machine code runs in every slot). A slot node whose distinctive values (not 0, 0.5, 1, -1) are shared with one
machine's preset values gets that machine name; the matched values vote for the index where they sit.
Usage: vendor/rocksdb/.venv/bin/python tools/research/decode_L_match.py /tmp/claude-1000/decode-L/nodes.json
Needs the card mounted (factory presets). Output: per slot and id, the machine name with its votes and the index per parameter.
Findings: docs/data/agent-L-bus-send-mix-fx.md."""
import sys, os, re, glob, json, struct
from collections import Counter, defaultdict
PRE = os.path.expandvars("/run/media/$USER/Tonverk/Elektron/Tonverk Factory Library/4-Presets")
d = json.load(open(sys.argv[1]))["projects"]
SKIP = {"d-FITTING_SILICA", "f-Factory-pipe"}
SKIP_NAMES = SKIP
def f32(s):
    try: return struct.unpack("<f", struct.pack("<f", float(s)))[0]
    except ValueError: return None
def distinct(v): return v is not None and v not in (0.0, 1.0, 0.5, -1.0)
# catalogue: machine name -> list of (param, value) from every preset that uses it
cat = defaultdict(lambda: defaultdict(Counter))  # name -> param -> value counts
machine_ids = defaultdict(Counter)                 # name -> insert ids seen in fx1_machine/fx2_machine
for p in sorted(glob.glob(PRE + "/*.tvpst")):
    txt = open(p, encoding="utf-8").read()
    for s in "12":
        m = re.search(r"^fx%s_machine = '(\d+)'" % s, txt, re.M)
        if not m: continue
        mid = int(m.group(1))
        for key, val in re.findall(r"^fx%s_([a-z0-9_]+) = '([^']*)'" % s, txt, re.M):
            if key == "machine": continue
            name = None
            for cand in ("compressor", "comb", "dirtshaper", "saturator_delay", "panoramic", "d_grader", "filterbank",
                         "infinite_flanger", "stege_fyra", "fazer"):
                if key.startswith(cand + "_"): name = cand; param = key[len(cand) + 1:]; break
            if name is None: continue
            machine_ids[name][mid] += 1
            v = f32(val)
            if distinct(v): cat[name][param][round(v, 6)] += 1
print("machine names and insert ids in presets:", {k: dict(v) for k, v in machine_ids.items()})
SLOTS = {"BUSFX1": (range(9, 13), 4), "BUSFX2": (range(9, 13), 5), "SEND04": (range(13, 16), 4),
         "SEND05": (range(13, 16), 5), "SEND06": (range(13, 16), 6), "MIX04": (range(16, 17), 4)}
d = json.load(open(sys.argv[1]))["projects"]
SKIP = {"d-FITTING_SILICA", "f-Factory-pipe"}
# common values (shared by many records in the evidence) carry no name: drop them from the matching set
from collections import Counter as _C
_freq = _C()
for _p in d:
    if _p in SKIP_NAMES: continue
    for _kit in d[_p]["kits"].values():
        for _node in _kit.values():
            _freq.update({round(v, 6) for i, v in _node.items() if distinct(v)})
_nrec = sum(len(k) for p in d if p not in SKIP_NAMES for k in d[p]["kits"].values())
COMMON = {v for v, c in _freq.items() if c > 0.01 * _nrec}
print("common values dropped:", len(COMMON), "of", len(_freq), "distinct values; node records:", _nrec)
vals = {name: {round(v, 6): p for p, cnt in params.items() for v in cnt if round(v, 6) not in COMMON} for name, params in cat.items()}
allvals = {name: set(v) for name, v in vals.items()}
def match(par):
    R = {round(v, 6) for i, v in par.items() if i != "0" and distinct(v)}
    if len(R) < 3: return None, 0.0, 0
    best = max(allvals, key=lambda n: len(R & allvals[n]))
    return best, len(R & allvals[best]) / len(R), len(R)
report = {}
for slot, (tracks, suffix) in SLOTS.items():
    votes = defaultdict(Counter); idxv = defaultdict(lambda: defaultdict(Counter)); nrec = Counter(); nmatch = Counter()
    for p in sorted(d):
        if p in SKIP: continue
        for kit, nodes in d[p]["kits"].items():
            for node, par in nodes.items():
                t, s = divmod(int(node), 100)
                if t not in tracks or s != suffix or "0" not in par: continue
                mid = round(par["0"], 4); nrec[mid] += 1
                name, share, nr = match(par)
                if name is None or share < 0.7: continue
                nmatch[mid] += 1; votes[mid][name] += 1
                for i, v in par.items():
                    if i == "0" or not distinct(v): continue
                    for pn, cnt in cat[name].items():
                        if round(v, 6) in cnt: idxv[(mid, name)][pn][int(i)] += 1
    print(f"== {slot}: records by id, matched (share >= 0.7 of >= 3 distinct values)")
    for mid in sorted(nrec):
        if mid != int(mid): continue
        print(f"  id {int(mid)}: {nrec[mid]} records, matched {nmatch[mid]}; names " + (", ".join(f"{k} x{v}" for k, v in votes[mid].most_common()) or "none"))
        for (m, name), pv in idxv.items():
            if m != mid: continue
            print(f"     {name}: " + ", ".join(f"{pn}->{c.most_common(1)[0][0]} ({c.most_common(1)[0][1]})" for pn, c in pv.items()))
