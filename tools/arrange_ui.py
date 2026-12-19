#!/usr/bin/env python3
"""tvai Studio: the local page for the tvai commands, in the browser.

    python3 tvai.py studio                              # opens on the Card panel
    python3 tvai.py ui <backup of a project> [--pattern A01]     # opens on Arrange with that project
    (or: python3 tools/arrange_ui.py [project] [--pattern A01] [--port 8765])

It serves on 127.0.0.1 only (tools/studio/, docs/ui-plan.md). Projects are read from local copies under
backups/card and out-projects, never from the card. Only the Card panel can write to the card, through `tvai push`
after a dry run and a typed confirm. Standard library only; pattern reading runs in the rocksdb venv.
"""
import argparse
import signal
import sys
import webbrowser
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
from studio import context, jobs, shell  # noqa: E402
from studio.server import Studio  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", nargs="?", help="LOCAL copy of a project to open (under backups/card or out-projects)")
    ap.add_argument("--pattern", default="A01")
    ap.add_argument("--plan", help="plan TOML that Arrange opens and saves for this project and pattern "
                                  "(default specs/arrange/<project> <pattern>.toml)")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--open", action="store_true", help="open the page in the default browser")
    a = ap.parse_args()
    # A server started in the background ignores SIGINT, and its jobs would inherit that: Cancel interrupts a
    # job with SIGINT so that its clean-up runs. A handled signal is reset to the default in a child process.
    signal.signal(signal.SIGINT, signal.default_int_handler)
    ctx = context.Context(jobs.default_runner(ROOT, ROOT / "out"))
    start = ""
    if a.src:
        try:
            start = ctx.rel(ctx.project_path(Path(a.src).resolve()))
        except ValueError as e:
            raise SystemExit(f"studio: {e} (projects are read from backups/card and out-projects)")
    if a.plan:
        if not start:
            raise SystemExit("studio: --plan needs a project")
        ctx.plan_file = (start, a.pattern, Path(a.plan).resolve())
    studio = Studio(ctx.runner)
    shell.register(studio, ctx, start)
    srv = studio.serve(a.port)

    def stop(*_):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, stop)          # `kill` cancels the jobs too, not only Ctrl+C
    url = f"http://127.0.0.1:{studio.port}/"
    if start:
        url += "?" + urlencode({"project": start, "pattern": a.pattern}) + "#arrange"
    print(f"tvai Studio: {url}  (Ctrl+C stops it)")
    if a.open:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("Stopping: running jobs are cancelled; a copy to the card finishes first.")
    finally:
        ctx.runner.shutdown()


if __name__ == "__main__":
    main()
