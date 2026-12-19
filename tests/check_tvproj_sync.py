#!/usr/bin/env python3
"""Regression test for tools/tvproj_sync.py (copy one track's preset to other patterns). No card, no models.

    vendor/rocksdb/.venv/bin/python tests/check_tvproj_sync.py

Source: the user's device save of AI TECHNO 01 (2026-11-02 02:34), where the A06 kick has a Dirtshaper and a
parallel compressor that the other patterns lack.

1. sync:    T1 from A06 to every other pattern exits 0.
2. scope:   every changed key is a T1 parameter or node shell in a target kit (nodes 100 to 199, not the
            mix node 107); nothing is removed, so the device's node shells survive.
3. equal:   T1's parameter values in each target kit equal those in A06.
4. mix:     node 107 (LEV, ROUT, sends) is unchanged in every kit.
5. noop:    syncing again from the result changes no key.
6. check:   tools/tvproj_check.py PASS against the device-made copies.
7. only:    --only fx1 changes node 105 (insert FX 1) in the 7 target kits and no other key.
8. reset:   FX1 at its defaults in A01, synced to A06, deletes A06's FX1 values and keeps the node shell.
9. packed:  a project saved on OS 1.5.0 is refused and no folder is left.
"""
import glob
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import needs

needs.paths("backups/card/User-Projects-2026-11-01", "backups/card/AI TECHNO 01-device-20261102-0234")

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable  # vendor/rocksdb/.venv/bin/python (rocksdict)
sys.path.insert(0, str(ROOT / "tools"))
from tvproj_diff import load  # noqa: E402

SOURCE = ROOT / "backups/card/AI TECHNO 01-device-20261102-0234"
DEVICE_GLOBS = ["backups/card/User-Projects-2026-11-01/*", "backups/card/*-device-*"]
KEY = re.compile(rb"^/project/data/kits/(\d{5})/data/presets/(\d{5})(/.*)?$")


def run(args):
    return subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True)


def t1_values(kv, kit):
    out = {}
    for k, v in kv.items():
        m = KEY.match(k)
        if m and int(m[1]) == kit and 100 <= int(m[2]) <= 199 and int(m[2]) != 107 and b"/data/parameters/" in k:
            out[k.split(b"/presets/", 1)[1]] = v
    return out


def main():
    tmp = Path(tempfile.mkdtemp(prefix="check_tvproj_sync_"))
    failed = []

    def result(name, ok, detail):
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
        if not ok:
            failed.append(name)

    try:
        out, again = tmp / "SYNC", tmp / "SYNC2"
        r = run(["tools/tvproj_sync.py", str(SOURCE), str(out), "--track", "1", "--from", "A06"])
        result("sync", r.returncode == 0, f"exit {r.returncode}")
        if r.returncode:
            print(r.stdout[-2000:], r.stderr[-2000:], sep="\n")
            return finish(failed)

        before, after = load(str(SOURCE), b""), load(str(out), b"")
        removed = [k for k in before if k not in after]
        changed = [k for k in after if before.get(k) != after[k]]
        targets = {0, 1, 2, 3, 4, 6, 7}
        outside = []
        for k in changed:
            m = KEY.match(k)
            if not (m and int(m[1]) in targets and 100 <= int(m[2]) <= 199 and int(m[2]) != 107):
                outside.append(k)
        result("scope", not removed and not outside and changed,
               f"{len(changed)} keys added or changed, {len(removed)} removed, {len(outside)} outside T1 targets")
        for k in (removed + outside)[:10]:
            print("   ", k.decode(errors="replace"))

        src = t1_values(after, 5)
        bad = [t for t in sorted(targets) if t1_values(after, t) != src]
        result("equal", src and not bad, f"{len(src)} T1 values in A06; mismatching kits {bad or 'none'}")

        mix = [k for k in set(before) | set(after) if b"/presets/00107" in k and before.get(k) != after.get(k)]
        result("mix", not mix, f"{len(mix)} keys of node 107 changed")

        r = run(["tools/tvproj_sync.py", str(out), str(again), "--track", "1", "--from", "A06"])
        again_kv = load(str(again), b"") if r.returncode == 0 else {}
        diff = sum(1 for k in set(after) | set(again_kv) if after.get(k) != again_kv.get(k))
        result("noop", r.returncode == 0 and diff == 0 and "replaced" not in r.stdout,
               f"exit {r.returncode}, {diff} keys differ on the second run")

        devices = sorted(p for g in DEVICE_GLOBS for p in glob.glob(str(ROOT / g)) if Path(p).is_dir())
        r = run(["tools/tvproj_check.py", str(out), *devices])
        last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
        result("check", r.returncode == 0 and "RESULT PASS" in last, f"{len(devices)} device copies: {last}")

        fx1 = tmp / "FX1"
        r = run(["tools/tvproj_sync.py", str(SOURCE), str(fx1), "--track", "1", "--from", "A06", "--only", "fx1"])
        kv = load(str(fx1), b"") if r.returncode == 0 else {}
        diff = [k for k in set(before) | set(kv) if before.get(k) != kv.get(k)]
        nodes = {(int(m[1]), int(m[2])) for k in diff for m in [KEY.match(k)] if m}
        ok = (r.returncode == 0 and diff and len(nodes) == len(targets)
              and all(n == 105 and kit in targets for kit, n in nodes) and all(KEY.match(k) for k in diff))
        result("only", ok, f"exit {r.returncode}, {len(diff)} keys changed in {sorted(nodes)[:3]}... "
                           f"({len(nodes)} kit-node pairs)")

        # 8. reset: A01's FX1 is at its defaults (no values), so syncing it to A06 must delete A06's FX1 values
        # and keep its node shell. Without this case no target holds a value the source lacks, and a sync
        # that never deletes passes every check above (premortem 2026-11-02, mutation run).
        reset = tmp / "RESET"
        r = run(["tools/tvproj_sync.py", str(SOURCE), str(reset), "--track", "1", "--from", "A01", "--to", "A06",
                 "--only", "fx1"])
        kv = load(str(reset), b"") if r.returncode == 0 else {}
        fx1_before = [k for k in before if k.startswith(b"/project/data/kits/00005/data/presets/00105/")]
        fx1_vals = [k for k in kv if k.startswith(b"/project/data/kits/00005/data/presets/00105/")
                    and b"/data/parameters/" in k]
        shell = b"/project/data/kits/00005/data/presets/00105/tag" in kv
        result("reset", r.returncode == 0 and fx1_before and not fx1_vals and shell,
               f"exit {r.returncode}, A06 FX1 keys before {len(fx1_before)}, values after {len(fx1_vals)}, "
               f"shell kept {shell}")

        # 9. An OS 1.5.0 (packed) project is refused and leaves no folder behind.
        packed = ROOT / "backups/card/User-Projects-20261212-1305/CONFIDENT TRANSITION ARR"
        if packed.is_dir():
            dst = tmp / "packed"
            r = run(["tools/tvproj_sync.py", str(packed), str(dst), "--track", "1", "--from", "A01"])
            result("packed", r.returncode != 0 and not dst.exists() and "OS 1.5.0" in r.stderr,
                   f"exit {r.returncode}, folder left {dst.exists()}, {r.stderr.strip()[-160:]}")
        else:
            print("SKIP packed: no OS 1.5.0 backup on this machine")
        return finish(failed)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def finish(failed):
    print("RESULT", "FAIL" if failed else "PASS", f"(failed: {', '.join(failed) if failed else 'none'})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
