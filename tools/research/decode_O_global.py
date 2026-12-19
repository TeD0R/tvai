"""Agent O: master track, node_to_kit, kit count, signal flow, sequencer and UI settings census per COPY (read only).
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_O_global.py <copy dir> [...]
Prints one line per copy: master pattern_id, node_to_kit distinct values and whether node_to_kit equals pattern_id, kit count,
signal_flow_version, sequencer_live_recording values, global_parameters node/index/values, subtracks and track_input_channels summary."""
import sys, os, re, struct, collections
from rocksdict import Rdict, Options, AccessType

def u16(v): return struct.unpack("<H", v)[0] if len(v) == 2 else None
def u32(v): return struct.unpack("<I", v)[0] if len(v) == 4 else None
def f32(v): return struct.unpack("<f", v)[0] if len(v) == 4 else None

for copy in sys.argv[1:]:
    name = os.path.basename(copy.rstrip("/"))
    db = Rdict(copy, options=Options(raw_mode=True), access_type=AccessType.read_only())
    kv = {}
    for k, v in db.items():
        ks = k.decode("utf-8", "replace")
        if ks.startswith("/project/data/kits/") and not ks.endswith("/tag"):
            continue
        if ks.startswith("/project/data/sequences/") or ks.startswith("/project/data/patterns/") or ks.startswith("/project/data/sample_mappings/") or ks.startswith("/project/data/samples/") or ks.startswith("/project/data/tracks/"):
            continue
        kv[ks[len("/project/data/"):]] = v
    db.close()
    kits = sum(1 for k in kv if re.match(r"kits/\d+/tag$", k))
    pid = u16(kv.get("master_track/data/pattern_id", b""))
    n2k = {k.split("/")[1]: u16(v) for k, v in kv.items() if re.match(r"node_to_kit/\d+$", k)}
    vals = collections.Counter(n2k.values())
    sf = u32(kv.get("signal_flow_version", b""))
    print(f"{name}: kits {kits}; master pattern_id {pid}; node_to_kit entries {len(n2k)} values {dict(vals)}; node_to_kit == pattern_id for {sum(1 for v in n2k.values() if v == pid)} of {len(n2k)}; signal_flow_version {sf}")
    gp = {}
    for k, v in kv.items():
        m = re.match(r"global_parameters/data/nodes/(\d+)/data/parameters/(\d+)/data/data$", k)
        if m:
            gp[(m.group(1), int(m.group(2)))] = (u32(v), f32(v))
    if gp:
        print("   global_parameters:", "; ".join(f"node {n} idx {i} f32 {round(f,4) if f is not None else None}" for (n, i), (u, f) in sorted(gp.items())))
    nodes = sorted({k.split("/")[4] for k in kv if k.startswith("global_parameters/data/nodes/")})
    if nodes: print("   global nodes:", nodes)
    seq = {k: (v.hex() if len(v) != 4 else f"u32 {u32(v)}") for k, v in kv.items() if k.startswith("sequencer_")}
    if seq: print("   sequencer:", seq)
    sub = {k.split("/")[-1]: v[0] for k, v in kv.items() if re.match(r"ui_settings/data/subtracks/\d+$", k)}
    if sub: print("   ui subtracks:", sub)
    ui = {k: (v.decode() if all(32 <= c < 127 for c in v) and v else (v[0] if len(v) == 1 else v.hex())) for k, v in kv.items() if k.startswith("ui_settings/data/") and not k.endswith("/tag")}
    print("   ui:", {k.replace("ui_settings/data/", ""): v for k, v in ui.items() if not k.endswith("subtracks") and "subtracks/" not in k})
