"""Hardware kernel check on a qBraid QPU (master plan F25, Sprint 2 Task P).
The card in docs/ALL_SPRINTS_MASTER_PLAN.md fixes the points, circuits,
metric and rule; it was committed (7953f1a) before any run.

A priced device runs only with the team lead's approval of that run, with
its task count and cost stated (Criterion H). A 0-credit device may be run
without approval, always with --require-free (CLAUDE.md standing rules,
since 2026-12-04). Three steps:

  prepare  (local, needs the AML data and baseline.py's scores)
      .venv\\Scripts\\python.exe experiments/src/hardware_kernel.py prepare
      Writes experiments/f25/points.json: the k = 4 seed-0 validation
      candidates with the highest stage-1 scores (no test row), their F17
      kernel inputs times F29's tuned scale 0.05, and the exact kernel.

  run      (from the team lead's PC with the qBraid SDK; locally with
           --backend aer for the noiseless falsifier, or --backend
           fake-garnet for IQM Garnet's noise model, fake_garnet.py)
      python experiments/src/hardware_kernel.py run --device DEVICE_ID
      Without --run it builds the 10 circuits, prints their size, the task
      and shot counts, and stops. With --run it also needs
      --confirm-tasks 10 --confirm-shots 10000, typed back.
      Writes experiments/f25/counts_<backend>.json.
      Each job's id is recorded as soon as it is sent; a rerun fetches a
      sent job by that id and never sends it again. A job sent before ids
      were recorded is named with --sent UNIT=JOB_ID (Task Z, #36).

  score    (local)
      .venv\\Scripts\\python.exe experiments/src/hardware_kernel.py score \\
          experiments/f25/counts_<backend>.json
      Writes experiments/results/hardware_kernel_f25.json through
      write_result (a clean tree is needed).

Rule (card F25): "signal survives" if the mean absolute deviation (MAD) of
the measured entries from the exact ones is below the MAD of the fully
depolarized reference, 1/256 for every entry; else "noise dominates".
Falsifier: the local noiseless Aer run must give "signal survives" with a
MAD under 0.05 before any device run.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

# `run` imports only qiskit (and qbraid), so it works on a qBraid Lab Python
# that cannot install this repository's pinned floors. The pipeline modules
# are imported inside `prepare` and `score` only.
ROOT = Path(__file__).resolve().parents[2]
F25_DIR = ROOT / "experiments" / "f25"
POINTS = F25_DIR / "points.json"
PROBE = F25_DIR / "qbraid_free_probe.json"  # scripts/qbraid_free_probe.py
OUT = ROOT / "experiments" / "results" / "hardware_kernel_f25.json"
K = 4
SCALE = 0.05  # F29's tuned scale at both seeds (bandwidth_f29.json)
SHOTS = 1000
SEED = 0
QUBITS = 8  # quantum_kernel.QUBITS; a test checks they agree
REPS = 2  # quantum_kernel.REPS; same test
DEPOLARIZED = 1 / 2 ** QUBITS
FALSIFIER_MAD = 0.05


def pairs(k: int = K) -> list[tuple[int, int]]:
    """The diagonal entries first, then every off-diagonal pair once."""
    return [(i, i) for i in range(k)] + list(combinations(range(k), 2))


def feature_map(x, reps: int = REPS):
    """The F17 ZZ feature map, as in quantum_kernel.feature_map (F34 uses
    reps=1)."""
    from qiskit.circuit.library import zz_feature_map
    return zz_feature_map(QUBITS, reps=reps).assign_parameters(list(x))


def circuit(x, y, reps: int = REPS):
    """U(x) then U(y) inverse, measured: P(all zeros) = |<y|x>|^2."""
    qc = feature_map(x, reps).compose(feature_map(y, reps).inverse())
    qc.measure_all()
    return qc


def card_for(reps: int) -> str:
    """F25 is the 2-repetition map; F34 the 1-repetition map (D14)."""
    return {REPS: "F25", 1: "F34"}[reps]


def plan(points: dict, reps: int = REPS) -> dict:
    X = np.asarray(points["angles"])
    idx = pairs(len(X))
    return {"pairs": idx,
            "circuits": [circuit(X[i], X[j], reps) for i, j in idx],
            "tasks": len(idx), "shots": len(idx) * SHOTS, "reps": reps,
            "card": card_for(reps)}


def exact_kernel(angles, reps: int) -> np.ndarray:
    """Statevector fidelities |<x_j|x_i>|^2 of the map at `reps`."""
    from qiskit.quantum_info import Statevector
    S = [Statevector(feature_map(x, reps)).data for x in np.asarray(angles)]
    return np.array([[abs(np.vdot(b, a)) ** 2 for b in S] for a in S])


def check_confirmation(p: dict, run: bool, tasks, shots) -> None:
    """Refuse a device run unless the counts were typed back exactly."""
    if not run:
        raise SystemExit("DRY RUN: nothing was submitted. Add --run "
                         f"--confirm-tasks {p['tasks']} --confirm-shots "
                         f"{p['shots']} to submit.")
    if tasks != p["tasks"] or shots != p["shots"]:
        raise SystemExit(f"REFUSING: --confirm-tasks {tasks} and "
                         f"--confirm-shots {shots} do not match this plan "
                         f"({p['tasks']} tasks, {p['shots']} shots).")


def zero_probability(counts: dict, qubits: int = QUBITS) -> float:
    """P(all zeros) from a counts dict, whatever its key format."""
    total = sum(counts.values())
    zero = 0
    for key, n in counts.items():
        bits = str(key).replace(" ", "")
        if bits.startswith("0x"):
            bits = format(int(bits, 16), f"0{qubits}b")
        if set(bits) <= {"0"}:
            zero += n
    return zero / total


def verdict(measured, exact) -> dict:
    m, e = np.asarray(measured, float), np.asarray(exact, float)
    mad = float(np.mean(np.abs(m - e)))
    ref = float(np.mean(np.abs(DEPOLARIZED - e)))
    return {"mad": round(mad, 6), "depolarized_mad": round(ref, 6),
            "verdict": "signal survives" if mad < ref else "noise dominates"}


def run_aer(circuits, shots):
    from qiskit import transpile
    from qiskit_aer import AerSimulator
    sim = AerSimulator(seed_simulator=SEED)
    res = sim.run(transpile(circuits, sim), shots=shots).result()
    return [res.get_counts(i) for i in range(len(circuits))]


def job_hashes(circuits, shots, device_id) -> list[str]:
    """Each job's identity for device_store: its QASM, shots and device."""
    import device_store
    from qiskit import qasm2
    return [device_store.job_sha256(f"{qasm2.dumps(c)}\nshots={shots}\n"
                                    f"device={device_id}") for c in circuits]


