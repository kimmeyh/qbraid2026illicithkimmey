"""List every qBraid device with its price: simulators first, then real
devices (Sprint 2 Task AA, #37).

Listing devices reads qBraid's device catalog and submits nothing, so it
costs no credits. It needs a qBraid API key: `QBRAID_API_KEY` in the
environment, or the key saved by `qbraid configure`.

For each device it prints the status, qubits, the price per task, per shot
and per minute (in credits; 100 credits = $1), and the cost of a run of
`--tasks` tasks and `--shots` shots in all (default: master plan F25, 10
tasks and 10,000 shots). A device billed per minute shows its rate; its run
cost depends on the run time, which is not known in advance.

Run (from the environment that has qbraid installed):
    python scripts/qbraid_device_prices.py
    python scripts/qbraid_device_prices.py --tasks 10 --shots 10000
Writes experiments/f25/qbraid_devices_<YYYY-MM-DD>.csv as well as printing.
"""
from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "experiments" / "f25"
FIELDS = ("kind", "device_id", "name", "status", "qubits", "per_task",
          "per_shot", "per_minute", "run_cost")


def credits(value) -> float | None:
    """A Credits value (or number) as a float; None when absent."""
    return None if value is None else float(value)


def run_cost(per_task, per_shot, per_minute, tasks: int, shots: int):
    """Credits for `tasks` tasks and `shots` shots in all, or None when the
    price is unknown or billed per minute (the run time is not known)."""
    if per_task is None or per_shot is None:
        return None
    if per_minute:
        return None
    return round(tasks * per_task + shots * per_shot, 4)


def is_free(per_task, per_shot, per_minute) -> bool:
    """True only when all three prices are known and zero."""
    return all(v is not None and v == 0
               for v in (per_task, per_shot, per_minute))


def row(device, tasks: int, shots: int) -> dict:
    """One device as a flat record, read defensively from its profile."""
    prof = device.profile
    pricing = getattr(prof, "pricing", None)
    pt = credits(getattr(pricing, "perTask", None))
    ps = credits(getattr(pricing, "perShot", None))
    pm = credits(getattr(pricing, "perMinute", None))
    try:
        status = str(device.status()).replace("DeviceStatus.", "")
    except Exception as err:  # a device whose status cannot be read
        status = f"unknown ({type(err).__name__})"
    return {"kind": "simulator" if prof.simulator else "QPU",
            "device_id": device.id, "name": getattr(prof, "name", None),
            "status": status, "qubits": getattr(prof, "num_qubits", None),
            "per_task": pt, "per_shot": ps, "per_minute": pm,
            "run_cost": run_cost(pt, ps, pm, tasks, shots)}


def order(rows: list[dict]) -> list[dict]:
    """Simulators first, then QPUs; within each, the cheapest known run
    first, per-minute and unpriced devices last, then by id."""
    def key(r):
        cost = r["run_cost"]
        return (r["kind"] != "simulator", cost is None,
                cost if cost is not None else 0, r["device_id"])
    return sorted(rows, key=key)


def fmt(v) -> str:
    return "?" if v is None else f"{v:g}"


def render(rows: list[dict], tasks: int, shots: int) -> str:
    lines = []
    for kind, title in (("simulator", "SIMULATORS"), ("QPU", "REAL DEVICES")):
        lines.append(f"{title} (run = {tasks} tasks, {shots} shots)")
        for r in (r for r in rows if r["kind"] == kind):
            cost = (f"{fmt(r['run_cost'])} credits" if r["run_cost"] is not None
                    else f"per minute: {fmt(r['per_minute'])} credits/min"
                    if r["per_minute"] else "price unknown")
            lines.append(
                f"  {r['device_id']}  [{r['status']}]  qubits {fmt(r['qubits'])}"
                f"  task {fmt(r['per_task'])}  shot {fmt(r['per_shot'])}"
                f"  minute {fmt(r['per_minute'])}  ->  run {cost}")
        lines.append("")
    return "\n".join(lines)


def write_csv(rows: list[dict], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    return path


def main(argv=None) -> int:  # pragma: no cover - calls the qBraid API
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", type=int, default=10)
    ap.add_argument("--shots", type=int, default=10_000)
    ap.add_argument("--csv", help="output path (default: a dated file in "
                                  "experiments/f25/)")
    args = ap.parse_args(argv)
    from qbraid.runtime import QbraidProvider
    rows = order([row(d, args.tasks, args.shots)
                  for d in QbraidProvider().get_devices()])
    print(render(rows, args.tasks, args.shots))
    out = Path(args.csv) if args.csv else (
        OUT_DIR / f"qbraid_devices_{time.strftime('%Y-%m-%d')}.csv")
    print("wrote", write_csv(rows, out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
