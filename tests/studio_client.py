"""Small helpers the Studio panel tests share (tests/check_studio_*.py)."""
import json
import sys
import time
import urllib.error
import urllib.request

fails = []


def check(name, ok, extra=""):
    print(("ok   " if ok else "FAIL ") + name + (f"  {extra}" if extra and not ok else ""))
    if not ok:
        fails.append(name)


def client(studio):
    """call(method, path, body) -> (status, JSON dict/list, or bytes)."""
    base = f"http://127.0.0.1:{studio.port}"

    def call(method, path, body=None, headers=None):
        h = {"Content-Type": "application/json"}
        if method == "POST":
            h["X-Tvai"] = "1"
        h.update(headers or {})
        h = {k: v for k, v in h.items() if v is not None}
        req = urllib.request.Request(base + path, method=method, headers=h,
                                     data=json.dumps(body).encode() if body is not None else None)
        try:
            with urllib.request.urlopen(req) as r:
                data = r.read()
                return r.status, json.loads(data or b"{}") if "json" in r.headers["Content-Type"] else data
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"{}")
    return call


def wait(call, job_id, seconds=10):
    """The finished job, with its log."""
    for _ in range(int(seconds * 20)):
        d = call("GET", f"/api/job?id={job_id}")[1]
        if d["status"] not in ("queued", "running"):
            return d
        time.sleep(0.05)
    raise SystemExit(f"job {job_id} did not finish")


def finish():
    print(f"{len(fails)} failed" if fails else "all passed")
    sys.exit(1 if fails else 0)
