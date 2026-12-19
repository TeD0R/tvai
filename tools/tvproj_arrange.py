"""Stage 2 of "Sound first, then arrange" (docs/arrangement-plan.md), fallback layout: one pattern per section.

    vendor/rocksdb/.venv/bin/python tools/tvproj_arrange.py <device save copy> <spec.toml> <new folder>

The source is a LOCAL backup of the sound sheet (`tvai project --stage sound`) after the user shaped the sounds
on the device and pressed SAVE. Its A01 holds the sounds. For every pattern of the spec this tool:

- copies A01's kit, all 16 tracks, buses and sends, exactly as saved (kit n belongs to pattern n);
- copies A01's pattern settings (BPM, swing, CHANGE, page mode, as the user left them), then sets the length
  from the spec (`steps`), and `change` only where the spec pattern names one;
- empties tracks 1 to 8 and fills each track the spec plays in that section. With `--trigs sheet` (the
  default), a section track whose spec trigs and length equal the ones the sheet was built from
  (tvproj_build.sound_spec) takes the user's saved A01 track as it is: trigs, velocities, p-locks, conditions
  and track length, so pattern edits made on the device carry into every section that plays the full part.
  A section variant (a break rhythm, fewer hats) is the difference between its spec trigs and the sheet's,
  applied to the user's saved A01 track (merge_variant): trigs it drops are deleted, trigs it adds are written,
  velocity changes move the user's velocity by the same amount; the user's own trigs, deletions, locks and
  micro timing stay. `sheet = false` on a pattern track entry, or `--trigs spec`, takes the spec's trigs only.
  A new sequence starts from the sheet's sequence of the same track, so the track's own settings carry over.

It never writes the spec's sound values (sample swaps, LEV, sends, named pages [src] [fltr] [amp] [lfo1] [lfo2],
insert FX [fx1] [fx2], a pattern's mix compressor) over the user's kit. A pattern track entry with
`override = true`, or `override = true` at the top of the spec, writes them; every value skipped or written is
listed. Named pages need a Single Player on that track in the saved kit. An insert FX of the machine already in
the slot keeps its other values; a different machine starts from an empty slot, as `tvai project` writes it.
Every named value written is read back. The plan file lists which section tracks came from the sheet and
which from the spec; the sheet itself stays in the source backup.

Song rows and trig conditions are not decoded yet (HANDOVER item 25), so the sections still play from a chain
(`<new folder>.plan.json`). Tweaks made after arranging are per pattern again; `tvai sync-track --only` copies
one part to the other patterns. The source folder is never written and the card is refused.
"""
import argparse
import json
import re
import shutil
import struct
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tvparams  # noqa: E402
from tvproj import D, SINGLE_PLAYER, Project, clone_project, pack_ids, seq_id_for, unpack_event, unpack_ids  # noqa: E402
from tvproj_build import NAMED_PAGES, parse_trigs, pattern_index, sound_spec, validate, vel_byte  # noqa: E402

SOUND_KEYS = ("sample", "lev", "snd1", "snd2", "snd3")
NAMED_KEYS = NAMED_PAGES + ("fx1", "fx2")


def describe_named(named):
    """'amp.dec 40 fx1 dirtshaper(drv 20)' for the report."""
    out = []
    for k, v in named.items():
        if k in NAMED_PAGES:
            out += [f"{k}.{x} {y}" for x, y in v.items()]
        else:
            vals = {x: y for x, y in v.items() if x != "machine"}
            out.append(f"{k} {v['machine']}" + (f"({', '.join(f'{x} {y}' for x, y in vals.items())})" if vals else ""))
    return " ".join(out)


