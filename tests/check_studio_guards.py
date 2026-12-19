#!/usr/bin/env python3
"""Studio server guards and job runner (tools/studio/, docs/ui-plan.md section 3). No models, no card, no device."""
import json
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from studio import arrange, context, guards, jobs, shell  # noqa: E402
from studio.server import Studio  # noqa: E402

fails = []


def check(name, ok, extra=""):
    print(("ok   " if ok else "FAIL ") + name + (f"  {extra}" if extra and not ok else ""))
    if not ok:
        fails.append(name)


tmp = Path(tempfile.mkdtemp(prefix="studio-test-"))
fake = tmp / "fake_tvai.py"
fake.write_text("""import sys, time
cmd = sys.argv[1]
print('start', cmd, flush=True)
try:
    time.sleep(float(sys.argv[2]))
except (IndexError, ValueError):
    time.sleep(0.1)
print('end', cmd, flush=True)
sys.exit(3 if cmd == 'review' else 0)
""")
runner = jobs.JobRunner(tmp / "state", [sys.executable, str(fake)])
studio = Studio(runner)
pattern = {"pattern": "A01", "steps": 16, "tracks": [{"n": 1}, {"n": 2}]}
src = tmp / "backups/card/B1/PROJ"
src.mkdir(parents=True)
(src / "CURRENT").write_text("x")
(tmp / "out-projects/TAKEN").mkdir(parents=True)
arrange.load_pattern = lambda s, p: pattern          # no RocksDB here
ctx = context.Context(runner, root=tmp, tvai_cmd=[sys.executable, str(fake)])
shell.register(studio, ctx)
PID = "backups/card/B1/PROJ"
plan_file = tmp / "specs/arrange/PROJ A01.toml"
srv = studio.serve(0)
threading.Thread(target=srv.serve_forever, daemon=True).start()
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
            return r.status, json.loads(r.read() or b"{}") if "json" in r.headers["Content-Type"] else r.read()
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


# paths
try:
    guards.safe_path("/run/media/USER/Tonverk/User", [ROOT]); check("card path refused", False)
except ValueError:
    check("card path refused", True)
try:
    guards.safe_path(ROOT / ".." / "etc", [ROOT]); check("path escape refused", False)
except ValueError:
    check("path escape refused", True)
check("path inside accepted", guards.safe_path(ROOT / "docs", [ROOT]) == (ROOT / "docs").resolve())

# headers
check("POST without X-Tvai is 403", call("POST", "/api/arrange/save", {"plan": {}}, {"X-Tvai": None})[0] == 403)
check("bad Host is 403", call("GET", "/api/projects", None, {"Host": "evil.example"})[0] == 403)
code, out = call("GET", "/api/projects")
check("projects listed", code == 200 and [p["id"] for p in out["projects"]] == [PID], str(out))
check("state works", call("GET", "/api/arrange/state?project=backups/card/B1/PROJ&pattern=A01")[0] == 200)
check("project outside the folders is 422", call("GET", "/api/arrange/state?project=../x&pattern=A01")[0] == 422)
check("bad pattern name is 422", call("GET", "/api/arrange/state?project=backups/card/B1/PROJ&pattern=Z99")[0] == 422)
check("static traversal 404", call("GET", "/static/..%2Fserver.py")[0] == 404)
check("static css served", call("GET", "/static/studio.css")[0] == 200)
check("home page served", b"studio.js" in call("GET", "/")[1])

# arrange routes
who = {"project": PID, "pattern": "A01"}
check("save with no sections is 422", call("POST", "/api/arrange/save", {**who, "plan": {"name": "X", "sections": []}})[0] == 422)
good = {"name": "X SONG", "sections": [{"label": "A", "bars": 24, "play": [1]}]}
code, out = call("POST", "/api/arrange/save", {**who, "plan": good})
check("save writes the plan (24 bars is fine for song rows)", code == 200 and plan_file.exists(), str(out))
check("legacy keeps the multiple-of-16 rule",
      call("POST", "/api/arrange/save", {**who, "plan": good, "legacy": True})[0] == 422)