def units(pairs_) -> list[str]:
    """The unit name of each job, in job order."""
    return [f"pair{i}{j}" for i, j in pairs_]


def parse_sent(items, pairs_) -> dict:
    """--sent UNIT=JOB_ID values, refused unless each names a known unit."""
    out = {}
    for item in items or []:
        unit, sep, job_id = item.partition("=")
        if not sep or not job_id or unit not in units(pairs_):
            raise SystemExit(f"REFUSING: --sent {item!r}; expected "
                             f"UNIT=JOB_ID with UNIT one of {units(pairs_)}")
        out[unit] = job_id
    return out


def check_free(device, probe=None) -> None:
    """Refuse unless the device's live price per task, per shot and per
    minute are all known and zero. Claude may run only such devices (team
    lead, 2026-12-04: "you have permission to run all jobs on qbraid
    devices that have 0 cost"); any other run needs the team lead's
    per-block approval (Criterion H)."""
    pricing = getattr(device.profile, "pricing", None)
    prices = [getattr(pricing, k, None)
              for k in ("perTask", "perShot", "perMinute")]
    if any(p is None or float(p) != 0 for p in prices):
        raise SystemExit(f"REFUSING: {device.id} is not free (per task, "
                         f"shot, minute: {prices}); --require-free allows "
                         "only a 0-credit device")
    # The 2026-12-04 catalog lists every openquantum: QPU at 0 credits. A
    # listed 0 is not trusted for real hardware: a QPU passes only when
    # scripts/qbraid_free_probe.py measured a finished job on it at 0
    # (D12 answer, Task AD).
    if not getattr(device.profile, "simulator", False) and (
            device.id not in measured_free(probe)):
        raise SystemExit(f"REFUSING: {device.id} is not a simulator and "
                         f"{Path(probe or PROBE).name} has no 0-cost job "
                         "on it (D12)")


