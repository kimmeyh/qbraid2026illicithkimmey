"""Hybrid against classical benchmark (master plan F18, Sprint 2 Task D).

Scores three arms on the same rows, split, seed and operating points:
stage 1 alone (the F15 baseline), stage 1 + the quantum-kernel second stage,
and stage 1 + the classical RBF-kernel second stage (F17, ADR-0014). For each
difference it gives a paired bootstrap 95% interval over test rows.

Premise falsifier, run first: the same interval for two seeds of the
baseline (`seed1 - seed0`), where any difference is noise. If that interval
excludes 0 for a metric, the method cannot separate an effect from noise
for that metric, and the result says the hybrid comparison on it cannot be
read. An interval that contains 0 is reported as "no difference shown".

The bootstrap is a Poisson bootstrap (each row weighted by a Poisson(1)
draw), which approximates resampling with replacement at this size and
keeps each replicate O(rows) on pre-sorted scores.

Run (after baseline.py and quantum_kernel.py):
    .venv\\Scripts\\python.exe experiments/src/benchmark.py
Writes experiments/results/benchmark_f18.json through provenance.write_result.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baseline as bl  # noqa: E402
import profile_data as pdx  # noqa: E402
import provenance  # noqa: E402
import quantum_kernel as qk  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiments" / "results" / "benchmark_f18.json"
F15 = ROOT / "experiments" / "results" / "baseline_f15.json"
F17 = ROOT / "experiments" / "results" / "hybrid_f17.json"
REPLICATES = 1000
SEED = 0
LEVEL = 0.95
METRICS = ("pr_auc", "f1_at_validation_threshold", "f1_at_0.5")


class Sorted:
    """One arm's scores sorted once, so a weighted metric is O(rows)."""

    def __init__(self, y, p):
        order = np.argsort(-p, kind="stable")
        self.y = y[order].astype(bool)
        self.p = p[order]
        # The last index of each run of tied scores.
        self.ends = np.flatnonzero(np.r_[self.p[1:] != self.p[:-1], True])
        self.order = order

    def pr_auc(self, w):
        """Average precision with row weights; tied scores share one
        threshold, as in sklearn's average_precision_score."""
        w = w[self.order]
        tp = np.cumsum(w * self.y)[self.ends]
        fp = np.cumsum(w * ~self.y)[self.ends]
        pos = tp[-1]
        if pos <= 0:
            return 0.0
        precision = tp / np.maximum(tp + fp, 1e-12)
        recall_step = np.diff(np.r_[0.0, tp]) / pos
        return float(np.sum(recall_step * precision))

    def f1(self, w, threshold):
        w = w[self.order]
        pred = self.p >= threshold
        tp = float(np.sum(w[pred & self.y]))
        fp = float(np.sum(w[pred & ~self.y]))
        fn = float(np.sum(w[~pred & self.y]))
        d = 2 * tp + fp + fn
        return 2 * tp / d if d else 0.0

    def metric(self, name, w, thr):
        if name == "pr_auc":
            return self.pr_auc(w)
        return self.f1(w, 0.5 if name == "f1_at_0.5" else thr)


def replicates(arms: dict, thresholds: dict, rng, reps=REPLICATES):
    """Each arm's metrics on all rows, and on `reps` Poisson-weighted
    replicates that share one weight draw across arms (so differences are
    paired). Returns (point, draws): {arm: {metric: value or array}}."""
    n = len(next(iter(arms.values())).p)
    ones = np.ones(n)
    point = {a: {m: s.metric(m, ones, thresholds[a]) for m in METRICS}
             for a, s in arms.items()}
    draws = {a: {m: np.empty(reps) for m in METRICS} for a in arms}
    for i in range(reps):
        w = rng.poisson(1.0, n).astype(float)
        for a, s in arms.items():
            for m in METRICS:
                draws[a][m][i] = s.metric(m, w, thresholds[a])
    return point, draws


def interval(point_diff: float, diff_draws) -> dict:
    """A difference and its percentile 95% interval."""
    lo, hi = np.quantile(diff_draws, [(1 - LEVEL) / 2, (1 + LEVEL) / 2])
    return {"difference": round(float(point_diff), 6),
            "ci95": [round(float(lo), 6), round(float(hi), 6)],
            "contains_zero": bool(lo <= 0 <= hi)}


def verdict(iv: dict) -> str:
    return "no difference shown" if iv["contains_zero"] else (
        "higher" if iv["difference"] > 0 else "lower")


