"""The Library panel's routes (docs/ui-plan.md, section 4): the library table, tagging, audio for the player,
the library scan and preparing files. Values are checked here before any command runs; the command line is built
from the checked values only, with the --name=value form."""
import csv
import os
import re
import subprocess
import threading
from pathlib import Path

from . import guards

MUSIC = Path("/mnt/Storage/Music/Music")       # read only source for prep
ID = re.compile(r"\d{4}")
KEY = re.compile(r"[A-G][#b]? (major|minor)")
MAX_IDS = 200
MAX_FILES = 50
AUDIO = {".wav", ".aif", ".aiff", ".flac", ".m4a", ".caf", ".mp3"}
KINDS = ("oneshot", "loop", "song")
STATUSES = ["keep", "candidate", "reject", "archive", "remove-candidate"]
STYLE_NAMES = {"dub": "Dub", "ind": "Industrial", "acd": "Acid", "fnk": "Funk", "hse": "House"}


def rows(ctx):
    """Every row of out/library.csv as a dict; no file means no rows."""
    path = ctx.out / "library.csv"
    if not path.is_file():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tag_args(body, known, tvai):
    """(ids, flags) for `tvai tag`, or raise ValueError with a list of problems. A field left out or empty is no
    change; note is changed whenever the key is sent (an empty note clears it)."""
    problems = []
    ids = body.get("ids")
    if not isinstance(ids, list) or not ids:
        raise ValueError(["Select at least one row."])
    if len(ids) > MAX_IDS:
        problems.append(f"Tag at most {MAX_IDS} rows at a time.")
    for i in ids:
        if not isinstance(i, str) or not ID.fullmatch(i):
            problems.append(f"{i!r} is not a four-digit id.")
        elif i not in known:
            problems.append(f"No row has the id {i}.")
    flags = []
    role = str(body.get("role") or "")
    if role and role not in tvai.ROLES:
        problems.append("Choose a role from the list.")
    style = str(body.get("style") or "")
    if style and style not in {c for _, c in tvai.STYLE_WORDS}:
        problems.append("Choose a style from the list.")
    key = str(body.get("key") or "")
    if key and (not KEY.fullmatch(key) or key not in tvai.CAMELOT):
        problems.append('Key must look like "A minor" or "Bb major".')
    energy = body.get("energy")
    if energy not in (None, "", 1, 2, 3, 4, 5, "1", "2", "3", "4", "5"):
        problems.append("Energy must be from 1 to 5.")
    status = str(body.get("status") or "")
    if status and status not in STATUSES:
        problems.append("Choose a status from the list.")
    note = body.get("note")
    if note is not None and (not isinstance(note, str) or len(note) > 200 or "\n" in note):
        problems.append("A note is one line of up to 200 characters.")
    if problems:
        raise ValueError(problems)
    for name, value in (("role", role), ("style", style), ("key", key), ("energy", str(energy or "")),
                        ("status", status)):
        if value:
            flags.append(f"--{name}={value}")
    if note is not None:
        flags.append(f"--note={note}")
    if not flags:
        raise ValueError(["Choose a change to make."])
    return list(ids), flags


