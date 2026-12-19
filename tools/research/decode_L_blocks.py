"""Decode L, step 5: block tests on the slot nodes.
(a) compressor block test: for machine id 3 on bus FX1 (T9-12 X04) and on the mix (T16 X04), how often each
    index of the candidate block (bus 14-20, mix 21-27) is present, and how many records hold values in 0..1.
(b) always-present test: for every bus X04 record regardless of id, how often each index in 79-86, 109, 111,
    148-149, 152-154 is present (a machine-independent block shows up in nearly all records).
(c) new-project default test: records with no node at all for each send (T13-15 X04) and the mix (T16 X04)
    among projects that hold only one kit (DELICATE PLAIN, INTEGRAL AREOSOL, FITTING SILICA are new or decode projects).
Usage: python3 tools/research/decode_L_blocks.py /tmp/claude-1000/decode-L/nodes.json
Duplicates (d-FITTING_SILICA, f-Factory-pipe) are skipped."""
import sys, json
from collections import Counter
d = json.load(open(sys.argv[1]))["projects"]
SKIP = {"d-FITTING_SILICA", "f-Factory-pipe"}
def recs(tracks, suffix):
    for p in sorted(d):
        if p in SKIP: continue
        for kit, nodes in d[p]["kits"].items():
            for node, par in nodes.items():
                t, s = divmod(int(node), 100)
                if t in tracks and s == suffix: yield p, int(kit), t, par
# (a) compressor blocks
for label, tracks, block in (("bus FX1 id 3", range(9, 13), range(14, 21)), ("mix id 3", range(16, 17), range(21, 28))):
    rs = [r for r in recs(tracks, 4) if round(r[3].get("0", -9), 4) == 3.0]
    present = Counter(i for r in rs for i in block if str(i) in r[3])
    inrange = sum(1 for r in rs if all(0 <= r[3][str(i)] <= 1 for i in block if str(i) in r[3]))
    print(f"(a) {label}: {len(rs)} records in {len({r[0] for r in rs})} projects; index presence " +
          ", ".join(f"{i}:{present[i]}" for i in block) + f"; records with all present values in 0..1: {inrange}")
# (b) always-present indices on bus X04, all ids
ALW = [79, 80, 81, 82, 83, 84, 85, 86, 109, 111, 148, 149, 152, 153, 154]
rs = list(recs(range(9, 13), 4))
print(f"(b) bus X04 records (all ids): {len(rs)}")
print("    presence: " + ", ".join(f"{i}:{sum(1 for r in rs if str(i) in r[3])}" for i in ALW))
nonb = [r for r in rs if round(r[3].get("0", -9), 4) not in (-9.0,)]
print(f"    records with machine id: {len(nonb)}; with no index 0 (shell): {len(rs) - len(nonb)}")
# (c) new-project defaults: which send and mix nodes are absent in each single-kit project
for p in ["u-DELICATE_PLAIN", "u-INTEGRAL_AREOSOL", "u-FITTING_SILICA", "u-DEXTEROUS_IMPROVISER", "u-IMMINENT_ECHELON", "u-INDIFFERENT_VERGE", "u-RESTORED_MALNUTRITIOS", "u-THEORETICAL_TRANQUILLITY"]:
    kits = d[p]["kits"]
    for kit in sorted(kits, key=int):
        ns = kits[kit]
        absent = [n for n in ("1304", "1404", "1504", "1604") if n not in ns]
        held = {n: round(ns[n]["0"], 2) for n in ("1304", "1404", "1504", "1604") if n in ns and "0" in ns[n]}
        print(f"(c) {p[2:]:20s} kit {int(kit):3d}: send/mix nodes absent {absent}; machine ids held {held}")