def write_named_over(p, i, n, named, unchecked, where):
    """Named pages and insert FX over the user's saved kit i, track n, then read them back by name."""
    pages = [k for k in NAMED_PAGES if k in named]
    if pages and int(p.node_params(i, n * 100 + 4).get(0, -1)) != SINGLE_PLAYER:
        raise SystemExit(f"tvproj_arrange: {where}: [{pages[0]}] needs a Single Player on T{n} in the saved kit")
    for page in pages:
        p.set_single(i, n, page, named[page], unchecked=unchecked)
    for slot in (1, 2):
        if f"fx{slot}" not in named:
            continue
        fx = dict(named[f"fx{slot}"])
        machine = fx.pop("machine")
        node = n * 100 + 4 + slot
        if int(p.node_params(i, node).get(0, 0)) != tvparams.FX_IDS[machine]:
            for k in list(p.keys(D + b"kits/%05d/data/presets/%05d/" % (i, node))):
                del p.db[k]  # another machine's values would mean something else to this one
        p.set_insert_fx(i, n, slot, machine, fx, unchecked=unchecked)
    got = p.read_named(i, n)
    for page in pages:
        for k, v in named[page].items():
            scale = tvparams.single_key(page, k)[1]
            if got["single"].get(f"{page}.{k}") != tvparams.decode(scale, tvparams.encode(scale, v)):
                raise SystemExit(f"tvproj_arrange: read-back: {where} {page}.{k} reads {got['single'].get(f'{page}.{k}')}")
    for slot in (1, 2):
        if f"fx{slot}" in named:
            fx = dict(named[f"fx{slot}"])
            machine = fx.pop("machine")
            name, vals = got[f"fx{slot}"]
            want = {k: tvparams.decode(tvparams.fx_key(machine, k)[1], tvparams.encode(tvparams.fx_key(machine, k)[1], v))
                    for k, v in fx.items()}
            if name != machine or any(vals.get(k) != v for k, v in want.items()):
                raise SystemExit(f"tvproj_arrange: read-back: {where} fx{slot} reads {name} {vals}")


def sheet_problems(p, spec):
    """Why this folder is not a sound sheet the spec can arrange, or [] if it is."""
    out = []
    if p.get("/project/data/patterns/00000/tag") is None:
        out.append("no pattern A01")
    for i in range(1, 128):
        if p.get(D + b"kits/%05d/tag" % i) is None:
            out.append(f"kit {i} is missing; device saves hold all 128 kits, so this is not a device save")
            break
    return out


def has_trigs(p, pattern):
    return any(any(True for _ in p.keys(D + b"sequences/%05d/data/events/" % seq_id_for(pattern, t)))
               for t in range(1, 17))


def trig_shape(t, entry, steps):
    """What a track plays in one pattern of the spec: sorted (step, note, velocity byte) and the track length."""
    return sorted(parse_trigs(entry.get("trigs", ""), t.get("note", 60), vel_byte(t))), entry.get("length", steps)


def seq_prefix(sid):
    return b"/project/data/sequences/%05d/" % sid


DEVICE_VEL = 201  # the device's default velocity byte (VEL 100)
VEL_LOCK = b"data/plock_velocity/some/data/value/data/data"  # float, byte / 255 (DECODE TEST B10)


def vel_lock(p, sid, eid, step):
    """Key of the velocity lock that plays for this trig, or None. The device stores a VEL edit as a lock on the
    step (group_modifiers, seen in GEOLOGIC SOUFFLE); an event lock is checked first (which wins is not tested)."""
    P = seq_prefix(sid) + b"data/"
    for k in (P + b"event_modifiers/%010d/" % eid + VEL_LOCK, P + b"group_modifiers/%05d/" % (step - 1) + VEL_LOCK):
        if k in p.db:
            return k
    return None


def track_events(p, sid):
    """{event id: (step, pitch, velocity byte as it plays, tick)} of one sequence. Velocity: the trig's lock, else
    the event byte, else the track's default velocity."""
    P = seq_prefix(sid) + b"data/"
    dv, dn = p.get(P + b"default_velocity"), p.get(P + b"default_note")
    out = {}
    if getattr(p, "packed", False):
        # OS 1.5.0: one packed value per event. Velocity locks live in packed event_modifiers, which are not
        # decoded, so the velocity is the event's own byte, else the track default (docs/findings.md 2026-12-11).
        for k in p.keys(P + b"events/"):
            m = re.match(rb".*/events/(\d{10})$", k)
            if m:
                step, pitch, vel, tick = unpack_event(p.db[k])
                out[int(m[1])] = (step, pitch, vel if vel is not None else (dv or bytes([DEVICE_VEL]))[0], tick)
        return out
    for k in p.keys(P + b"events/"):
        m = re.match(rb".*/events/(\d{10})/data/schedule$", k)
        if not m:
            continue
        eid, tick = int(m[1]), struct.unpack("<I", p.db[k])[0]
        e = P + b"events/%010d/data/" % eid
        g = p.get(e + b"group/some")
        step = struct.unpack("<H", g)[0] + 1 if g else round(tick / 120) + 1
        pitch = p.get(e + b"data/data/data/data/pitch/some") or dn or bytes([60])
        lock = vel_lock(p, sid, eid, step)
        if lock:
            vel = round(struct.unpack("<f", p.db[lock])[0] * 255)
        else:
            vel = (p.get(e + b"data/data/data/data/velocity/some") or dv or bytes([DEVICE_VEL]))[0]
        out[eid] = (step, pitch[0], vel, tick)
    return out