check("build into an existing folder is 409",
      call("POST", "/api/arrange/build", {**who, "plan": {**good, "name": "TAKEN"}})[0] == 409)
check("build name with slash is 422",
      call("POST", "/api/arrange/build", {**who, "plan": {**good, "name": "../x"}})[0] == 422)
many = {"name": "M", "sections": [{"label": "A", "bars": 1, "play": [1]}] * 100}
check("100 rows are refused", call("POST", "/api/arrange/save", {**who, "plan": many})[0] == 422)
code, out = call("POST", "/api/arrange/build", {**who, "plan": good})
check("build runs song-rows", code == 200 and out["output"].startswith("start song-rows"), str(out))
code, out = call("POST", "/api/arrange/build", {**who, "plan": {**good, "name": "Y", "sections": [
    {"label": "A", "bars": 16, "play": [1]}]}, "legacy": True})
check("legacy build runs arrange-pattern", code == 200 and out["output"].startswith("start arrange-pattern"), str(out))
check("unknown reference is 404", call("POST", "/api/arrange/suggest", {**who, "reference": "../../etc/passwd"})[0] == 404)

# jobs
check("push is not runnable", call("POST", "/api/job", {"cmd": "push", "args": []})[0] == 422)
check("unknown command refused", call("POST", "/api/job", {"cmd": "rm", "args": ["-rf", "/"]})[0] == 422)
check("card argument refused", call("POST", "/api/job", {"cmd": "list", "args": ["/run/media/USER/Tonverk"]})[0] == 422)
check("card in --opt=value refused", call("POST", "/api/job", {"cmd": "list", "args": ["--out=/run/media/x"]})[0] == 422)
code, j = call("POST", "/api/job", {"cmd": "backup", "args": ["0.1"]})
for _ in range(50):
    time.sleep(0.1)
    code, d = call("GET", f"/api/job?id={j['id']}")
    if d["status"] not in ("queued", "running"):
        break
check("CPU job runs and logs", d["status"] == "done" and d["log"] == ["start backup", "end backup"], str(d))
code, j = call("POST", "/api/job", {"cmd": "review", "args": ["0.1"]})
time.sleep(0.8)
check("failing job is failed with rc", call("GET", f"/api/job?id={j['id']}")[1]["status"] == "failed")

# one GPU job at a time
a = call("POST", "/api/job", {"cmd": "song", "args": ["1.2"]})[1]
b = call("POST", "/api/job", {"cmd": "sfx", "args": ["0.2"]})[1]
time.sleep(0.25)
sa, sb = (call("GET", f"/api/job?id={x['id']}")[1]["status"] for x in (a, b))
check("second GPU job waits", (sa, sb) == ("running", "queued"), f"{sa} {sb}")
cpu = call("POST", "/api/job", {"cmd": "pattern", "args": ["0.1"]})[1]
time.sleep(0.5)
check("CPU job runs beside a GPU job",
      call("GET", f"/api/job?id={cpu['id']}")[1]["status"] == "done" and
      call("GET", f"/api/job?id={a['id']}")[1]["status"] == "running")
time.sleep(1.4)
check("queued GPU job runs after", call("GET", f"/api/job?id={b['id']}")[1]["status"] == "done")

# cancel
c = call("POST", "/api/job", {"cmd": "stems", "args": ["5"]})[1]
time.sleep(0.4)
check("cancel a running job", call("POST", "/api/job/cancel", {"id": c["id"]})[0] == 200)
time.sleep(0.5)
check("cancelled status", call("GET", f"/api/job?id={c['id']}")[1]["status"] == "cancelled")

# history survives a restart
again = jobs.JobRunner(tmp / "state", [sys.executable, str(fake)])
check("history reloaded", len(again.list()) >= 6 and again.get(j["id"]).lines[:1] == ["start review"])

srv.shutdown()
print(f"{len(fails)} failed" if fails else "all passed")
sys.exit(1 if fails else 0)
