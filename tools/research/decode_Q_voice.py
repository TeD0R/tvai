"""Agent Q: Subtracks (gen_machine 2, gen_drum_*) parameter index map, voice block and non-voice names.

Read only. Project copies come from /tmp/claude-1000/decode-Q/proj (scratch copies); each one is copied again into a
temp folder before rocksdict opens it read only. Factory presets are read from the card (read only).

Usage (from the project root, with -I):
  vendor/rocksdb/.venv/bin/python -I tools/research/decode_Q_voice.py [--rebuild] [--test all|align|rule|search|nonvoice]

Method
  1. Subtracks presets: gen_machine = '2' AND the file holds gen_drum_voice0_* keys (23 files). Eight files say
     gen_machine = '2' but hold gen_multi_* keys only; they are excluded and listed.
  2. Subtracks SRC nodes: node suffix 04, track 1 to 8, index 0 = 2.0.
  3. Alignment (data led, no rule assumed): for each preset value that is numeric and not the preset default, and each
     voice-block name p (file order, 0 to 53) and voice k (0 to 7), vote for base b = node_index - p - 54 k wherever the
     node holds the same float32. Each node/preset pair gets the base with the most votes. Pair accepted when the best
     base has >= 60 % of the preset's distinctive voice entries and at least twice the second-best base.
  4. Rule test: with the accepted pair base b, count per name and voice: equal, differ, absent (non-default values only).
  5. Search: non-voice gen_drum names over indices 0 to b-1 of each accepted pair.
"""
import glob, os, pickle, re, shutil, struct, sys, tempfile
from collections import Counter, defaultdict

PRE = os.path.expandvars("/run/media/$USER/Tonverk/Elektron/Tonverk Factory Library/4-Presets")
SCRATCH = "/tmp/claude-1000/decode-Q"
PROJ_DIR = SCRATCH + "/proj"
PKL = SCRATCH + "/data.pkl"
VOICE0_RULE = 139
STRIDE = 54
PAT = re.compile(rb"/project/data/kits/(\d+)/data/presets/(\d+)/data/parameters/(\d+)/data/data$")


def numeric(x):
    try:
        return struct.unpack("<f", struct.pack("<f", float(x)))[0]
    except ValueError:
        return None


def load_presets():
    out = {}
    for p in sorted(glob.glob(PRE + "/*.tvpst")):
        txt = open(p, encoding="utf-8").read()
        if not re.search(r"^gen_machine = '2'", txt, re.M):
            continue
        kv = re.findall(r"^(gen_drum_[a-z0-9_]+) = '([^']*)'", txt, re.M)
        if not any(k.startswith("gen_drum_voice0_") for k, _ in kv):
            print("excluded (gen_machine 2, only gen_multi keys):", os.path.basename(p))
            continue
        out[os.path.basename(p)] = kv
    return out


def load_copy(path):
    from rocksdict import Rdict, Options, AccessType
    tmp = tempfile.mkdtemp(prefix="decodeQ_")
    dst = os.path.join(tmp, "p")
    shutil.copytree(path, dst)
    db = Rdict(dst, options=Options(raw_mode=True), access_type=AccessType.read_only())
    nodes = {}
    try:
        for k in db.keys(from_key=b"/project/data/kits/"):
            if not k.startswith(b"/project/data/kits/"):
                break
            m = PAT.match(k)
            if not m:
                continue
            v = db[k]
            if len(v) != 4:
                continue
            kit, node, idx = map(int, m.groups())
            nodes.setdefault((kit, node), {})[idx] = struct.unpack("<f", v)[0]
    finally:
        db.close()
        shutil.rmtree(tmp)
    return nodes


def build_data(rebuild):
    if not rebuild and os.path.exists(PKL):
        with open(PKL, "rb") as f:
            return pickle.load(f)
    data = {"presets": load_presets(), "nodes": {}}
    for pth in sorted(glob.glob(PROJ_DIR + "/*")):
        if os.path.isdir(pth):
            data["nodes"][os.path.basename(pth)] = load_copy(pth)
    with open(PKL, "wb") as f:
        pickle.dump(data, f)
    return data