def is_free(entry: dict) -> bool:
    """A probe job that finished with a reported cost of 0."""
    return entry.get("status") == "COMPLETED" and entry.get("cost") == 0


def measured_free(path=None) -> set[str]:
    """Device ids the free-cost probe measured at 0 credits."""
    path = Path(path or PROBE)
    if not path.exists():
        return set()
    doc = json.loads(path.read_text(encoding="utf-8"))
    return {d for d, e in doc.get("devices", {}).items() if is_free(e)}


def run_qbraid(circuits, shots, device_id, pairs_, store_dir=None,
               sent=None, require_free=False,
               card="F25"):  # pragma: no cover - device
    """Submit through qBraid: all jobs first, then the results
    (send_then_collect). Before each send,
    device_store.begin refuses a job already sent and writes its intent;
    each response is saved before it is read (require_saved), so a stopped
    run is never resent by accident. Written against the qbraid runtime API
    as documented (QbraidProvider, get_device, run, result); not executed
    by Claude, because Claude never calls a device (Criterion H)."""
    import device_store
    from qbraid.runtime import QbraidProvider, load_job
    hashes = job_hashes(circuits, shots, device_id)
    device = QbraidProvider().get_device(device_id)
    print("device:", device_id, "status:", device.status(), flush=True)
    if require_free:
        check_free(device)
    for unit, job_id in (sent or {}).items():
        device_store.mark_sent(hashes[units(pairs_).index(unit)], job_id,
                               store_dir)
    return send_then_collect(device, device_id, load_job, circuits, shots,
                             hashes, pairs_, card, store_dir)


def send_then_collect(device, device_id, load_job, circuits, shots, hashes,
                      pairs_, card, store_dir=None):
    """Send every job not yet sent, then wait for the results in order
    (D16): all jobs join the queue together, so a run waits about one queue
    time, not one per job. A job already sent is fetched by its recorded id,
    never sent again."""
    import device_store
    jobs = []
    for c, h, (i, j) in zip(circuits, hashes, pairs_):
        unit = f"pair{i}{j}"
        sent_id = device_store.sent_job_id(h, store_dir)
        if sent_id:
            job = load_job(sent_id)
            print("fetching sent job", sent_id, unit, flush=True)
        else:
            device_store.begin(card, unit, device_id, h, store_dir)
            job = device.run(c, shots=shots)
            device_store.mark_sent(h, job.id, store_dir)
            print("job", job.id, unit, flush=True)
        jobs.append((unit, h, job))
    out = []
    for unit, h, job in jobs:
        counts = {str(k): int(v) for k, v in
                  job.result().data.get_counts().items()}
        saved = device_store.save_response(card, unit, device_id, h,
                                           str(job.id), {"counts": counts},
                                           store_dir)
        device_store.require_saved(saved)
        out.append(counts)
    return out


