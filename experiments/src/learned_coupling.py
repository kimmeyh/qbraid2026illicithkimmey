"""Learned-coupling kernel on the positive control (master plan F33, Sprint
2 Task W). The card in docs/ALL_SPRINTS_MASTER_PLAN.md fixes the design,
rule and falsifier; it was committed (7953f1a) before this ran.

F27's q1_matched lane drew its chain couplings at seed 1 and lost to its own
zero-coupling ablation. Here the six couplings J_k and the time t of the
same chain feature map are fitted by centered kernel-target alignment
(Cortes, Mohri and Rostamizadeh 2012) on training rows only: a seeded
subsample of FIT_ROWS training rows, L-BFGS-B with J in [0, 2] and t in
[0.5, 4], starting from F27's seed-1 draw and F27's chosen time. The SVM C
is then chosen on validation ROC-AUC, as in F27. Rows, split and bar are
F27's: the bar's and q1_off's test scores are read back from F27's per-row
scores, refused unless they are the file F27 recorded.

Rule (F27's g6, unchanged): "certify" if the paired stratified bootstrap
95% lower bound of AUC(learned) - max over the bar of AUC, on test, is
above 0; else "refuse". Mechanism: learned - q1_off.
Falsifier: if the mean absolute error of the learned J against the
generator's J is not below the seed-1 draw's, the fit is not finding the
process, and a refusal says nothing about the edge.

Run (after positive_control.py):
    .venv\\Scripts\\python.exe experiments/src/learned_coupling.py
Writes experiments/results/learned_coupling_f33.json and
data/processed/f33_scores.parquet (gitignored).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baseline as bl  # noqa: E402
import positive_control as pc  # noqa: E402
import provenance  # noqa: E402
import spectral_bar as sb  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiments" / "results" / "learned_coupling_f33.json"
SCORES = ROOT / "data" / "processed" / "f33_scores.parquet"
F27 = ROOT / "experiments" / "results" / "positive_control_f27.json"
FIT_ROWS = 800
J_BOUNDS = (0.0, 2.0)
T_BOUNDS = (0.5, 4.0)
MAXITER = 60


def centered_alignment(K, y) -> float:
    """Centered kernel-target alignment of K with labels y in {0, 1}."""
    n = len(y)
    H = np.eye(n) - 1.0 / n
    Kc = H @ K @ H
    s = 2.0 * np.asarray(y, float) - 1.0
    Y = np.outer(s, s)
    return float(np.sum(Kc * Y) / (np.linalg.norm(Kc) * np.linalg.norm(Y)))


def fit_couplings(P, y, J0, t0, states=sb.chain_states, maxiter=MAXITER):
    """Maximize centered alignment over (J, t) within the card's bounds."""
    from scipy.optimize import minimize
    n_j = len(J0)

    def loss(theta):
        S = states(P, theta[:n_j], theta[n_j])
        return -centered_alignment(pc.fidelity(S, S), y)

    x0 = np.concatenate([np.asarray(J0, float), [float(t0)]])
    res = minimize(loss, x0, method="L-BFGS-B",
                   bounds=[J_BOUNDS] * n_j + [T_BOUNDS],
                   options={"maxiter": maxiter})
    return res.x[:n_j], float(res.x[n_j]), {
        "start_alignment": round(-loss(x0), 6),
        "end_alignment": round(-float(res.fun), 6),
        "iterations": int(res.nit), "converged": bool(res.success),
        "message": str(res.message)}


def falsifier(J_learned, J_start, J_true) -> dict:
    mae = float(np.mean(np.abs(np.asarray(J_learned) - J_true)))
    mae0 = float(np.mean(np.abs(np.asarray(J_start) - J_true)))
    return {"mae_learned": round(mae, 6), "mae_seed1_draw": round(mae0, 6),
            "fired": not mae < mae0}


def f27_scores() -> tuple[dict, pd.DataFrame]:
    doc = json.loads(F27.read_text(encoding="utf-8"))
    path = ROOT / doc["per_row_scores"]["path"]
    if not path.exists():
        raise SystemExit(f"REFUSING: {path} is absent; run positive_control")
    if hashlib.sha256(path.read_bytes()).hexdigest() != \
            doc["per_row_scores"]["sha256"]:
        raise SystemExit(f"REFUSING: {path} is not the file F27 recorded")
    return doc, pd.read_parquet(path)


def check_rows(f27_rows, rows) -> None:
    """F27's recorded test rows must be these rows, in this order."""
    if not np.array_equal(f27_rows, rows):
        raise SystemExit("REFUSING: F27's test rows differ from these")


