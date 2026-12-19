"""Agent S: FX machine id checks for insert, bus, send and mix slots.
Usage: python3 -I tools/research/decode_S_check.py /tmp/claude-1000/decode-L/nodes.json
Reads nodes.json (projects -> kits -> node -> {index: value}); index 0 is the FX machine id.
Prints per slot type: (1) manual-order prediction against each known id (hits and misses),
(2) observed id records and index blocks, (3) block size against the manual parameter count.
Read only. Nothing is written except stdout."""
import json, sys
from collections import defaultdict, Counter

DUPLICATES = {"d-FITTING_SILICA", "f-Factory-pipe"}  # same kit data as u-FITTING_SILICA and u-Factory

# Manual OS 1.4.1 appendix A.3 lists (references/manual/tonverk-manual-os1.4.1.txt, lines 5462-5550).
MANUAL_LISTS = {
    "insert": ["Bypass", "Chrono Pitch", "Comb Filter", "Compressor", "Daisy Delay", "Degrader",
               "Dirtshaper", "Filter Folder", "Filterbank", "Frequency Warper", "Infinite Flanger",
               "Low-pass Filter", "Panoramic Chorus", "Phase 98", "Saturator Delay"],
    "bus": ["Bypass", "Chrono Pitch", "Comb Filter", "Compressor", "Daisy Delay", "Degrader",
            "Dirtshaper", "Filter Folder", "Filterbank", "Frequency Warper", "Infinite Flanger",
            "Low-pass Filter", "Panoramic Chorus", "Phase 98", "Saturator Delay", "Steel Box Reverb",
            "Supervoid Reverb", "Warble"],
    "send": ["Bypass", "Compressor", "Daisy Delay", "Filter Folder", "Panoramic Chorus",
             "Rumsklang Reverb", "Saturator Delay", "Steel Box Reverb", "Supervoid Reverb"],
    "mix": ["Bypass", "Chrono Pitch", "Comb Filter", "Compressor", "Daisy Delay", "Degrader",
            "Dirtshaper", "Filterbank", "Frequency Warper", "Infinite Flanger", "Low-pass Filter",
            "Multimode Filter", "Panoramic Chorus", "Phase 98", "Saturator Delay", "Steel Box Reverb",
            "Supervoid Reverb", "Warble"],
}

# Manual parameter counts (headings in A.3.x; SCS is bus and mix only, so the insert block has 7).
MANUAL_COUNT = {
    "Bypass": 0, "Chrono Pitch": 8, "Comb Filter": 8, "Compressor": 8, "Daisy Delay": 8,
    "Degrader": 8, "Dirtshaper": 8, "Filter Folder": 8, "Filterbank": 8, "Frequency Warper": 8,
    "Infinite Flanger": 5, "Low-pass Filter": 7, "Multimode Filter": 8, "Panoramic Chorus": 5,
    "Phase 98": 8, "Rumsklang Reverb": 6, "Saturator Delay": 7, "Steel Box Reverb": 8,
    "Supervoid Reverb": 7, "Warble": 8,
}

# Known insert names: factory preset key families (fx1_<family>_*), 175 presets on the card.
# Stege Fyra and Fazer are not in the OS 1.4.1 manual list.
KNOWN_INSERT = {1: "Degrader", 2: "Compressor", 3: "Comb Filter", 4: "Panoramic Chorus",
                5: "Saturator Delay", 6: "Filterbank", 7: "Infinite Flanger", 8: "Stege Fyra",
                9: "Fazer", 13: "Dirtshaper"}
# Preset key counts per family (distinct keys across the 175 presets), to compare with manual counts.
PRESET_KEYS = {"Degrader": 8, "Compressor": 7, "Comb Filter": 8, "Panoramic Chorus": 5,
               "Saturator Delay": 7, "Filterbank": 8, "Infinite Flanger": 5, "Stege Fyra": 7,
               "Fazer": 8, "Dirtshaper": 8}
# Device or user evidence for other slots (see docs/tonverk-project-format.md, lines 109-110, 134).
KNOWN_OTHER = {
    ("insert", 2): "Compressor (device nodes, presets)",
    ("bus", 3): "Compressor (node statistics, user projects; UNCONFIRMED on device)",
    ("mix", 3): "Compressor (user V4 save readback)",
    ("send", 5): "Saturator Delay (block share only; user says send 2 default)",
}

