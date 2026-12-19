"""Print every stored key and value that the device test rows B1 to B18 touch (docs/device-tests.md, part B).

Usage:
  vendor/rocksdb/.venv/bin/python tools/decode_test_readback.py <copy>
  vendor/rocksdb/.venv/bin/python tools/decode_test_readback.py <copy> --diff <other copy>

<copy> is a COPY of a project folder (a backup), never the card. Each copy is copied again to a temporary folder and
opened read only, so RocksDB never writes to the source. Paths under /run/media are refused.

Rows and what they print (kit 0 unless stated; node = track x 100 + suffix; pattern A01 = 0, A02 = 1):
  B1   node 104 indices 30 to 36 (AMP)            B2   node 104 indices 9 to 14 (SRC: STRT and END)
  B3   node 104 indices 39 to 47 (LFO 1), all of nodes 101 and 102
  B4   node 204 indices 171 to 232 (Subtracks voice 0, version 40 layout), plus signal_flow_version
  B5   node 204 indices outside 171 to 666 (8 voices x 62), other kit 0 keys that mention node 204 or choke
  B6   nodes X05 and X06 for tracks 1 to 8 (index 0, the machine id, first)
  B7   nodes 504, 604, 704 (all indices), all wavetables/ keys
  B8   nodes 1304, 1404, 1504 (all indices)
  B9 to B13 (one group): every event of sequence 0 (pattern A01, track 1), its p-locks, and the non-event keys of
       sequence 0 (track defaults, used to read "none" values)
  B14 and B15 (one group): every event of sequence 2 (pattern A01, track 3), its p-locks, and its non-event keys
  B16  pattern A02 keys (not tracks' speed or mute keys), and non-event keys of sequences 16 to 31
  B17  SPEED: bpm_mode keys of every track of pattern A02
  B18  mute keys: project level (track mute and solo, mute mode) and pattern A02 track mute keys

Event lines: the schedule key gives the tick, the step by tick // 120 + 1, the stored group (step - 1) and the micro
timing (tick minus group x 120, signed). Velocity is the byte; the screen shows byte x 127 / 255 (docs/data). A key
that is "none" prints the track default it falls back to. Parameter lines print the float32 raw, raw x 127 and
raw x 12000 (sample positions use a 1/12000 grid). The parameter type tags (data/tag = Value, tag =
PresetParameterValueV1) and event type tags are not printed.

Labels are stable across copies (event ids differ between projects, so events are labelled by tick and pitch), which
is what --diff matches on. Rows with no keys print "absent". The device saves only changed values: a parameter with no key is at its default.
"""
import bisect
import os
import re
import shutil
import struct
import sys
import tempfile

from rocksdict import AccessType, Options, Rdict

P = b"/project/data/"
NONE_MARK = "none"


class Copy:
    """A copy of a project, read into memory once. Keys are sorted so that prefixes can be walked by bisect."""

    def __init__(self, path):
        real = os.path.realpath(path)
        if "/run/media" in real:
            sys.exit(f"refusing to read {path}: it is under /run/media (the card). Use a backup copy.")
        tmp = tempfile.mkdtemp()
        try:
            shutil.copytree(path, tmp + "/p")
            db = Rdict(tmp + "/p", options=Options(raw_mode=True), access_type=AccessType.read_only())
            self.d = {k: v for k, v in db.items() if k.startswith(P)}
            db.close()
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.keys = sorted(self.d)

    def get(self, key):
        return self.d.get(key)

    def under(self, prefix):
        i = bisect.bisect_left(self.keys, prefix)
        while i < len(self.keys) and self.keys[i].startswith(prefix):
            yield self.keys[i]
            i += 1


class E:
    """One printed line: a label (stable across copies), the raw stored bytes (None = absent) and its text."""

    def __init__(self, label, raw, text=None, idx=None):
        self.label = label
        self.idx = idx
        self.raw = raw
        self.text = text if text is not None else describe(raw)

    def shown(self):
        return self.text if self.raw is not None else "absent (not stored: default, or key missing)"


