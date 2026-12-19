"""Agent P: turn decode_P_enums observations into per-string rows with status (2026-11-02).

Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_P_analyse.py [obs.json] [rows.json]
Rule for a row (preset string s of enumeration e on machine class c):
  stored = the float32 value seen most often for s (modal value); pairs = observations of s with a stored value;
  matches = pairs whose value equals the modal value and the modal value is not the default
              (a value stored by at least 50 % of all observations of e on c, absent ones included, does not count);
  conflicts = pairs whose value differs from the modal value, plus strings whose modal value equals another string's modal value.
  CONFIRMED = matches >= 3 from >= 3 distinct presets, conflicts = 0.
  UNCONFIRMED = matches >= 1 or some pairs but not CONFIRMED.
  UNKNOWN = no pair with a stored value.
Counts are per (copy, kit, track[, voice]) unit for pairs; matches also counted per preset name.
"""
import sys, json, struct
from collections import Counter, defaultdict

def f32r(x):
    return None if x is None else round(x, 9)

obs = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-1000/decode-P/obs.json"))
rows_out = sys.argv[2] if len(sys.argv) > 2 else "/tmp/claude-1000/decode-P/rows.json"

groups = defaultdict(list)
for o in obs:
    if o["enum"].startswith("check_") or o["enum"].startswith("__"):
        continue
    groups[(o["enum"], o["machine"])].append(o)

summary = {}
rows = []
for (enum, mach), lst in sorted(groups.items()):
    stored = [o for o in lst if o["value"] is not None]
    all_vals = Counter(f32r(o["value"]) for o in stored)
    total = len(stored)
    # default = a value stored by at least half of all observations at this index (absent ones count as not stored),
    # the approximation of K's rule that a default every node stores does not count as a match
    default_vals = {v for v, c in all_vals.items() if len(lst) and c / len(lst) >= 0.5}
    by_s = defaultdict(list)
    for o in lst:
        by_s[o["string"]].append(o)
    modal = {}
    for s, os_ in by_s.items():
        c = Counter(f32r(o["value"]) for o in os_ if o["value"] is not None)
        if c:
            modal[s] = c.most_common(1)[0][0]
    collide = defaultdict(set)
    for s, v in modal.items():
        collide[v].add(s)
    for s in sorted(by_s, key=lambda x: (x is None, str(x))):
        os_ = by_s[s]
        st = [o for o in os_ if o["value"] is not None]
        absent = len(os_) - len(st)
        idxs = sorted({o["idx"] for o in os_})
        if not st:
            status = "UNKNOWN"
            m_units = c_units = 0
            mv = None
            pres = set()
        else:
            mv = modal[s]
            is_def = mv in default_vals
            good = [o for o in st if f32r(o["value"]) == mv]
            bad = [o for o in st if f32r(o["value"]) != mv]
            m_units = len({tuple(o["unit"]) for o in good}) if not is_def else 0
            pres = {o["preset"] for o in good} if not is_def else set()
            c_units = len(bad) + (len(collide[mv]) - 1 if len(collide[mv]) > 1 else 0)
            if m_units >= 3 and len(pres) >= 3 and c_units == 0:
                status = "CONFIRMED"
            elif m_units >= 1 or len(st) > 0:
                status = "UNCONFIRMED"
            else:
                status = "UNKNOWN"
        rows.append(dict(enum=enum, machine=mach, string=s, index=idxs, stored=mv, pairs=len(st), absent=absent,
                         matches=m_units, presets=len(pres), conflicts=c_units, default=(mv in default_vals) if mv is not None else None,
                         status=status))
    summary[(enum, mach)] = dict(observations=len(lst), with_value=len(stored), distinct_strings=len(by_s))

json.dump(rows, open(rows_out, "w"), indent=1, default=str)
for (enum, mach), s in summary.items():
    print(f"{enum:20s} {mach:6s} obs {s['observations']:5d} with value {s['with_value']:5d} strings {s['distinct_strings']}")
print("rows", len(rows), dict(Counter(r["status"] for r in rows)))

# per-enumeration totals (pairs = observations with a stored value; matches and conflicts summed over strings)
tot = defaultdict(lambda: Counter())
for r in rows:
    t = tot[r["enum"]]
    t["pairs"] += r["pairs"]
    t["matches"] += r["matches"]
    t["conflicts"] += r["conflicts"]
    t[r["status"]] += 1
print("\nper enumeration: pairs (stored values), matches (units), conflicts, rows by status")
for enum in sorted(tot):
    t = tot[enum]
    print(f"  {enum:20s} pairs {t['pairs']:4d} matches {t['matches']:4d} conflicts {t['conflicts']:3d}  "
          f"CONFIRMED {t['CONFIRMED']} UNCONFIRMED {t['UNCONFIRMED']} UNKNOWN {t['UNKNOWN']}")
