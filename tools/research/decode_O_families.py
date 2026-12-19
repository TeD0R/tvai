"""Agent O: value census for the project-level key families (read only, copies only).
Usage: vendor/rocksdb/.venv/bin/python -I tools/research/decode_O_families.py <copy dir> [...]
Prints per family (digits replaced by N): number of copies holding it, key count, and the distinct values (hex, decoded
as u8/u16/u32/f32 where the length fits) with counts. Families are the ones assigned to agent O."""
import sys, os, re, struct, collections
from rocksdict import Rdict, Options, AccessType

FAM = re.compile(r"^/project/data/("
                 r"master_track/.*|global_parameters/.*|auto_channels/.*|signal_flow_version|"
                 r"sequencer_[a-z_]+(/.*)?|node_to_kit/\d+|ui_settings/.*|kits/\d+/tag|"
                 r"track_input_channels/.*|songs.*|wavetables/.*|samples/\d+/data/data/data/capacity/.*|samples/\d+/data/data/data/name|"
                 r"samples/\d+/data/data/tag|samples/\d+/tag|samples/\d+/data/tag|tracks/\d+/.*|tag|sample_mappings/\d+/data/kind/.*|sample_mappings/\d+/data/name|sample_mappings/\d+/data/loaded_from/.*"
                 r")$")


def dec(v):
    out = []
    if len(v) == 1: out.append("u8=%d" % v[0])
    if len(v) == 2: out.append("u16=%d" % struct.unpack("<H", v)[0])
    if len(v) == 4:
        out.append("u32=%d" % struct.unpack("<I", v)[0]); out.append("f32=%g" % struct.unpack("<f", v)[0])
    if v and all(32 <= x < 127 for x in v): out.append("txt=" + v.decode())
    return " ".join(out) if out else "hex=" + v[:24].hex()


fam_copies = collections.defaultdict(set); fam_keys = collections.Counter(); fam_vals = collections.defaultdict(collections.Counter)
for copy in sys.argv[1:]:
    name = os.path.basename(copy.rstrip("/"))
    db = Rdict(copy, options=Options(raw_mode=True), access_type=AccessType.read_only())
    for k, v in db.items():
        ks = k.decode("utf-8", "replace")
        if not FAM.match(ks):
            continue
        g = re.sub(r"\d+", "N", ks)
        fam_copies[g].add(name); fam_keys[g] += 1
        fam_vals[g][dec(v)] += 1
    db.close()
for g in sorted(fam_keys):
    vals = fam_vals[g]
    top = ", ".join(f"{a} x{b}" for a, b in vals.most_common(6))
    print(f"{g}\n    copies {len(fam_copies[g])} keys {fam_keys[g]} distinct {len(vals)}: {top}")