def describe(raw):
    """Generic decode of a stored value: text for printable tags, numbers for 1, 2 and 4 bytes, hex otherwise."""
    if raw is None:
        return "absent"
    if len(raw) == 0:
        return "empty"
    if len(raw) >= 3 and all(32 <= c < 127 for c in raw):
        return "text " + repr(raw.decode())
    if len(raw) == 4:
        return f"u32 {struct.unpack('<I', raw)[0]} f32 {struct.unpack('<f', raw)[0]:.8g}"
    if len(raw) == 2:
        return f"u16 {struct.unpack('<H', raw)[0]}"
    if len(raw) == 1:
        return f"u8 {raw[0]}"
    return f"hex {raw[:32].hex()}" + (f" ({len(raw)} bytes)" if len(raw) > 32 else "")


def float_text(raw):
    """A parameter float: raw, raw x 127 (screen scale for most values) and raw x 12000 (sample grid)."""
    v = struct.unpack("<f", raw)[0]
    return f"raw {v:.8g}  x127 {v * 127:.2f}  x12000 {v * 12000:.1f}"


def param_key(kit, node, idx):
    return P + b"kits/%05d/data/presets/%05d/data/parameters/%05d/data/data" % (kit, node, idx)


def node_has_params(pr, kit, node):
    base = P + b"kits/%05d/data/presets/%05d/" % (kit, node)
    return any(True for _ in pr.under(base))


def param_entries(pr, kit, node, indices=None):
    """Entries for one kit node. indices=None prints every stored index; a range prints absent for missing ones."""
    base = P + b"kits/%05d/data/presets/%05d/data/parameters/" % (kit, node)
    present = {}
    for k in pr.under(base):
        m = re.fullmatch(rb"(\d+)/data/data", k[len(base):])
        if m:
            present[int(m[1])] = pr.get(k)
    if not present and not node_has_params(pr, kit, node):
        return [E(f"kit{kit} n{node} node", None)]
    out = []
    wanted = sorted(present) if indices is None else indices
    for idx in wanted:
        raw = present.get(idx)
        label = f"kit{kit} n{node} p{idx:03d}"
        if raw is None:
            out.append(E(label, None, idx=idx))
        elif len(raw) == 4:
            out.append(E(label, raw, float_text(raw), idx=idx))
        else:
            out.append(E(label, raw, idx=idx))
    return out


def event_ids(pr, sid):
    """Event ids of a sequence in tick order, with their schedule, so that chords keep a stable order."""
    pre = P + b"sequences/%05d/data/events/" % sid
    ids = set()
    for k in pr.under(pre):
        m = re.match(rb"(\d{10})/data/schedule$", k[len(pre):])
        if m:
            ids.add(m[1])
    rows = []
    for e in ids:
        raw = pr.get(pre + e + b"/data/schedule")
        rows.append((struct.unpack("<I", raw)[0] if raw and len(raw) == 4 else -1, e))
    return sorted(rows)


def seq_defaults(pr, sid):
    base = P + b"sequences/%05d/data/" % sid
    vel = pr.get(base + b"default_velocity")
    dur = pr.get(base + b"default_note_duration")
    return (vel[0] if vel else None), (struct.unpack("<I", dur)[0] if dur and len(dur) == 4 else None)


