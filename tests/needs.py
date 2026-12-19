"""Skip a test when something it needs is not on this computer (2026-12-19).

Some tests read the maintainer's device backups (`backups/card`, never in the repository: they hold card contents) or
a tool installed under `vendor/`. On a fresh clone those are missing, which is not a failure of the code. Call this
before the first import or line that needs them:

    import needs
    needs.paths("backups/card/User-Projects-20261211-2157")

The exit code is 77, which `make test` counts as skipped. Paths are relative to the repository root.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = 77
VENV = "vendor/rocksdb/.venv/bin/python"  # rocksdict; README, Setup


def paths(*wanted):
    missing = [p for p in wanted if not (ROOT / p).exists()]
    if missing:
        print("SKIP needs " + ", ".join(missing))
        sys.exit(SKIP)
