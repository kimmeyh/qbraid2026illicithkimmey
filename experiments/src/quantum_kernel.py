"""Quantum-kernel second stage on the baseline's alerts (master plan F17,
Sprint 2 Task C; design in docs/adr/0014-quantum-approach.md, approved
2026-12-01, Sprint 2 D5).

Stage 1 is the F15 baseline (baseline.py, reported arm). Its highest-scored
`CANDIDATES` rows in validation and in test are re-scored by a support vector
machine with an 8-qubit quantum fidelity kernel, k(x, y) = |<psi(x)|psi(y)>|^2,
where psi is a ZZ feature map. The classical control arm is the same SVM with
an RBF kernel on the same candidates and features. Rows outside the
candidates keep their stage-1 score.

No test row chooses anything: the scaler and both SVMs are fitted on
validation candidates; the validation threshold comes from out-of-fold
predictions on validation; test candidates are picked by stage-1 score only.

Simulators: exact statevectors (`qiskit.quantum_info.Statevector`) for the
kernel, and Qiskit Aer for a finite-shot check of a few kernel entries. Any
other backend is refused (`ALLOWED`), so no metered device can be reached
from here (Criterion H). At 8 qubits the kernel is classically simulable; this
prototype cannot show a quantum advantage, and its results must not be
described as one (ADR-0014).

Run (after baseline.py has written data/processed/f15_scores.parquet):
    .venv\\Scripts\\python.exe experiments/src/quantum_kernel.py --seed 0
    .venv\\Scripts\\python.exe experiments/src/quantum_kernel.py --seed 1
(`--pilot` times a small run and scores no test row.) Seed 0 writes
experiments/results/hybrid_f17.json and data/processed/f17_scores.parquet
(gitignored); seed 1 adds `_seed1` to both names (`outputs`).
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baseline as bl  # noqa: E402
import profile_data as pdx  # noqa: E402
import provenance  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PILOT_OUT = ROOT / "data" / "processed" / "hybrid_f17_pilot.json"
# Stage 1 is the F15 reported arm at seed s; the second stages use SVM seed s.
STAGE1_FMT = "with_bank_features/seed{}"
SEEDS = (0, 1)


def outputs(seed: int) -> tuple[Path, Path]:
    """(result file, per-row scores file) for one seed; seed 0 keeps the
    first run's names."""
    if seed not in SEEDS:
        raise ValueError(f"seed {seed} is not one of {SEEDS}")
    suffix = "" if seed == 0 else f"_seed{seed}"
    return (ROOT / "experiments" / "results" / f"hybrid_f17{suffix}.json",
            ROOT / "data" / "processed" / f"f17_scores{suffix}.parquet")

ALLOWED = ("statevector", "aer_simulator")
QUBITS = 8
REPS = 2
CANDIDATES = 2000  # per split; the pilot uses PILOT_CANDIDATES
PILOT_CANDIDATES = 500
SVM_C = 1.0
FOLDS = 5
# The stage-1 logit plus seven graph features fixed before any score.
KERNEL_FEATURES = ("log_amount_paid", "src_out_prior", "dst_in_prior",
                   "src_distinct_receivers_prior", "dst_distinct_senders_prior",
                   "src_out_24h", "dst_in_24h")


def feature_map(x):
    """The ZZ feature map circuit for one sample (QUBITS angles)."""
    from qiskit.circuit.library import zz_feature_map
    qc = zz_feature_map(QUBITS, reps=REPS)
    return qc.assign_parameters(list(x))


def statevectors(X, backend="statevector"):
    """One state per row of X; only the allowed local simulators."""
    if backend not in ALLOWED:
        raise ValueError(f"backend {backend!r} is not an allowed local "
                         f"simulator {ALLOWED} (Criterion H)")
    from qiskit.quantum_info import Statevector
    if backend == "aer_simulator":
        from qiskit_aer import AerSimulator
        sim = AerSimulator(method="statevector")
        out = []
        for x in X:
            qc = feature_map(x)
            qc.save_statevector()
            out.append(np.asarray(sim.run(qc).result().get_statevector()))
        return np.array(out)
    return np.array([Statevector(feature_map(x)).data for x in X])


def fidelity_kernel(A, B):
    """|<a|b>|^2 for every pair of states."""
    return np.abs(A.conj() @ B.T) ** 2


def mean_off_diagonal(K) -> float:
    """The mean kernel value between distinct samples: near 0 means the
    kernel has concentrated and every pair looks unrelated."""
    n = len(K)
    return float((K.sum() - np.trace(K)) / (n * n - n))