def main():
    args = sys.argv[1:]
    rebuild = "--rebuild" in args
    which = args[args.index("--test") + 1] if "--test" in args else "all"
    os.makedirs(SCRATCH, exist_ok=True)
    data = build_data(rebuild)
    presets = data["presets"]
    print("Subtracks presets used:", len(presets))

    names_all = {p: [k for k, _ in kv] for p, kv in presets.items()}
    v0_order = None
    nv_order = None
    for name, kv in presets.items():
        vn = [k[len("gen_drum_voice0_"):] for k, _ in kv if k.startswith("gen_drum_voice0_")]
        nv = [k[len("gen_drum_"):] for k, _ in kv if not k.startswith("gen_drum_voice")]
        if v0_order is None:
            v0_order, nv_order = vn, nv
        assert vn == v0_order and nv == nv_order, name
    print("voice-0 names:", len(v0_order), "| non-voice names:", nv_order)

    # Most common value per key = default for the rule of "non-default".
    cnt = defaultdict(Counter)
    for kv in presets.values():
        for k, v in kv:
            cnt[k][v] += 1
    dflt = {k: c.most_common(1)[0][0] for k, c in cnt.items()}

    # Preset entries: key -> (voice k or None, name p, float value); only numeric, non-default.
    pre_entries = {}
    for name, kv in presets.items():
        ents = []
        for k, v in kv:
            fv = numeric(v)
            if fv is None or v == dflt[k]:
                continue
            if k.startswith("gen_drum_voice"):
                kk = int(k[len("gen_drum_voice")])
                p = v0_order.index(k[len("gen_drum_voice%d_" % kk):])
                ents.append((k, kk, p, fv))
            else:
                ents.append((k, None, None, fv))
        pre_entries[name] = ents

    sub_nodes = []
    for copy, nodes in data["nodes"].items():
        for (kit, node), par in nodes.items():
            if node % 100 == 4 and 1 <= node // 100 <= 8 and par.get(0) == 2.0:
                sub_nodes.append((copy, kit, node, par))
    print("Subtracks SRC nodes (index 0 = 2):", len(sub_nodes))

    # Alignment: vote for base b per node/preset pair.
    pairs = []
    rejected = 0
    for copy, kit, node, par in sub_nodes:
        by_val = defaultdict(list)
        for idx, x in par.items():
            by_val[x].append(idx)
        for pname, ents in pre_entries.items():
            vent = [(kk, p, fv) for (_, kk, p, fv) in ents if kk is not None]
            if len(vent) < 6:
                continue
            votes = Counter()
            for kk, p, fv in vent:
                for idx in by_val.get(fv, ()):
                    votes[idx - p - STRIDE * kk] += 1
            if not votes:
                continue
            ranked = votes.most_common(2)
            b, n1 = ranked[0]
            n2 = ranked[1][1] if len(ranked) > 1 else 0
            if n1 >= 0.6 * len(vent) and n1 >= 2 * max(n2, 1):
                pairs.append({"copy": copy, "kit": kit, "node": node, "preset": pname, "base": b,
                              "n": n1, "of": len(vent), "second": n2})
            else:
                rejected += 1
    print("alignment: accepted pairs %d, rejected node/preset candidates %d" % (len(pairs), rejected))
    with open(SCRATCH + "/pairs.pkl", "wb") as f:
        pickle.dump({"pairs": pairs, "v0_order": v0_order, "nv_order": nv_order, "dflt": dflt}, f)
    print("accepted pairs by preset:")
    for pname, n in Counter(p["preset"] for p in pairs).most_common():
        print("   %3d %s" % (n, pname))
    print("base index distribution over accepted pairs:", Counter(p["base"] for p in pairs).most_common())
    print("accepted pairs by base (count of pairs): ", Counter(p["base"] for p in pairs).most_common(5))

    par_of = lambda pr: data["nodes"][pr["copy"]][(pr["kit"], pr["node"])]

    if which in ("all", "rule"):
        print("\n== Voice block: name, predicted index (139 + p), equal / differ / absent over accepted pairs (non-default) ==")
        print("   (base taken from each pair's own alignment; the 139 column shows the same test with base fixed at 139)")
        out_rows = []
        for p_, vname in enumerate(v0_order):
            eq = df = ab = 0
            eq139 = df139 = ab139 = 0
            eq_pairs = set()
            voices_eq = set()
            for pr in pairs:
                par = par_of(pr)
                pname = pr["preset"]
                for k in range(8):
                    key = "gen_drum_voice%d_%s" % (k, vname)
                    if key not in presets_dict(presets)[pname] or presets_dict(presets)[pname][key] == dflt[key]:
                        continue
                    v = numeric(presets_dict(presets)[pname][key])
                    if v is None:
                        continue
                    idx = pr["base"] + p_ + STRIDE * k
                    if idx in par and par[idx] == v:
                        eq += 1
                        eq_pairs.add((pr["copy"], pr["kit"], pr["node"], pname))
                        voices_eq.add(k)
                    elif idx in par:
                        df += 1
                    else:
                        ab += 1
                    idx = VOICE0_RULE + p_ + STRIDE * k
                    if idx in par and par[idx] == v:
                        eq139 += 1
                    elif idx in par:
                        df139 += 1
                    else:
                        ab139 += 1
            out_rows.append((vname, eq, df, ab, len(eq_pairs), len(voices_eq), eq139, df139, ab139))
            print("  %-18s equal %4d  differ %4d  absent %4d  pairs_eq %2d  voices_eq %d   | base 139: eq %4d diff %4d abs %4d"
                  % (vname, eq, df, ab, len(eq_pairs), len(voices_eq), eq139, df139, ab139))
        with open(SCRATCH + "/voice_rows.pkl", "wb") as f:
            pickle.dump(out_rows, f)

    if which in ("all", "nonvoice"):
        print("\n== Non-voice gen_drum names: indices 0 to base-1, non-default values, accepted pairs ==")
        for nv in nv_order:
            key = "gen_drum_" + nv
            tally = Counter()
            total = 0
            for pr in pairs:
                pv = presets_dict(presets)[pr["preset"]].get(key)
                if pv is None or pv == dflt[key]:
                    continue
                v = numeric(pv)
                if v is None:
                    continue
                total += 1
                par = par_of(pr)
                for idx, x in par.items():
                    if x == v and idx < pr["base"]:
                        tally[idx] += 1
            print("  %-20s non-default pair-values %3d  top indices %s" % (nv, total, tally.most_common(4)))


_PD = {}


def presets_dict(presets):
    if id(presets) not in _PD:
        _PD[id(presets)] = {p: dict(kv) for p, kv in presets.items()}
    return _PD[id(presets)]


if __name__ == "__main__":
    main()
