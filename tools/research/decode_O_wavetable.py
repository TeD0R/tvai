"""Agent O: find the Wavefinder SLOT parameter. Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_O_wavetable.py <copy dir> [...] (copies only).
For each copy with wavetables/N entries, and each SRC node (track x 100 + 4) with machine id m (parameter 0), counts the
parameter indices whose float is an exact integer in 1..N (N = wavetable count) and how many distinct values they take.
A SLOT parameter takes several distinct ids from the wavetable list; the 0/1/2 noise of other parameters does not."""
import sys, os, re, collections
sys.path.insert(0, "/mnt/Storage/tonverk-ai/tools/research")
from decode_O_common import *

stats = collections.defaultdict(lambda: collections.Counter())  # machine -> idx -> nodes with int in 1..N
distinct = collections.defaultdict(lambda: collections.defaultdict(set))
nodes_by_machine = collections.Counter()
for copy in sys.argv[1:]:
    name = os.path.basename(copy.rstrip("/"))
    w = load(copy, "wavetables/")
    n_wt = len([k for k in w if k.count("/") == 1])
    if n_wt == 0:
        continue
    kits = load(copy, "kits/")
    vals = collections.defaultdict(dict)
    for k, v in kits.items():
        m = re.match(r"kits/(\d+)/data/presets/(\d+)/data/parameters/(\d+)/data/data$", k)
        if m:
            vals[(int(m.group(1)), int(m.group(2)))][int(m.group(3))] = f32(v)
    for (kit, node), pv in vals.items():
        if node % 100 != 4 or pv.get(0) is None:
            continue
        mach = int(pv[0])
        nodes_by_machine[mach] += 1
        for idx, x in pv.items():
            if x is not None and x == int(x) and 1 <= int(x) <= n_wt:
                stats[mach][idx] += 1
                distinct[mach][idx].add(int(x))
print("SRC nodes by machine id (kits of all copies):", dict(sorted(nodes_by_machine.items())))
for mach in sorted(stats, key=lambda m: -nodes_by_machine[m]):
    top = [(idx, c, len(distinct[mach][idx])) for idx, c in stats[mach].most_common(6)]
    print(f"machine {mach}: nodes {nodes_by_machine[mach]}; (idx, nodes with int in 1..N, distinct values): {top}")