def prepare() -> int:
    import pandas as pd
    import baseline as bl
    import profile_data as pdx
    import quantum_kernel as qk
    df = pdx.load()
    t1, t2 = pdx.boundaries(df["ts"])
    split = pdx.assign(df["ts"], t1, t2).to_numpy()
    val = split == "validation"
    s1 = pd.read_parquet(bl.SCORES)[qk.STAGE1_FMT.format(SEED)] \
        .to_numpy(float)
    F = bl.features(df, split == "train")
    vc = qk.top(s1, val, qk.CANDIDATES)
    fit = np.zeros(len(df), bool)
    fit[vc] = True
    Z = qk.kernel_inputs(F, s1, fit)
    chosen = vc[np.argsort(-s1[vc], kind="stable")[:K]]
    X = Z[chosen] * SCALE
    S = qk.statevectors(X)
    Kx = qk.fidelity_kernel(S, S)
    F25_DIR.mkdir(parents=True, exist_ok=True)
    POINTS.write_text(json.dumps({
        "card": "F25", "scale": SCALE, "seed": SEED, "k": K,
        "rows": [int(r) for r in chosen],
        "labels": [int(v) for v in df[pdx.LABEL].to_numpy()[chosen]],
        "angles": X.round(10).tolist(), "exact_kernel": Kx.round(10).tolist(),
        "source": "seed-0 validation candidates, highest stage-1 scores; "
                  "no test row"}, indent=1), encoding="utf-8")
    print("wrote", POINTS.relative_to(ROOT))
    return 0


def run(args) -> int:
    points = json.loads(Path(args.points).read_text(encoding="utf-8"))
    p = plan(points, args.reps)
    print(f"card {p['card']}: ZZ map at {p['reps']} repetition(s)",
          flush=True)
    depth = [c.depth() for c in p["circuits"]]
    tdepth = None
    print(f"{p['tasks']} circuits, {SHOTS} shots each: {p['tasks']} tasks, "
          f"{p['shots']} shots in all. Depth before transpiling: "
          f"{min(depth)} to {max(depth)}.", flush=True)
    if args.backend == "aer":
        counts = run_aer(p["circuits"], SHOTS)
        name = "aer"
    elif args.backend == "fake-garnet":
        import fake_garnet
        counts, tdepth = fake_garnet.run(p["circuits"], SHOTS, SEED)
        print(f"Depth after transpiling to Garnet: {min(tdepth)} to "
              f"{max(tdepth)}.", flush=True)
        name = "fake_garnet"
    else:
        if not args.device:
            raise SystemExit("REFUSING: --device is required for qbraid")
        check_confirmation(p, args.run, args.confirm_tasks,
                           args.confirm_shots)
        sent = parse_sent(args.sent, p["pairs"])
        counts = run_qbraid(p["circuits"], SHOTS, args.device, p["pairs"],
                            sent=sent, require_free=args.require_free,
                            card=p["card"])
        name = args.device.replace(":", "_").replace("/", "_")
    stem = f"counts_{name}" if p["card"] == "F25" else (
        f"counts_{p['card'].lower()}_{name}")
    out = Path(args.out) if args.out else F25_DIR / f"{stem}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"backend": name, "shots": SHOTS,
                               "card": p["card"], "reps": p["reps"],
                               "transpiled_depth": tdepth,
                               "pairs": p["pairs"], "counts": counts,
                               "finished": time.strftime("%Y-%m-%dT%H:%M:%S")},
                              indent=1), encoding="utf-8")
    print("wrote", out, flush=True)
    return 0


