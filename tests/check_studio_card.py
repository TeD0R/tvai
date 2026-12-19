#!/usr/bin/env python3
"""The Card panel's routes and the push gate (tools/studio/card.py). Fake tvai, no card, nothing mounted."""
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
from studio import card, context, jobs  # noqa: E402
from studio.server import Studio  # noqa: E402
from studio_client import check, client, finish, wait  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="studio-card-"))
fake = tmp / "fake.py"
fake.write_text("import sys\nprint(' '.join(sys.argv[1:]))\nsys.exit(1 if '2000-01-01' in sys.argv else 0)\n")
runner = jobs.JobRunner(tmp / "state", [sys.executable, str(fake)])
ctx = context.Context(runner, root=tmp)
studio = Studio(runner)
card.register(studio, ctx, probe=lambda: {"found": False, "count": 0})
srv = studio.serve(0)
threading.Thread(target=srv.serve_forever, daemon=True).start()
call = client(studio)

check("status does not fail without a card", call("GET", "/api/card/status")[1] == {"found": False, "count": 0})
check("push cannot run through the job API", call("POST", "/api/job", {"cmd": "push", "args": []})[0] == 422)
check("bad date is 422", call("POST", "/api/card/push/dry", {"date": "--keep-mounted"})[0] == 422)
check("run without a dry run is 409", call("POST", "/api/card/push/run", {"dry_id": "x", "confirm": "keep"})[0] == 409)

code, j = call("POST", "/api/card/push/dry", {"date": "2026-12-12"})
d = wait(call, j["id"])
check("dry run passes --dry-run", d["log"] == ["push --date 2026-12-12 --dry-run"], str(d["log"]))
check("wrong confirm is 422", call("POST", "/api/card/push/run", {"dry_id": j["id"], "confirm": "yes"})[0] == 422)
code, run = call("POST", "/api/card/push/run", {"dry_id": j["id"], "confirm": "2026-12-12"})
check("typed confirm starts the copy", code == 200 and wait(call, run["id"])["log"] == ["push --date 2026-12-12"])
check("a dry run allows one copy", call("POST", "/api/card/push/run", {"dry_id": j["id"], "confirm": "2026-12-12"})[0] == 409)

j = call("POST", "/api/card/push/dry", {"date": "2000-01-01"})[1]
wait(call, j["id"])
check("a failed dry run allows nothing",
      call("POST", "/api/card/push/run", {"dry_id": j["id"], "confirm": "2000-01-01"})[0] == 409)

j = call("POST", "/api/card/push/dry", {"keep": True})[1]
wait(call, j["id"])
card.DRY_SECONDS = -1
check("an old dry run is refused", call("POST", "/api/card/push/run", {"dry_id": j["id"], "confirm": "keep"})[0] == 409)

srv.shutdown()
finish()