def delete_event(p, sid, eid, tick):
    """Remove one event, its own modifiers and its tick entry (the tick too when no other event sits on it)."""
    P = seq_prefix(sid) + b"data/"
    if getattr(p, "packed", False):
        # OS 1.5.0: the event and its modifiers are single keys; the tick is a packed id list. The device itself
        # leaves empty ticks (`02 00`) behind, so an emptied tick stays, as on the device.
        for k in (P + b"events/%010d" % eid, P + b"event_modifiers/%010d" % eid):
            if k in p.db:
                del p.db[k]
        t = P + b"ticks/%010d" % tick
        ids = unpack_ids(p.db[t])
        if eid not in ids:
            raise SystemExit(f"tvproj_arrange: event {eid} is not in its tick {tick} (sequence {sid})")
        p.db[t] = pack_ids([x for x in ids if x != eid])
        return
    for pre in (P + b"events/%010d/" % eid, P + b"event_modifiers/%010d/" % eid):
        for k in list(p.keys(pre)):
            del p.db[k]
    t = P + b"ticks/%010d/" % tick
    del p.db[t + b"data/events/%010d" % eid]
    if not any(True for _ in p.keys(t + b"data/events/")):
        for k in list(p.keys(t)):
            del p.db[k]


def drop_orphan_modifiers(p, sid):
    """Delete event_modifiers entries that are orphaned (their event is gone) or empty (every field `none`, no
    node_plocks value). CHARGING GREATCOAT T5 holds both kinds from the device. Once a drop removed every trig
    with a real lock, only those shapes were left, no device sequence holds them alone, and tvproj_check failed
    (2026-12-11). Both carry no lock, so deleting them changes nothing that plays. The empty containers stay:
    the device writes them on every sequence. Used by tvproj_arrange_pattern and merge_variant."""
    base = seq_prefix(sid) + b"data/"
    if getattr(p, "packed", False):
        # OS 1.5.0: modifiers are packed and not decoded, so only orphans go (never a modifier of a live event).
        have = {m[1] for k in p.keys(base + b"events/") if (m := re.match(rb".*/events/(\d{10})$", k))}
        for k in list(p.keys(base + b"event_modifiers/")):
            m = re.match(rb".*/event_modifiers/(\d{10})$", k)
            if m and m[1] not in have:
                del p.db[k]
        return
    have = {m[1] for k in p.keys(base + b"events/") if (m := re.match(rb".*/events/(\d{10})/tag$", k))}
    entries = {}
    for k in p.keys(base + b"event_modifiers/"):
        m = re.match(rb".*/event_modifiers/(\d{10})/(.*)$", k)
        if m:
            entries.setdefault(m[1], []).append((k, m[2]))
    for eid, keys in entries.items():
        empty = all(rest == b"tag" or rest.endswith(b"/none") or rest == b"data/plocks_by_destination"
                    or re.fullmatch(rb"data/plocks_by_destination/\d+/(tag|data/node_plocks)", rest)
                    for _, rest in keys)
        if eid not in have or empty:
            for k, _ in keys:
                del p.db[k]


def set_playing_vel(p, i, n, eid, step, vel):
    """Set the velocity a trig plays at: in its lock when the user locked it, else in the event byte."""
    lock = vel_lock(p, seq_id_for(i, n), eid, step)
    if lock:
        p.db[lock] = struct.pack("<f", vel / 255)
    else:
        p.set_velocity(i, n, eid, vel)


