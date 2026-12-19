#!/usr/bin/env python3
"""The Pattern panel's routes (tools/studio/pattern.py). A fake tvai script, a fake project folder, the pattern
loader and the pattern list replaced: no RocksDB, no card, nothing mounted. Run: python3 tests/check_studio_pattern.py"""
import json
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
from studio import arrange, context, jobs, pattern  # noqa: E402
from studio.server import Studio  # noqa: E402
from studio_client import check, client, finish  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="studio-pattern-"))
log = tmp / "calls.jsonl"
fake = tmp / "fake_tvai.py"
fake.write_text(f"""import json, sys
from pathlib import Path
args = sys.argv[1:]
with open({str(log)!r}, "a") as f:
    f.write(json.dumps(args) + "\\n")
if args[0] == "review":
    out = Path(args[args.index("--out") + 1])
    out.write_text("# Pattern review: PROJ A02\\n\\n120 BPM, 16 steps, CHANGE 64.\\n\\n"
                   "| Track | Machine | Sound | Role | Rhythm | Trigs |\\n|---|---|---|---|---|---|\\n"
                   "| T1 | Single Player | kick.wav | kick | four on the floor | 4 |\\n\\n"
                   "## Change\\n\\n- Move the kick to its own track (Source: user default `kick alone`.)\\n")
    sys.exit(0)
if args[0] == "sync-track":
    if "--track" in args and args[args.index("--track") + 1] == "7":
        print("tvproj_sync: this copy is OS 1.5.0 layout and the writer refuses it", file=sys.stderr)
        sys.exit(1)
    Path(args[args.index("--out") + 1]).mkdir(parents=True)
    print("copied")
    sys.exit(0)
sys.exit(2)
""")

runner = jobs.JobRunner(tmp / "state", [sys.executable, str(fake)])
ctx = context.Context(runner, root=tmp, tvai_cmd=[sys.executable, str(fake)])
proj = tmp / "backups/card/B1/PROJ"
proj.mkdir(parents=True)
(proj / "CURRENT").write_text("PROJ\n")
PID = "backups/card/B1/PROJ"
PATTERNS = ["A01", "A02", "A03"]


def fake_patterns(pid):
    if pid != PID:
        raise ValueError(f"{pid!r} is not a local project copy")
    return PATTERNS


ctx.patterns = fake_patterns  # the real one reads RocksDB through the project venv

FAKE_PATTERN = {"pattern": "A01", "bpm": 120.0, "steps": 16, "change": 64, "tracks": [
    {"n": 1, "machine": "Single Player", "sound": "/mnt/sdcard/User/Single Samples/kick.wav", "role": "kick",
     "rhythm": "four on the floor", "length": 16, "trigs": [[1, 60, 100], [5, 60, 100]]},
    {"n": 2, "machine": "Subtracks", "sound": "/mnt/sdcard/User/Drum Sets/AI/Set", "role": "drums", "rhythm": "",
     "length": 16, "trigs": [[3, 62, 90]],
     "voices": [{"note": 62, "sample": "/x/hat.wav", "empty_zone": False, "role": "closedhat", "rhythm": "offbeat",
                 "trigs": 1}]},
]}
loaded = []


def fake_load(src, pattern_name):
    loaded.append((str(src), pattern_name))
    return FAKE_PATTERN


arrange.load_pattern = fake_load

studio = Studio(runner)
pattern.register(studio, ctx)
srv = studio.serve(0)
threading.Thread(target=srv.serve_forever, daemon=True).start()
call = client(studio)


def last_call():
    lines = log.read_text().splitlines() if log.exists() else []
    return json.loads(lines[-1]) if lines else None


SRC = str(proj.resolve())
sync = lambda **kw: call("POST", "/api/pattern/sync", {"project": PID, **kw})  # noqa: E731

# Summary
code, data = call("GET", f"/api/pattern/summary?project={PID}&pattern=A01")
check("summary returns the loaded pattern", code == 200 and data["pattern"]["tracks"][0]["n"] == 1, str(data)[:200])
check("summary reads the pattern the request named", loaded[-1] == (SRC, "A01"), str(loaded[-1:]))
check("summary: bad project id is 422", call("GET", "/api/pattern/summary?project=../../etc&pattern=A01")[0] == 422)
check("summary: bad pattern name is 422", call("GET", f"/api/pattern/summary?project={PID}&pattern=A17")[0] == 422)

