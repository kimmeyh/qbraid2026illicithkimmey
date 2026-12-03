"""Quantum-kernel bandwidth, tuned on validation, against a tuned RBF
control (master plan F29, Sprint 2 Task M). The card in
docs/ALL_SPRINTS_MASTER_PLAN.md fixes the grids and the rule; it was
committed (4923809) before this ran.

Everything is F17's (quantum_kernel.py) except two scales:
  - the quantum angles are F17's [0, pi] angles times s, s in S_GRID;
  - the RBF gamma is F17's gamma times m, m in M_GRID.
s = 1 and m = 1 reproduce F17 exactly. Each is chosen per seed by the
out-of-fold PR-AUC on the validation candidates (F17's folds); no test row
chooses anything. Comparisons use F18's rule unchanged (benchmark.py:
paired Poisson bootstrap, stage-1 seed noise band, falsifier), on both
test sets, at seeds 0 and 1:
  tuned quantum - tuned RBF; tuned quantum - stage 1;
  tuned quantum - F17 quantum.

Run (after baseline.py):
    .venv\\Scripts\\python.exe experiments/src/bandwidth.py
Writes experiments/results/bandwidth_f29.json and
data/processed/f29_scores.parquet (gitignored).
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
import benchmark as bm  # noqa: E402
import profile_data as pdx  # noqa: E402
import provenance  # noqa: E402
import quantum_kernel as qk  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiments" / "results" / "bandwidth_f29.json"
SCORES = ROOT / "data" / "processed" / "f29_scores.parquet"
S_GRID = (0.05, 0.1, 0.2, 0.35, 0.5, 1.0)
M_GRID = (0.03, 0.1, 0.3, 1.0, 3.0, 10.0)
SEEDS = qk.SEEDS


def rbf_gamma(Z_fit) -> float:
    """F17's gamma: 1 / (features * variance of the fit rows' inputs)."""
    return 1.0 / (Z_fit.shape[1] * Z_fit.var())


def oof_pr_auc(y, oof) -> float:
    from sklearn.metrics import average_precision_score
    return float(average_precision_score(y, oof))


def choose(rows: dict) -> float:
    """The grid value with the highest out-of-fold PR-AUC; ties go to the
    first (smaller) value."""
    best = max(rows.values(), key=lambda r: r["oof_pr_auc"])
    return next(k for k, r in rows.items()
                if r["oof_pr_auc"] == best["oof_pr_auc"])


def arm_scores(s1, y, val, test, vc, tc, oof, p_test):
    """F17's lift and validation threshold for one second stage."""
    p, p_val = s1.copy(), s1.copy()
    p_val[vc] = qk.lift(oof, s1, val, vc)
    p[tc] = qk.lift(p_test, s1, test, tc)
    return p, bl.validation_threshold(y[val], p_val[val])


CROSS = {"tuned_quantum_minus_tuned_rbf": ("tuned_rbf", "tuned_quantum"),
         "tuned_quantum_minus_stage1": ("stage1", "tuned_quantum"),
         "tuned_quantum_minus_f17_quantum": ("f17_quantum", "tuned_quantum")}
FALSIFIER_FAMILIES = ("tuned_quantum", "tuned_rbf")


