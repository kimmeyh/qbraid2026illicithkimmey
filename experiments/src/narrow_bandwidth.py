"""Narrower bandwidth grid for the quantum kernel (master plan F32, Sprint 2
Task V). The card in docs/ALL_SPRINTS_MASTER_PLAN.md fixes the grid and the
rule; it was committed (7953f1a) before this ran.

F29 chose s = 0.05, the smallest scale on its grid, at both seeds. Here
s in {0.005, 0.01, 0.02, 0.035, 0.05} is chosen per seed by out-of-fold
validation PR-AUC, exactly as in F29 (bandwidth.py's functions; F17's
candidates, folds, C and lift). The tuned RBF and F29's tuned quantum arms
are read back from F29's per-row scores, whose SHA-256 F29 recorded, so
they are the arms F29 reported. Comparisons under the F18 rule unchanged,
on both test sets, at seeds 0 and 1:
  narrow quantum - F29 tuned RBF; narrow quantum - F29 tuned quantum.

Run (after bandwidth.py):
    .venv\\Scripts\\python.exe experiments/src/narrow_bandwidth.py
Writes experiments/results/narrow_bandwidth_f32.json and
data/processed/f32_scores.parquet (gitignored).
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
import bandwidth as bw  # noqa: E402
import baseline as bl  # noqa: E402
import benchmark as bm  # noqa: E402
import profile_data as pdx  # noqa: E402
import provenance  # noqa: E402
import quantum_kernel as qk  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiments" / "results" / "narrow_bandwidth_f32.json"
SCORES = ROOT / "data" / "processed" / "f32_scores.parquet"
F29 = ROOT / "experiments" / "results" / "bandwidth_f29.json"
S_GRID = (0.005, 0.01, 0.02, 0.035, 0.05)
SEEDS = qk.SEEDS
CROSS = {"narrow_quantum_minus_tuned_rbf": ("tuned_rbf", "narrow_quantum"),
         "narrow_quantum_minus_f29_quantum": ("tuned_quantum",
                                              "narrow_quantum")}
FAMILIES = ("narrow_quantum", "tuned_rbf")


def f29_arms() -> tuple[dict, pd.DataFrame]:
    """F29's per-row scores and thresholds, refused if the scores file is
    not the one F29 recorded."""
    doc = json.loads(F29.read_text(encoding="utf-8"))
    path = ROOT / doc["per_row_scores"]["path"]
    if not path.exists():
        raise SystemExit(f"REFUSING: {path} is absent; run bandwidth.py")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != doc["per_row_scores"]["sha256"]:
        raise SystemExit(f"REFUSING: {path} is not the file F29 recorded")
    return doc["thresholds"], pd.read_parquet(path)


def check_split(split, f29_split) -> None:
    """F29's recorded scores must be over these rows, in this order."""
    if not np.array_equal(split, f29_split):
        raise SystemExit("REFUSING: the split differs from F29's rows")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--replace", metavar="REASON",
                    help="replace a committed result; the reason is recorded")
    args = ap.parse_args(argv)
    thresholds, f29 = f29_arms()
    t0 = time.perf_counter()
    df = pdx.load()
    t1, t2 = pdx.boundaries(df["ts"])
    split = pdx.assign(df["ts"], t1, t2).to_numpy()
    check_split(split, f29["split"].to_numpy())
    val, test = split == "validation", split == "test"
    tail = df["ts"].to_numpy() >= np.datetime64(pdx.TAIL_START)
    y = df[pdx.LABEL].to_numpy(np.int8)
    s15 = pd.read_parquet(bl.SCORES)
    F = bl.features(df, split == "train")
    arms, grids, chosen, scores = {}, {}, {}, {}
    for seed in SEEDS:
        s1 = s15[qk.STAGE1_FMT.format(seed)].to_numpy(float)
        vc, tc = qk.top(s1, val, qk.CANDIDATES), qk.top(s1, test,
                                                        qk.CANDIDATES)
        fit_mask = np.zeros(len(df), bool)
        fit_mask[vc] = True
        Z = qk.kernel_inputs(F, s1, fit_mask)
        rows, out = {}, {}
        for s in S_GRID:
            Sv, St = qk.statevectors(Z[vc] * s), qk.statevectors(Z[tc] * s)
            Kvv = qk.fidelity_kernel(Sv, Sv)
            oof, p_test = qk.second_stage(Kvv, y[vc],
                                          qk.fidelity_kernel(St, Sv), seed)
            rows[s] = {"oof_pr_auc": round(bw.oof_pr_auc(y[vc], oof), 6),
                       "kernel_mean_off_diagonal":
                           round(qk.mean_off_diagonal(Kvv), 6)}
            out[s] = (oof, p_test)
            print("seed", seed, "s", s, rows[s], flush=True)
        s_best = bw.choose(rows)
        grids[f"seed{seed}"] = {str(k): v for k, v in rows.items()}
        chosen[f"seed{seed}"] = {"quantum_scale": s_best}
        arms[f"narrow_quantum_seed{seed}"] = bw.arm_scores(
            s1, y, val, test, vc, tc, *out[s_best])
        scores[f"narrow_quantum_seed{seed}"] = \
            arms[f"narrow_quantum_seed{seed}"][0].astype(np.float32)
        for name in ("stage1", "tuned_rbf", "tuned_quantum"):
            key = f"{name}_seed{seed}"
            p = (s1 if name == "stage1"
                 else f29[key].to_numpy(np.float64))
            arms[key] = (p, thresholds[key])
        if s_best == 0.05:
            chosen[f"seed{seed}"]["same_as_f29_max_abs_diff"] = float(np.max(
                np.abs(scores[f"narrow_quantum_seed{seed}"]
                       - f29[f"tuned_quantum_seed{seed}"].to_numpy())))
    sets = {"test": test, "test_without_tail": test & ~tail}
    results = bw.compare(arms, y, sets, CROSS, FAMILIES)
    SCORES.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(scores).to_parquet(SCORES, index=False)
    p, thr = arms["narrow_quantum_seed0"]
    metrics, conf = bl.score_sets(y, p, sets, thr)
    doc = {
        "card": "F32", "rule": "docs/ALL_SPRINTS_MASTER_PLAN.md F32 and the "
                               "F18 rule unchanged; card committed in "
                               "7953f1a before this run",
        "protocol": "docs/PROTOCOL_SPLIT.md",
        "design": "F29 (bandwidth.py) with a narrower quantum grid; the "
                  "tuned RBF and F29 tuned quantum arms are F29's recorded "
                  "per-row scores",
        "sources": {"f29_scores_sha256": hashlib.sha256(
            (ROOT / json.loads(F29.read_text(encoding="utf-8"))
             ["per_row_scores"]["path"]).read_bytes()).hexdigest()},
        "grid": list(S_GRID), "grids": grids, "chosen": chosen,
        "thresholds": {a: t for a, (_, t) in arms.items()},
        "bootstrap": {"kind": "paired Poisson bootstrap over test rows",
                      "replicates": bm.REPLICATES, "level": bm.LEVEL,
                      "seed": bm.SEED},
        "results": results,
        "reported_arm": "narrow_quantum_seed0",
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
