"""Background jobs for the Studio (docs/ui-plan.md, section 2).

A job runs `python3 tvai.py <command> <args>` in a child process, streams its log, and is listed after a restart.
Only commands in ALLOWED run. `push` is not among them: only the Card panel may start it, after its dry run and typed confirm.
One GPU job at a time: Stable Audio, ACE-Step and the separators share the 8 GB card. CPU jobs run alongside.
"""
import json
import os
import signal
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path

from . import guards

ALLOWED = {"sfx", "loop", "prep", "song", "stems", "kit", "list", "tag", "project", "arrange", "pattern",
           "arrange-pattern", "song-rows", "backup", "review", "sync-track", "vocal-chops"}
GPU = {"sfx", "loop", "song", "stems", "kit"}


class Job:
    def __init__(self, cmd, args, log_path, scratch=None):
        self.id = uuid.uuid4().hex[:10]
        self.cmd, self.args, self.gpu = cmd, list(args), cmd in GPU
        self.status = "queued"          # queued, running, done, failed, cancelled, lost
        self.rc = None
        self.started = self.ended = None
        self.lines = []
        self.log_path = log_path
        self.proc = None
        self.thread = None
        self.cancel_requested = False
        self.scratch = str(scratch) if scratch else None     # TVAI_OUT for this job

    def info(self):
        return {"id": self.id, "cmd": self.cmd, "args": self.args, "gpu": self.gpu, "status": self.status,
                "rc": self.rc, "scratch": self.scratch, "started": self.started, "ended": self.ended, "lines": len(self.lines)}


class JobRunner:
    def __init__(self, state_dir, tvai_cmd, env=None):
        self.dir = Path(state_dir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.index = self.dir / "studio-jobs.jsonl"
        self.tvai_cmd = list(tvai_cmd)
        self.env = env
        self.jobs = {}
        self.order = []
        self.gpu_lock = threading.Lock()
        self.lock = threading.Lock()
        self._load_history()

    def _load_history(self):
        if not self.index.exists():
            return
        for line in self.index.read_text().splitlines():
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            j = Job(d["cmd"], d["args"], self.dir / f"{d['id']}.log", d.get("scratch"))
            j.id, j.status, j.rc, j.started, j.ended = d["id"], d["status"], d["rc"], d["started"], d["ended"]
            if j.log_path.exists():
                j.lines = j.log_path.read_text(errors="replace").splitlines()
            self.jobs[j.id] = j
            self.order.append(j.id)

    def submit(self, cmd, args, scratch=None, push_checked=False):
        """scratch: folder used as TVAI_OUT. push_checked: only the Card panel sets it, after its own gate."""
        if cmd not in ALLOWED and not (cmd == "push" and push_checked):
            raise ValueError(f"{cmd!r} cannot run from the page")
        if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
            raise ValueError("args must be a list of strings")
        for a in args:
            if any(part.startswith(guards.CARD_PREFIXES) or ("/" in part and guards.on_card(part))
                   for part in a.split("=", 1) + [a]):
                raise ValueError("an argument points at the card; work on a local backup")
        job = Job(cmd, args, None, scratch)
        job.log_path = self.dir / f"{job.id}.log"
        with self.lock:
            self.jobs[job.id] = job
            self.order.append(job.id)
        job.thread = threading.Thread(target=self._run, args=(job,), daemon=True)
        job.thread.start()
        return job

    def _run(self, job):
        if job.gpu:
            self.gpu_lock.acquire()
        try:
            if job.cancel_requested:
                return self._finish(job, "cancelled", None)
            job.status, job.started = "running", time.time()
            env = dict(os.environ if self.env is None else self.env)
            env["PYTHONUNBUFFERED"] = "1"
            if job.scratch:
                env["TVAI_OUT"] = job.scratch
            with open(job.log_path, "w") as log:
                job.proc = subprocess.Popen(self.tvai_cmd + [job.cmd] + job.args, stdout=subprocess.PIPE,
                                            stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, env=env,
                                            start_new_session=True)
                for line in job.proc.stdout:
                    line = line.rstrip("\n")
                    job.lines.append(line)
                    log.write(line + "\n")
                    log.flush()
                rc = job.proc.wait()
            self._finish(job, "cancelled" if job.cancel_requested else ("done" if rc == 0 else "failed"), rc)
        finally:
            if job.gpu:
                self.gpu_lock.release()

    def _finish(self, job, status, rc):
        job.status, job.rc, job.ended = status, rc, time.time()
        if not job.log_path.exists():
            job.log_path.write_text("")
        with self.lock, open(self.index, "a") as f:
            f.write(json.dumps({**job.info(), "lines": None}) + "\n")

    def cancel(self, job_id):
        """Stop a job this runner started: its own process group only. A push is never stopped from the page,
        because it is writing to the card. SIGINT first, so that the command's clean-up runs (ACE-Step leaves
        instruction.txt behind otherwise, and `song` then refuses to run); SIGTERM if it is still there."""
        job = self.jobs.get(job_id)
        if not job or job.cmd == "push" or job.status not in ("queued", "running"):
            return False
        job.cancel_requested = True
        if job.proc and job.proc.poll() is None:
            os.killpg(job.proc.pid, signal.SIGINT)
            threading.Timer(10, self._terminate, args=(job.proc,)).start()
        return True

    @staticmethod
    def _terminate(proc):
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGTERM)

    def shutdown(self):
        """Before the server stops: cancel the jobs, wait for a push to finish. No job runs on unseen."""
        live = [j for j in self.jobs.values() if j.status in ("queued", "running")]
        for job in sorted(live, key=lambda j: j.status != "queued"):
            self.cancel(job.id)
        for job in live:
            if job.thread:
                job.thread.join(None if job.cmd == "push" else 15)

    def get(self, job_id):
        return self.jobs.get(job_id)

    def list(self):
        return [self.jobs[i].info() for i in reversed(self.order)]


def default_runner(root, state_dir):
    return JobRunner(state_dir, [sys.executable, str(Path(root) / "tvai.py")])
