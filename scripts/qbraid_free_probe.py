"""Measure what a small job really costs on each qBraid device listed at 0
credits (Sprint 2 Task AD, #41; the team lead's D12 answer, 2026-12-04:
"test it with a few shot item and determine the cost from the output ...
If they are really free then we can consider them free and use them").

For each ONLINE device whose listed price per task, per shot and per minute
is 0, it:
  1. asks qBraid for a quote (GET /jobs/cost-estimate; nothing is sent) and
     skips the device if the quote is above 0;
  2. sends one 2-qubit Bell circuit with --shots shots (default 10),
     through the device store (an intent before the send, the job id after);
  3. on a later run, once the job has finished, reads the cost qBraid
     reports on the result and stores the response.
It never waits for a queue: run it again to collect what has finished. A
sent job is never sent again. It also reads the wallet balance when it
first sends and when every job is final, and keeps only the change
(`balance_change`; the repository is public), so the measured costs can
be checked against the wallet. `--only DEVICE --shots N` retries one
device whose send failed, for example below its minimum shots.

A device counts as free when its job finished and the reported cost is 0.
`hardware_kernel.check_free` lets a QPU through only when this file says
so; simulators listed at 0 pass as before.

Run (from the environment that has qbraid and the API key):
    python scripts/qbraid_free_probe.py
Writes experiments/f25/qbraid_free_probe.json.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "src"))
from hardware_kernel import PROBE, is_free, measured_free  # noqa: E402,F401

CARD = "AD"
DONE = ("COMPLETED", "FAILED", "CANCELLED")


def listed_free(pricing) -> bool:
    """All three listed prices known and 0."""
    vals = [getattr(pricing, k, None)
            for k in ("perTask", "perShot", "perMinute")]
    return all(v is not None and float(v) == 0 for v in vals)


def quote_allows(quote) -> tuple[bool, str]:
    """Send only if the quote is 0 or qBraid cannot quote the device (its
    listed price is 0, so the run itself is the measurement)."""
    if quote is None:
        return True, "no quote"
    if getattr(quote, "pricingAvailable", False):
        cost = float(quote.estimatedCost)
        return cost == 0, f"quoted {cost:g} credits"
    return True, f"not quoted: {getattr(quote, 'reason', None)}"


def bell():
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure_all()
    return qc


def job_hash(device_id: str, shots: int) -> str:
    import device_store
    from qiskit import qasm2
    return device_store.job_sha256(
        f"{qasm2.dumps(bell())}\nshots={shots}\ndevice={device_id}")


def load(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"card": CARD, "circuit": "2-qubit Bell", "devices": {}}


def save(doc: dict, path: Path) -> None:
    doc["updated"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=1, sort_keys=True),
                    encoding="utf-8")


def main(argv=None) -> int:  # pragma: no cover - calls qBraid
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", type=int, default=10)
    ap.add_argument("--out", default=str(PROBE))
    ap.add_argument("--only", action="append", metavar="DEVICE_ID",
                    help="probe only this device; retries a failed send "
                         "(for example with a device's minimum --shots)")
    args = ap.parse_args(argv)
    import device_store
    from qbraid.runtime import QbraidProvider, load_job
    # qbraid-core 0.x: the wallet client; only the credit value is kept
    # (the balance record also holds organization and user ids, and this
    # repository is public).
    from qbraid_core.client import QbraidClientV1 as QbraidClient

    out = Path(args.out)
    doc = load(out)
    provider = QbraidProvider()
    for device in provider.get_devices():
        did = device.id
        if args.only and did not in args.only:
            continue
        entry = doc["devices"].get(did, {})
        if entry.get("status") in DONE:
            continue
        if entry.get("status") == "SEND FAILED" and not args.only:
            continue  # its intent blocks that shot count; retry with --only
        # A sent job is identified by the shots it was sent with.
        h = job_hash(did, entry["shots"] if "job_id" in entry
                     else args.shots)
        sent_id = device_store.sent_job_id(h)
        if not sent_id:
            if not listed_free(getattr(device.profile, "pricing", None)):
                continue
            status = str(device.status()).replace("DeviceStatus.", "")
            if status != "ONLINE":
                doc["devices"][did] = {"status": f"not sent: {status}"}
                continue
            try:
                ok, why = quote_allows(
                    provider.client.estimate_cost(did, args.shots))
            except Exception as err:
                ok, why = True, f"quote failed: {type(err).__name__}"
            if not ok:
                doc["devices"][did] = {"status": f"not sent: {why}"}
                continue
            doc.setdefault("balance_before",
                           QbraidClient().user_credits_value())
            device_store.begin(CARD, "bell", did, h)
            try:
                job = device.run(bell(), shots=args.shots)
            except Exception as err:
                doc["devices"][did] = {"status": "SEND FAILED",
                                       "error": f"{type(err).__name__}: {err}"
                                       [:300], "quote": why}
                print(did, "send failed:", err, flush=True)
                continue
            device_store.mark_sent(h, job.id)
            doc["devices"][did] = {"job_id": str(job.id), "quote": why,
                                   "shots": args.shots, "status": "SENT",
                                   "kind": "simulator" if
                                   device.profile.simulator else "QPU"}
            print(did, "sent", job.id, flush=True)
            continue
        job = load_job(sent_id)
        status = str(job.status()).replace("JobStatus.", "")
        entry.update({"job_id": sent_id, "status": status})
        if job.is_terminal_state():
            res = job.result()
            # qbraid 0.13: the cost is in Result.details, not an attribute.
            raw = (getattr(res, "details", None) or {}).get("cost")
            cost = None if raw is None else float(raw)
            entry["cost"] = cost
            counts = {}
            try:
                counts = {str(k): int(v)
                          for k, v in res.data.get_counts().items()}
            except Exception:
                pass
            saved = device_store.save_response(
                CARD, "bell", did, h, sent_id,
                {"status": status, "cost": cost, "counts": counts})
            device_store.require_saved(saved)
        doc["devices"][did] = entry
        print(did, status, "cost", entry.get("cost"), flush=True)
    pending = [d for d, e in doc["devices"].items()
               if e.get("status") not in DONE and "job_id" in e]
    if not pending and "balance_before" in doc:
        # Only the change is kept: the repository is public.
        doc["balance_change"] = round(QbraidClient().user_credits_value()
                                      - doc.pop("balance_before"), 4)
    save(doc, out)
    print("free (measured):", sorted(measured_free(out)))
    print("still running:", pending or "none")
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
