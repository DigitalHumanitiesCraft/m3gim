#!/usr/bin/env python3
"""The one check to run before a push; a push to main publishes the site.

Runs three parts and stops at the first failure with exit code 1, naming the
part: the shipped data against a fresh pipeline run, the Node tests of the
frontend, and the Python invariants without a browser. Browser tests and the
Datenspiegel stay separate runs, see README.md § Tests.

Usage:
    python scripts/check-before-push.py
"""

import os
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FRESH_RUN = "tests/test_10_determinismus.py"
PYTEST = [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider"]


def _parts() -> list[tuple[str, list[str]]]:
    """Name and command of each part, the quickest finding first."""
    node_tests = sorted(
        path.relative_to(REPO_ROOT).as_posix()
        for path in (REPO_ROOT / "tests" / "frontend").glob("*.test.mjs")
    )
    if not node_tests:
        raise SystemExit("[FEHLER] Keine Node-Tests unter tests/frontend/ gefunden")
    return [
        ("Vergleich mit einem neuen Pipeline-Lauf", [*PYTEST, FRESH_RUN]),
        ("Node-Tests", ["node", "--test", "--test-reporter=dot", *node_tests]),
        ("Invarianten ohne Browser",
         [*PYTEST, "tests", f"--ignore={FRESH_RUN}",
          "-m", "not slow and not data_quality and not frontend"]),
    ]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    # An override would check a staging state instead of what is published.
    env = {name: value for name, value in os.environ.items()
           if not name.startswith("M3GIM_")}
    for name, command in _parts():
        print(f"[START] {name}", flush=True)
        start = time.monotonic()
        try:
            code = subprocess.run(command, cwd=REPO_ROOT, env=env).returncode
        except FileNotFoundError:
            print(f"[FEHLER] {command[0]} ist nicht installiert")
            code = 1
        if code:
            print(f"[FEHLER] {name} fehlgeschlagen. Nicht pushen.")
            return 1
        print(f"[OK] {name} ({time.monotonic() - start:.0f} s)", flush=True)
    print("[OK] Alle Prüfungen vor dem Push bestanden")
    return 0


if __name__ == "__main__":
    sys.exit(main())
