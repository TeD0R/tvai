#!/usr/bin/env python3
"""The Build panel's routes (tools/studio/build.py): spec editor and the three stages. Fake tvai, temp root,
no card, no RocksDB, nothing written to the real specs/ or out-projects/."""
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
from studio import build, context, jobs  # noqa: E402
from studio.server import Studio  # noqa: E402
from studio_client import check, client, finish, wait  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="studio-build-")).resolve()
(tmp / "specs").mkdir()
SPEC = 'name = "A TEST"\nbpm = 128\n'
(tmp / "specs" / "a.toml").write_text(SPEC)
proj = tmp / "backups/card/B1/PROJ"
proj.mkdir(parents=True)
(proj / "CURRENT").write_text("MANIFEST-000001\n")
fake = tmp / "fake.py"
fake.write_text("import sys\nprint(' '.join(sys.argv[1:]))\n")   # echoes its argv: the test reads the exact command

runner = jobs.JobRunner(tmp / "state", [sys.executable, str(fake)])
ctx = context.Context(runner, root=tmp, tvai_cmd=[sys.executable, str(fake)])
studio = Studio(runner)
build.register(studio, ctx)
srv = studio.serve(0)
threading.Thread(target=srv.serve_forever, daemon=True).start()
call = client(studio)

spec = tmp / "specs" / "a.toml"
out = tmp / "out-projects"
projpath = "backups/card/B1/PROJ"

# spec editor
code, names = call("GET", "/api/build/specs")
check("list specs names the saved files", code == 200 and names == ["a"], str(names))
code, d = call("GET", "/api/build/spec?name=a")
check("read a spec returns its text", code == 200 and d.get("text") == SPEC, str(d))
check("read with a bad name is 422", call("GET", "/api/build/spec?name=..%2Fa")[0] == 422)
check("read a missing spec is 404", call("GET", "/api/build/spec?name=nope")[0] == 404)
check("save with a bad name is 422", call("POST", "/api/build/save", {"name": "a b", "text": SPEC})[0] == 422)
check("check with no text is 422", call("POST", "/api/build/check", {"text": 3})[0] == 422)

code, d = call("POST", "/api/build/check", {"text": 'name = "x"\nbad = \n'})
check("parse error reports the line", code == 200 and d["valid"] is False and d["line"] == 2
      and d["problems"] and "Line 2" in d["problems"][0], str(d))
code, d = call("POST", "/api/build/check", {"text": "bpm = 128\n"})
check("a spec without a name fails Check", d["valid"] is False and "name" in d["problems"][0], str(d))
code, d = call("POST", "/api/build/check", {"text": 'name = "a/b"\n'})
check("a name with a folder character fails Check", d["valid"] is False, str(d))
code, d = call("POST", "/api/build/check", {"text": SPEC})
check("a valid spec passes Check", code == 200 and d == {"valid": True, "problems": [], "line": None}, str(d))

code, d = call("POST", "/api/build/save", {"name": "b", "text": SPEC})
check("save a new spec", code == 200 and (tmp / "specs" / "b.toml").read_text() == SPEC + "", str(d))
code, d = call("POST", "/api/build/save", {"name": "b", "text": SPEC + "# changed\n"})
check("save over an existing spec without overwrite is 409", code == 409 and d.get("exists") is True, str(d))
check("409 leaves the old text", (tmp / "specs" / "b.toml").read_text() == SPEC)
code, d = call("POST", "/api/build/save", {"name": "b", "text": SPEC + "# changed\n", "overwrite": True})
check("save with overwrite true replaces it", code == 200 and (tmp / "specs" / "b.toml").read_text().endswith("changed\n"))
code, d = call("POST", "/api/build/save", {"name": "c", "text": "name ="})
check("a spec that fails Check is not saved", code == 422 and not (tmp / "specs" / "c.toml").exists(), str(d))

# stages: exact argv
code, d = call("POST", "/api/build/run", {"stage": "sound", "spec": "a", "name": "X"})
check("sound stage starts", code == 200 and d["folder"] == "X SOUND" and d["dest"] == "out-projects/X SOUND", str(d))
check("sound stage argv is exact",
      wait(call, d["id"])["log"] == [f"project {spec} --stage sound --out {out / 'X SOUND'}"])

code, d = call("POST", "/api/build/run", {"stage": "song", "spec": "a", "name": "Y"})
check("song stage argv is exact",
      code == 200 and wait(call, d["id"])["log"] == [f"project {spec} --stage song --out {out / 'Y'}"])

code, d = call("POST", "/api/build/run", {"stage": "arrange", "spec": "a", "name": "Z", "trigs": "spec",
                                           "project": projpath})
check("arrange stage argv is exact", code == 200 and d["folder"] == "Z ARR"
      and wait(call, d["id"])["log"] == [f"arrange {proj} {spec} --out {out / 'Z ARR'} --trigs spec"])

code, d = call("POST", "/api/build/run", {"stage": "arrange", "spec": "a", "name": "Z2", "project": projpath})
check("arrange defaults to the sheet trigs",
      code == 200 and wait(call, d["id"])["log"][0].endswith("--trigs sheet"))

# stages: refusals
(out / "Exists SOUND").mkdir(parents=True)
check("an existing output folder is 409",
      call("POST", "/api/build/run", {"stage": "sound", "spec": "a", "name": "Exists"})[0] == 409)
check("a folder name with a slash is 422",
      call("POST", "/api/build/run", {"stage": "sound", "spec": "a", "name": "a/b"})[0] == 422)
check("a blank folder name is 422",
      call("POST", "/api/build/run", {"stage": "song", "spec": "a", "name": "  "})[0] == 422)
code, d = call("POST", "/api/build/run", {"stage": "sound", "spec": "a", "name": "x" * 19})
check("a folder over 24 characters with its suffix is 422", code == 422 and "24" in d["problems"][0], str(d))
check("a stage that is not one of three is 422",
      call("POST", "/api/build/run", {"stage": "push", "spec": "a", "name": "Q"})[0] == 422)
check("a spec not saved yet is 422",
      call("POST", "/api/build/run", {"stage": "song", "spec": "missing", "name": "Q"})[0] == 422)
check("an arrange with a bad project is 422",
      call("POST", "/api/build/run", {"stage": "arrange", "spec": "a", "name": "Q", "trigs": "sheet",
                                       "project": "backups/card/NOPE"})[0] == 422)
check("an arrange project outside the folders is 422",
      call("POST", "/api/build/run", {"stage": "arrange", "spec": "a", "name": "Q", "trigs": "sheet",
                                       "project": "../etc"})[0] == 422)
check("an arrange with a bad trigs value is 422",
      call("POST", "/api/build/run", {"stage": "arrange", "spec": "a", "name": "Q", "trigs": "all",
                                       "project": projpath})[0] == 422)
srv.shutdown()
finish()