def score_doc(points: dict, counts_doc: dict) -> dict:
    card = counts_doc.get("card", "F25")
    if card == "F25":
        E = np.asarray(points["exact_kernel"])
    else:  # F34: the exact values of its own map
        E = exact_kernel(points["angles"], counts_doc["reps"])
    idx = [tuple(x) for x in counts_doc["pairs"]]
    measured = [zero_probability(c) for c in counts_doc["counts"]]
    exact = [float(E[i, j]) for i, j in idx]
    off = [n for n, (i, j) in enumerate(idx) if i != j]
    from scipy.stats import spearmanr
    rho = spearmanr([measured[n] for n in off], [exact[n] for n in off])[0]
    v = verdict(measured, exact)
    extra = {}
    if card == "F34":  # judged on the off-diagonal entries only
        extra = {"all_entries": v, "reps": counts_doc["reps"],
                 "transpiled_depth": counts_doc.get("transpiled_depth")}
        v = verdict([measured[n] for n in off], [exact[n] for n in off])
    return {
        "card": card, "rule": RULES[card],
        **extra,
        "backend": counts_doc["backend"], "shots": counts_doc["shots"],
        "points": {"rows": points["rows"], "scale": points["scale"],
                   "k": points["k"]},
        "entries": [{"pair": list(p), "exact": round(e, 6),
                     "measured": round(m, 6)}
                    for p, e, m in zip(idx, exact, measured)],
        "diagonal_mean": round(float(np.mean(
            [measured[n] for n, (i, j) in enumerate(idx) if i == j])), 6),
        "off_diagonal_spearman": None if np.isnan(rho) else round(float(rho),
                                                                   6),
        **v,
        "falsifier_threshold_mad": FALSIFIER_MAD,
        "cannot_show": "an advantage: 8 qubits are classically simulable "
                       "and 4 points train no model",
    }


RULES = {"F25": "docs/ALL_SPRINTS_MASTER_PLAN.md F25, committed in "
                "7953f1a before any run",
         "F34": "docs/ALL_SPRINTS_MASTER_PLAN.md F34, committed in "
                "ac50ad6 before any run: off-diagonal MAD below the "
                "fully depolarized off-diagonal MAD"}


def output_for(backend: str, card: str = "F25") -> Path:
    """The falsifier run on Aer, and any qBraid simulator, get their own
    file, so a simulator can never stand in for the device result. The
    backend is the device id with ':' and '/' made '_', so a simulator's
    holds '_sim_' (qBraid ids are provider:vendor:sim|qpu:name). F34
    always writes hardware_kernel_f34_<backend>.json (its card)."""
    if card != "F25":
        return OUT.with_name(f"hardware_kernel_{card.lower()}_"
                             f"{backend}.json")
    if backend == "aer":
        return OUT.with_name("hardware_kernel_f25_aer_falsifier.json")
    if "_sim_" in backend or backend == "fake_garnet":
        return OUT.with_name(f"hardware_kernel_f25_{backend}.json")
    return OUT


def score(args) -> int:
    import provenance
    points = json.loads(POINTS.read_text(encoding="utf-8"))
    counts_doc = json.loads(Path(args.counts).read_text(encoding="utf-8"))
    doc = score_doc(points, counts_doc)
    print(json.dumps({k: doc[k] for k in ("backend", "mad",
                                          "depolarized_mad", "verdict")}))
    out = output_for(doc["backend"], doc["card"])
    provenance.write_result(out, doc, __file__, seeds=[SEED],
                            run_id=provenance.new_run_id(),
                            replace=args.replace)
    print("wrote", out.relative_to(ROOT))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("prepare")
    r = sub.add_parser("run")
    r.add_argument("--backend", choices=("qbraid", "aer", "fake-garnet"),
                   default="qbraid")
    r.add_argument("--device")
    r.add_argument("--points", default=str(POINTS))
    r.add_argument("--out")
    r.add_argument("--run", action="store_true")
    r.add_argument("--confirm-tasks", type=int)
    r.add_argument("--confirm-shots", type=int)
    r.add_argument("--sent", action="append", metavar="UNIT=JOB_ID",
                   help="a job sent before its id was recorded; it is "
                        "fetched, not sent again")
    r.add_argument("--reps", type=int, choices=(1, REPS), default=REPS,
                   help="ZZ map repetitions: 2 is card F25, 1 is card "
                        "F34 (D14)")
    r.add_argument("--require-free", action="store_true",
                   help="refuse unless the device's live price is 0 "
                        "credits (every run Claude starts passes it)")
    s = sub.add_parser("score")
    s.add_argument("counts")
    s.add_argument("--replace", metavar="REASON")
    args = ap.parse_args(argv)
    return {"prepare": lambda: prepare(), "run": lambda: run(args),
            "score": lambda: score(args)}[args.cmd]()


if __name__ == "__main__":
    raise SystemExit(main())
