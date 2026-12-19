"""Copy one track's preset from one pattern to other patterns, in a NEW local copy of a project.

    vendor/rocksdb/.venv/bin/python tools/tvproj_sync.py <source copy> <new folder> --track 1 --from A03
        [--to A01 A02 ...] [--with-mix | --only fx1 ...]

Why: the Tonverk keeps a separate copy of every track's preset in each pattern (manual OS 1.4.1, section 9,
p. 33), so changing the kick in one pattern does not change it in the others. Shape the sound once on the
device, SAVE, back the project up, and run this to give every other pattern the same sound.

What is copied: every kit node of the track (node = track x 100 + 0 to 99) from the source pattern's kit
to each target pattern's kit (kit N belongs to pattern N; docs/tonverk-project-format.md). The target's
parameter values are deleted first, so every value equals the source, defaults included. Node shells
(a node's tag and empty parameter list, which the device writes for nodes at their defaults, for example
in the pattern that was active at SAVE) are kept, and the source's shells are added. That is the preset as the manual
defines it: SRC, FLTR, AMP, the two insert FX and MOD.

What stays per pattern unless --with-mix is given: the mix node (X07 on tracks 1 to 8, X06 on buses 9 to 12)
with LEV, ROUT and the send levels, because the manual keeps routing outside the preset and our specs set
LEV and sends per pattern. Trigs, sample locks and other p-locks live in the sequences and are never touched.

--only copies named parts and leaves the rest of each pattern's sound alone: src (machine, sample and its
SRC page), fx1 and fx2 (insert FX machine and settings; FX pages 2 and 3, manual 12.9 and 12.10), lfo
(LFO 1 and 2), mix. On buses 9 to 12: fx1, fx2, mix. FLTR and AMP are not decoded as separate nodes yet.

Sample references are pool ids (Single Player) or mapping ids (Subtracks, Multi Player). Both are per
project, so a copied id means the same sound in every pattern.

The source folder is never written (it is cloned first) and the card is refused.
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tvproj import D, Project, clone_project  # noqa: E402

BANKS = "ABCDEFGH"
MACHINES = {0: "Single Player", 1: "Multi Player", 2: "Subtracks"}


def pattern_index(pid):
    m = re.fullmatch(r"([A-H])(\d\d)", pid.upper())
    if not m or not 1 <= int(m[2]) <= 16:
        raise SystemExit(f"tvproj_sync: bad pattern id {pid!r} (A01 to H16)")
    return BANKS.index(m[1]) * 16 + int(m[2]) - 1


def pattern_name(i):
    return f"{BANKS[i // 16]}{i % 16 + 1:02d}"


def mix_node(track):
    return track * 100 + (7 if track <= 8 else 6)


# Decoded node suffixes (docs/tonverk-project-format.md). FLTR and AMP sit in the undecoded suffixes
# (00, 03, 08 to 15), so they can only be copied as part of the whole sound.
PARTS_AUDIO = {"lfo": [1, 2], "src": [4], "fx1": [5], "fx2": [6], "mix": [7]}
PARTS_BUS = {"fx1": [4], "fx2": [5], "mix": [6]}


def selected_nodes(track, only, with_mix):
    """Node ids to copy: the named parts only, or the whole track (without the mix node unless with_mix)."""
    if only:
        parts = PARTS_AUDIO if track <= 8 else PARTS_BUS
        bad = [x for x in only if x not in parts]
        if bad:
            raise SystemExit(f"tvproj_sync: --only {' '.join(bad)} is not a part of track {track} "
                             f"(choose from {', '.join(parts)})")
        return sorted({track * 100 + n for x in only for n in parts[x]})
    return [n for n in range(track * 100, track * 100 + 100) if with_mix or n != mix_node(track)]


def track_nodes(p, kit, track, nodes=None):
    """{key suffix after presets/: value} for the given nodes of the track (default all) in one kit."""
    out = {}
    for node in nodes if nodes is not None else range(track * 100, track * 100 + 100):
        base = D + b"kits/%05d/data/presets/" % kit
        pre = base + b"%05d" % node
        for k in p.keys(pre):
            if k == pre or k.startswith(pre + b"/"):
                out[k[len(base):]] = p.db[k]
    return out


def is_value(k):
    """A parameter key (.../parameters/<n>/...), as opposed to a node shell."""
    return b"/data/parameters/" in k


def values(nodes):
    return {k: v for k, v in nodes.items() if is_value(k)}


def param(nodes, node, index):
    import struct
    v = nodes.get(b"%05d/data/parameters/%05d/data/data" % (node, index))
    return None if v is None else struct.unpack("<f", v)[0]


def describe(p, nodes, track, samples, mappings):
    """One line: machine and sound of the track, from its SRC node (X04). Buses have FX there, not a sound."""
    if track > 8:
        return f"bus, {len(values(nodes))} parameter values"
    src = track * 100 + 4
    mach = param(nodes, src, 0)
    mach = 0 if mach is None else int(round(mach))
    snd = param(nodes, src, 168 if mach == 2 else 7)  # Subtracks drum set at 168 (tvproj.MAPPING_INDEX)
    name = MACHINES.get(mach, f"machine {mach}")
    if snd is None:
        return f"{name}, no sound"
    snd = int(round(snd))
    if mach == 0:
        path = samples.get(snd, f"pool id {snd} (missing)")
        return f"{name}, {path.rsplit('/', 1)[-1]}"
    return f"{name}, {mappings.get(snd, f'mapping {snd}')}"


def mapping_names(p):
    out = {}
    for k in p.keys(D + b"sample_mappings/"):
        m = re.match(rb".*/sample_mappings/(\d+)/data/name$", k)
        if m:
            out[int(m[1])] = p.db[k].decode(errors="replace")
    return out


def existing_patterns(p):
    return sorted({int(m[1]) for k in p.keys(D + b"patterns/")
                   for m in [re.match(rb".*/patterns/(\d+)/", k)] if m})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="LOCAL copy of a device-saved project (never the card)")
    ap.add_argument("dst", help="new local folder (must not exist)")
    ap.add_argument("--track", type=int, required=True, help="track 1 to 12")
    ap.add_argument("--from", dest="frm", required=True, help="source pattern, for example A03")
    ap.add_argument("--to", nargs="+", help="target patterns (default: every other pattern in the project)")
    ap.add_argument("--with-mix", action="store_true", help="also copy LEV, ROUT and send levels")
    ap.add_argument("--only", nargs="+", metavar="PART",
                    help="copy only these parts: src fx1 fx2 lfo mix on tracks 1 to 8; fx1 fx2 mix on buses")
    a = ap.parse_args()
    if a.only and a.with_mix:
        ap.error("--with-mix and --only exclude each other; add mix to --only instead")

    if not 1 <= a.track <= 12:
        raise SystemExit("tvproj_sync: --track must be 1 to 12 (sends and mix are not supported)")
    for path in (a.src, a.dst):
        if str(Path(path).resolve()).startswith("/run/media"):
            raise SystemExit("tvproj_sync: refusing a path on the card; work on local copies")
    src_i = pattern_index(a.frm)
    a.nodes = selected_nodes(a.track, a.only, a.with_mix)

    clone_project(a.src, a.dst)
    try:
        sync(a, src_i)
    except BaseException:
        shutil.rmtree(a.dst)  # never leave a half-written copy behind
        raise


def sync(a, src_i):
    with Project(a.dst) as p:
        p.legacy_only("sync-track")   # it reads and copies 1.4.x preset keys; a packed track reads as empty
        pats = existing_patterns(p)
        if src_i not in pats:
            raise SystemExit(f"tvproj_sync: {pattern_name(src_i)} is not a pattern in this project "
                             f"(have {', '.join(pattern_name(i) for i in pats)})")
        targets = [pattern_index(t) for t in a.to] if a.to else [i for i in pats if i != src_i]
        targets = [t for t in dict.fromkeys(targets) if t != src_i]
        missing = [pattern_name(t) for t in targets if t not in pats]
        if missing:
            raise SystemExit(f"tvproj_sync: not patterns in this project: {', '.join(missing)}")

        samples, mappings = p.samples(), mapping_names(p)
        source = track_nodes(p, src_i, a.track, a.nodes)
        if not source and not a.only:
            raise SystemExit(f"tvproj_sync: track {a.track} has no preset nodes in {pattern_name(src_i)}")
        what = (f"only {' '.join(a.only)}" if a.only else
                "mix included" if a.with_mix else "mix kept per pattern")
        if a.only and not values(source):
            what += "; at its defaults in the source, so the targets are reset to the defaults"
        print(f"T{a.track} from {pattern_name(src_i)}: "
              f"{describe(p, track_nodes(p, src_i, a.track), a.track, samples, mappings)} ({len(source)} keys, {what})")

        for t in targets:
            before = track_nodes(p, t, a.track, a.nodes)
            shown = describe(p, track_nodes(p, t, a.track), a.track, samples, mappings)
            base = D + b"kits/%05d/data/presets/" % t
            if p.get(D + b"kits/%05d/tag" % t) is None or p.get(base[:-1]) is None:
                raise SystemExit(f"tvproj_sync: kit of {pattern_name(t)} is missing; device projects have "
                                 "all 128 kits, so this copy is not a device save")
            for k in before:
                if is_value(k):  # node shells (tag, empty parameter list) stay as the device wrote them
                    del p.db[base + k]
            for k, v in source.items():
                p.put(base + k, v)
            status = "unchanged" if values(before) == values(source) else "replaced"
            print(f"  {pattern_name(t)}: {shown} -> {status}")

        # Read back inside the same handle: every target now equals the source.
        bad = [pattern_name(t) for t in targets if values(track_nodes(p, t, a.track, a.nodes)) != values(source)]
        if bad:
            raise SystemExit(f"tvproj_sync: read-back mismatch in {', '.join(bad)}")
        print(f"Read-back: T{a.track} identical in {len(targets)} target pattern(s).")


if __name__ == "__main__":
    main()