def merge_variant(p, i, n, sheet, variant, length):
    """Apply the spec's difference between the sheet's part and this section's variant to the user's saved A01
    track, already copied into pattern i, track n. A three-way merge keyed by (step, note):

    - a trig the variant drops is deleted, if the user still has it;
    - a trig the variant adds is written with the spec's velocity, unless the user already has that trig;
    - a trig both keep at a different velocity moves by the spec's difference from the user's velocity
      (VEL 120 -> 100 in the spec on a trig the user set to 110 gives 90), in the user's lock if there is one;
    - every other trig stays as the user left it: their own trigs, deletions, locks, conditions, micro timing;
    - the length is the variant's where it differs from the sheet's, else the user's.

    A sheet trig and a user trig on the same step pair up by note; one left over on each side pair up anyway,
    so a note the user changed on a step still counts as the same trig. Step locks (group_modifiers) of a
    step whose last trig is deleted go with it. Returns what changed, for the plan file.
    sheet and variant: ([(step, note, velocity byte or None)], length)."""
    sid = seq_id_for(i, n)
    base = {(s, nt): v for s, nt, v in sheet[0]}
    want = {(s, nt): v for s, nt, v in variant[0]}
    user = track_events(p, sid)
    pair, used = {}, set()
    for key in sorted(base):
        eid = next((e for e, u in sorted(user.items()) if e not in used and u[:2] == key), None)
        if eid is not None:
            pair[key] = eid
            used.add(eid)
    for s in sorted({k[0] for k in base}):
        left_b = [k for k in base if k[0] == s and k not in pair]
        left_u = [e for e, u in user.items() if u[0] == s and e not in used]
        if len(left_b) == 1 and len(left_u) == 1:
            pair[left_b[0]] = left_u[0]
            used.add(left_u[0])
    out = {"removed": [], "added": [], "velocity": [], "user_kept": [], "user_deleted": []}
    cleared = set()
    for key in sorted(base):
        eid = pair.get(key)
        if key not in want:
            if eid is not None:
                delete_event(p, sid, eid, user[eid][3])
                cleared.add(user[eid][0])
                out["removed"].append(key)
        elif eid is None:
            out["user_deleted"].append(key)
        elif (want[key] or DEVICE_VEL) != (base[key] or DEVICE_VEL):
            vel = max(1, min(255, user[eid][2] + (want[key] or DEVICE_VEL) - (base[key] or DEVICE_VEL)))
            set_playing_vel(p, i, n, eid, user[eid][0], vel)
            out["velocity"].append((*key, vel))
    if out["removed"]:
        drop_orphan_modifiers(p, sid)
    left = track_events(p, sid)
    P = seq_prefix(sid) + b"data/"
    for s in sorted(cleared):
        if not any(u[0] == s for u in left.values()):
            for k in list(p.keys(P + b"group_modifiers/%05d/" % (s - 1))):
                del p.db[k]
    if variant[1] != sheet[1]:
        p.ensure_sequence(sid, p.pattern_bpm(i), variant[1])  # the sequence exists, so this sets the length only
    for key in sorted(k for k in want if k not in base):
        if any(e not in used and u[:2] == key for e, u in left.items()):
            continue
        eid = p.add_note(i, n, key[0], key[1], steps=variant[1])
        if want[key] is not None:
            p.set_velocity(i, n, eid, want[key])
        out["added"].append(key)
    out["user_kept"] = sorted(u[:2] for e, u in user.items() if e not in used)
    # Read back: every trig the variant drops is gone; every trig it plays is there unless the user deleted it.
    now = {u[:2] for u in track_events(p, sid).values()}
    stray = sorted(k for k in base if k not in want and k in now and k not in out["user_kept"])
    moved = {k for k, e in pair.items() if user[e][:2] != k}  # the user changed the note on this step
    missing = sorted(k for k in want if k not in now and k not in out["user_deleted"] and k not in moved)
    if stray or missing:
        raise SystemExit(f"tvproj_arrange: read-back: pattern {i} T{n} merge left {stray} and lost {missing}")
    return out


