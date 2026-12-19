"""Agent O: check pitch and key-center of each card .elmulti against the note number in its sample file names (read only).
Usage: python3 tools/research/decode_O_elmulti_names.py"""
import glob, os, re, tomllib, collections
root = os.path.expandvars("/run/media/$USER/Tonverk/Elektron/Tonverk Factory Library/1-Multi-sampled Instruments")
c = collections.Counter(); files_bad = collections.Counter(); ex = []
for f in sorted(glob.glob(os.path.join(root, "**", "*.elmulti"), recursive=True)):
    t = tomllib.loads(open(f, "rb").read().decode("utf-8"))
    bad_here = 0
    for zi, z in enumerate(t["key-zones"]):
        for l in z["velocity-layers"]:
            for s in l["sample-slots"]:
                m = re.search(r"-(\d{3})-", s["sample"])
                n = int(m.group(1)) if m else None
                if n is None:
                    c["no number in name"] += 1
                    continue
                ok_p = n == z["pitch"]; ok_k = float(n) == z["key-center"]
                c["pitch==name" if ok_p else "pitch!=name"] += 1
                c["key-center==name" if ok_k else "key-center!=name"] += 1
                if not ok_p:
                    bad_here += 1
                    if len(ex) < 6: ex.append((os.path.basename(f), zi, z["pitch"], s["sample"]))
    if bad_here:
        files_bad[os.path.basename(f)] = bad_here
print(dict(c))
print("files with pitch != name number:", len(files_bad), "of", len(glob.glob(os.path.join(root, '**', '*.elmulti'), recursive=True)))
for k, v in files_bad.most_common(12): print("  ", k, v)
for e in ex: print("  example", e)
