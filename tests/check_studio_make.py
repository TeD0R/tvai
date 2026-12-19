#!/usr/bin/env python3
"""The Make panel's routes (tools/studio/make.py) and its page files. Fake tvai, no model, no GPU, nothing mounted."""
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
from studio import context, jobs, make  # noqa: E402
from studio.server import Studio  # noqa: E402
from studio_client import check, client, finish, wait  # noqa: E402

tmp = Path(tempfile.mkdtemp(prefix="studio-make-")).resolve()
(tmp / "specs/song").mkdir(parents=True)
(tmp / "specs/song/scout-turbo.toml").write_text('[tvai]\nmodel = "turbo"\n')
(tmp / "specs/song/reference-sft.toml").write_text('[tvai]\nmodel = "sft"\n')
(tmp / "lyrics").mkdir()
(tmp / "lyrics/a.txt").write_text("[Verse]\nsea and dawn\n")
(tmp / "lyrics/b.txt").write_text("[Verse]\nya habibi, sea and dawn\n")
for rel in ("out/songs/s1/s1_full.wav", "out/eval/eval_full.wav", "out-scratch/songs/s2/s2_full.wav",
            "out/songs/s1/stems/s1_vocals_full.wav", "out/kit/oneshots/kick/a.wav", "out/kit/oneshots/kick/b.wav",
            "out/kit/oneshots/kick/c.wav", "out/notes.txt"):
    (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
    (tmp / rel).write_bytes(b"RIFF")
fake = tmp / "fake.py"
# prints the argv and TVAI_OUT as one JSON line, so the log can be compared exactly
fake.write_text("import json, os, sys\n"
                "print(json.dumps({'argv': sys.argv[1:], 'tvai_out': os.environ.get('TVAI_OUT')}))\n"
                "sys.exit(1 if '--fail' in sys.argv else 0)\n")
runner = jobs.JobRunner(tmp / "state", [sys.executable, str(fake)])
ctx = context.Context(runner, root=tmp)
studio = Studio(runner)
make.register(studio, ctx)
srv = studio.serve(0)
threading.Thread(target=srv.serve_forever, daemon=True).start()
call = client(studio)
SCRATCH = str(ctx.scratch)
SONG = str(tmp / "out/songs/s1/s1_full.wav")
SCRATCH_SONG = str(tmp / "out-scratch/songs/s2/s2_full.wav")
STEM = str(tmp / "out/songs/s1/stems/s1_vocals_full.wav")
SCOUT = str(tmp / "specs/song/scout-turbo.toml")
LYRICS_A = str(tmp / "lyrics/a.txt")
KEYWORDS_ALL = ("love, organic sound, orphic repetition, timbre, deep atmosphere, sonic field, integrated loudness, "
                "noise spectre")
GOOD_CAPTION = f"{KEYWORDS_ALL}, warm dry close mix, short subtle room reverb, uplifting hypnotic"


def run(body):
    """POST /api/make, wait for the job, return (its argv, its TVAI_OUT)."""
    code, j = call("POST", "/api/make", body)
    if code != 200:
        return code, j
    d = wait(call, j["id"])
    line = json.loads(d["log"][0])
    return line["argv"], line["tvai_out"], d


def refused(body):
    code, j = call("POST", "/api/make", body)
    return code == 422 and bool(j.get("problems")), j


before = len(runner.list())
argv, out, d = run({"cmd": "sfx", "prompt": "deep kick, dry", "n": 4, "dur": 3, "seed": -1, "scratch": True})
check("sfx argv", argv == ["sfx", "deep kick, dry", "-n", "4", "--seed", "-1", "--dur", "3"], str(argv))
check("sfx scratch sets TVAI_OUT", out == SCRATCH, str(out))
check("sfx job is listed with its argv", d["args"][0] == "deep kick, dry" and d["scratch"] == SCRATCH)

argv, out, _ = run({"cmd": "sfx", "prompt": "rim, bright", "n": 2, "dur": 4, "seed": 7, "texture": True,
                    "scratch": False})
check("sfx texture argv", argv == ["sfx", "rim, bright", "-n", "2", "--seed", "7", "--dur", "4", "--texture"], str(argv))
check("sfx without scratch does not set TVAI_OUT", out != SCRATCH, str(out))

argv, out, _ = run({"cmd": "loop", "prompt": "hats 16ths", "bpm": "122", "bars": 2, "n": 4, "seed": -1,
                    "scratch": False})
check("loop argv", argv == ["loop", "hats 16ths", "--bpm", "122", "--bars", "2", "-n", "4", "--seed", "-1"], str(argv))

argv, out, _ = run({"cmd": "kit", "name": "AI Dub 1", "style": "", "seed": -1, "files": ["", "", "", "", "", "", "", ""],
                    "scratch": False})
check("kit generate argv", argv == ["kit", "AI Dub 1", "--style", "dub techno", "--seed", "-1"], str(argv))
K = [str(tmp / f"out/kit/oneshots/kick/{x}.wav") for x in "ab"]
argv, out, _ = run({"cmd": "kit", "name": "AI Dub 2", "files": K + ["", "", "", "", "", ""], "scratch": False})
check("kit files argv keeps the order given", argv == ["kit", "AI Dub 2", *K], str(argv))

song_body = {"cmd": "song", "caption": GOOD_CAPTION, "bpm": "122", "key": "A minor", "bars": 128, "takes": 1,
             "seed": -1, "preset": "specs/song/scout-turbo.toml", "lyrics": "a.txt", "lang": "ar",
             "instrumental": False, "own_caption": False, "eval": True, "name": "test1", "scratch": True}
argv, out, _ = run(song_body)
check("song argv", argv == ["song", GOOD_CAPTION, "--bpm", "122", "--key", "A minor", "--bars", "128", "-n", "1",
                            "--seed", "-1", "--preset", SCOUT, "--lang", "ar", "--lyrics", LYRICS_A, "--eval",
                            "--name", "test1"], str(argv))
check("song scratch sets TVAI_OUT", out == SCRATCH, str(out))
argv, out, _ = run({**song_body, "takes": 2, "seed": 42, "eval": False, "lyrics": "", "instrumental": True,
                    "own_caption": True, "name": "", "scratch": False, "preset": "specs/song/reference-sft.toml"})
check("song instrumental, own caption, two takes",
      argv == ["song", GOOD_CAPTION, "--bpm", "122", "--key", "A minor", "--bars", "128", "-n", "2", "--seed", "42",
               "--preset", str(tmp / "specs/song/reference-sft.toml"), "--lang", "ar", "--instrumental",
               "--own-caption"], str(argv))

argv, out, _ = run({"cmd": "stems", "song": SONG})
check("stems argv", argv == ["stems", SONG], str(argv))
check("stems on a song in out runs without scratch", out != SCRATCH, str(out))
argv, out, _ = run({"cmd": "stems", "song": SCRATCH_SONG})
check("stems on a scratch song runs in scratch", argv == ["stems", SCRATCH_SONG] and out == SCRATCH, str(argv))

argv, out, _ = run({"cmd": "vocal-chops", "stem": STEM, "bpm": "122", "src_bpm": "", "key": "", "name": "",
                    "max_bars": 4, "pickup_steps": 8})
check("vocal-chops argv", argv == ["vocal-chops", STEM, "--bpm", "122", "--max-bars", "4", "--pickup-steps", "8"],
      str(argv))
argv, _, _ = run({"cmd": "vocal-chops", "stem": STEM, "bpm": 122, "src_bpm": 120, "key": "D minor", "name": "v1",
                  "max_bars": 2, "pickup_steps": 4})
check("vocal-chops with src, key and name",
      argv == ["vocal-chops", STEM, "--bpm", "122", "--max-bars", "2", "--pickup-steps", "4", "--src-bpm", "120",
               "--key", "D minor", "--name", "v1"], str(argv))

before_bad = len(runner.list())
bad = [
    ("bpm not a number", {"cmd": "loop", "prompt": "x", "bpm": "fast"}),
    ("bpm out of range", {"cmd": "loop", "prompt": "x", "bpm": "1000"}),
    ("song bpm zero", {**song_body, "bpm": "0"}),
    ("song bars float", {**song_body, "bars": 12.5}),
    ("bad key", {**song_body, "key": "a minor"}),
    ("key with another scale", {**song_body, "key": "C dorian"}),
    ("preset outside the list", {**song_body, "preset": "specs/song/nope.toml"}),
    ("preset path outside", {**song_body, "preset": "/etc/passwd"}),
    ("lyrics outside lyrics/", {**song_body, "lyrics": "../secret.txt"}),
    ("instrumental with lyrics", {**song_body, "instrumental": True}),
    ("prompt starts with a dash", {"cmd": "sfx", "prompt": "--help"}),
    ("loop prompt starts with a dash", {"cmd": "loop", "prompt": "-x", "bpm": "120"}),
    ("song caption starts with a dash", {**song_body, "caption": "-n 9"}),
    ("kit name starts with a dash", {"cmd": "kit", "name": "-x", "files": []}),
    ("kit file on the card", {"cmd": "kit", "name": "K", "files": ["/run/media/USER/Tonverk/a.wav"]}),
    ("kit file outside the folders", {"cmd": "kit", "name": "K", "files": ["/etc/hosts"]}),
    ("kit gap", {"cmd": "kit", "name": "K", "files": ["", K[1]]}),
    ("kit too many slots", {"cmd": "kit", "name": "K", "files": K * 5}),
    ("stems on a card path", {"cmd": "stems", "song": "/run/media/USER/Tonverk/x_full.wav"}),
    ("stems on an evaluation take", {"cmd": "stems", "song": str(tmp / "out/eval/eval_full.wav")}),
    ("stems on a file that is not offered", {"cmd": "stems", "song": str(tmp / "out/notes.txt")}),
    ("vocal chops on a card path", {"cmd": "vocal-chops", "stem": "/run/media/USER/Tonverk/v.wav", "bpm": "122"}),
    ("vocal chops with a bad key", {"cmd": "vocal-chops", "stem": STEM, "bpm": "122", "key": "H"}),
    ("unknown command", {"cmd": "push"}),
]
for name, body in bad:
    ok, j = refused(body)
    check(f"422: {name}", ok, str(j))
check("refused requests start no job", len(runner.list()) == before_bad,
      f"{len(runner.list()) - before_bad} started")

code, j = call("POST", "/api/make", {"cmd": "sfx", "prompt": "--help"})
check("the problems come back as a list", code == 422 and isinstance(j["problems"], list), str(j))

# warnings: they come back, never a 422, for a prompt that breaks a rule
code, j = call("POST", "/api/make/check", {"kind": "song", "caption": GOOD_CAPTION, "lyrics": "a.txt", "key": "A major"})
check("a clean caption gives no warnings", code == 200 and j["warnings"] == [], str(j))
code, j = call("POST", "/api/make/check", {"kind": "song", "caption": "melancholic " + GOOD_CAPTION, "key": "A major"})
check("sad mood words warn", code == 200 and any("sad mood" in w for w in j["warnings"]), str(j))
code, j = call("POST", "/api/make/check", {"kind": "song", "caption": "warm dry close mix, short subtle room reverb",
                                           "key": "A major"})
check("missing keywords warn", code == 200 and any("eight keywords" in w for w in j["warnings"]), str(j))
code, j = call("POST", "/api/make/check", {"kind": "song", "caption": f"{KEYWORDS_ALL}, warm wet hall, uplifting",
                                           "key": "A major"})
check("no dry or little reverb warns", code == 200 and any("reverb" in w for w in j["warnings"]), str(j))
long_caption = GOOD_CAPTION + ", warm lush pad" * 60
code, j = call("POST", "/api/make/check", {"kind": "song", "caption": long_caption, "key": "A major"})
check("a long caption warns about tokens", code == 200 and any("tokens" in w for w in j["warnings"]), str(j))
code, j = call("POST", "/api/make/check", {"kind": "song", "caption": GOOD_CAPTION, "lyrics": "b.txt", "key": "A major"})
check("banned lyric phrase warns", code == 200 and any("habibi" in w for w in j["warnings"]), str(j))
code, j = call("POST", "/api/make/check", {"kind": "song", "caption": GOOD_CAPTION, "key": "A minor"})
check("minor key warns", code == 200 and any("minor" in w for w in j["warnings"]), str(j))
code, j = call("POST", "/api/make/check", {"kind": "sound", "caption": "kick, dry"})
check("a sound prompt gets the keyword warning only",
      code == 200 and len(j["warnings"]) == 1 and "eight keywords" in j["warnings"][0], str(j))
check("every warning is one line", all("\n" not in w and w for w in
                                     call("POST", "/api/make/check", {"kind": "song", "caption": "sad", "key": "A minor",
                                                                      "lyrics": "b.txt"})[1]["warnings"]))
code, j = call("POST", "/api/make/check", {"kind": "song", "caption": GOOD_CAPTION, "lyrics": "../x.txt"})
check("a lyrics name outside the list is 422", code == 422, str(j))

code, opt = call("GET", "/api/make/options")
check("options list the presets, default first", opt["default_preset"] == "specs/song/scout-turbo.toml"
      and "specs/song/reference-sft.toml" in opt["presets"], str(opt))
check("options list lyrics files", opt["lyrics"] == ["a.txt", "b.txt"], str(opt["lyrics"]))
songs = [s["id"] for s in opt["songs"]]
check("options list songs under out and scratch (repository-relative), not evaluation takes",
      ctx.rel(SONG) in songs and ctx.rel(SCRATCH_SONG) in songs and not any("eval" in x for x in songs)
      and not any("stems" in x for x in songs), str(songs))
check("options list the vocal stem", any(s["name"] == "s1_vocals_full.wav" for s in opt["vocal_stems"]), str(opt))

# static page: ids, no innerHTML, syntax
html = (ROOT / "tools/studio/static/make.html").read_text()
js = (ROOT / "tools/studio/static/make.js").read_text()
ids = re.findall(r'\bid="([^"]+)"', html)
check("every element id in make.html starts with make-", ids and all(i.startswith("make-") for i in ids),
      str([i for i in ids if not i.startswith("make-")]))
check("make.js never writes HTML from data", "innerHTML" not in js and "outerHTML" not in js)
node = subprocess.run(["node", "--check", str(ROOT / "tools/studio/static/make.js")], capture_output=True, text=True)
check("node --check make.js", node.returncode == 0, node.stderr.strip())

srv.shutdown()
finish()
