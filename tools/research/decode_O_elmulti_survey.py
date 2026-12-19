"""Agent O: survey the factory .elmulti files on the card (read only). Prints field inventory and value counts.
Usage: python3 tools/research/decode_O_elmulti_survey.py [library root]"""
import sys, glob, tomllib, collections, os
root = sys.argv[1] if len(sys.argv) > 1 else os.path.expandvars("/run/media/$USER/Tonverk/Elektron/Tonverk Factory Library")
files = sorted(glob.glob(os.path.join(root, "1-Multi-sampled Instruments", "**", "*.elmulti"), recursive=True))
print("files", len(files))
top_keys = collections.Counter(); zone_keys = collections.Counter(); layer_keys = collections.Counter(); slot_keys = collections.Counter()
loop_modes = collections.Counter(); strategies = collections.Counter(); vel = collections.Counter()
layers_per_zone = collections.Counter(); slots_per_layer = collections.Counter(); version = collections.Counter()
zones_total = 0; slots_total = 0; bad = []
for f in files:
    with open(f, "rb") as fh:
        raw = fh.read()
    try:
        t = tomllib.loads(raw.decode("utf-8"))
    except Exception as e:
        bad.append((f, str(e))); continue
    top_keys.update(t.keys())
    version[t.get("version")] += 1
    for z in t.get("key-zones", []):
        zones_total += 1
        zone_keys.update(z.keys())
        layers = z.get("velocity-layers", [])
        layers_per_zone[len(layers)] += 1
        for l in layers:
            layer_keys.update(l.keys())
            strategies[l.get("strategy")] += 1
            vel[l.get("velocity")] += 1
            slots = l.get("sample-slots", [])
            slots_per_layer[len(slots)] += 1
            for s in slots:
                slots_total += 1
                slot_keys.update(s.keys())
                loop_modes[s.get("loop-mode")] += 1
print("parse failures", len(bad), bad[:3])
print("version values", dict(version))
print("top-level keys", dict(top_keys))
print("zones", zones_total, "keys", dict(zone_keys))
print("layers keys", dict(layer_keys), "per zone", dict(layers_per_zone))
print("strategy", dict(strategies))
print("velocity values (count)", dict(vel.most_common(20)), "distinct", len(vel))
print("slots per layer", dict(slots_per_layer), "slots", slots_total)
print("slot keys", dict(slot_keys))
print("loop-mode", dict(loop_modes))
