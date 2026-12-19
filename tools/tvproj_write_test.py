"""Write test: add kick trigs to a COPY of a Tonverk project (never the card's folder).

Usage: vendor/rocksdb/.venv/bin/python tools/tvproj_write_test.py <copy dir> <steps 1-16 ...>
Adds note events (pitch 60 = subtrack 1, track defaults for velocity and length) to
sequence 00000, with the key layout read from DELICATE PLAIN (2026-11-01):
  events/<id 10>/... (EventV1 > EventDataV1 > Note > NoteV2), schedule u32 LE ticks,
  group u16 LE = zero-based step, and the tick index ticks/<tick 10>/data/events/<id>.
120 ticks per step. Writes with format_version 5, XXH3, Snappy, like RocksDB 8.1.1 on the Tonverk.
"""
import sys, struct
from pathlib import Path
from rocksdict import Rdict, Options, BlockBasedOptions, ChecksumType, DBCompressionType, FlushOptions

copy = Path(sys.argv[1]); steps = [int(s) for s in sys.argv[2:]]
o = Options(raw_mode=True)
t = BlockBasedOptions(); t.set_format_version(5); t.set_checksum_type(ChecksumType.xxh3())
o.set_block_based_table_factory(t); o.set_compression_type(DBCompressionType.snappy())
db = Rdict(str(copy), options=o)
P = b"/project/data/sequences/00000/data/"
ids = [int(k[len(P) + 7:].split(b"/")[0]) for k in db.keys(from_key=P + b"events/") if k.startswith(P + b"events/") and len(k) > len(P) + 7]
nxt = max(ids, default=-1) + 1
used = {int.from_bytes(db[k], "little") for k in db.keys(from_key=P + b"events/") if k.startswith(P + b"events/") and k.endswith(b"/data/schedule")}
for st in steps:
    tick = (st - 1) * 120
    if tick in used: print("step", st, "already has a trig, skipped"); continue
    e = P + b"events/%010d/" % nxt
    D = e + b"data/data/data/data/data/"
    for k, v in [(D + b"duration/none", b""), (D + b"pitch/some", bytes([60])), (D + b"velocity/none", b""),
                 (e + b"data/data/data/data/tag", b"NoteV2"), (e + b"data/data/data/tag", b"Note"),
                 (e + b"data/data/tag", b"EventDataV1"), (e + b"data/group/some", struct.pack("<H", st - 1)),
                 (e + b"data/schedule", struct.pack("<I", tick)), (e + b"tag", b"EventV1"),
                 (P + b"ticks/%010d/data/events" % tick, b""), (P + b"ticks/%010d/data/events/%010d" % (tick, nxt), b""),
                 (P + b"ticks/%010d/tag" % tick, b"TickV1")]:
        db[k] = v
    print("step", st, "tick", tick, "event", nxt); nxt += 1
db.flush(); db.close()
cfg = copy / "rocksdict-config.json"
if cfg.exists(): cfg.unlink()