def main(argv=None) -> int:
    from sklearn.metrics import average_precision_score, roc_auc_score
    ap = argparse.ArgumentParser()
    ap.add_argument("--replace", metavar="REASON",
                    help="replace a committed result; the reason is recorded")
    args = ap.parse_args(argv)
    f27, frame = f27_scores()
    t0 = time.perf_counter()
    df = sb.sample(sb.load_energy(), pc.ROWS, pc.SAMPLE_SEED)
    P, y = sb.dense_substrate(df, pc.GENERATOR_SEED, pc.T_LABEL)
    tr, va, te = sb.stratified_split(y, (0.6, 0.2, 0.2), pc.SEED)
    check_rows(frame["row"].to_numpy(), df.index.to_numpy()[te])
    n = P.shape[1]
    J_start = np.random.default_rng(pc.KERNEL_SEED).uniform(0.5, 1.5, n - 1)
    J_true = np.random.default_rng(pc.GENERATOR_SEED).uniform(0.5, 1.5,
                                                              n - 1)
    t_start = float(f27["chosen"]["q1_matched"]["setting"])
    fit = np.sort(np.random.default_rng(pc.SEED).choice(tr, FIT_ROWS,
                                                        replace=False))
    t = time.perf_counter()
    J, t_fit, opt = fit_couplings(P[fit], y[fit], J_start, t_start)
    opt["seconds"] = round(time.perf_counter() - t, 1)
    print("fit", opt, "J", J.round(3), "t", round(t_fit, 3), flush=True)
    fals = falsifier(J, J_start, J_true)
    S = sb.chain_states(P, J, t_fit)
    v, setting, s_va, s_te, conc = pc.svm_lane(
        lambda _s: S, ("learned",), y, tr, va, te, pc.SEED, roc_auc_score)
    print("learned val", round(v, 4), setting, flush=True)

    yt = y[te]
    test_scores = {"learned": s_te, "q1_off": frame["q1_off"].to_numpy(),
                   "q1_matched_f27": frame["q1_matched"].to_numpy(),
                   **{k: frame[k].to_numpy() for k in sb.BAR}}
    point = {k: {"roc_auc": round(float(roc_auc_score(yt, s)), 6),
                 "pr_auc": round(float(average_precision_score(yt, s)), 6)}
             for k, s in test_scores.items()}
    point["oracle_diagnostic_f27"] = f27["test_point"]["oracle_diagnostic"]
    draws = sb.paired_auc_draws(yt, test_scores, pc.REPS, pc.SEED,
                                roc_auc_score)
    bar_max = np.max([draws[k] for k in sb.BAR], axis=0)
    best_bar = max(sb.BAR, key=lambda k: point[k]["roc_auc"])
    lo, hi = sb.lower_upper(draws["learned"] - bar_max)
    gate = {"delta_vs_bar_max": round(point["learned"]["roc_auc"]
                                      - point[best_bar]["roc_auc"], 6),
            "ci95": [round(lo, 6), round(hi, 6)],
            "verdict": "certify" if lo > 0 else "refuse"}
    lo, hi = sb.lower_upper(draws["learned"] - draws["q1_off"])
    mechanism = {"learned_minus_q1_off": round(
        point["learned"]["roc_auc"] - point["q1_off"]["roc_auc"], 6),
        "ci95": [round(lo, 6), round(hi, 6)], "holds": lo > 0}
    print("gate", gate, "mechanism", mechanism, "falsifier", fals,
          flush=True)

    p_va, p_te = pc.to_probability(s_va, y[va], s_te)
    thr = bl.validation_threshold(y[va], p_va)
    metrics, conf = bl.score_sets(yt, p_te, {"test": np.ones(len(te), bool)},
                                  thr)
    SCORES.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"row": frame["row"], "label": yt,
                  "learned": np.asarray(s_te, np.float64)}).to_parquet(
        SCORES, index=False)
    doc = {
        "card": "F33", "rule": "docs/ALL_SPRINTS_MASTER_PLAN.md F33 (F27's "
                               "g6 unchanged), committed in 7953f1a before "
                               "this run",
        "source": "Mancilla and Tagliani 2026, arXiv:2607.15815, p. 8 "
                  "Section 6.4; alignment: Cortes, Mohri and Rostamizadeh "
                  "2012",
        "sources": {"f27_scores_sha256": f27["per_row_scores"]["sha256"]},
        "fit": {"rows": FIT_ROWS, "from": "training rows only, seeded "
                "subsample", "J_bounds": list(J_BOUNDS),
                "t_bounds": list(T_BOUNDS), "start_J": J_start.round(6)
                .tolist(), "start_t": t_start, "learned_J": J.round(6)
                .tolist(), "learned_t": round(t_fit, 6), **opt},
        "chosen": setting, "kernel_mean_off_diagonal": round(conc, 6),
        "test_point": point, "best_bar_member_on_test": best_bar,
        "bootstrap": {"kind": "paired stratified bootstrap over test rows",
                      "replicates": pc.REPS, "seed": pc.SEED, "level": 0.95},
        "g6_certificate": gate, "mechanism": mechanism,
        "falsifier": {**fals, "rule": "fires unless the learned J's mean "
                      "absolute error against the generator's J is below "
                      "the seed-1 draw's"},
        "reported_arm": "learned (Platt-scaled on validation)",
        "test_metrics": metrics, "confusion": conf,
        "per_row_scores": {
            "path": SCORES.relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256(SCORES.read_bytes()).hexdigest()},
        "not_an_advantage": "7 qubits: an exact classical simulation",
        "not_a_finding": "semi-synthetic labels; nothing here is a finding "
                         "about energy or payments",
        "runtime_seconds": round(time.perf_counter() - t0),
    }
    provenance.write_result(OUT, doc, __file__,
                            seeds=[pc.SEED, pc.GENERATOR_SEED,
                                   pc.KERNEL_SEED],
                            run_id=provenance.new_run_id(),
                            replace=args.replace, test_sets=("test",))
    print(f"wrote {OUT.relative_to(ROOT)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
