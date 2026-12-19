"""Decode L, step 7: are parameter index blocks shared across slots when the machine ids are not?
For each slot and machine id, count the stored indices (index 0 and the always-present bus block 79-86, 109, 111,
148-149, 152-154 excluded) and find which insert block (factory preset layout, param-map-presets.md) holds most of them.
Usage: python3 tools/research/decode_L_blockshare.py /tmp/claude-1000/decode-L/nodes.json
Duplicates (d-FITTING_SILICA, f-Factory-pipe) are skipped. Edewuuy is kept (32 of 34 kits equal Factory, see report)."""
import sys, json
from collections import Counter, defaultdict
d = json.load(open(sys.argv[1]))["projects"]
SKIP = {"d-FITTING_SILICA", "f-Factory-pipe"}
INSERT = {1: range(1, 10), 2: range(10, 17), 3: range(18, 26), 4: range(26, 31), 5: range(31, 38),
          6: range(38, 46), 7: range(46, 51), 8: range(51, 58), 9: range(58, 66), 13: range(90, 98)}
ALWAYS = set(range(79, 87)) | {109, 111, 148, 149, 152, 153, 154}
SLOTS = {"BUSFX1": (range(9, 13), 4), "BUSFX2": (range(9, 13), 5), "SEND04": (range(13, 16), 4), "MIX04": (range(16, 17), 4)}
for name, (tracks, suffix) in SLOTS.items():
    cnt = defaultdict(Counter); nrec = Counter()
    for p in sorted(d):
        if p in SKIP: continue
        for kit, nodes in d[p]["kits"].items():
            for node, par in nodes.items():
                t, s = divmod(int(node), 100)
                if t in tracks and s == suffix and "0" in par:
                    mid = int(round(par["0"], 4)); nrec[mid] += 1
                    for i in par:
                        i = int(i)
                        if i != 0 and i not in ALWAYS: cnt[mid][i] += 1
    print(f"== {name}")
    for mid in sorted(cnt):
        if not cnt[mid]: continue
        tot = sum(cnt[mid].values())
        score = {b: sum(c for i, c in cnt[mid].items() if i in r) / tot for b, r in INSERT.items()}
        best = max(score, key=score.get)
        print(f"  id {mid}: {nrec[mid]} records, {tot} stored non-always indices; best insert block id {best} ({score[best]:.0%} inside {INSERT[best].start}-{INSERT[best].stop - 1}); same-id block {'%.0f%%' % (100 * score[mid]) if mid in INSERT else 'n/a'}")
