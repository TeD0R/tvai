#!/usr/bin/env python3
"""A copy that stops half way must not leave a file that looks finished. No card: find_card is replaced.

1. push: killed in the middle of the second file, the card holds no half file under a real name, and the next
   push copies it in full (push skips names that exist, so a half file would stay for ever).
2. backup: a backup that stops half way leaves no folder under the backup name, and the Studio does not list it.
3. The Studio does not cancel a running push, and refuses a relative path that leads to the card.
4. Cancel and a server stop interrupt a job so that its clean-up runs (ACE-Step's instruction.txt).
"""
import argparse
import shutil
import signal
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import card_backup  # noqa: E402
import tvai  # noqa: E402
from studio import context, jobs  # noqa: E402

fails = []


def check(name, ok, extra=""):
    print(("ok   " if ok else "FAIL ") + name + (f"  {extra}" if extra and not ok else ""))
    if not ok:
        fails.append(name)


class Killed(BaseException):
    pass


def half_then_die(real, after):
    n = [0]

    def copy(src, dst, *a, **k):
        n[0] += 1
        if n[0] == after:
            Path(dst).write_bytes(Path(src).read_bytes()[:10])
            raise Killed()
        return real(src, dst, *a, **k)
    return copy


tmp = Path(tempfile.mkdtemp(prefix="interrupted-"))
real_copy = shutil.copy2

# 1. push
card = tmp / "card"
(card / "User/Single Samples").mkdir(parents=True)
(card / "User/Drum Sets").mkdir(parents=True)
src = tmp / "out/2026-01-01/oneshots"
src.mkdir(parents=True)
for name in ("a.wav", "b.wav"):
    (src / name).write_bytes(b"x" * 1000)
tvai.OUT = tmp / "out"
tvai.find_card = lambda: (card, "/dev/test")
args = argparse.Namespace(keep=False, date="2026-01-01", dry_run=False)
shutil.copy2 = half_then_die(real_copy, 2)
try:
    tvai.cmd_push(args)
except Killed:
    pass
shutil.copy2 = real_copy
target = card / "User/Single Samples/AI/2026-01-01/oneshots"
check("no half file under a real name", not (target / "b.wav").exists(), str(list(target.iterdir())))
tvai.cmd_push(args)
check("the next push copies it in full", (target / "b.wav").stat().st_size == 1000)
check("no temporary file left", sorted(p.name for p in target.iterdir()) == ["a.wav", "b.wav"],
      str(sorted(p.name for p in target.iterdir())))

# 2. backup
projects = tmp / "projects/P"
projects.mkdir(parents=True)
for name in ("CURRENT", "data.sst"):
    (projects / name).write_bytes(b"y" * 1000)
dest = tmp / "root/backups/card/B"
real_tree = shutil.copytree
def stopping_tree(s, d, **k):
    shutil.copytree = real_tree          # copytree calls itself for sub-folders
    return real_tree(s, d, copy_function=half_then_die(real_copy, 2))


shutil.copytree = stopping_tree
try:
    card_backup.backup(tmp / "projects", dest)
except Killed:
    pass
shutil.copytree = real_tree
check("no folder under the backup name", not dest.exists())
runner = jobs.JobRunner(tmp / "state", [sys.executable, "-c", "import time; time.sleep(5)"])
ctx = context.Context(runner, root=tmp / "root")
check("a half backup is not listed", ctx.projects() == [], str(ctx.projects()))

# 3. job runner
job = runner.submit("push", [], push_checked=True)
check("a push is not cancelled from the page", runner.cancel(job.id) is False and not job.cancel_requested)
if job.proc:
    job.proc.kill()
try:
    runner.submit("project", ["x.toml", "--out", "../" * 12 + "run/media/x"])
    check("a relative path to the card is refused", False)
except ValueError:
    check("a relative path to the card is refused", True)
try:
    runner.submit("project", ["x.toml", "--out=" + "../" * 12 + "run/media/x"])
    check("the same in --out=", False)
except ValueError:
    check("the same in --out=", True)

# 4. cancel and shutdown let the job clean up
signal.signal(signal.SIGINT, signal.default_int_handler)      # as tools/arrange_ui.py does
marker = tmp / "cleaned"
job_code = ("import pathlib, sys, time\n"
            "try:\n    print('up', flush=True); time.sleep(30)\n"
            "finally:\n    pathlib.Path(sys.argv[2]).write_text('x')\n")
runner = jobs.JobRunner(tmp / "state2", [sys.executable, "-c", job_code])
for how in ("cancel", "shutdown"):
    marker.unlink(missing_ok=True)
    job = runner.submit("song", [str(marker)])
    for _ in range(100):
        if job.lines:
            break
        time.sleep(0.05)
    runner.cancel(job.id) if how == "cancel" else runner.shutdown()
    job.thread.join(10)
    check(f"{how}: the job's clean-up ran and it is recorded as cancelled",
          marker.exists() and job.status == "cancelled", f"{marker.exists()} {job.status}")

print(f"{len(fails)} failed" if fails else "all passed")
sys.exit(1 if fails else 0)