def main() -> int:
    for path in (bl.SCORES, qk.SCORES, F15, F17):
        if not path.exists():
            raise SystemExit(f"REFUSING: {path} is absent; run baseline.py "
                             "and quantum_kernel.py first")
    t0 = time.perf_counter()
    df = pdx.load()
    t1, t2 = pdx.boundaries(df["ts"])
    split = pdx.assign(df["ts"], t1, t2).to_numpy()
    test = split == "test"
    tail = df["ts"].to_numpy() >= np.datetime64(pdx.TAIL_START)
    y = df[pdx.LABEL].to_numpy(np.int8)
    s15 = pd.read_parquet(bl.SCORES)
    s17 = pd.read_parquet(qk.SCORES)
    r15 = json.loads(F15.read_text(encoding="utf-8"))
    r17 = json.loads(F17.read_text(encoding="utf-8"))
    if not np.array_equal(s15["split"].to_numpy(), split) or not \
            np.array_equal(s17["split"].to_numpy(), split):
        raise SystemExit("REFUSING: a scores file is not in this split's row "
                         "order")
    arms = {
        "stage1_seed0": (s15[qk.STAGE1].to_numpy(float),
                         r15["arms"][qk.STAGE1]["validation_threshold"]),
        "stage1_seed1": (s15["with_bank_features/seed1"].to_numpy(float),
                         r15["arms"]["with_bank_features/seed1"]
                         ["validation_threshold"]),
        "quantum_kernel": (s17["quantum_kernel"].to_numpy(float),
                           r17["arms"]["quantum_kernel"]["validation_threshold"]),
        "rbf_kernel": (s17["rbf_kernel"].to_numpy(float),
                       r17["arms"]["rbf_kernel"]["validation_threshold"]),
    }
    comparisons = {
        "reference_seed1_minus_seed0": ("stage1_seed0", "stage1_seed1"),
        "quantum_minus_rbf": ("rbf_kernel", "quantum_kernel"),
        "quantum_minus_stage1": ("stage1_seed0", "quantum_kernel"),
        "rbf_minus_stage1": ("stage1_seed0", "rbf_kernel"),
    }
    sets = {"test": test, "test_without_tail": test & ~tail}
    out = {}
    for set_name, rows in sets.items():
        rng = np.random.default_rng(SEED)
        sorted_arms = {a: Sorted(y[rows], p[rows]) for a, (p, _) in arms.items()}
        point, draws = replicates(sorted_arms,
                                  {a: t for a, (_, t) in arms.items()}, rng)
        res = {"arm_metrics": {a: {m: round(v, 6) for m, v in point[a].items()}
                               for a in arms}}
        for comp, (a, b) in comparisons.items():
            res[comp] = {}
            for m in METRICS:
                iv = interval(point[b][m] - point[a][m],
                              draws[b][m] - draws[a][m])
                iv["verdict"] = verdict(iv)
                res[comp][m] = iv
        readable = {m: res["reference_seed1_minus_seed0"][m]["contains_zero"]
                    for m in METRICS}
        res["falsifier"] = {
            "rule": "the seed reference interval must contain 0, or the "
                    "comparison on that metric cannot be read",
            "metric_readable": readable}
        out[set_name] = res
        print(set_name, json.dumps({c: {m: res[c][m]["ci95"] for m in METRICS}
                                    for c in comparisons}), flush=True)
    p, thr = arms["quantum_kernel"]
    metrics, conf = bl.score_sets(y, p, sets, thr)
    doc = {
        "card": "F18", "design": "docs/adr/0014-quantum-approach.md",
        "protocol": "docs/PROTOCOL_SPLIT.md",
        "arms": {a: {"validation_threshold": t} for a, (_, t) in arms.items()},
        "sources": {"f15": F15.relative_to(ROOT).as_posix(),
                    "f17": F17.relative_to(ROOT).as_posix(),
                    "f15_scores_sha256": r15["per_row_scores"]["sha256"],
                    "f17_scores_sha256": r17["per_row_scores"]["sha256"]},
        "bootstrap": {"kind": "paired Poisson bootstrap over test rows",
                      "replicates": REPLICATES, "level": LEVEL, "seed": SEED},
        "comparisons": out,
        "reported_arm": "quantum_kernel",
        "test_metrics": metrics, "confusion": conf,
        "not_an_advantage": r17["not_an_advantage"],
        "runtime_seconds": round(time.perf_counter() - t0),
    }
    provenance.write_result(OUT, doc, __file__, seeds=[SEED],
                            run_id=provenance.new_run_id())
    print(f"wrote {OUT.relative_to(ROOT)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
