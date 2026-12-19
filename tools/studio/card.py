"""The Card panel's routes: card status (read only, never mounts), backup, and the only route that can write to
the card: `tvai push`, allowed once after a matching dry run and a typed confirm (docs/ui-plan.md, section 3).
Nothing here unmounts, ejects or powers off the card (user rule)."""
import datetime
import json
import re
import shutil
import subprocess
import threading
import time

DRY_SECONDS = 600     # a dry run older than this no longer allows the copy


def detect():
    """Look for the card without mounting it."""
    import tvai
    r = subprocess.run(["lsblk", "-J", "-o", "PATH,FSTYPE,LABEL,MOUNTPOINT"], capture_output=True, text=True)
    cands = tvai.card_candidates(json.loads(r.stdout), tvai.udev_vendor) if r.returncode == 0 else []
    if len(cands) != 1:
        return {"found": False, "count": len(cands)}
    (vol, via), = cands
    mnt = vol.get("mountpoint")
    return {"found": True, "via": via, "device": vol["path"], "mountpoint": mnt,
            "free": shutil.disk_usage(mnt).free if mnt else None}


def push_args(body):
    """The `tvai push` arguments for a request, or ValueError."""
    if body.get("keep") is True:
        return ["--keep"]
    date = str(body.get("date", ""))
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise ValueError("Give the date as YYYY-MM-DD.")
    datetime.date.fromisoformat(date)
    return ["--date", date]


def register(studio, ctx, probe=detect):
    dry = {}            # dry-run job id -> (args, TVAI_OUT); removed when used
    lock = threading.Lock()

    def status(s, r):
        return 200, probe()

    def backup(s, r):
        return 200, ctx.runner.submit("backup", []).info()

    def push_dry(s, r):
        try:
            args = push_args(r.body)
        except ValueError as e:
            return 422, {"problems": [str(e)]}
        out = ctx.scratch if r.body.get("scratch") is True else None
        job = ctx.runner.submit("push", [*args, "--dry-run"], scratch=out, push_checked=True)
        dry[job.id] = (args, out)
        return 200, job.info()

    def push_run(s, r):
        with lock:
            key = str(r.body.get("dry_id", ""))
            job = ctx.runner.get(key)
            if key not in dry or not job:
                return 409, {"problems": ["Run a new dry run first."]}
            args, out = dry[key]
            if job.status != "done":
                return 409, {"problems": ["The dry run has not finished without errors."]}
            if time.time() - job.ended > DRY_SECONDS:
                return 409, {"problems": ["The dry run is more than 10 minutes old. Run it again."]}
            word = "keep" if args == ["--keep"] else args[1]
            if r.body.get("confirm") != word:
                return 422, {"problems": [f"Type {word} to confirm."]}
            del dry[key]
            return 200, ctx.runner.submit("push", args, scratch=out, push_checked=True).info()

    studio.route("GET", "/api/card/status", status)
    studio.route("POST", "/api/card/backup", backup)
    studio.route("POST", "/api/card/push/dry", push_dry)
    studio.route("POST", "/api/card/push/run", push_run)