def event_entries(pr, sid):
    """Every event of a sequence: schedule, group, note, velocity, length, kind, p-locks and other lock keys."""
    out = []
    pre = P + b"sequences/%05d/data/events/" % sid
    mod_pre = P + b"sequences/%05d/data/event_modifiers/" % sid
    dvel, ddur = seq_defaults(pr, sid)
    seen = {}
    ev_ids = set()
    for sched, e in event_ids(pr, sid):
        ev_ids.add(e)
        base = pre + e + b"/"
        group_raw = pr.get(base + b"data/group/some")
        group = struct.unpack("<H", group_raw)[0] if group_raw and len(group_raw) == 2 else None
        pitch = None
        vel = dur = kind = dur_key = None
        vel_none = dur_none = False
        for k in pr.under(base):
            rest = k[len(base):]
            if rest.endswith(b"/pitch/some"):
                pitch = pr.get(k)[0]
            elif rest.endswith(b"/velocity/some"):
                vel = pr.get(k)[0]
            elif rest.endswith(b"/velocity/none"):
                vel_none = True
            elif rest.endswith(b"/duration/some"):
                dur_key = k
                dur = struct.unpack("<I", pr.get(k))[0]
            elif rest.endswith(b"/duration/none"):
                dur_none = True
            elif rest == b"data/data/data/tag":
                kind = pr.get(k).decode(errors="replace")
        n = (sched, -1 if pitch is None else pitch)
        seen[n] = seen.get(n, 0) + 1
        lab = f"s{sid} t{sched} n{pitch if pitch is not None else '-'}" + (f" #{seen[n]}" if seen[n] > 1 else "")
        if group is not None:
            step_floor = sched // 120 + 1
            micro = sched - group * 120
            sched_text = (f"tick {sched}, step {step_floor} (tick // 120 + 1), stored group {group} "
                          f"(step {group + 1}), micro {micro:+d} ticks")
        else:
            sched_text = f"tick {sched}, step {sched // 120 + 1} (tick // 120 + 1), no group key"
        out.append(E(lab + " schedule", pr.get(base + b"data/schedule"), sched_text))
        if group_raw is not None:
            out.append(E(lab + " group/some", group_raw, f"step index {group}"))
        if pitch is not None:
            out.append(E(lab + " pitch/some", bytes([pitch]), f"note {pitch}"))
        if vel is not None:
            out.append(E(lab + " velocity/some", bytes([vel]),
                         f"byte {vel} (screen {vel * 127 / 255:.1f} at byte x 127 / 255)"))
        elif vel_none:
            out.append(E(lab + " velocity/none", b"", f"none (track default byte {dvel})"))
        if dur is not None:
            out.append(E(lab + " duration/some", pr.get(dur_key), f"{dur} ticks ({dur / 120:g} steps)"))
        elif dur_none:
            out.append(E(lab + " duration/none", b"",
                         f"none (track default {ddur} ticks, {ddur / 120 if ddur else 0:g} steps)"))
        if kind is not None:
            out.append(E(lab + " kind", pr.get(base + b"data/data/data/tag"), f"kind {kind}"))
        out.extend(mod_entries(pr, sid, e, lab, mod_pre))
    orphans = set()
    for k in pr.under(mod_pre):
        m = re.match(rb"(\d{10})/", k[len(mod_pre):])
        if m and m[1] not in ev_ids:
            orphans.add(m[1])
    for e in sorted(orphans):
        for k in pr.under(mod_pre + e + b"/"):
            if pr.get(k):
                out.append(E(f"s{sid} orphan modifier {e.decode()} {k[len(mod_pre) + 11:].decode(errors='replace')}",
                             pr.get(k)))
    return out, ev_ids


def mod_entries(pr, sid, e, lab, mod_pre):
    """P-locks and other lock keys of one event: node, parameter index, value, unlock condition."""
    out = []
    base = mod_pre + e + b"/data/"
    pl = re.compile(rb"plocks_by_destination/(\d{5})/data/node_plocks/(\d{5})/data/value/data/data$")
    unlock = {}
    for k in pr.under(base):
        rest = k[len(base):]
        m = re.match(rb"plocks_by_destination/(\d{5})/data/node_plocks/(\d{5})/data/unlock_condition/data/tag$", rest)
        if m:
            unlock[(int(m[1]), int(m[2]))] = pr.get(k).decode(errors="replace")
    for k in pr.under(base):
        rest = k[len(base):]
        if rest.startswith(b"plocks_by_destination/"):
            m = pl.match(rest)
            if m and pr.get(k):
                node, idx = int(m[1]), int(m[2])
                raw = pr.get(k)
                tail = f"node {node} idx {idx} = " + (float_text(raw) if len(raw) == 4 else describe(raw))
                if (node, idx) in unlock:
                    tail += f"; unlock {unlock[(node, idx)]}"
                out.append(E(f"{lab} plock n{node} p{idx:03d}", raw, tail))
        elif rest.endswith(b"/none") or not pr.get(k) or rest.endswith(b"/tag") or rest.endswith(b"/data/tag"):
            continue  # "none" means no lock; "tag" keys are type names (ParameterLockDataV1 and similar)
        else:
            m = re.match(rb"(plock_\w+)/some/data/value/data/data$", rest)
            if m and len(pr.get(k)) == 4:
                name = m[1].decode()
                cond = pr.get(base + rest[: -len(b"/data/value/data/data")] + b"/data/unlock_condition/data/tag")
                value = struct.unpack("<f", pr.get(k))[0]
                tail = f"{name} = raw {value:.8g}" + (f"; unlock {cond.decode()}" if cond else "")
                out.append(E(f"{lab} {name}", pr.get(k), tail))
            else:
                out.append(E(f"{lab} mod {rest.decode(errors='replace')}", pr.get(k)))
    return out


