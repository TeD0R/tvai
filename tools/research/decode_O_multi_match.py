"""Agent O: match each MultiSample mapping in evidence COPIES to its .elmulti on the card (read only) and compare field by field.
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_O_multi_match.py <copy dir> [<copy dir> ...]
Writes nothing. Prints one line per mapping (only the fields that differ, plus counts), then totals."""
import sys, os, tomllib, collections, json
sys.path.insert(0, "/mnt/Storage/tonverk-ai/tools/research")
from decode_O_common import *

CARD = os.path.expandvars("/run/media/$USER/Tonverk")
tot = collections.Counter()          # field-level counts over all mappings
pairs_vel = collections.Counter()    # (toml velocity float, project byte)
loop_pairs = collections.Counter()   # (toml loop-mode, project state, tag)
keep_pairs = collections.Counter()   # (toml keep-looping present, project state)
pitch_cls = collections.Counter()
samp_cls = collections.Counter()
mapping_status = collections.Counter()
for copy in sys.argv[1:]:
    name = os.path.basename(copy.rstrip("/"))
    d = load(copy, "sample_mappings/")
    pool = {k: text(v) for k, v in load(copy, "samples/").items() if k.endswith("/data/data")}
    ids = sorted({k.split("/")[1] for k in d if k.count("/") >= 2})
    for mid in ids:
        p = f"sample_mappings/{mid}/data/"
        kind = text(d[p + "kind/some/data/tag"]) if (p + "kind/some/data/tag") in d else ("none" if (p + "kind/none") in d else "?")
        if kind != "MultiSample":
            continue
        lf_state, lf = opt(d, p + "loaded_from")
        lf = text(lf)
        card_file = CARD + lf[len("/mnt/sdcard"):] if lf and lf.startswith("/mnt/sdcard/") else None
        if not card_file or not os.path.isfile(card_file):
            mapping_status["no card file"] += 1
            continue
        with open(card_file, "rb") as fh:
            t = tomllib.loads(fh.read().decode("utf-8"))
        zones_p = sorted(children(d, p + "key_zones/"), key=int)
        zt = t["key-zones"]
        res = collections.Counter()
        res["zones project=%d toml=%d" % (len(zones_p), len(zt))] += 1 if len(zones_p) == len(zt) else 0
        if len(zones_p) != len(zt):
            res["zone count BAD"] += 1
        for zi, zk in enumerate(zones_p[: len(zt)]):
            zp = p + f"key_zones/{zk}/data/"
            z = zt[zi]
            pitch = u8(d.get(zp + "nominal_pitch"))
            kc = f32(d.get(zp + "pitch_keycenter"))
            if pitch == z["pitch"] and kc == float(z["key-center"]):
                res["pitch+key-center ok"] += 1
            else:
                res["pitch/key-center BAD"] += 1
                num = int(z["velocity-layers"][0]["sample-slots"][0]["sample"].split("-")[-3]) if "-" in z["velocity-layers"][0]["sample-slots"][0]["sample"] else None
                pitch_cls["project pitch = toml pitch" if pitch == z["pitch"] else "project pitch != toml pitch"] += 1
            layers_p = sorted(children(d, zp + "velocity_layers/"), key=int)
            ls = z["velocity-layers"]
            res["layers ok" if len(layers_p) == len(ls) else "layers BAD"] += 1
            for li, lk in enumerate(layers_p[: len(ls)]):
                lp = zp + f"velocity_layers/{lk}/data/"
                l = ls[li]
                vb = u8(d.get(lp + "nominal_velocity"))
                pairs_vel[(l["velocity"], vb)] += 1
                st = text(d.get(lp + "strategy/data/tag"))
                res["strategy ok" if st == l["strategy"] else "strategy BAD"] += 1
                slots_p = sorted(children(d, lp + "sample_slots/"), key=int)
                ss = l["sample-slots"]
                res["slots ok" if len(slots_p) == len(ss) else "slots BAD"] += 1
                for si, sk in enumerate(slots_p[: len(ss)]):
                    sp = lp + f"sample_slots/{sk}/data/"
                    s = ss[si]
                    pid = u32(d.get(sp + "sample_slot"))
                    pth = pool.get(f"samples/{pid:010d}/data/data")
                    base = os.path.basename(pth) if pth else None
                    if base == s["sample"]:
                        samp_cls["pool name = toml sample"] += 1
                        res["sample ok"] += 1
                    else:
                        res["sample BAD"] += 1
                        samp_cls["pool name differs from toml (other file)" if base else "pool id missing"] += 1
                    lm_state, _ = opt(d, sp + "loop_mode")
                    lm_tag = text(d.get(sp + "loop_mode/some/data/tag")) if lm_state == "some" else None
                    loop_pairs[(s.get("loop-mode"), lm_state, lm_tag)] += 1
                    if s.get("loop-mode") is not None:
                        res["loop-mode ok" if lm_tag == s["loop-mode"] else "loop-mode BAD"] += 1
                    for tk, pk in (("loop-start", "loop_start"), ("loop-end", "loop_end"), ("loop-crossfade", "loop_crossfade")):
                        st2, v2 = opt(d, sp + pk)
                        pv = u32(v2) if st2 == "some" else None
                        if tk in s:
                            res[f"{tk} ok" if pv == s[tk] else f"{tk} BAD"] += 1
                        elif st2 == "none":
                            res[f"{tk} absent both"] += 1
                        else:
                            res[f"{tk} BAD (project set, toml absent)"] += 1
                    kst, _ = opt(d, sp + "keep_looping_on_release")
                    keep_pairs[("keep-looping-on-release" in s, kst)] += 1
        for k, v in res.items():
            tot[k] += v
        bad = {k: v for k, v in res.items() if "BAD" in k}
        mapping_status["compared"] += 1
        if bad:
            mapping_status["with BAD fields"] += 1
        print(f"{name} map {mid} {text(d.get(p+'name'))!r} file={os.path.basename(card_file)}: "
              + json.dumps(dict(sorted(res.items())), sort_keys=True))
print("MAPPINGS", dict(mapping_status))
print("FIELD TOTALS")
for k in sorted(tot):
    print(f"  {k}: {tot[k]}")
print("POOL NAME CLASSES", dict(samp_cls))
print("PITCH CLASSES", dict(pitch_cls))
print("VELOCITY PAIRS (toml float -> project byte): count")
for (f, b), n in sorted(pairs_vel.items(), key=lambda x: (x[0][0], x[0][1] or 0)):
    print(f"  {f:.8f} -> {b} (0x{b:02x}) x{n}   round(f*255)={round(f*255)}")
print("LOOP (toml loop-mode, project state, tag): count")
for k, n in loop_pairs.most_common():
    print("  ", k, n)
print("KEEP-LOOPING (toml has key, project state): count")
for k, n in keep_pairs.most_common():
    print("  ", k, n)
