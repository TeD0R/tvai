"""The Jobs panel's routes (docs/ui-plan.md, section 4). The job list and the live log use the job API in server.py;
here are the result files: the WAV paths a job printed that exist inside the job's output folders.

A result file is served only when it sits inside ctx.out or the job's scratch folder after resolving symlinks,
so a printed `../../x.wav` or a link out of the folder gives 404."""
import re
from pathlib import Path

from . import guards

WAV_END = re.compile(r"\.wav(?=\s|$)")


def roots(ctx, job):
    """The folders a job's result files may sit in: its scratch folder (TVAI_OUT for that job) and ctx.out."""
    out = [Path(ctx.out).resolve()]
    if job.scratch:
        out.insert(0, Path(job.scratch).resolve())
    return out


def _inside(p, folders):
    return any(p == f or p.is_relative_to(f) for f in folders)


def result_files(job, folders):
    """[(text, path)]: every WAV path named in the job's log that is an existing file inside folders, in log order,
    each path once. A path printed relative to a folder is tried against each folder, scratch first."""
    found, seen = [], set()
    for line in job.lines:
        for m in WAV_END.finditer(line):
            end = m.end()
            starts = [i for i in range(end) if i == 0 or line[i - 1].isspace()]
            for s in starts:                 # longest candidate first; the first existing file wins
                text = line[s:end].strip()
                hit = None
                for base in folders:
                    try:
                        p = Path(text) if Path(text).is_absolute() else base / text
                        p = p.resolve()
                    except (OSError, RuntimeError, ValueError):
                        continue
                    if _inside(p, folders) and not guards.on_card(p) and p.is_file():
                        hit = p
                        break
                if hit is not None:
                    if hit not in seen:
                        seen.add(hit)
                        found.append((text, hit))
                    break
    return found


def register(studio, ctx):
    def job_of(r):
        return studio.runner.get((r.query.get("id") or [""])[0])

    def files(s, r):
        job = job_of(r)
        if not job:
            return 404, {"error": "unknown job"}
        found = result_files(job, roots(ctx, job))
        return 200, {"files": [{"n": i, "name": text, "bytes": p.stat().st_size} for i, (text, p) in enumerate(found)]}

    def audio(s, r):
        job = job_of(r)
        n = (r.query.get("n") or [""])[0]
        if not job or not n.isdigit():
            return 404, {"error": "not found"}
        found = result_files(job, roots(ctx, job))
        if int(n) >= len(found):
            return 404, {"error": "not found"}
        try:
            return 200, (found[int(n)][1].read_bytes(), "audio/wav")
        except FileNotFoundError:
            return 404, {"error": "not found"}

    studio.route("GET", "/api/jobs/files", files)
    studio.route("GET", "/api/jobs/audio", audio)