def compare(arms: dict, y, sets: dict, cross: dict = CROSS,
            falsifier_families: tuple = FALSIFIER_FAMILIES) -> dict:
    """F18's rule, unchanged, over these arms (benchmark.py). F32 passes
    its own comparisons and falsifier families; the defaults are F29's."""
    families = ("stage1",) + tuple(falsifier_families)
    within = {f"{f}_seed1_minus_seed0": (f"{f}_seed0", f"{f}_seed1")
              for f in families}
    out = {}
    for set_name, rows in sets.items():
        rng = np.random.default_rng(bm.SEED)
        srt = {a: bm.Sorted(y[rows], p[rows]) for a, (p, _) in arms.items()}
        point, draws = bm.replicates(srt, {a: t for a, (_, t) in
                                           arms.items()}, rng)

        def iv(a, b, m):
            return bm.interval(point[b][m] - point[a][m],
                               draws[b][m] - draws[a][m])

        res = {"arm_metrics": {a: {m: round(v, 6) for m, v in
                                   point[a].items()} for a in arms},
               "within_family": {c: {m: iv(a, b, m) for m in bm.METRICS}
                                 for c, (a, b) in within.items()},
               "noise_band": {}, "falsifier_fired": {}, "comparisons": {}}
        for m in bm.METRICS:
            band = abs(res["within_family"]["stage1_seed1_minus_seed0"][m]
                       ["difference"])
            fired = bm.falsifier_fires(
                [res["within_family"][f"{f}_seed1_minus_seed0"][m]
                 for f in falsifier_families], band)
            res["noise_band"][m] = round(band, 6)
            res["falsifier_fired"][m] = fired
            for c, (a, b) in cross.items():
                per = {f"seed{s}": iv(f"{a}_seed{s}", f"{b}_seed{s}", m)
                       for s in SEEDS}
                res["comparisons"].setdefault(c, {})[m] = {
                    **per, "verdict": ("unreadable: falsifier fired" if fired
                                       else bm.band_verdict(list(per.values()),
                                                            band))}
        out[set_name] = res
        print(set_name, json.dumps({c: {m: v["verdict"] for m, v in d.items()}
                                    for c, d in res["comparisons"].items()}),
              flush=True)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--replace", metavar="REASON",
                    help="replace a committed result; the reason is recorded")
    args = ap.parse_args(argv)
    if not bl.SCORES.exists():
        raise SystemExit(f"REFUSING: {bl.SCORES} is absent; run baseline.py "
                         "first")
    t0 = time.perf_counter()
    df = pdx.load()
    t1, t2 = pdx.boundaries(df["ts"])
    split = pdx.assign(df["ts"], t1, t2).to_numpy()
    val, test = split == "validation", split == "test"
    tail = df["ts"].to_numpy() >= np.datetime64(pdx.TAIL_START)
    y = df[pdx.LABEL].to_numpy(np.int8)
    s15 = pd.read_parquet(bl.SCORES)
    F = bl.features(df, split == "train")
    arms, grids, chosen, scores = {}, {}, {}, {"split": split}
    for seed in SEEDS:
        s1 = s15[qk.STAGE1_FMT.format(seed)].to_numpy(float)
        vc, tc = qk.top(s1, val, qk.CANDIDATES), qk.top(s1, test,
                                                        qk.CANDIDATES)
        fit_mask = np.zeros(len(df), bool)
        fit_mask[vc] = True
        Z = qk.kernel_inputs(F, s1, fit_mask)
        q_rows, q_test = {}, {}
        for s in S_GRID:
            Sv, St = qk.statevectors(Z[vc] * s), qk.statevectors(Z[tc] * s)
            Kvv = qk.fidelity_kernel(Sv, Sv)
            oof, p_test = qk.second_stage(Kvv, y[vc],
                                          qk.fidelity_kernel(St, Sv), seed)
            q_rows[s] = {"oof_pr_auc": round(oof_pr_auc(y[vc], oof), 6),
                         "kernel_mean_off_diagonal":
                             round(qk.mean_off_diagonal(Kvv), 6)}
            q_test[s] = (oof, p_test)
            print("seed", seed, "s", s, q_rows[s], flush=True)
        g0 = rbf_gamma(Z[vc])
        r_rows, r_test = {}, {}
        for m in M_GRID:
            g = m * g0
            oof, p_test = qk.second_stage(qk.rbf_kernel(Z[vc], Z[vc], g),
                                          y[vc],
                                          qk.rbf_kernel(Z[tc], Z[vc], g), seed)
            r_rows[m] = {"oof_pr_auc": round(oof_pr_auc(y[vc], oof), 6),
                         "gamma": g}
            r_test[m] = (oof, p_test)
            print("seed", seed, "m", m, r_rows[m], flush=True)
        s_best, m_best = choose(q_rows), choose(r_rows)
        grids[f"seed{seed}"] = {"quantum_scale": {str(k): v for k, v in
                                                  q_rows.items()},
                                "rbf_gamma_multiplier": {str(k): v for k, v
                                                         in r_rows.items()}}
        chosen[f"seed{seed}"] = {"quantum_scale": s_best,
                                 "rbf_gamma_multiplier": m_best}
        arms[f"stage1_seed{seed}"] = (
            s1, json.loads((ROOT / "experiments" / "results" /
                            "baseline_f15.json").read_text(encoding="utf-8"))
            ["arms"][qk.STAGE1_FMT.format(seed)]["validation_threshold"])
        for arm, (oof, p_test) in (("tuned_quantum", q_test[s_best]),
                                   ("tuned_rbf", r_test[m_best]),
                                   ("f17_quantum", q_test[1.0])):
            arms[f"{arm}_seed{seed}"] = arm_scores(s1, y, val, test, vc, tc,
                                                   oof, p_test)
            scores[f"{arm}_seed{seed}"] = arms[f"{arm}_seed{seed}"][0] \
                .astype(np.float32)
        f17 = pd.read_parquet(qk.outputs(seed)[1])["quantum_kernel"] \
            .to_numpy(np.float32)
        chosen[f"seed{seed}"]["f17_reproduced_max_abs_diff"] = float(
            np.max(np.abs(scores[f"f17_quantum_seed{seed}"] - f17)))
    sets = {"test": test, "test_without_tail": test & ~tail}
    results = compare(arms, y, sets)
    SCORES.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(scores).to_parquet(SCORES, index=False)
    p, thr = arms["tuned_quantum_seed0"]
    metrics, conf = bl.score_sets(y, p, sets, thr)
    doc = {
        "card": "F29", "rule": "docs/ALL_SPRINTS_MASTER_PLAN.md F29 and the "
                               "F18 rule unchanged; card committed in "
                               "4923809 before this run",
        "protocol": "docs/PROTOCOL_SPLIT.md", "design": "F17 except the "
        "two scales (quantum_kernel.py)",
        "grids": grids, "chosen": chosen,
        "thresholds": {a: t for a, (_, t) in arms.items()},
        "bootstrap": {"kind": "paired Poisson bootstrap over test rows",
                      "replicates": bm.REPLICATES, "level": bm.LEVEL,
                      "seed": bm.SEED},
        "results": results,
        "reported_arm": "tuned_quantum_seed0",
        "test_metrics": metrics, "confusion": conf,
        "per_row_scores": {
            "path": SCORES.relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256(SCORES.read_bytes()).hexdigest()},
        "not_an_advantage": "8 qubits are classically simulable (ADR-0014)",
        "runtime_seconds": round(time.perf_counter() - t0),
    }
    provenance.write_result(OUT, doc, __file__, seeds=list(SEEDS),
                            run_id=provenance.new_run_id(),
                            replace=args.replace)
    print(f"wrote {OUT.relative_to(ROOT)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
