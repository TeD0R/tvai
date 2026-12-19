"""The Pattern panel's routes (docs/ui-plan.md, section 4): one pattern's tracks, its review, and the copy of one
track's sound to other patterns (`tvai sync-track`, always into a NEW local folder under out-projects).

Every route validates its own input and answers (422, {"problems": [...]}) when it is wrong. The command lines are
built here, never from the browser, and run with the Studio's own `tvai` command (ctx.tvai_cmd)."""
import re
import subprocess
import tempfile
from pathlib import Path

from . import arrange, guards

PATTERN = re.compile(r"[A-H](0[1-9]|1[0-6])")
PARTS = ("src", "fx1", "fx2", "lfo", "mix")    # tvproj_sync.PARTS_AUDIO (tracks 1 to 8)
BUS_PARTS = ("fx1", "fx2", "mix")             # tvproj_sync.PARTS_BUS (tracks 9 to 12)
TIMEOUT = 300                                  # seconds for one review or copy


def pattern_name(value):
    """The pattern name, or ValueError."""
    if not isinstance(value, str) or not PATTERN.fullmatch(value):
        raise ValueError(f"{value!r} is not a pattern name (A01 to H16).")
    return value


def last_line(text):
    lines = [x for x in (text or "").strip().splitlines() if x.strip()]
    return lines[-1] if lines else ""


def sync_request(ctx, body):
    """Check a sync request. Returns (problems, plan). plan = {"argv": tvai arguments with absolute paths,
    "shown": the same with paths relative to the repository, "dest": the new folder}; plan is None when wrong."""
    try:
        src = ctx.project_path(body.get("project"))
    except ValueError as e:
        return [str(e)], None
    try:
        names = ctx.patterns(str(body.get("project")))
    except ValueError as e:
        return [str(e)], None
    problems = []
    track = body.get("track")
    if not isinstance(track, int) or isinstance(track, bool) or not 1 <= track <= 12:
        problems.append("Pick a track from 1 to 12.")
    frm = body.get("from")
    try:
        pattern_name(frm)
        if frm not in names:
            problems.append(f"{frm} is not a pattern in this project.")
    except ValueError as e:
        problems.append(str(e))
    to = body.get("to") or []
    if not isinstance(to, list):
        problems.append("The target patterns must be a list.")
        to = []
    for name in to:
        if name == frm:
            problems.append(f"{name} is the source pattern; it cannot also be a target.")
        elif name not in names:
            problems.append(f"{name} is not a pattern in this project.")
    targets = [n for n in names if n in to and n != frm]
    parts = body.get("parts") or []
    if not isinstance(parts, list) or any(not isinstance(x, str) for x in parts):
        problems.append("The parts must be a list of names.")
        parts = []
    allowed = PARTS if isinstance(track, int) and track <= 8 else BUS_PARTS
    bad = [x for x in parts if x not in allowed]
    if bad:
        problems.append(f"{', '.join(bad)} is not a part of track {track}; choose from {', '.join(allowed)}.")
    if problems:
        return problems, None
    picked = [x for x in allowed if x in parts]          # in the tool's order, no repeats
    lev = body.get("with_lev") is True                   # LEV, ROUT and sends: the mix node
    argv = ["sync-track", str(src), "--track", str(track), "--from", frm]
    shown = ["sync-track", ctx.rel(src), "--track", str(track), "--from", frm]
    if targets:
        argv += ["--to", *targets]
        shown += ["--to", *targets]
    if picked:
        only = picked + (["mix"] if lev and "mix" not in picked else [])
        argv += ["--only", *only]
        shown += ["--only", *only]
    elif lev:
        argv.append("--with-mix")
        shown.append("--with-mix")
    dest = ctx.out_projects / f"{src.name} SYNC T{track}"
    try:
        guards.safe_path(dest, [ctx.out_projects])
    except ValueError as e:
        return [str(e)], None
    argv += ["--out", str(dest)]
    shown += ["--out", ctx.rel(dest)]
    return [], {"argv": argv, "shown": shown, "dest": dest}


def register(studio, ctx):
    def summary(s, r):
        try:
            src = ctx.project_path((r.query.get("project") or [""])[0])
            pat = pattern_name((r.query.get("pattern") or [""])[0])
            data = arrange.load_pattern(src, pat)
        except ValueError as e:
            return 422, {"problems": [str(e)]}
        return 200, {"pattern": data, "project": src.name}

    def review(s, r):
        try:
            src = ctx.project_path(r.body.get("project"))
            pat = pattern_name(r.body.get("pattern"))
        except ValueError as e:
            return 422, {"problems": [str(e)]}
        with tempfile.TemporaryDirectory(prefix="studio-review-") as tmp:
            out = Path(tmp) / "review.md"
            argv = ctx.tvai_cmd + ["review", str(src), "--pattern", pat, "--out", str(out)]
            try:
                p = subprocess.run(argv, capture_output=True, text=True, cwd=ctx.root, timeout=TIMEOUT)
            except subprocess.TimeoutExpired:
                return 422, {"problems": [f"The review took more than {TIMEOUT // 60} minutes and was stopped."]}
            if p.returncode or not out.is_file():
                return 422, {"problems": [last_line(p.stderr) or last_line(p.stdout) or "The review failed."],
                             "output": (p.stdout + p.stderr).strip()}
            markdown = out.read_text()
        return 200, {"markdown": markdown, "cli": ["review", ctx.rel(src), "--pattern", pat]}

    def sync(s, r):
        problems, plan = sync_request(ctx, r.body)
        if problems:
            return 422, {"problems": problems}
        dest = plan["dest"]
        if dest.exists():
            return 409, {"problems": [f"{ctx.rel(dest)} already exists. Remove the old folder yourself, or copy "
                                      "again with another source name."]}
        ctx.out_projects.mkdir(exist_ok=True)
        try:
            p = subprocess.run(ctx.tvai_cmd + plan["argv"], capture_output=True, text=True, cwd=ctx.root,
                               timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            return 422, {"problems": [f"The copy took more than {TIMEOUT // 60} minutes and was stopped."]}
        output = (p.stdout + p.stderr).strip()
        ok = p.returncode == 0
        return (200 if ok else 422), {
            "ok": ok, "output": output, "folder": ctx.rel(dest), "cli": plan["shown"],
            "problems": [] if ok else ["The copy failed. A project saved on OS 1.5.0 may be refused by the writer; "
                                       "the tool's message is in the output."]}

    studio.route("GET", "/api/pattern/summary", summary)
    studio.route("POST", "/api/pattern/review", review)
    studio.route("POST", "/api/pattern/sync", sync)
