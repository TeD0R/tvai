"""Agent O: field-by-field table from one .elmulti on the card to its sample_mappings record in a project.
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_O_multi_fieldmap.py <copy dir> <mapping id> <elmulti path> [zone]
Prints, for one zone (default 0), each .elmulti field next to the RocksDB key and decoded value."""
import sys, os, tomllib
sys.path.insert(0, "/mnt/Storage/tonverk-ai/tools/research")
from decode_O_common import *
copy, mid, f = sys.argv[1], int(sys.argv[2]), sys.argv[3]
zone = int(sys.argv[4]) if len(sys.argv) > 4 else 0
d = load(copy, "sample_mappings/")
pool = {k: text(v) for k, v in load(copy, "samples/").items() if k.endswith("/data/data")}
t = tomllib.loads(open(f, "rb").read().decode("utf-8"))
p = f"sample_mappings/{mid:010d}/data/"
zk = f"{zone:010d}"
zp = p + f"key_zones/{zk}/data/"
z = t["key-zones"][zone]
print(f"# .elmulti {os.path.basename(f)} key-zones[{zone}] -> project mapping {mid:010d}, zone {zk}")
print("| .elmulti field | value in file | RocksDB key (under sample_mappings/<id>/data/) | stored value |")
print("|---|---|---|---|")
print(f"| `name` (file) | {t['name']!r} | `name` | {text(d[p+'name'])!r} |")
print(f"| `version` | {t['version']} | none | not stored |")
print(f"| `pitch` | {z['pitch']} | `key_zones/{zk}/data/nominal_pitch` | {u8(d[zp+'nominal_pitch'])} (u8) |")
print(f"| `key-center` | {z['key-center']} | `key_zones/{zk}/data/pitch_keycenter` | {f32(d[zp+'pitch_keycenter'])} (float32) |")
lay = sorted(children(d, zp + "velocity_layers/"), key=int)
for li, lk in enumerate(lay):
    l = z["velocity-layers"][li]
    lp = zp + f"velocity_layers/{lk}/data/"
    print(f"| `velocity` | {l['velocity']} | `velocity_layers/{lk}/data/nominal_velocity` | {u8(d[lp+'nominal_velocity'])} (u8, 0x{u8(d[lp+'nominal_velocity']):02x}) |")
    print(f"| `strategy` | {l['strategy']!r} | `velocity_layers/{lk}/data/strategy/data/tag` | {text(d[lp+'strategy/data/tag'])!r} |")
    for sk in sorted(children(d, lp + "sample_slots/"), key=int):
        sp = lp + f"sample_slots/{sk}/data/"
        s = l["sample-slots"][int(sk)]
        pid = u32(d[sp + "sample_slot"])
        print(f"| `sample` | {s['sample']!r} | `sample_slots/{sk}/data/sample_slot` | {pid} -> pool `{pool.get(f'samples/{pid:010d}/data/data')}` |")
        lm = text(d.get(sp + "loop_mode/some/data/tag"))
        print(f"| `loop-mode` | {s.get('loop-mode')!r} | `sample_slots/{sk}/data/loop_mode/some/data/tag` | {lm!r} (absent in file: `loop_mode/none`) |" if 'loop-mode' in s else f"| (`loop-mode` absent) | - | `loop_mode/none` | state {opt(d, sp+'loop_mode')[0]} |")
        for tk, pk in (("loop-start", "loop_start"), ("loop-end", "loop_end"), ("loop-crossfade", "loop_crossfade")):
            st, v = opt(d, sp + pk)
            if tk in s:
                print(f"| `{tk}` | {s[tk]} | `sample_slots/{sk}/data/{pk}/some` | {u32(v)} (u32) |")
            else:
                print(f"| (`{tk}` absent) | - | `{pk}/{st}` | not set |")
        st, _ = opt(d, sp + "keep_looping_on_release")
        print(f"| `keep-looping-on-release` | {'yes' if 'keep-looping-on-release' in s else 'absent'} | `keep_looping_on_release/{st}` | {'set' if st=='some' else 'none'} |")
        print(f"| (no field) | - | `trim_start/{opt(d, sp+'trim_start')[0]}`, `trim_end/{opt(d, sp+'trim_end')[0]}` | not set in file |")
