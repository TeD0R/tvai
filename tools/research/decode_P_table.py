"""Agent P: print the per-string rows from rows.json as Markdown tables (one table per enumeration and class).
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_P_table.py [rows.json]"""
import sys, json
from collections import defaultdict
rows = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-1000/decode-P/rows.json"))
groups = defaultdict(list)
for r in rows:
    groups[(r["enum"], r["machine"])].append(r)
for (enum, mach), rs in sorted(groups.items()):
    print(f"\n### {enum} ({mach})\n")
    print("| String | Stored float32 | Index | Pairs | Absent | Matches (units) | Presets | Conflicts | Default | Status |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in sorted(rs, key=lambda x: str(x["string"])):
        stored = "none" if r["stored"] is None else f"{r['stored']:.9g}"
        idx = ",".join(str(i) for i in r["index"][:3]) + ("..." if len(r["index"]) > 3 else "")
        print(f"| `{r['string'] or chr(39)*2}` | {stored} | {idx} | {r['pairs']} | {r['absent']} | {r['matches']} | {r['presets']} | {r['conflicts']} | {'yes' if r['default'] else 'no'} | {r['status']} |")
