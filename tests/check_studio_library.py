#!/usr/bin/env python3
"""The Library panel's routes (tools/studio/library.py). Fake tvai, a temporary repository, no card, nothing real
written: library.csv and the WAVs live in a temporary out/ folder that TVAI_OUT points at."""
import csv
import sys
import tempfile
import threading
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT))
import tvai  # noqa: E402
from studio import context, jobs, library  # noqa: E402
from studio.server import Studio  # noqa: E402
from studio_client import check, client, finish, wait  # noqa: E402


def write_wav(path, seconds=0.1):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(48000)
        w.writeframes(b"\x00\x10" * int(48000 * seconds))


tmp = Path(tempfile.mkdtemp(prefix="studio-library-"))
repo = tmp / "repo"
out = repo / "out"
music = tmp / "music"
elsewhere = tmp / "elsewhere"
write_wav(out / "loops" / "a.wav")
write_wav(repo / "escape.wav")          # inside the repository, but outside out/
write_wav(elsewhere / "x.wav")
write_wav(music / "song.wav")
write_wav(repo / "keep.wav")            # a source the prep form may name

with open(out / "library.csv", "w", newline="") as f:
    w = csv.DictWriter(f, tvai.LIB_FIELDS)
    w.writeheader()
    w.writerow({"id": "0001", "file": "loops/a.wav", "kind": "loop", "role": "kick", "style": "dub", "bpm": "120",
                "key": "A minor", "energy": "3", "status": "keep", "note": "warm"})
    w.writerow({"id": "0002", "file": "../escape.wav", "kind": "loop"})
    w.writerow({"id": "0003", "file": str(elsewhere / "x.wav"), "kind": "oneshot"})

fake = tmp / "fake_tvai.py"
fake.write_text("""import os, sys, time
if sys.argv[1] == 'list':
    time.sleep(1.5)                       # keeps a scan running long enough to test the tag refusal
print(' '.join(sys.argv[1:]))
print('TVAI_OUT=' + str(os.environ.get('TVAI_OUT')))
""")

runner = jobs.JobRunner(tmp / "state", [sys.executable, str(fake)])
ctx = context.Context(runner, root=repo, out=out, tvai_cmd=[sys.executable, str(fake)])
studio = Studio(runner)
library.register(studio, ctx, music=music)
srv = studio.serve(0)
threading.Thread(target=srv.serve_forever, daemon=True).start()
call = client(studio)

code, rows = call("GET", "/api/library")
check("rows are listed from library.csv", code == 200 and [r["id"] for r in rows] == ["0001", "0002", "0003"], str(rows))
check("the first row keeps its tags", rows[0]["role"] == "kick" and rows[0]["note"] == "warm", str(rows[0]))
code, terms = call("GET", "/api/library/terms")
check("terms come from tvai.py", code == 200 and "kick" in terms["roles"] and {s["code"] for s in terms["styles"]}
      == {"dub", "ind", "acd", "fnk", "hse"}, str(terms)[:200])
check("no library.csv means no rows",
      library.rows(context.Context(runner, root=repo, out=tmp / "no-such-out")) == [])

code, data = call("GET", "/api/library/audio?id=0001")
check("audio is served for a known id", code == 200 and isinstance(data, bytes) and data[:4] == b"RIFF", str(code))
check("unknown id is 404", call("GET", "/api/library/audio?id=9999")[0] == 404)
check("malformed id is 404", call("GET", "/api/library/audio?id=abc")[0] == 404)
check("a row whose file escapes out/ (relative) is 404", call("GET", "/api/library/audio?id=0002")[0] == 404)
check("a row whose file escapes out/ (absolute) is 404", call("GET", "/api/library/audio?id=0003")[0] == 404)