def prep_args(body, ctx, music):
    """The `tvai prep` arguments for a request, or ValueError with a list of problems."""
    problems = []
    kind = body.get("kind")
    if kind not in KINDS:
        raise ValueError(["Choose a kind: one-shot, loop or song."])
    files = body.get("files")
    if not isinstance(files, list) or not [f for f in files if isinstance(f, str) and f.strip()]:
        raise ValueError(["Give at least one file path."])
    paths = []
    for f in (x.strip() for x in files if isinstance(x, str) and x.strip()):
        if len(paths) >= MAX_FILES:
            problems.append(f"Prepare at most {MAX_FILES} files at a time.")
            break
        if not f.startswith("/") and not f.startswith("~"):
            problems.append(f"{f} needs its full path, starting with /.")
            continue
        try:
            p = guards.safe_path(f, [ctx.root, music])
        except ValueError as e:
            problems.append(str(e))
            continue
        if not p.is_file():
            problems.append(f"{p} is not a file.")
        elif p.suffix.lower() not in AUDIO:
            problems.append(f"{p.name} is not an audio file.")
        else:
            paths.append(str(p))
    args = ["prep", kind, *paths]
    bpm = body.get("bpm")
    if kind in ("loop", "song"):
        try:
            value = float(bpm)
            if not 20 <= value <= 300:
                raise ValueError
        except (TypeError, ValueError):
            problems.append("Give the BPM, from 20 to 300.")
        else:
            args.append(f"--bpm={value:g}")
    if kind == "loop":
        bars = body.get("bars", 2)
        if not (isinstance(bars, int) and not isinstance(bars, bool) and 1 <= bars <= 64):
            problems.append("Bars must be a whole number from 1 to 64.")
        else:
            args.append(f"--bars={bars}")
    if kind == "oneshot" and body.get("whole") is True:
        args.append("--whole")
    if kind == "song":
        key = str(body.get("key") or "").strip()
        if key:
            if KEY.fullmatch(key):
                args.append(f"--key={key}")
            else:
                problems.append('Key must look like "A minor" or "F# minor", or stay empty.')
        cut = body.get("cut", 8)
        if not (isinstance(cut, int) and not isinstance(cut, bool) and 1 <= cut <= 64):
            problems.append("Section length must be a whole number of bars, from 1 to 64.")
        else:
            args.append(f"--cut={cut}")
    if problems:
        raise ValueError(problems)
    return args


def register(studio, ctx, music=MUSIC):
    import tvai                                 # the tag names, styles and key table come from tvai.py
    lock = threading.Lock()                     # one tag run at a time: lib_write uses one temp file
    env = {**os.environ, "TVAI_OUT": str(ctx.out)}
    known_styles = {c for _, c in tvai.STYLE_WORDS}

    def list_busy():
        return any(j["cmd"] == "list" and j["status"] in ("queued", "running") for j in ctx.runner.list())

    def get_rows(s, r):
        return 200, rows(ctx)

    def get_terms(s, r):
        """The tag choices, from tvai.py, so the page never keeps its own copy."""
        return 200, {"roles": tvai.ROLES, "statuses": STATUSES,
                     "styles": [{"code": c, "name": STYLE_NAMES.get(c, c)} for c in sorted(known_styles)]}

    def scan(s, r):
        return 200, ctx.runner.submit("list", [], scratch=ctx.out).info()

    def tag(s, r):
        with lock:
            if list_busy():
                return 409, {"problems": ["A scan is running. Wait for it to finish, then tag."]}
            try:
                ids, flags = tag_args(r.body, {x.get("id") for x in rows(ctx)}, tvai)
            except ValueError as e:
                return 422, {"problems": e.args[0]}
            res = subprocess.run([*ctx.tvai_cmd, "tag", *ids, *flags], capture_output=True, text=True, env=env,
                                 timeout=300)
            if res.returncode:
                lines = (res.stderr or res.stdout).strip().splitlines()
                return 422, {"problems": lines[-3:] or ["The tag did not change anything."]}
            return 200, {"ok": True, "output": res.stdout.splitlines()}

    def audio(s, r):
        wanted = (r.query.get("id") or [""])[0]
        row = next((x for x in rows(ctx) if ID.fullmatch(wanted) and x.get("id") == wanted), None)
        if not row or not row.get("file"):
            return 404, {"error": "no such file"}
        try:
            p = guards.safe_path(ctx.out / row["file"], [ctx.out])
        except ValueError:
            return 404, {"error": "no such file"}
        if p.suffix.lower() != ".wav" or not p.is_file():
            return 404, {"error": "no such file"}
        return 200, (p.read_bytes(), "audio/wav")

    def prep(s, r):
        try:
            args = prep_args(r.body, ctx, music)
        except ValueError as e:
            return 422, {"problems": e.args[0]}
        scratch = ctx.out if r.body.get("scratch") is False else ctx.scratch   # ticked by default
        try:
            return 200, ctx.runner.submit(args[0], args[1:], scratch=scratch).info()
        except ValueError as e:
            return 422, {"problems": [str(e)]}

    studio.route("GET", "/api/library", get_rows)
    studio.route("GET", "/api/library/terms", get_terms)
    studio.route("POST", "/api/library/scan", scan)
    studio.route("POST", "/api/library/tag", tag)
    studio.route("GET", "/api/library/audio", audio)
    studio.route("POST", "/api/library/prep", prep)
