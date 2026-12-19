"""The Arrange panel: one device-made pattern laid out as a song.

Build runs `tvai song-rows`: one row per section over the one pattern, which is never copied or changed (user rule
2026-12-11, memory new-patterns-leave-mine). `tvai arrange-pattern` (a pattern copy per section) stays as the legacy
route, offered only under Advanced.
"""
import json
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import arrangement  # noqa: E402

from . import guards  # noqa: E402

PROJ_PY = ROOT / "vendor/rocksdb/.venv/bin/python"
REFS = ROOT / "docs/data/ref-arrangements"


def load_pattern(src, pattern):
    with tempfile.NamedTemporaryFile(suffix=".json") as f:
        r = subprocess.run([str(PROJ_PY), str(ROOT / "tools/tvproj_pattern.py"), str(src), "--pattern", pattern,
                            "--json", f.name], capture_output=True, text=True)
        if r.returncode:
            raise ValueError(r.stderr.strip() or r.stdout.strip())
        return json.loads(Path(f.name).read_text())


def references(refs=REFS):
    out = []
    for f in sorted(Path(refs).glob("*.json")):
        try:
            r = json.loads(f.read_text())
        except json.JSONDecodeError:
            continue
        shape = " ".join(f"{p['label']} {p['bars']}" for p in r["parts"])
        out.append({"id": f.stem, "name": r["name"], "bpm": r["bpm"], "bars": r["bars"], "shape": shape,
                    "parts": [{"label": p["label"], "bars": p["bars"]} for p in r["parts"]],
                    "reliable": arrangement.reliability(r) == "ok"})
    return sorted(out, key=lambda x: (not x["reliable"], x["name"].lower()))


ROWS_MAX = 99  # manual 10.11


def plan_problems(plan, pattern, legacy=False):
    """What the page can check before a build (tools/tvsong.py and tools/tvproj_arrange_pattern.py check again)."""
    out = []
    name = plan.get("name", "").strip()
    if not name:
        out.append("Give the project a name.")
    elif len(name) > 24:
        out.append(f"The name has {len(name)} characters; the longest device-made name seen is 24.")
    elif re.search(r'[/\\:*?"<>|]', name) or name in (".", ".."):
        out.append("The name cannot contain / \\ : * ? \" < > |")
    if not plan.get("sections"):
        out.append("Add at least one section.")
    if not legacy and len(plan.get("sections", [])) > ROWS_MAX:
        out.append(f"A song holds {ROWS_MAX} rows.")
    tracks = {t["n"] for t in pattern["tracks"]}
    for k, s in enumerate(plan.get("sections", []), 1):
        bars = s.get("bars")
        if not isinstance(bars, int) or isinstance(bars, bool) or bars < 1:
            out.append(f"Section {k}: bars must be a whole number, 1 or more.")
        elif legacy and bars > 16 and bars % 16:
            out.append(f"Section {k}: above 16 bars, use a multiple of 16 (it plays as 16-bar repeats).")
        elif not legacy and pattern.get("steps") and (bars * 16) % pattern["steps"]:
            out.append(f"Section {k}: {bars} bars do not divide into plays of {pattern['steps']} steps.")
        if set(s.get("play", [])) - tracks:
            out.append(f"Section {k}: plays a track the pattern does not have.")
    return out


def to_toml(plan):
    q = lambda s: json.dumps(s, ensure_ascii=False)  # noqa: E731
    lines = ["# Arrangement plan (docs/project-spec.md, 'Arrangement plan from one pattern'); edited in tvai ui.",
             f"name = {q(plan['name'].strip())}", f"source = {q(plan.get('source', 'A01'))}"]
    if plan.get("reference"):
        lines.append(f"reference = {q(plan['reference'])}")
    if plan.get("replace"):
        lines.append("replace = true")
    lines.append("")
    for s in plan["sections"]:
        lines += ["[[sections]]", f"label = {q(s.get('label', ''))}", f"bars = {int(s['bars'])}",
                  f"play = [{', '.join(str(n) for n in sorted(s.get('play', [])))}]"]
        drop = {k: sorted(v) for k, v in s.get("drop", {}).items() if v and int(k) in s.get("play", [])}
        if drop:
            lines.append("drop = { " + ", ".join(f"{k} = [{', '.join(map(str, v))}]" for k, v in sorted(drop.items())) + " }")
        if s.get("note"):
            lines.append(f"note = {q(s['note'])}")
        lines.append("")
    return "\n".join(lines)