check("tag: a four-digit id is required", call("POST", "/api/library/tag", {"ids": ["12"], "role": "kick"})[0] == 422)
check("tag: an unknown id is 422", call("POST", "/api/library/tag", {"ids": ["9999"], "role": "kick"})[0] == 422)
check("tag: a role outside tvai's list is 422", call("POST", "/api/library/tag", {"ids": ["0001"], "role": "xylophone"})[0] == 422)
check("tag: energy 6 is 422", call("POST", "/api/library/tag", {"ids": ["0001"], "energy": 6})[0] == 422)
check("tag: a status outside the list is 422", call("POST", "/api/library/tag", {"ids": ["0001"], "status": "gone"})[0] == 422)
check("tag: a bad key is 422", call("POST", "/api/library/tag", {"ids": ["0001"], "key": "H major"})[0] == 422)
check("tag: a note with a line break is 422", call("POST", "/api/library/tag", {"ids": ["0001"], "note": "a\nb"})[0] == 422)
code, bad = call("POST", "/api/library/tag", {"ids": ["0001"]})
check("tag: nothing to change is 422", code == 422 and bad["problems"] == ["Choose a change to make."], str(bad))
code, problems = call("POST", "/api/library/tag", {"ids": ["12", "9999"], "role": "xylophone"})
check("tag: every problem is listed", code == 422 and len(problems["problems"]) == 3, str(problems))

code, scan = call("POST", "/api/library/scan")
check("scan submits the list job", code == 200 and scan["cmd"] == "list", str(scan))
code, refused = call("POST", "/api/library/tag", {"ids": ["0001"], "role": "snare"})
check("tag waits while a scan runs", code == 409, str(code))
final = wait(call, scan["id"])
check("scan runs with TVAI_OUT on out/", final["log"][:2] == ["list", f"TVAI_OUT={out}"], str(final["log"]))

code, saved = call("POST", "/api/library/tag", {"ids": ["0001"], "role": "snare", "style": "acd", "key": "D minor",
                                                  "energy": "4", "status": "keep", "note": "-dash first"})
check("tag runs tvai tag with each value as --name=value", code == 200 and
      saved["output"][0] == "tag 0001 --role=snare --style=acd --key=D minor --energy=4 --status=keep --note=-dash first",
      str(saved))
check("tag runs with TVAI_OUT on out/", saved["output"][1] == f"TVAI_OUT={out}", str(saved))
code, cleared = call("POST", "/api/library/tag", {"ids": ["0001"], "note": ""})
check("an empty note clears the note", code == 200 and cleared["output"][0] == "tag 0001 --note=", str(cleared))

check("prep: a path outside the folders is 422",
      call("POST", "/api/library/prep", {"kind": "oneshot", "files": [str(elsewhere / "x.wav")]})[0] == 422)
check("prep: a card path is 422",
      call("POST", "/api/library/prep", {"kind": "oneshot", "files": ["/run/media/USER/Tonverk/x.wav"]})[0] == 422)
check("prep: a loop without BPM is 422",
      call("POST", "/api/library/prep", {"kind": "loop", "files": [str(repo / "keep.wav")]})[0] == 422)
check("prep: a relative path is 422",
      call("POST", "/api/library/prep", {"kind": "oneshot", "files": ["keep.wav"]})[0] == 422)
check("prep: a song key that is not a key is 422",
      call("POST", "/api/library/prep", {"kind": "song", "files": [str(music / "song.wav")], "bpm": "122",
                                         "key": "H"})[0] == 422)

code, job = call("POST", "/api/library/prep", {"kind": "oneshot", "files": [str(repo / "keep.wav")], "whole": True})
done = wait(call, job["id"])
check("prep oneshot argv, whole clip, TVAI_OUT is the scratch folder",
      done["log"] == [f"prep oneshot {repo / 'keep.wav'} --whole", f"TVAI_OUT={ctx.scratch}"], str(done["log"]))

code, job = call("POST", "/api/library/prep", {"kind": "loop", "files": [str(music / "song.wav")], "bpm": "120",
                                               "bars": 4, "scratch": False})
done = wait(call, job["id"])
check("prep loop argv, and unticked scratch writes to out/",
      done["log"] == [f"prep loop {music / 'song.wav'} --bpm=120 --bars=4", f"TVAI_OUT={out}"], str(done["log"]))

code, job = call("POST", "/api/library/prep", {"kind": "song", "files": [str(music / "song.wav")], "bpm": 122.5,
                                               "key": "A minor", "cut": 4})
done = wait(call, job["id"])
check("prep song argv", done["log"][0] == f"prep song {music / 'song.wav'} --bpm=122.5 --key=A minor --cut=4",
      str(done["log"]))

srv.shutdown()
finish()
