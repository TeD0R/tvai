"""Count lock-related key shapes (digits replaced by N) per project dump, and list which projects hold each family.

Usage: vendor/rocksdb/.venv/bin/python tools/research/decode_M_census.py <dump.pkl> [<dump.pkl> ...]
Prints one line per shape under event_modifiers, group_modifiers, pitch_modifiers and events: count of keys, and the
number of projects (dumps) holding it. Reads pickles written by decode_M_dump.py only.
"""
import pickle
import re
import sys
from collections import Counter

FAM = (b"/event_modifiers/", b"/group_modifiers/", b"/pitch_modifiers/", b"/events/", b"/ticks/")


def shape(k):
    return re.sub(rb"/\d+", b"/N", k).decode()


def main(paths):
    total = Counter()
    proj = Counter()
    for p in paths:
        with open(p, "rb") as f:
            d = pickle.load(f)
        seen = set()
        for k in d:
            if any(x in k for x in FAM):
                s = shape(k)
                total[s] += 1
                seen.add(s)
        for s in seen:
            proj[s] += 1
    for s, n in sorted(total.items()):
        short = s.replace("/project/data/sequences/N/data/", "")
        print(f"{n:7d} proj {proj[s]:2d}  {short}")


if __name__ == "__main__":
    main(sys.argv[1:])