def seq_other(pr, sid, skip_ids=frozenset()):
    """Non-event keys of a sequence (defaults, groups, pitch, tick and event modifiers not in skip_ids)."""
    base = P + b"sequences/%05d/" % sid
    out = []
    for k in pr.under(base):
        rest = k[len(base):]
        if rest.startswith(b"data/events/") or rest.startswith(b"data/ticks/"):
            continue
        if rest.startswith(b"data/event_modifiers/"):
            if rest.split(b"/")[2] in skip_ids:
                continue
        out.append(E(f"s{sid} {rest.decode(errors='replace')}", pr.get(k)))
    return out


def b1(pr):
    return param_entries(pr, 0, 104, range(30, 37))


def b2(pr):
    return param_entries(pr, 0, 104, range(9, 15))


def b3(pr):
    return param_entries(pr, 0, 104, range(39, 48)) + param_entries(pr, 0, 101) + param_entries(pr, 0, 102)


def b4(pr):
    out = param_entries(pr, 0, 204, range(171, 233))
    sf = pr.get(P + b"signal_flow_version")
    out.append(E("signal_flow_version", sf, describe(sf) if sf else None))
    return out


def b5(pr):
    out = []
    out.extend(e for e in param_entries(pr, 0, 204) if e.idx is None or not (171 <= e.idx <= 666))
    for k in pr.under(P + b"kits/00000/"):
        if b"/presets/00204/" in k and b"/parameters/" not in k:
            out.append(E("kit0 " + k[len(P + b'kits/00000/'):].decode(errors="replace"), pr.get(k)))
        elif b"choke" in k.lower():
            out.append(E("kit0 " + k[len(P + b'kits/00000/'):].decode(errors="replace"), pr.get(k)))
    for k in pr.under(P):
        if b"choke" in k.lower() and not k.startswith(P + b"kits/00000/"):
            out.append(E("project " + k[len(P):].decode(errors="replace"), pr.get(k)))
    return out


def b6(pr):
    out = []
    for t in range(1, 9):
        for n in (t * 100 + 5, t * 100 + 6):
            out.extend(param_entries(pr, 0, n))
    return out


def b7(pr):
    out = []
    for n in (504, 604, 704):
        out.extend(param_entries(pr, 0, n))
    for k in pr.under(P + b"wavetables/"):
        out.append(E("wavetables " + k[len(P + b'wavetables/'):].decode(errors="replace"), pr.get(k)))
    if not out:
        out.append(E("wavetables", None))
    return out


def b8(pr):
    out = []
    for n in (1304, 1404, 1504):
        out.extend(param_entries(pr, 0, n))
    return out


def b9_13(pr):
    ev, _ = event_entries(pr, 0)
    return ev + seq_other(pr, 0, skip_ids=set(_))


def b14_15(pr):
    ev, ids = event_entries(pr, 2)
    return ev + seq_other(pr, 2, skip_ids=ids)


def pattern1_base():
    return P + b"patterns/00001/"


def b16(pr):
    out = []
    base = pattern1_base()
    for k in pr.under(base):
        rest = k[len(base):]
        if b"bpm_mode" in rest or b"mute" in rest or b"note_mutes" in rest:
            continue
        out.append(E("A02 " + rest.decode(errors="replace"), pr.get(k)))
    for s in range(16, 32):
        out.extend(seq_other(pr, s))
    return out


def b17(pr):
    out = []
    base = pattern1_base()
    for k in pr.under(base):
        rest = k[len(base):]
        if b"bpm_mode" in rest:
            out.append(E("A02 " + rest.decode(errors="replace"), pr.get(k)))
    return out