# Review
code, data = call("POST", "/api/pattern/review", {"project": PID, "pattern": "A02"})
check("review returns the markdown", code == 200 and data["markdown"].startswith("# Pattern review: PROJ A02"),
      str(data)[:200])
check("review runs tvai review with the pattern and a temp --out",
      last_call()[:5] == ["review", SRC, "--pattern", "A02", "--out"] and last_call()[5].endswith("review.md"),
      str(last_call()))
check("review: bad pattern is 422", call("POST", "/api/pattern/review", {"project": PID, "pattern": "A17"})[0] == 422)
check("review: bad project id is 422", call("POST", "/api/pattern/review", {"project": "backups", "pattern": "A01"})[0] == 422)

# Copy: validation
check("sync: bad project id is 422", call("POST", "/api/pattern/sync", {"project": "../x", "track": 1, "from": "A01"})[0] == 422)
check("sync: track 0 is 422", sync(track=0, **{"from": "A01"})[0] == 422)
check("sync: track 13 is 422", sync(track=13, **{"from": "A01"})[0] == 422)
check("sync: a track given as text is 422", sync(track="1", **{"from": "A01"})[0] == 422)
check("sync: unknown part is 422", sync(track=1, **{"from": "A01", "parts": ["fx9"]})[0] == 422)
check("sync: lfo on a bus (track 9) is 422", sync(track=9, **{"from": "A01", "parts": ["lfo"]})[0] == 422)
check("sync: source pattern not in project is 422", sync(track=1, **{"from": "H16"})[0] == 422)
check("sync: source ticked as a target is 422", sync(track=1, **{"from": "A01", "to": ["A01"]})[0] == 422)
code, data = sync(track=0, **{"from": "A01"})
check("sync: problems are a list", isinstance(data.get("problems"), list) and data["problems"], str(data))
check("sync: nothing runs when the check fails", not (tmp / "out-projects").exists())

# Copy: argv and output
code, data = sync(track=2, **{"from": "A01", "to": ["A02"], "parts": ["fx1"], "with_lev": True})
dest = (tmp / "out-projects" / "PROJ SYNC T2").resolve()
expect = ["sync-track", SRC, "--track", "2", "--from", "A01", "--to", "A02", "--only", "fx1", "mix",
          "--out", str(dest)]
check("sync: argv passed to sync-track exactly", last_call() == expect, str(last_call()))
check("sync: returns 200 and the new folder", code == 200 and data["folder"].endswith("PROJ SYNC T2"), str(data))
check("sync: returns the command line as shown", data["cli"][:4] == ["sync-track", "backups/card/B1/PROJ", "--track", "2"],
      str(data.get("cli")))
check("sync: output of the tool is returned", data["output"] == "copied", repr(data.get("output")))

code, data = sync(track=4, **{"from": "A03", "with_lev": True})
check("sync: no parts and LEV means --with-mix, no --to",
      last_call() == ["sync-track", SRC, "--track", "4", "--from", "A03", "--with-mix",
                      "--out", str((tmp / "out-projects" / "PROJ SYNC T4").resolve())], str(last_call()))
code, _ = sync(track=10, **{"from": "A01", "parts": ["mix", "fx1"]})
check("sync: a bus takes fx1 and mix, in tool order",
      code == 200 and last_call() == ["sync-track", SRC, "--track", "10", "--from", "A01", "--only", "fx1", "mix",
                                      "--out", str((tmp / "out-projects" / "PROJ SYNC T10").resolve())],
      str(last_call()))

# Copy: existing folder is 409 (the copy made above exists)
check("sync: an existing output folder is 409", sync(track=2, **{"from": "A01"})[0] == 409)

# Copy: failure shows the tool's message
code, data = sync(track=7, **{"from": "A01"})
check("sync: a refused copy is 422 with the tool's message",
      code == 422 and "OS 1.5.0" in data.get("output", "") and data["problems"], str(data))

srv.shutdown()
finish()
