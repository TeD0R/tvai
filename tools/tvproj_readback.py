"""Read back a COPY of a Tonverk project: per pattern, the settings and every trig; per kit, routing and FX.

Usage: vendor/rocksdb/.venv/bin/python tools/tvproj_readback.py <copy> [patterns, e.g. 0-7]
Encodings: docs/tonverk-project-format.md (node X07 = FX page 1: 0 LEV, 1 ROUT, 4/6/8 SND1-3; insert FX nodes X05,
X06; bus FX1 node X04, SCS node X11). Never point it at the card.
"""
import re
import shutil
import struct
import sys
import tempfile

from rocksdict import AccessType, Options, Rdict

D = b"/project/data/"
ROUT = ["MIX AB", "OUT CD", "OUT EF", "BUS 1", "BUS 2", "BUS 3", "BUS 4"]
MACHINE = {0: "Single", 1: "Multi", 2: "Subtracks"}
COMP = ["SCF", "THR", "RAT", "ATK", "REL", "MUP", "MIX"]  # manual A.3.4 (p. 102 to 103); unset = device default
RATIOS = "1.50 2.00 3.00 4.00 6.00 8.00 16.00 20.00".split()  # the manual's eight ratios, stored as n / 7


def comp(ps, first):
    """Compressor block at index `first`, in the preset order sidechain_filter, threshold, ratio, attack_time,
    release_time, makeup_gain, mix (factory presets; insert block matched exactly in 3 device nodes). SCF is
    bipolar on screen (negative low-pass, positive high-pass, p. 103) with the centre stored as 64 / 127, so it
    prints as value x 127 - 64. MUP is shown in dB on the device; its dB scale is unknown, so it prints raw 0-127."""
    out = []
    for i, n in enumerate(COMP):
        if first + i not in ps:
            continue
        v = ps[first + i]
        out.append(f"{n} {'raw ' if n == 'MUP' else ''}"
                   f"{RATIOS[round(v * 7)] if n == 'RAT' else round(v * 127) - 64 if n == 'SCF' else round(v * 127)}")
    return "compressor " + " ".join(out)


def main():
    src = sys.argv[1]
    lo, hi = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "0-7").split("-"))
    tmp = tempfile.mkdtemp()
    shutil.copytree(src, tmp + "/p")
    db = Rdict(tmp + "/p", options=Options(raw_mode=True), access_type=AccessType.read_only())

    def g(k):
        return db[k] if k in db else None

    def u(k, fmt="<I"):
        v = g(k)
        return struct.unpack(fmt, v)[0] if v else None

    def params(kit, node):
        out = {}
        pre = D + b"kits/%05d/data/presets/%05d/data/parameters/" % (kit, node)
        for k in db.keys(from_key=pre):
            if not k.startswith(pre):
                break
            m = re.match(rb".*/parameters/(\d+)/data/data$", k)
            if m:
                out[int(m[1])] = struct.unpack("<f", db[k])[0]
        return out

    samples = {}
    for k in db.keys(from_key=D + b"samples/"):
        if not k.startswith(D + b"samples/"):
            break
        m = re.match(rb".*/samples/(\d+)/data/data$", k)
        if m:
            samples[int(m[1])] = db[k].decode().rsplit("/", 1)[-1]
    names = {}
    for k in db.keys(from_key=D + b"sample_mappings/"):
        if not k.startswith(D + b"sample_mappings/"):
            break
        m = re.match(rb".*/sample_mappings/(\d+)/data/name$", k)
        if m:
            names[int(m[1])] = db[k].decode()

    for pat in range(lo, hi + 1):
        md = D + b"patterns/%05d/data/metadata/data/" % pat
        if g(md + b"bpm") is None:
            continue
        reset = g(md + b"reset_length/data/tag")
        print(f"P{pat:02d} (A{pat + 1:02d}) bpm {u(md + b'bpm') / 240:g} len {u(md + b'pattern_length') // 120}"
              f" CHANGE {u(md + b'change_quantization') // 120} RESET {reset.decode() if reset else '?'}"
              f" page {(g(md + b'page_mode/data/tag') or b'?').decode()}")
        for t in range(16):
            sid = u(D + b"patterns/%05d/data/tracks/%05d/data/sequence_id" % (pat, t), "<H")
            node = (t + 1) * 100
            src = params(pat, node + 4)
            desc = ""
            if t < 8 and src:
                mach = int(src.get(0, 0))
                snd = int(src.get(168 if mach == 2 else 7, 0))  # Subtracks drum set at 168 (tvproj.MAPPING_INDEX)
                desc = MACHINE.get(mach, f"m{mach}") + " " + (names.get(snd, f"map{snd}") if mach == 2 else samples.get(snd, f"s{snd}"))
                for slot in (1, 2):  # insert FX1 and FX2 (nodes X05, X06); compressor = machine 2 there
                    fx = params(pat, node + 4 + slot)
                    if int(fx.get(0, 0)) == 2:
                        desc += f" | FX{slot} " + comp(fx, 10)
            elif t >= 8 and src:
                desc = f"FX1 machine {int(src.get(0, -1))}"
                first = 21 if t == 15 else 14  # compressor block: SCF THR RAT ATK REL MUP MIX (bus 14-20, mix 21-27)
                # Sends can hold a compressor too (manual p. 99 to 100), but its machine id there is not decoded,
                # so send FX print as raw machine ids. Bus FX2 (node X05) is not decoded either.
                if int(src.get(0, -1)) == 3 and (t < 12 or t == 15):
                    desc = "FX1 " + comp(src, first)
            r = params(pat, node + (7 if t < 8 else 6))
            if r:
                desc += f" | LEV {round(r[0] * 127) if 0 in r else '-'} ROUT {ROUT[int(r.get(1, 0))]}" + "".join(
                    f" SND{i} {round(r[2 + 2 * i] * 127)}" for i in (1, 2, 3) if 2 + 2 * i in r)
            if t >= 8:
                scs = params(pat, node + 11)
                if scs:
                    desc += f" | SCS {int(scs.get(0, 0))}"
            trigs = []
            length = None
            if sid is not None:
                P = D + b"sequences/%05d/data/" % sid
                length = u(P + b"length")
                for k in db.keys(from_key=P + b"events/"):
                    if not k.startswith(P + b"events/"):
                        break
                    if k.endswith(b"/data/schedule"):
                        e = k[: -len(b"/data/schedule")]
                        n = e + b"/data/data/data/data/data/"
                        pitch = g(n + b"pitch/some")
                        vel = g(n + b"velocity/some")
                        trigs.append((db[k] and struct.unpack("<I", db[k])[0] // 120 + 1,
                                      pitch[0] if pitch else None, vel[0] if vel else None))
            if not desc and not trigs:
                continue
            tr = " ".join(f"{s}" + (f":{p}" if p not in (None, 60) else "") + (f"v{v}" if v else "")
                          for s, p, v in sorted(trigs, key=lambda x: tuple(-1 if y is None else y for y in x)))
            print(f"   T{t + 1:<2} {desc:<60} len {length // 120 if length else '-':<4} {tr}")
    db.close()
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