def b18(pr):
    out = []
    for k in pr.under(P):
        rest = k[len(P):]
        if rest.startswith(b"patterns/"):
            continue  # pattern mutes are listed below for A02 only
        if rest.startswith(b"sequences/") or rest.startswith(b"kits/"):
            continue
        if b"mute" in rest or b"solo" in rest:
            out.append(E("project " + rest.decode(errors="replace"), pr.get(k)))
    base = pattern1_base()
    for k in pr.under(base):
        rest = k[len(base):]
        if b"mute" in rest or b"solo" in rest:
            out.append(E("A02 " + rest.decode(errors="replace"), pr.get(k)))
    return out


# (rows covered, title, function)
ROWS = [
    ("B1", "T1 AMP: kit 0 node 104 indices 30 to 36", b1),
    ("B2", "T1 SRC: kit 0 node 104 indices 9 to 14 (STRT and END)", b2),
    ("B3", "T1 LFO 1: kit 0 node 104 indices 39 to 47, all of nodes 101 and 102", b3),
    ("B4", "T2 Subtracks voice 0: kit 0 node 204 indices 171 to 232, plus signal_flow_version", b4),
    ("B5", "T2 outside voice 0: node 204 indices outside 171 to 666, kit 0 keys mentioning node 204 or choke", b5),
    ("B6", "T1 to T8 insert FX: nodes X05 and X06, index 0 first", b6),
    ("B7", "T5, T6, T7: nodes 504, 604, 704 and all wavetables/ keys", b7),
    ("B8", "T13, T14, T15 sends: nodes 1304, 1404, 1504", b8),
    ("B9 to B13", "sequence 0 (pattern A01, track 1): every event and p-lock, and its non-event keys", b9_13),
    ("B14 and B15", "sequence 2 (pattern A01, track 3): every event and p-lock, and its non-event keys", b14_15),
    ("B16", "pattern A02 keys (not speed, not mutes) and non-event keys of sequences 16 to 31", b16),
    ("B17", "SPEED: bpm_mode of every track of pattern A02", b17),
    ("B18", "mutes and solos: project level and pattern A02", b18),
]


def run_rows(pr):
    """Yield (row label, title, entries) for every row."""
    for label, title, fn in ROWS:
        entries = fn(pr)
        if not entries:
            entries = [E(f"{label} (no keys under this row)", None)]
        yield label, title, entries


def main(argv):
    args = list(argv)
    other = None
    if "--diff" in args:
        i = args.index("--diff")
        if i + 1 >= len(args):
            sys.exit("usage: decode_test_readback.py <copy> [--diff <other copy>]")
        other = args[i + 1]
        del args[i:i + 2]
    if len(args) != 1:
        sys.exit("usage: decode_test_readback.py <copy> [--diff <other copy>]")
    A = Copy(args[0])
    print(f"copy A: {args[0]} ({len(A.d)} keys under /project/data/)")
    if other is None:
        for label, title, entries in run_rows(A):
            print(f"\n== {label}: {title}")
            present = 0
            for e in entries:
                if e.raw is not None:
                    present += 1
                print(f"  {e.label:<40} {e.shown()}")
            print(f"  -- {label}: {present} keys printed, {len(entries) - present} absent")
        return
    B = Copy(other)
    print(f"copy B: {other} ({len(B.d)} keys under /project/data/)")
    print("(--diff: only keys whose stored bytes differ between A and B, or that exist in one copy only)")
    for (label, title, ea), (_, _, eb) in zip(run_rows(A), run_rows(B)):
        mb = {e.label: e for e in eb}
        ma = {e.label: e for e in ea}
        lines = []
        for lab in list(ma) + [x for x in mb if x not in ma]:
            a = ma.get(lab)
            b = mb.get(lab)
            ra = a.raw if a else None
            rb = b.raw if b else None
            if ra != rb:
                lines.append(f"  {lab:<40} A: {a.shown() if a else 'absent'}  ->  B: {b.shown() if b else 'absent'}")
        print(f"\n== {label}: {title}")
        for line in lines:
            print(line)
        print(f"  -- {label}: {len(lines)} keys differ")


if __name__ == "__main__":
    main(sys.argv[1:])