def default_name(project):
    """"<project> SONG" within 24 characters, cut at a word, not in the middle of one."""
    words = project.removesuffix(" ARR").split()
    while len(words) > 1 and len(" ".join(words)) > 19:
        words.pop()
    return f"{' '.join(words)[:19]} SONG"


def register(studio, ctx, refs=REFS):
    """Add the Arrange routes."""
    loaded = {}

    def open_state(pid, pat):
        """(pattern summary, plan file, project folder) of one project and pattern, or ValueError."""
        src = ctx.project_path(pid)
        if not re.fullmatch(r"[A-H](0[1-9]|1[0-6])", str(pat)):
            raise ValueError(f"{pat!r} is not a pattern name")
        key = (str(src), pat, (src / "CURRENT").stat().st_mtime)
        if key not in loaded:
            loaded[key] = load_pattern(src, pat)
        plan_path = ctx.root / "specs" / "arrange" / f"{src.name} {pat}.toml"
        if ctx.plan_file and ctx.plan_file[:2] == (ctx.rel(src), pat):
            plan_path = ctx.plan_file[2]
        return loaded[key], plan_path, src

    def get_state(s, r):
        try:
            pattern, plan_path, src = open_state((r.query.get("project") or [""])[0],
                                                 (r.query.get("pattern") or ["A01"])[0])
            plan = tomllib.loads(plan_path.read_text()) if plan_path.exists() else \
                {"name": default_name(src.name), "source": pattern["pattern"], "sections": []}
        except (ValueError, tomllib.TOMLDecodeError) as e:
            return 422, {"problems": [str(e)]}
        return 200, {"pattern": pattern, "plan": plan, "references": references(refs), "project": src.name,
                     "plan_path": ctx.rel(plan_path)}

    def suggest(s, r):
        f = Path(refs) / (str(r.body.get("reference", "")) + ".json")
        if not f.resolve().is_relative_to(Path(refs).resolve()) or not f.exists():
            return 404, {"error": "unknown reference"}
        try:
            pattern, _, _ = open_state(r.body.get("project"), r.body.get("pattern"))
        except ValueError as e:
            return 422, {"problems": [str(e)]}
        plan, notes = arrangement.suggest(pattern, json.loads(f.read_text()), r.body.get("name"))
        return 200, {"plan": plan, "notes": notes}

    def save_or_build(s, r):
        plan = r.body.get("plan", {})
        legacy = r.body.get("legacy") is True
        build = r.path.endswith("/build")
        try:
            pattern, plan_path, src = open_state(r.body.get("project"), r.body.get("pattern"))
        except ValueError as e:
            return 422, {"problems": [str(e)]}
        bad = plan_problems(plan, pattern, legacy)
        if bad:
            return 422, {"problems": bad}
        plan["source"] = pattern["pattern"]
        dest = ctx.out_projects / plan["name"].strip()
        if build:
            try:
                guards.safe_path(dest, [ctx.out_projects])
            except ValueError as e:
                return 422, {"problems": [str(e)]}
            if dest.exists():
                return 409, {"problems": [f"{ctx.rel(dest)} already exists. Rename the project, or remove the old "
                                          "folder yourself."]}
        plan_path.parent.mkdir(parents=True, exist_ok=True)
        plan_path.write_text(to_toml(plan))
        if not build:
            return 200, {"saved": ctx.rel(plan_path)}
        cmd = "arrange-pattern" if legacy else "song-rows"
        ctx.out_projects.mkdir(exist_ok=True)
        p = subprocess.run(ctx.tvai_cmd + [cmd, str(src), str(plan_path), "--out", str(dest)],
                           capture_output=True, text=True, cwd=ctx.root)
        output = (p.stdout + p.stderr).strip()
        return (200 if p.returncode == 0 else 422), {
            "ok": p.returncode == 0, "output": output, "folder": ctx.rel(dest),
            "warnings": [x[len("WARNING: "):] for x in output.splitlines() if x.startswith("WARNING: ")],
            "problems": [] if p.returncode == 0 else ["The build failed; see the output."]}

    studio.route("GET", "/api/arrange/state", get_state)
    studio.route("POST", "/api/arrange/suggest", suggest)
    studio.route("POST", "/api/arrange/save", save_or_build)
    studio.route("POST", "/api/arrange/build", save_or_build)