def shot_kernel_entry(x, y, shots, seed):
    """One kernel entry estimated with finite shots on Qiskit Aer: the
    probability of all zeros after U(x) then U(y) inverse."""
    from qiskit_aer import AerSimulator
    qc = feature_map(x).compose(feature_map(y).inverse())
    qc.measure_all()
    counts = AerSimulator(seed_simulator=seed).run(qc, shots=shots).result() \
        .get_counts()
    return counts.get("0" * QUBITS, 0) / shots


def kernel_inputs(F, stage1, fit_rows):
    """Angles in [0, pi] per feature: log1p counts, the stage-1 logit, and a
    min-max scale fitted on `fit_rows` only (clipped outside it)."""
    cols = [np.log1p(F[c].to_numpy(float)) if c != "log_amount_paid"
            else F[c].to_numpy(float) for c in KERNEL_FEATURES]
    p = np.clip(stage1, 1e-6, 1 - 1e-6)
    cols.append(np.log(p / (1 - p)))
    Z = np.column_stack(cols)
    lo, hi = Z[fit_rows].min(axis=0), Z[fit_rows].max(axis=0)
    span = np.where(hi > lo, hi - lo, 1.0)
    return np.pi * np.clip((Z - lo) / span, 0, 1)


def top(scores, rows, k):
    """The k rows of `rows` with the highest stage-1 scores."""
    idx = np.flatnonzero(rows)
    return idx[np.argsort(-scores[idx], kind="stable")[:k]]


def second_stage(K_fit, y_fit, K_apply, seed):
    """SVM on a precomputed kernel: out-of-fold probabilities on the fit
    rows, and probabilities on the apply rows from a fit on all fit rows."""
    from sklearn.model_selection import StratifiedKFold
    from sklearn.svm import SVC
    oof = np.zeros(len(y_fit))
    for tr, te in StratifiedKFold(FOLDS, shuffle=True,
                                  random_state=seed).split(K_fit, y_fit):
        m = SVC(C=SVM_C, kernel="precomputed", probability=True,
                random_state=seed)
        m.fit(K_fit[np.ix_(tr, tr)], y_fit[tr])
        oof[te] = m.predict_proba(K_fit[np.ix_(te, tr)])[:, 1]
    m = SVC(C=SVM_C, kernel="precomputed", probability=True, random_state=seed)
    m.fit(K_fit, y_fit)
    return oof, m.predict_proba(K_apply)[:, 1]


def lift(svm_p, s1, split_rows, cand):
    """Candidate scores mapped into (c, 1], where c is the highest stage-1
    score among this split's rows that are NOT candidates. Every re-scored
    candidate then ranks above every row stage 1 did not pass on, and the
    order among candidates is the second stage's (Sprint 2 Phase 5 review,
    Task I: unmapped, up to 564 test candidates scored below 0.163, the
    highest non-candidate score, so PR-AUC mixed two scales). Uses stage-1
    scores only, never labels."""
    rest = split_rows.copy()
    rest[cand] = False
    c = float(s1[rest].max()) if rest.any() else 0.0
    lo = np.nextafter(c, 1.0)
    return lo + (1.0 - lo) * np.clip(svm_p, 0.0, 1.0)


