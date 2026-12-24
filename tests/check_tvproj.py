#!/usr/bin/env python3
"""Golden regression test for the Tonverk project writer. Needs no card and no models.

    vendor/rocksdb/.venv/bin/python tests/check_tvproj.py

Builds AI_TECHNO_DEMO from the device-saved V4 backup with tools/ai_techno_demo.py into a temporary
folder, then checks it against the golden out-projects/AI_TECHNO_DEMO:

1. build:     tools/ai_techno_demo.py runs and exits 0.
2. keys:      key-by-key equality with the golden (RocksDB internal files such as LOG, MANIFEST and
              OPTIONS are not compared, only the key-value pairs).
3. readback:  tools/tvproj_readback.py prints the same text for both copies.
4. check:     tools/tvproj_check.py PASS against the device-made copies in backups/card.

Nothing is written to the card or to out-projects/ or backups/. The temporary folder is removed at the end.
Exit 1 if any check fails. Why: the main session is refactoring tools/tvproj.py and the update and demo
scripts; this test proves that the refactor changes no output.
"""
import glob
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import needs

needs.paths("backups/card/User-Projects-2026-11-01", "backups/card/AI TECHNO 01 V4-device-20261101-2347",
            "out-projects/AI_TECHNO_DEMO")

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable  # must be vendor/rocksdb/.venv/bin/python (rocksdict)
sys.path.insert(0, str(ROOT / "tools"))
from tvproj_diff import load  # noqa: E402  (read-only copy, key-value pairs only)

SOURCE = ROOT / "backups/card/AI TECHNO 01 V4-device-20261101-2347"
GOLDEN = ROOT / "out-projects/AI_TECHNO_DEMO"
DEVICE_GLOBS = ["backups/card/User-Projects-2026-11-01/*", "backups/card/*-device-*"]


def run(args):
    return subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True)


def result(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    return ok


def main():
    tmp = Path(tempfile.mkdtemp(prefix="check_tvproj_"))
    built = tmp / "DEMO"
    failed = []
    try:
        # 1. build
        r = run(["tools/ai_techno_demo.py", str(SOURCE), str(built)])
        ok = r.returncode == 0 and built.is_dir()
        if not result("build", ok, f"ai_techno_demo.py exit {r.returncode}"):
            failed.append("build")
            print(r.stdout[-2000:], r.stderr[-2000:], sep="\n")
            return finish(failed)

        # 2. key-by-key against the golden
        gold, new = load(str(GOLDEN), b""), load(str(built), b"")
        only_gold = [k for k in gold if k not in new]
        only_new = [k for k in new if k not in gold]
        changed = [k for k in gold if k in new and gold[k] != new[k]]
        n = len(set(gold) | set(new))
        differing = len(only_gold) + len(only_new) + len(changed)
        ok = differing == 0 and n > 0
        if not result("keys", ok,
                      f"{n} keys compared, {differing} differing "
                      f"(only in golden {len(only_gold)}, only in build {len(only_new)}, changed {len(changed)})"):
            failed.append("keys")
            for k in sorted(only_gold)[:10]:
                print("  only in golden:", k.decode(errors="replace"))
            for k in sorted(only_new)[:10]:
                print("  only in build:", k.decode(errors="replace"))
            for k in sorted(changed)[:10]:
                print("  changed:", k.decode(errors="replace"))

        # 3. readback text
        rb_gold = run(["tools/tvproj_readback.py", str(GOLDEN)])
        rb_new = run(["tools/tvproj_readback.py", str(built)])
        lines_gold, lines_new = rb_gold.stdout.splitlines(), rb_new.stdout.splitlines()
        ok = rb_gold.returncode == 0 and rb_new.returncode == 0 and lines_gold == lines_new and lines_gold
        diff_lines = sum(1 for a, b in zip(lines_gold, lines_new) if a != b) + abs(len(lines_gold) - len(lines_new))
        if not result("readback", ok, f"{len(lines_gold)} lines golden, {len(lines_new)} build, "
                                       f"{diff_lines} differing"):
            failed.append("readback")
            if rb_new.returncode or rb_gold.returncode:
                print(rb_gold.stderr[-1000:], rb_new.stderr[-1000:], sep="\n")

        # 4. structure check against the device-made copies
        devices = sorted(p for g in DEVICE_GLOBS for p in glob.glob(str(ROOT / g)) if Path(p).is_dir())
        r = run(["tools/tvproj_check.py", str(built), *devices])
        last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
        ok = r.returncode == 0 and "RESULT PASS" in last
        if not result("check", ok, f"tvproj_check exit {r.returncode}, {len(devices)} device copies: {last}"):
            failed.append("check")
            print(r.stdout[-3000:], r.stderr[-1000:], sep="\n")
        return finish(failed)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def finish(failed):
    print("RESULT", "FAIL" if failed else "PASS", f"(failed: {', '.join(failed) if failed else 'none'})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
