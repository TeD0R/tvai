"""The Build panel's routes (docs/ui-plan.md, section 4): the spec editor and the three build stages.

The spec editor reads and writes specs/<name>.toml only. The stages run `tvai project` and `tvai arrange` into a NEW
folder under out-projects/ (never the card, never an existing folder). Nothing here copies to the card: that is the
Card panel's gate (tools/studio/card.py), and the page only shows the manual steps.
"""
import re
import tomllib
from pathlib import Path

from . import guards

NAME = re.compile(r"[A-Za-z0-9_-]+")                 # a spec file name, without .toml
FOLDER_BAD = re.compile(r'[/\\:*?"<>|]')            # characters a folder name may not hold (the page says so)
FOLDER_MAX = 24                                      # the longest device-made name seen (docs/findings.md)
SUFFIX = {"sound": " SOUND", "song": "", "arrange": " ARR"}   # the folder name each stage adds (tvai.py)
TRIGS = ("sheet", "spec")
LINE = re.compile(r"at line (\d+)")


def spec_name_ok(name):
    return isinstance(name, str) and bool(NAME.fullmatch(name))


def check_text(text):
    """(problems, line). The TOML parse error comes with its line; the name is required (docs/project-spec.md)."""
    try:
        spec = tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        m = LINE.search(str(e))
        line = int(m.group(1)) if m else None
        return [f"Line {line}: {e}" if line else str(e)], line
    name = spec.get("name")
    if not isinstance(name, str) or not name.strip():
        return ["The spec needs a name = \"...\" at the top (the project name on the device)."], None
    if FOLDER_BAD.search(name):
        return ["The name cannot contain / \\ : * ? \" < > |"], None
    return [], None


def folder_problems(name, stage):
    """What is wrong with the output folder name for a stage, or []. Returns (folder, problems)."""
    name = (name or "").strip()
    if not name:
        return "", ["Give the folder a name."]
    if FOLDER_BAD.search(name) or name in (".", ".."):
        return name, ["The name cannot contain / \\ : * ? \" < > |"]
    folder = name + SUFFIX[stage]
    if len(folder) > FOLDER_MAX:
        return folder, [f"The folder name would be {len(folder)} characters ({folder}); the limit is {FOLDER_MAX}, "
                        f"and the stage adds \"{SUFFIX[stage].strip() or 'nothing'}\" to your name."]
    return folder, []


def register(studio, ctx):
    specs = ctx.root / "specs"

    def spec_path(name):
        if not spec_name_ok(name):
            raise ValueError("A spec name is letters, digits, _ and - only.")
        return guards.safe_path(specs / f"{name}.toml", [specs])

    def list_specs(s, r):
        return 200, sorted(p.stem for p in specs.glob("*.toml"))

    def read_spec(s, r):
        try:
            p = spec_path((r.query.get("name") or [""])[0])
        except ValueError as e:
            return 422, {"problems": [str(e)]}
        if not p.is_file():
            return 404, {"problems": ["No such spec."]}
        return 200, {"name": p.stem, "text": p.read_text(encoding="utf-8")}

    def check(s, r):
        text = r.body.get("text")
        if not isinstance(text, str):
            return 422, {"problems": ["Send the spec text."]}
        problems, line = check_text(text)
        return 200, {"valid": not problems, "problems": problems, "line": line}

    def save(s, r):
        name, text = r.body.get("name"), r.body.get("text")
        if not isinstance(text, str):
            return 422, {"problems": ["Send the spec text."]}
        try:
            p = spec_path(name)
        except ValueError as e:
            return 422, {"problems": [str(e)]}
        problems, _ = check_text(text)
        if problems:
            return 422, {"problems": problems}        # only a spec that passes Check is saved
        if p.exists() and r.body.get("overwrite") is not True:
            return 409, {"problems": [f"specs/{name}.toml exists. Replace it?"], "exists": True}
        p.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
        return 200, {"name": name, "file": ctx.rel(p)}

    def run(s, r):
        b = r.body
        stage = b.get("stage")
        if stage not in SUFFIX:
            return 422, {"problems": ["Choose a stage: sound, song or arrange."]}
        try:
            spec = spec_path(b.get("spec"))
        except ValueError as e:
            return 422, {"problems": [str(e)]}
        if not spec.is_file():
            return 422, {"problems": ["Save the spec first: the build reads the saved file."]}
        problems, _ = check_text(spec.read_text(encoding="utf-8"))
        if problems:
            return 422, {"problems": problems}
        folder, problems = folder_problems(b.get("name"), stage)
        if problems:
            return 422, {"problems": problems}
        try:
            dest = guards.safe_path(ctx.out_projects / folder, [ctx.out_projects])
        except ValueError as e:
            return 422, {"problems": [str(e)]}
        if dest.exists():
            return 409, {"problems": [f"{ctx.rel(dest)} exists. Give the folder another name."]}
        if stage == "arrange":
            trigs = b.get("trigs", "sheet")
            if trigs not in TRIGS:
                return 422, {"problems": ["Section trigs: sheet or spec."]}
            try:
                src = ctx.project_path(b.get("project", ""))
            except ValueError as e:
                return 422, {"problems": [f"Choose the sound sheet in the toolbar first ({e})."]}
            args = ["arrange", str(src), str(spec), "--out", str(dest), "--trigs", trigs]
        else:
            args = ["project", str(spec), "--stage", stage, "--out", str(dest)]
        try:
            job = ctx.runner.submit(args[0], args[1:])
        except ValueError as e:
            return 422, {"problems": [str(e)]}
        return 200, {**job.info(), "folder": folder, "dest": ctx.rel(dest)}

    studio.route("GET", "/api/build/specs", list_specs)
    studio.route("GET", "/api/build/spec", read_spec)
    studio.route("POST", "/api/build/check", check)
    studio.route("POST", "/api/build/save", save)
    studio.route("POST", "/api/build/run", run)