def rbf_kernel(A, B, gamma):
    d = (A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None, :] - 2 * A @ B.T
    return np.exp(-gamma * np.maximum(d, 0))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true",
                    help=f"{PILOT_CANDIDATES} candidates per split; writes "
                         "only a gitignored timing file")
    ap.add_argument("--seed", type=int, choices=SEEDS, default=0,
                    help="stage-1 seed and SVM seed")
    ap.add_argument("--replace", metavar="REASON",
                    help="replace a committed result; the reason and the "
                         "replaced run's id are recorded")
    args = ap.parse_args(argv)
    SEED = args.seed
    STAGE1 = STAGE1_FMT.format(SEED)
    OUT, SCORES = outputs(SEED)
    if not bl.SCORES.exists():
        raise SystemExit(f"REFUSING: {bl.SCORES} is absent; run baseline.py "
                         "first")
    k = PILOT_CANDIDATES if args.pilot else CANDIDATES
    t0 = time.perf_counter()
    df = pdx.load()
    t1, t2 = pdx.boundaries(df["ts"])
    split = pdx.assign(df["ts"], t1, t2).to_numpy()
    val, test = split == "validation", split == "test"
    tail = df["ts"].to_numpy() >= np.datetime64(pdx.TAIL_START)
    y = df[pdx.LABEL].to_numpy(np.int8)
    s1 = pd.read_parquet(bl.SCORES)[STAGE1].to_numpy(float)
    F = bl.features(df, split == "train")
    vc, tc = top(s1, val, k), top(s1, test, k)
    fit_mask = np.zeros(len(df), bool)
    fit_mask[vc] = True
    Z = kernel_inputs(F, s1, fit_mask)
    timing = {"features_s": round(time.perf_counter() - t0, 1)}

    t = time.perf_counter()
    Sv, St = statevectors(Z[vc]), statevectors(Z[tc])
    Kq_vv, Kq_tv = fidelity_kernel(Sv, Sv), fidelity_kernel(St, Sv)
    timing["quantum_kernel_s"] = round(time.perf_counter() - t, 1)
    concentration = mean_off_diagonal(Kq_vv)
    gamma = 1.0 / (Z.shape[1] * Z[vc].var())
    Kc_vv, Kc_tv = rbf_kernel(Z[vc], Z[vc], gamma), rbf_kernel(Z[tc], Z[vc], gamma)

    # Finite-shot check of a few kernel entries against the exact values.
    rng = np.random.default_rng(SEED)
    pairs = rng.choice(len(vc), size=(10, 2), replace=False)
    shot_err = [abs(shot_kernel_entry(Z[vc[i]], Z[vc[j]], 4000, SEED)
                    - Kq_vv[i, j]) for i, j in pairs]

    t = time.perf_counter()
    arms, scores = {}, {"stage1": s1.astype(np.float32)}
    for arm, (Kvv, Ktv) in (("quantum_kernel", (Kq_vv, Kq_tv)),
                            ("rbf_kernel", (Kc_vv, Kc_tv))):
        oof, p_test = second_stage(Kvv, y[vc], Ktv, SEED)
        if args.pilot:  # timing only: the pilot never scores test
            continue
        p = s1.copy()
        p_val_oof = s1.copy()
        p_val_oof[vc] = lift(oof, s1, val, vc)
        p[tc] = lift(p_test, s1, test, tc)
        thr = bl.validation_threshold(y[val], p_val_oof[val])
        metrics, conf = bl.score_sets(
            y, p, {"test": test, "test_without_tail": test & ~tail}, thr)
        arms[arm] = {"validation_threshold": thr, "test_metrics": metrics,
                     "confusion": conf,
                     "candidates_illicit": {"validation": int(y[vc].sum()),
                                            "test": int(y[tc].sum())}}
        scores[arm] = p.astype(np.float32)
        print(f"{arm}: {metrics['test']}", flush=True)
    timing["second_stage_s"] = round(time.perf_counter() - t, 1)
    timing["total_s"] = round(time.perf_counter() - t0, 1)
    print("timing", timing, flush=True)

    if args.pilot:
        PILOT_OUT.write_text(pd.Series(timing).to_json(), encoding="utf-8")
        return 0
    SCORES.parent.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(scores)
    frame["split"] = split
    frame.to_parquet(SCORES, index=False)
    primary = arms["quantum_kernel"]
    doc = {
        "card": "F17", "design": "docs/adr/0014-quantum-approach.md",
        "protocol": "docs/PROTOCOL_SPLIT.md", "stage1": f"F15 {STAGE1}",
        "qubits": QUBITS, "feature_map": f"ZZ, reps={REPS}",
        "kernel_features": list(KERNEL_FEATURES) + ["stage1_logit"],
        "candidates_per_split": k, "svm_c": SVM_C, "folds": FOLDS,
        "simulators": {"kernel": "qiskit.quantum_info.Statevector (exact)",
                       "shot_check": "qiskit_aer.AerSimulator, 4000 shots, "
                                     "10 entries"},
        "shot_check_max_abs_error": round(float(max(shot_err)), 4),
        "kernel_mean_off_diagonal": round(concentration, 6),
        "reported_arm": "quantum_kernel",
        "test_metrics": primary["test_metrics"],
        "confusion": primary["confusion"],
        "arms": arms,
        "per_row_scores": {
            "path": SCORES.relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256(SCORES.read_bytes()).hexdigest(),
            "note": "hand-built until F6 ports outcome_record (CLAUDE.md)"},
        "not_an_advantage": "8 qubits are classically simulable; this "
                            "prototype shows a working hybrid, not a "
                            "quantum advantage (ADR-0014)",
        "timing_seconds": timing,
    }
    provenance.write_result(OUT, doc, __file__, seeds=[SEED],
                            run_id=provenance.new_run_id(),
                            replace=args.replace)
    print(f"wrote {OUT.relative_to(ROOT)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