def arrange(src, spec, dest, trigs="sheet"):
    validate(spec)
    pats = spec.get("patterns", [])
    if not pats:
        raise SystemExit("spec: no patterns to arrange")
    every = bool(spec.get("override", False))
    report = {"written": [], "skipped": [], "trigs_from_sheet": [], "trigs_merged": {}, "trigs_from_spec": []}
    sheet = sound_spec(spec)[0]["patterns"][0]  # what the sound sheet was built with
    sheet_shape = {int(n): trig_shape(spec["tracks"][str(n)], e, sheet.get("steps", 16))
                   for n, e in sheet["tracks"].items()}
    d = clone_project(src, dest)
    with Project(d) as p:
        bad = sheet_problems(p, spec)
        if bad:
            raise SystemExit("tvproj_arrange: " + "; ".join(bad))
        # The user's saved A01 tracks, before anything is written (A01 is itself a target pattern).
        saved = {n: {k[len(seq_prefix(seq_id_for(0, n))):]: p.db[k] for k in p.keys(seq_prefix(seq_id_for(0, n)))}
                 for n in range(1, 9)}
        md0 = "/project/data/patterns/00000/data/metadata/data/"
        change0 = p.get(md0 + "change_quantization")
        sheet_seq = {t: (D + b"sequences/%05d/tag" % seq_id_for(0, t)) in p.db for t in range(1, 9)}
        replaced = [pat["id"] for pat in pats if pattern_index(pat["id"]) and has_trigs(p, pattern_index(pat["id"]))]
        if replaced:
            print(f"note: these patterns already held trigs in the save and are rebuilt from A01: {', '.join(replaced)}")

        # Every target pattern: A01's pattern tree and kit first, so the sheet's settings and sounds carry over.
        for pat in pats:
            i = pattern_index(pat["id"])
            if i:
                base = "/project/data/patterns/%05d" % i
                for k in list(p.keys(base.encode() + b"/")) + ([base.encode()] if base.encode() in p.db else []):
                    del p.db[k]
                p.ensure_pattern(i, steps=pat.get("steps", 16))  # copies pattern 0, keeps its BPM
                p.copy_kit(0, i)
            else:
                p.ensure_pattern(0, steps=pat.get("steps", 16))
            md = "/project/data/patterns/%05d/data/metadata/data/" % i
            if "change" in pat:
                p.set_pattern_meta(i, change=pat["change"], reset=None, page_mode=None)
            elif change0 is not None:
                p.put(md + "change_quantization", change0)

        def kit(i):
            pre = D + b"kits/%05d" % i
            return {k[len(pre):]: p.db[k] for k in p.keys(pre + b"/data/presets/")}
        kit0 = kit(0)  # the user's saved A01 kit, before any override

        for pat in pats:
            i = pattern_index(pat["id"])
            steps = pat.get("steps", 16)
            bpm = p.pattern_bpm(i)
            entries = {int(k): v for k, v in pat.get("tracks", {}).items()}
            for n in range(1, 9):
                sid = seq_id_for(i, n)
                p.clear_events(sid)
                length = entries.get(n, {}).get("length", steps)
                if (D + b"sequences/%05d/tag" % sid) in p.db or n in entries:
                    p.ensure_sequence(sid, bpm, length, template=seq_id_for(0, n) if sheet_seq[n] else 0)
            for n, pt in sorted(entries.items()):
                t = spec["tracks"][str(n)]
                length = pt.get("length", steps)
                if trigs == "sheet" and saved[n] and n in sheet_shape and pt.get("sheet", True):
                    sid = seq_id_for(i, n)
                    for k in list(p.keys(seq_prefix(sid))):
                        del p.db[k]
                    for rest, v in saved[n].items():
                        p.db[seq_prefix(sid) + rest] = v
                    shape = trig_shape(t, pt, steps)
                    if shape == sheet_shape[n]:
                        report["trigs_from_sheet"].append(f"{pat['id']} T{n}")
                    else:
                        m = merge_variant(p, i, n, sheet_shape[n], shape, length)
                        report["trigs_merged"][f"{pat['id']} T{n}"] = {k: [list(x) for x in v] for k, v in m.items() if v}
                else:
                    for step, note, vel in parse_trigs(pt.get("trigs", ""), t.get("note", 60), vel_byte(t)):
                        eid = p.add_note(i, n, step, note, steps=length)
                        if vel is not None:
                            p.set_velocity(i, n, eid, vel)
                    report["trigs_from_spec"].append(f"{pat['id']} T{n}")
                sound = {k: pt[k] for k in SOUND_KEYS if k in pt}
                named = {k: pt[k] for k in NAMED_KEYS if k in pt}
                if not sound and not named:
                    continue
                where = " ".join([f"{pat['id']} T{n}"] + [f"{k.upper()} {v}" for k, v in sound.items()] +
                                 ([describe_named(named)] if named else []))
                if every or pt.get("override", False):
                    if "sample" in sound:
                        p.set_machine(i, n, SINGLE_PLAYER, p.add_sample(sound["sample"]))
                    sends = {k: pt[f"snd{k}"] for k in (1, 2, 3) if f"snd{k}" in pt}
                    p.set_fx_page(i, n, lev=pt.get("lev"), sends=sends)
                    if named:
                        write_named_over(p, i, n, named, spec.get("unchecked", False), where)
                    report["written"].append(where)
                else:
                    report["skipped"].append(where)
            if isinstance(pat.get("mix_compressor"), dict):
                where = f"{pat['id']} mix compressor"
                if every:
                    p.set_compressor(i, "mix", pat["mix_compressor"])
                    report["written"].append(where)
                else:
                    report["skipped"].append(where)

        # Read back: every target kit equals the saved A01 kit except in the nodes an override wrote.
        allowed = {}  # pattern id -> kit nodes an override wrote (track nodes X04 to X07, mix compressor 1604)
        for w in report["written"]:
            pid, what = w.split()[:2]
            nodes = {1604} if what == "mix" else {int(what[1:]) * 100 + x for x in (4, 5, 6, 7)}
            allowed.setdefault(pid, set()).update(nodes)
        for pat in pats:
            ki = kit(pattern_index(pat["id"]))
            diff = {int(re.match(rb"/data/presets/(\d{5})", k)[1]) for k in set(ki) | set(kit0)
                    if ki.get(k) != kit0.get(k)}
            stray = diff - allowed.get(pat["id"], set())
            if stray:
                raise SystemExit(f"tvproj_arrange: read-back: kit of {pat['id']} differs from A01's kit "
                                 f"in nodes {sorted(stray)}")

    plan = {"name": spec["name"], "stage": "arranged", "source": str(src), "chain": spec.get("chain", []),
            "patterns": [{k: pat[k] for k in ("id", "label", "bars") if k in pat} for pat in pats], **report}
    Path(str(d) + ".plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False) + "\n")
    return d, report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="LOCAL backup of the saved sound sheet (never the card)")
    ap.add_argument("spec", help="the song spec (docs/project-spec.md)")
    ap.add_argument("dest", help="new local folder (must not exist)")
    ap.add_argument("--trigs", choices=("sheet", "spec"), default="sheet",
                    help="sheet (default): a section track that plays the full part takes the saved A01 track; "
                         "spec: always the spec's trigs")
    a = ap.parse_args()
    for path in (a.src, a.dest):
        if str(Path(path).resolve()).startswith("/run/media"):
            raise SystemExit("tvproj_arrange: refusing a path on the card; work on local copies")
    spec = tomllib.loads(Path(a.spec).read_text())
    if Path(a.dest).exists():
        raise SystemExit(f"tvproj_arrange: {a.dest} exists; refusing to overwrite")
    try:
        d, report = arrange(a.src, spec, a.dest, a.trigs)
    except BaseException:
        if Path(a.dest).exists():
            shutil.rmtree(a.dest)  # never leave a half-written copy behind
        raise
    n = len(spec["patterns"])
    print(f"written {d}: {n} patterns, each with A01's kit; {len(report['trigs_from_sheet'])} section tracks "
          f"as your saved A01, {len(report['trigs_merged'])} variants applied to your saved A01, "
          f"{len(report['trigs_from_spec'])} from the spec")
    for where, m in report["trigs_merged"].items():
        parts = [f"{len(v)} {k.replace('_', ' ')}" for k, v in m.items()]
        print(f"  {where}: " + (", ".join(parts) if parts else "no change"))
    for w in report["written"]:
        print("  override written:", w)
    if report["skipped"]:
        print(f"  {len(report['skipped'])} per-section sound values kept from your kit "
              "(add override = true to write them):")
        for w in report["skipped"]:
            print("   ", w)


if __name__ == "__main__":
    main()
