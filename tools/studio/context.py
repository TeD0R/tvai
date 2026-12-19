"""What every panel may use: the folders, the job runner and the list of local project copies.

Projects are named by an id, the folder relative to the repository (for example
"backups/card/User-Projects-20261212-1305/CONFIDENT TRANSITION ARR"). Only folders under backups/card and
out-projects that hold a RocksDB CURRENT file are projects, so a request can never name another path.
"""
import subprocess
import sys
from pathlib import Path

from . import guards

ROOT = Path(__file__).resolve().parent.parent.parent
PROJECT_ROOTS = ("backups/card", "out-projects")


class Context:
    def __init__(self, runner, root=ROOT, out=None, tvai_cmd=None):
        self.root = Path(root).resolve()
        self.out = Path(out).resolve() if out else self.root / "out"
        self.scratch = self.root / "out-scratch"
        self.out_projects = self.root / "out-projects"
        self.backups = self.root / "backups" / "card"
        self.runner = runner
        self.tvai_cmd = list(tvai_cmd or [sys.executable, str(ROOT / "tvai.py")])
        self.proj_py = ROOT / "vendor/rocksdb/.venv/bin/python"
        self.plan_file = None           # (project id, pattern, path) from `tvai ui --plan`

    def rel(self, path):
        """A path as the user would type it: relative to the repository when inside it."""
        p = Path(path).resolve()
        return str(p.relative_to(self.root)) if p.is_relative_to(self.root) else str(p)

    def projects(self):
        """Local project copies, newest save first: [{id, name, folder, saved}]."""
        out = []
        for base in PROJECT_ROOTS:
            top = self.root / base
            for cur in list(top.glob("*/CURRENT")) + list(top.glob("*/*/CURRENT")):
                d = cur.parent
                if any(part.endswith(".partial") for part in d.relative_to(top).parts):
                    continue        # a backup that did not finish (tools/card_backup.py)
                saved = max((f.stat().st_mtime for f in d.iterdir() if f.is_file()), default=0.0)
                out.append({"id": self.rel(d), "name": d.name, "folder": self.rel(d.parent), "saved": saved})
        return sorted(out, key=lambda x: (-x["saved"], x["id"]))

    def project_path(self, pid):
        """The folder of a project id, or ValueError."""
        p = guards.safe_path(self.root / str(pid), [self.root / b for b in PROJECT_ROOTS])
        if not (p / "CURRENT").is_file():
            raise ValueError(f"{pid!r} is not a local project copy")
        return p

    def patterns(self, pid):
        """Names of the patterns a project copy holds, for example ["A01", "A02"]."""
        code = ("import sys; sys.path.insert(0, sys.argv[2]); import tvproj_pattern as t\n"
                "import shutil\n"
                "p, tmp = t.open_copy(sys.argv[1])\n"
                "with p:\n"
                "    print('\\n'.join(t.pattern_name(i) for i in t.existing_patterns(p)))\n"
                "shutil.rmtree(tmp)\n")
        r = subprocess.run([str(self.proj_py), "-c", code, str(self.project_path(pid)), str(ROOT / "tools")],
                           capture_output=True, text=True)
        if r.returncode:
            raise ValueError((r.stderr.strip() or r.stdout.strip()).splitlines()[-1])
        return r.stdout.split()
