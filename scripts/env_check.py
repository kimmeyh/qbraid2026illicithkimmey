"""Time this workstation's process costs before a long run (F177 change f,
Sprint 31 D8).

    <venv python> scripts/env_check.py          print the timings
    <venv python> scripts/env_check.py --json   the same as JSON

Each measurement runs in a fresh Python process, as a test's subprocess
does, and is printed beside the idle range F180 measured on 2026-11-05
(`docs/testing/F180_TESTING_ANALYSIS.md` in hsbc-qfraud-phase2, "How this
was measured"; the ranges are that workstation's, not re-measured here). A
measurement above its range's top is marked SLOW, so a slow machine is
seen before a run, not during it. Exit 0 always: this reports, it does
not gate.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# name: (code run in a fresh interpreter, idle range in seconds, 2026-11-05)
CHECKS = {
    "python start": ("pass", (0.6, 0.7)),
    "import numpy, pandas, sklearn": ("import numpy, pandas, sklearn",
                                      (18.0, 22.0)),
}
STAT_FILES = 200
STAT_IDLE_MS = (3.0, 9.0)


def fresh(code: str) -> float | None:
    """Seconds for a fresh interpreter to run `code`; None when it fails.

    PORTED 2026-11-24: a fresh repository may not have numpy, pandas or
    sklearn installed. A failed import is reported as "not installed"
    rather than crashing the whole report or timing a failure."""
    t0 = time.perf_counter()
    proc = subprocess.run([sys.executable, "-c", code], capture_output=True)
    if proc.returncode != 0:
        return None
    return time.perf_counter() - t0


# Where stat_ms finds .py files, first non-empty wins. PORTED 2026-11-24:
# the source had only experiments/; a new repository may have none there.
STAT_GLOBS = ("experiments/**/*.py", "scripts/**/*.py", ".claude/hooks/*.py")


def stat_ms(n: int = STAT_FILES) -> float:
    files: list[Path] = []
    for pattern in STAT_GLOBS:
        files = sorted(ROOT.glob(pattern))[:n]
        if files:
            break
    if not files:
        raise SystemExit(f"no .py files under {ROOT} ({', '.join(STAT_GLOBS)})")
    t0 = time.perf_counter()
    for f in files:
        f.stat()
    return (time.perf_counter() - t0) * 1000 / len(files)


def verdict(value: float, idle: tuple[float, float]) -> str:
    return "SLOW" if value > idle[1] else "ok"


def measure() -> list[dict]:
    rows = []
    for name, (code, idle) in CHECKS.items():
        v = fresh(code)
        if v is None:
            rows.append({"check": name, "seconds": None, "idle": idle,
                         "verdict": "n/a (failed; not installed?)"})
            continue
        rows.append({"check": name, "seconds": round(v, 2), "idle": idle,
                     "verdict": verdict(v, idle)})
    v = stat_ms()
    rows.append({"check": f"os.stat per file ({STAT_FILES} files), ms",
                 "seconds": round(v, 2), "idle": STAT_IDLE_MS,
                 "verdict": verdict(v, STAT_IDLE_MS)})
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true")
    as_json = ap.parse_args(argv).json
    rows = measure()
    if as_json:
        print(json.dumps(rows, indent=1))
        return 0
    for r in rows:
        lo, hi = r["idle"]
        print(f"{r['verdict']:4s}  {r['check']}: {r['seconds']} "
              f"(idle {lo}-{hi} on 2026-11-05)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