SLOTS = {  # slot type -> (suffix, track range or node list)
    "insert FX1": ("insert", "05", range(1, 9)),
    "insert FX2": ("insert", "06", range(1, 9)),
    "bus FX1": ("bus", "04", range(9, 13)),
    "bus FX2": ("bus", "05", range(9, 13)),
    "send FX": ("send", "04", range(13, 16)),
    "mix FX": ("mix", "04", [16]),
}


def load(path):
    data = json.load(open(path))["projects"]
    out = {}
    for name, proj in data.items():
        if name in DUPLICATES:
            continue
        out[name] = proj
    return out


def records(projects, track_range, suffix):
    recs = []  # (project, kit, node, {index: value})
    for pname, proj in projects.items():
        for kit, nodes in proj["kits"].items():
            for node, par in nodes.items():
                n = int(node)
                t, s = divmod(n, 100)
                if s != int(suffix) or t not in track_range:
                    continue
                if "0" not in par:
                    continue
                recs.append((pname, kit, node, {int(k): v for k, v in par.items()}))
    return recs


def main(path):
    projects = load(path)
    print(f"projects after dedupe: {len(projects)}")
    summary = {}
    for label, (kind, suffix, trange) in SLOTS.items():
        if suffix == "04" and kind == "mix":
            trange = [16]
        recs = records(projects, trange, suffix)
        if label == "mix FX":
            recs = [r for r in recs if r[2] == "1604"]
        by_id = defaultdict(list)
        for p, kit, node, par in recs:
            by_id[int(round(par[0]))].append((p, kit, node, par))
        summary[label] = (kind, by_id)
        print(f"\n=== {label}: {len(recs)} records, ids {sorted(by_id)}")
        for mid in sorted(by_id):
            rs = by_id[mid]
            cnt = Counter()
            for *_, par in rs:
                for i in par:
                    if i:
                        cnt[i] += 1
            half = len(rs) / 2
            stored = sorted(i for i, c in cnt.items() if c >= half)
            allidx = sorted(cnt)
            span = (f"{stored[0]}-{stored[-1]} ({len(stored)} indices in >=half)" if stored else "none")
            projs = sorted(set(p for p, *_ in rs))
            print(f"  id {mid:>2}: {len(rs):>3} records in {len(projs)} projects; "
                  f"indices in >=half {span}; all indices {allidx[0] if allidx else '-'}..{allidx[-1] if allidx else '-'}")

    # (1) manual-order prediction against the known ids
    print("\n=== Manual-order hypothesis (id = position in the manual list)")
    for kind, lst in MANUAL_LISTS.items():
        for base in (0, 1):
            hits, misses = [], []
            known = KNOWN_INSERT if kind == "insert" else {}
            if kind != "insert":
                known = {mid: name for (k, mid), name in KNOWN_OTHER.items() if k == kind}
                known = {m: n.split(" (")[0] for m, n in known.items()}
            for mid, name in sorted(known.items()):
                pred = lst[mid - base] if 0 <= mid - base < len(lst) else None
                (hits if pred == name else misses).append((mid, name, pred))
            print(f"  {kind} base {base}: {len(hits)} hits, {len(misses)} misses of {len(known)} known")
            for mid, name, pred in misses:
                print(f"      miss id {mid}: known {name}, predicted {pred}")

    # (2) block size against manual count and preset key count
    print("\n=== Block size: stored index block (insert, from factory preset families) vs manual count")
    blocks_preset = {1: (1, 8), 2: (10, 16), 3: (18, 25), 4: (26, 30), 5: (31, 37), 6: (38, 45),
                     7: (46, 50), 8: (51, 57), 9: (58, 65), 13: (90, 97)}
    for mid, name in sorted(KNOWN_INSERT.items()):
        a, b = blocks_preset[mid]
        m = MANUAL_COUNT.get(name, "not in manual")
        print(f"  id {mid:>2} {name:<18} block {a}-{b} = {b-a+1} slots; preset keys {PRESET_KEYS[name]}; manual {m}")

    # (3) insert block order: are block starts monotonic in id?
    starts = [(mid, blocks_preset[mid][0]) for mid in sorted(blocks_preset)]
    mono = all(starts[i][1] < starts[i + 1][1] for i in range(len(starts) - 1))
    print(f"\nInsert blocks ascending in id: {mono}")
    used = set()
    for a, b in blocks_preset.values():
        used.update(range(a, b + 1))
    free = [i for i in range(1, 115) if i not in used]
    runs = []
    for i in free:
        if runs and runs[-1][1] == i - 1:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    print("Insert index runs not in a known block (1 to 114): " + ", ".join(f"{a}-{b}" if a != b else str(a) for a, b in runs))
    return summary


if __name__ == "__main__":
    main(sys.argv[1])
