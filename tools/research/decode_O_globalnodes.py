"""Agent O: global_parameters nodes, track_input_channels and sample-pool BUFFER entries per COPY (read only).
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_O_globalnodes.py <copy> [...]"""
import sys, os, re, struct
from rocksdict import Rdict, Options, AccessType
for copy in sys.argv[1:]:
    name = os.path.basename(copy.rstrip("/"))
    db = Rdict(copy, options=Options(raw_mode=True), access_type=AccessType.read_only())
    gp = {}; tic = {}; samp = {}
    for k, v in db.items():
        ks = k.decode("utf-8", "replace")
        m = re.match(r"/project/data/global_parameters/data/nodes/(\d+)/data/parameters/(\d+)$", ks)
        if m: gp.setdefault(m.group(1), {})[int(m.group(2))] = round(struct.unpack("<f", v)[0], 4) if len(v) == 4 else v.hex()
        m = re.match(r"/project/data/track_input_channels/(\d+)/data/channels/(\d+)/data/data$", ks)
        if m: tic.setdefault(m.group(1), {})[int(m.group(2))] = v[0] if len(v) == 1 else v.hex()
        m = re.match(r"/project/data/samples/(\d+)/data/data/data/capacity/data/secs$", ks)
        if m: samp[m.group(1)] = struct.unpack("<Q", v)[0] if len(v) == 8 else v.hex()
    db.close()
    if gp: print(name, "global nodes", {n: dict(sorted(p.items())) for n, p in sorted(gp.items())})
    if tic: print(name, "track_input_channels", {t: [c[i] for i in sorted(c)] for t, c in tic.items()})
    if samp: print(name, "pool BUFFER entries (id: capacity secs)", samp)
