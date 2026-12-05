"""Positive control: quantum-process labels on real covariates (master plan
F27, Sprint 2 Task K). The card in docs/ALL_SPRINTS_MASTER_PLAN.md fixes
the rule and falsifier; it was committed (4923809) before this ran.

Rows: 6,000 SPECTRA Energy rows (real UCI 851 covariates). Labels: the
Fourier Wall dense substrate rebuilt from its published construction
(spectral_bar.dense_substrate, generator seed 0, t = 3). Split: stratified
60/20/20 train/validation/test. Every lane gets the same phases and rows.

Lanes:
  q1_matched   fidelity-kernel SVM whose feature map is the chain family,
               couplings drawn at seed 1 (never the generator's), time
               chosen from {1, 2, 3, 4} and C from {0.1, 1, 10} on
               validation ROC-AUC;
  q1_off       q1_matched with every coupling 0 (the mechanism ablation);
  q0_zz        the generic ZZ fidelity kernel (reps 2) on the same phases;
  the bar      logreg, gam, ga2m, hgb, joint (spectral_bar), each tuned on
               validation.
  oracle_diagnostic  the generator's own couplings: a leaked ceiling,
               reported beside the gate and never in it.
Verdict (the paper's g6): "certify" if the paired stratified bootstrap 95%
lower bound of AUC(q1_matched) - max over the bar of AUC(k), on test, is
above 0; else "refuse". Mechanism: lower bound of q1_matched - q1_off.

At 7 qubits the q lanes are exact classical simulations: a "certify" is
about inductive bias, not about quantum hardware (see the card).

Run:
    .venv\\Scripts\\python.exe experiments/src/positive_control.py
Writes experiments/results/positive_control_f27.json and
data/processed/f27_scores.parquet (gitignored).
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
import provenance  # noqa: E402
import spectral_bar as sb  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiments" / "results" / "positive_control_f27.json"
SCORES = ROOT / "data" / "processed" / "f27_scores.parquet"
ROWS = 6000
SAMPLE_SEED = 0
GENERATOR_SEED = 0
KERNEL_SEED = 1
SEED = 0  # split, models and bootstrap
T_LABEL = 3.0
T_GRID = (1.0, 2.0, 3.0, 4.0)
SVM_C_GRID = (0.1, 1.0, 10.0)
REPS = 1000


def fidelity(A, B):
    return np.abs(A.conj() @ B.T) ** 2


def zz_states(P):
    """Generic ZZ feature map (reps 2) statevectors, exact (Qiskit)."""
    from qiskit.circuit.library import zz_feature_map
    from qiskit.quantum_info import Statevector
    qc = zz_feature_map(P.shape[1], reps=2)
    return np.array([Statevector(qc.assign_parameters(list(x))).data
                     for x in P])


def svm_lane(states_for, settings, y, tr, va, te, seed, auc):
    """For each kernel setting and C, fit a precomputed-kernel SVM on
    train and keep the best validation ROC-AUC; return its scores on
    validation and test and the chosen setting."""
    from sklearn.svm import SVC
    best = None
    for s in settings:
        S = states_for(s)
        K_tr = fidelity(S[tr], S[tr])
        K_va, K_te = fidelity(S[va], S[tr]), fidelity(S[te], S[tr])
        for C in SVM_C_GRID:
            m = SVC(C=C, kernel="precomputed", random_state=seed)
            m.fit(K_tr, y[tr])
            v = auc(y[va], m.decision_function(K_va))
            if best is None or v > best[0]:
                best = (v, {"setting": s, "C": C},
                        m.decision_function(K_va), m.decision_function(K_te),
                        float(np.mean(K_tr[~np.eye(len(tr), dtype=bool)])))
    return best


def to_probability(s_va, y_va, s_te):
    """Platt scaling fitted on validation, so the operating points 0.5 and
    the validation threshold mean what they mean in the AML results."""
    from sklearn.linear_model import LogisticRegression
    m = LogisticRegression().fit(s_va.reshape(-1, 1), y_va)
    return (m.predict_proba(s_va.reshape(-1, 1))[:, 1],
            m.predict_proba(s_te.reshape(-1, 1))[:, 1])


def main(argv=None) -> int:
    from sklearn.metrics import average_precision_score, roc_auc_score
    ap = argparse.ArgumentParser()
    ap.add_argument("--replace", metavar="REASON",
                    help="replace a committed result; the reason is recorded")
    args = ap.parse_args(argv)
    t0 = time.perf_counter()
    df = sb.sample(sb.load_energy(), ROWS, SAMPLE_SEED)
    P, y = sb.dense_substrate(df, GENERATOR_SEED, T_LABEL)
    tr, va, te = sb.stratified_split(y, (0.6, 0.2, 0.2), SEED)
    n = P.shape[1]
    J_kernel = np.random.default_rng(KERNEL_SEED).uniform(0.5, 1.5, n - 1)
    timing = {}

    val_scores, test_scores, chosen, concentration = {}, {}, {}, {}
    t = time.perf_counter()
    J_generator = np.random.default_rng(GENERATOR_SEED).uniform(0.5, 1.5,
                                                                n - 1)
    for lane, J in (("q1_matched", J_kernel), ("q1_off", np.zeros(n - 1)),
                    ("oracle_diagnostic", J_generator)):
        cache = {}

        def states_for(tt, J=J, cache=cache):
            if tt not in cache:
                cache[tt] = sb.chain_states(P, J, tt)
            return cache[tt]
        v, setting, s_va, s_te, conc = svm_lane(states_for, T_GRID, y, tr,
                                               va, te, SEED, roc_auc_score)
        val_scores[lane], test_scores[lane] = s_va, s_te
        chosen[lane], concentration[lane] = setting, round(conc, 6)
        print(lane, setting, "val", round(v, 4), flush=True)
    timing["chain_lanes_s"] = round(time.perf_counter() - t, 1)
    t = time.perf_counter()
    Z = zz_states(P)
    v, setting, s_va, s_te, conc = svm_lane(lambda _s: Z, ("reps=2",), y, tr,
                                           va, te, SEED, roc_auc_score)
    val_scores["q0_zz"], test_scores["q0_zz"] = s_va, s_te
    chosen["q0_zz"], concentration["q0_zz"] = setting, round(conc, 6)
    print("q0_zz", setting, "val", round(v, 4), flush=True)
    timing["zz_lane_s"] = round(time.perf_counter() - t, 1)

    t = time.perf_counter()
    for name in sb.BAR:
        m = sb.tune(name, P[tr], y[tr], P[va], y[va], SEED, roc_auc_score)
        val_scores[name], test_scores[name] = m.score(P[va]), m.score(P[te])
        chosen[name] = {"setting": m.setting}
        if m.basis is not None and m.basis.joint:
            chosen[name]["joint_terms"] = [
                {"subset": list(S), "freqs": [round(f, 3) for f in fs]}
                for S, fs in m.basis.joint]
        print(name, m.setting, "val",
              round(roc_auc_score(y[va], val_scores[name]), 4), flush=True)
    timing["bar_s"] = round(time.perf_counter() - t, 1)

    yt = y[te]
    point = {k: {"roc_auc": round(float(roc_auc_score(yt, s)), 6),
                 "pr_auc": round(float(average_precision_score(yt, s)), 6)}
             for k, s in test_scores.items()}
    draws = sb.paired_auc_draws(yt, test_scores, REPS, SEED, roc_auc_score)
    bar_max = np.max([draws[k] for k in sb.BAR], axis=0)
    best_bar = max(sb.BAR, key=lambda k: point[k]["roc_auc"])
    gates = {}
    for lane in ("q1_matched", "q0_zz"):
        d = draws[lane] - bar_max
        lo, hi = sb.lower_upper(d)
        gates[lane] = {
            "delta_vs_bar_max": round(point[lane]["roc_auc"]
                                      - point[best_bar]["roc_auc"], 6),
            "ci95": [round(lo, 6), round(hi, 6)],
            "verdict": "certify" if lo > 0 else "refuse"}
    lo, hi = sb.lower_upper(draws["q1_matched"] - draws["q1_off"])
    mechanism = {"q1_matched_minus_q1_off": round(
                     point["q1_matched"]["roc_auc"]
                     - point["q1_off"]["roc_auc"], 6),
                 "ci95": [round(lo, 6), round(hi, 6)],
                 "holds": lo > 0}
    print("gates", gates, "mechanism", mechanism, flush=True)

    p_va, p_te = to_probability(val_scores["q1_matched"], y[va],
                                test_scores["q1_matched"])
    thr = bl.validation_threshold(y[va], p_va)
    metrics, conf = bl.score_sets(y[te], p_te, {"test": np.ones(len(te),
                                                                 bool)}, thr)
    SCORES.parent.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame({k: np.asarray(s, np.float64)
                          for k, s in test_scores.items()})
    frame.insert(0, "label", yt)
    frame.insert(0, "row", df.index.to_numpy()[te])
    frame.to_parquet(SCORES, index=False)
    timing["total_s"] = round(time.perf_counter() - t0, 1)
    doc = {
        "card": "F27", "rule": "docs/ALL_SPRINTS_MASTER_PLAN.md F27, "
                               "committed in 4923809 before this run",
        "source": "Mancilla and Tagliani 2026, The Fourier Wall, "
                  "arXiv:2607.15815, p. 8 Section 6.4 (dense substrate)",
        "data": {"file": "data/raw/spectra/spectra_energy_steel.csv",
                 "sha256": sb.ENERGY_SHA256, "rows_sampled": ROWS,
                 "sample_seed": SAMPLE_SEED,
                 "label": "rebuilt: 7-site Heisenberg chain on whitened "
                          f"phases, t={T_LABEL}, 3 Trotter steps, "
                          f"generator seed {GENERATOR_SEED}; the released "
                          "`target` column is not used"},
        "split": {"train": len(tr), "validation": len(va), "test": len(te),
                  "positives_test": int(yt.sum())},
        "chosen": chosen, "kernel_mean_off_diagonal": concentration,
        "kernel_couplings_seed": KERNEL_SEED,
        "oracle_diagnostic": "the generator's own couplings, time chosen "
                             "on validation: a LEAKED ceiling for a "
                             "fidelity-kernel SVM at this size, outside "
                             "the certificate; not a contestant",
        "test_point": point,
        "bootstrap": {"kind": "paired stratified bootstrap over test rows",
                      "replicates": REPS, "seed": SEED, "level": 0.95},
        "best_bar_member_on_test": best_bar,
        "g6_certificate": gates, "mechanism": mechanism,
        "reported_arm": "q1_matched (Platt-scaled on validation)",
        "test_metrics": metrics, "confusion": conf,
        "per_row_scores": {
            "path": SCORES.relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256(SCORES.read_bytes()).hexdigest()},
        "not_an_advantage": "7 qubits: every q lane is an exact classical "
                            "simulation; a certify verdict is about "
                            "inductive bias, not quantum hardware (F27)",
        "not_a_finding": "semi-synthetic labels; nothing here is a finding "
                         "about energy or payments",
        "timing_seconds": timing,
    }
    provenance.write_result(OUT, doc, __file__, seeds=[SEED, GENERATOR_SEED,
                                                       KERNEL_SEED],
                            run_id=provenance.new_run_id(),
                            replace=args.replace, test_sets=("test",))
    print(f"wrote {OUT.relative_to(ROOT)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
