#!/usr/bin/env python3
"""The Jobs panel's routes (tools/studio/jobsview.py): result files and audio. A fake tvai writes WAV files into
TVAI_OUT or the output folder, prints their relative paths and also prints escapes. Nothing real is touched."""
import os
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
from studio import context, jobs, jobsview  # noqa: E402
from studio.server import Studio  # noqa: E402
from studio_client import check, client, finish, wait  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="studio-jobs-")).resolve()
out = tmp / "out"
out.mkdir()
scratch = tmp / "scratch"
scratch.mkdir()
secret = tmp / "secret.wav"                  # outside every folder the page may use
secret.write_bytes(b"SECRET-OUTSIDE")
(out / "link.wav").symlink_to(secret)        # a link inside out that points outside

WAV = bytes(range(256)) * 4                  # bytes that must come back unchanged
fake = tmp / "fake_tvai.py"
fake.write_text(f"""import os, sys
from pathlib import Path
OUT = Path(os.environ.get("TVAI_OUT") or {str(out)!r})
cmd = sys.argv[1]
if cmd == "sfx":
    p = OUT / "songs" / "take one.wav"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes({WAV!r})
    print("songs/take one.wav  12 s")
    print("../../etc/passwd.wav")            # an escape that does not exist
    print("../secret.wav")                   # an escape that exists
    print("link.wav")                        # a link out of the folder
elif cmd == "loop":
    (OUT / "loop.wav").write_bytes(b"SCRATCH" if os.environ.get("TVAI_OUT") else b"LOOP")
    print("loop.wav")
else:
    print("no wav here")
""")

# The jobs must not inherit a TVAI_OUT from the shell that runs this test (CLAUDE.md asks for one in experiments):
# the fake would write there and the checks on out/ would fail (findings, 2026-12-24).
env = {k: v for k, v in os.environ.items() if k != "TVAI_OUT"}
runner = jobs.JobRunner(tmp / "state", [sys.executable, str(fake)], env=env)
ctx = context.Context(runner, root=tmp, out=out)
studio = Studio(runner)
jobsview.register(studio, ctx)
srv = studio.serve(0)
threading.Thread(target=srv.serve_forever, daemon=True).start()
call = client(studio)

code, j = call("POST", "/api/job", {"cmd": "sfx", "args": ["--name", "take"]})
d = wait(call, j["id"])
check("the fake job runs", d["status"] == "done" and d["rc"] == 0, str(d))

code, body = call("GET", f"/api/jobs/files?id={j['id']}")
check("files endpoint answers 200", code == 200, str(code))
names = [f["name"] for f in body.get("files", [])]
check("the real WAV is listed", "songs/take one.wav" in names, str(names))
check("escapes and links are not listed",
      not any("passwd" in n or "secret" in n or "link" in n for n in names), str(names))
check("the list has one entry", len(names) == 1, str(names))

code, audio = call("GET", f"/api/jobs/audio?id={j['id']}&n=0")
check("audio serves file 0", code == 200 and audio == WAV, f"{code} {len(audio) if isinstance(audio, bytes) else audio!r}")

check("unknown n is 404", call("GET", f"/api/jobs/audio?id={j['id']}&n=5")[0] == 404)
check("non-numeric n is 404", call("GET", f"/api/jobs/audio?id={j['id']}&n=../x")[0] == 404)
check("unknown job is 404", call("GET", "/api/jobs/files?id=nope")[0] == 404)
check("unknown job audio is 404", call("GET", "/api/jobs/audio?id=nope&n=0")[0] == 404)
check("no id is 404", call("GET", "/api/jobs/files")[0] == 404)

code, s = call("POST", "/api/job", {"cmd": "loop", "args": []})
wait(call, s["id"])
code, body = call("GET", f"/api/jobs/files?id={s['id']}")
check("a job without scratch finds its file in out", [f["name"] for f in body["files"]] == ["loop.wav"], str(body))

# a scratch job: TVAI_OUT is the scratch folder, so the fake writes its loop.wav there (SCRATCH, not LOOP)
sj = runner.submit("loop", [], scratch=scratch)
wait(call, sj.id)
code, body = call("GET", f"/api/jobs/files?id={sj.id}")
check("a scratch job lists its file", code == 200 and [f["name"] for f in body["files"]] == ["loop.wav"], str(body))
code, audio = call("GET", f"/api/jobs/audio?id={sj.id}&n=0")
check("a scratch job serves the scratch copy", audio == b"SCRATCH", repr(audio)[:40])

code, page = call("GET", "/static/jobs.js")
check("jobs.js is served", code == 200 and b"Studio.panel" in page)

srv.shutdown()
finish()
