"""Hybrid against classical benchmark (master plan F18, Sprint 2 Task D).

Scores three arms on the same rows, split and operating points, each at two
model seeds: stage 1 alone (the F15 baseline), stage 1 + the quantum-kernel
second stage, and stage 1 + the classical RBF-kernel second stage (F17,
ADR-0014). For each difference it gives a paired bootstrap 95% interval over
test rows, per seed.

The rule (docs/sprints/SPRINT_2_PLAN.md, Task D redesign note, fixed before
this version ran): the first version's falsifier fired (commit 34952de),
because a row bootstrap has no term for retraining variance. Now a
difference is called "higher" or "lower" only if at both seeds its interval
excludes 0 in that direction and its size exceeds the noise band, the
stage-1 seed difference (`band_verdict`). Otherwise: "no difference shown".
Falsifier: the second stages' own seed differences are noise; if the rule
would call one, every verdict on that metric and set is marked unreadable
(`falsifier_fires`).

The bootstrap is a Poisson bootstrap (each row weighted by a Poisson(1)
draw), which approximates resampling with replacement at this size and
keeps each replicate O(rows) on pre-sorted scores.

Run (after baseline.py and quantum_kernel.py --seed 0 and --seed 1):
    .venv\\Scripts\\python.exe experiments/src/benchmark.py
Writes experiments/results/benchmark_f18.json through provenance.write_result.
"""
from __future__ import annotations

import argparse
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
REPLICATES = 1000
SEED = 0  # the bootstrap's seed
SEEDS = (0, 1)  # model seeds: stage 1 and both second stages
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


def band_verdict(ivs: list, band: float) -> str:
    """The redesigned rule: "higher" only if at every seed the interval lies
    above 0 and the point difference exceeds the seed noise band; "lower"
    by the mirror rule; otherwise "no difference shown"."""
    if all(iv["ci95"][0] > 0 and iv["difference"] > band for iv in ivs):
        return "higher"
    if all(iv["ci95"][1] < 0 and iv["difference"] < -band for iv in ivs):
        return "lower"
    return "no difference shown"


def falsifier_fires(within: list, band: float) -> bool:
    """True if the rule would call a within-family seed difference, which is
    noise by construction: then the band understates the noise."""
    return any(band_verdict([iv], band) != "no difference shown"
               for iv in within)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--replace", metavar="REASON",
                    help="replace a committed result; the reason and the "
                         "replaced run's id are recorded")
    args = ap.parse_args(argv)
    inputs = (bl.SCORES, F15) + tuple(p for s in SEEDS
                                      for p in qk.outputs(s))
    for path in inputs:
        if not path.exists():
            raise SystemExit(f"REFUSING: {path} is absent; run baseline.py "
                             "and quantum_kernel.py --seed 0 and --seed 1 "
                             "first")
    t0 = time.perf_counter()
    df = pdx.load()
    t1, t2 = pdx.boundaries(df["ts"])
    split = pdx.assign(df["ts"], t1, t2).to_numpy()
    test = split == "test"
    tail = df["ts"].to_numpy() >= np.datetime64(pdx.TAIL_START)
    y = df[pdx.LABEL].to_numpy(np.int8)
    s15 = pd.read_parquet(bl.SCORES)
    r15 = json.loads(F15.read_text(encoding="utf-8"))
    arms, sources = {}, {"f15": F15.relative_to(ROOT).as_posix(),
                         "f15_scores_sha256": r15["per_row_scores"]["sha256"]}
    check_order(s15, split)
    for s in SEEDS:
        col = qk.STAGE1_FMT.format(s)
        arms[f"stage1_seed{s}"] = (s15[col].to_numpy(float),
                                   r15["arms"][col]["validation_threshold"])
        out, scores = qk.outputs(s)
        s17 = pd.read_parquet(scores)
        check_order(s17, split)
        r17 = json.loads(out.read_text(encoding="utf-8"))
        sources[f"f17_seed{s}"] = out.relative_to(ROOT).as_posix()
        sources[f"f17_seed{s}_scores_sha256"] = r17["per_row_scores"]["sha256"]
        for arm in ("quantum_kernel", "rbf_kernel"):
            arms[f"{arm}_seed{s}"] = (
                s17[arm].to_numpy(float),
                r17["arms"][arm]["validation_threshold"])
    cross = {"quantum_minus_rbf": ("rbf_kernel", "quantum_kernel"),
             "quantum_minus_stage1": ("stage1", "quantum_kernel"),
             "rbf_minus_stage1": ("stage1", "rbf_kernel")}
    within = {f"{f}_seed1_minus_seed0": (f"{f}_seed0", f"{f}_seed1")
              for f in ("stage1", "quantum_kernel", "rbf_kernel")}
    sets = {"test": test, "test_without_tail": test & ~tail}
    out = {}
    for set_name, rows in sets.items():
        rng = np.random.default_rng(SEED)
        sorted_arms = {a: Sorted(y[rows], p[rows]) for a, (p, _) in arms.items()}
        point, draws = replicates(sorted_arms,
                                  {a: t for a, (_, t) in arms.items()}, rng)

        def iv(a, b, m):
            return interval(point[b][m] - point[a][m],
                            draws[b][m] - draws[a][m])

        res = {"arm_metrics": {a: {m: round(v, 6) for m, v in point[a].items()}
                               for a in arms},
               "within_family": {c: {m: iv(a, b, m) for m in METRICS}
                                 for c, (a, b) in within.items()},
               "noise_band": {}, "falsifier_fired": {}, "comparisons": {}}
        for m in METRICS:
            band = abs(res["within_family"]["stage1_seed1_minus_seed0"][m]
                       ["difference"])
            fired = falsifier_fires(
                [res["within_family"][c][m]
                 for c in ("quantum_kernel_seed1_minus_seed0",
                           "rbf_kernel_seed1_minus_seed0")], band)
            res["noise_band"][m] = round(band, 6)
            res["falsifier_fired"][m] = fired
            for c, (a, b) in cross.items():
                per_seed = {f"seed{s}": iv(f"{a}_seed{s}", f"{b}_seed{s}", m)
                            for s in SEEDS}
                res["comparisons"].setdefault(c, {})[m] = {
                    **per_seed,
                    "verdict": ("unreadable: falsifier fired" if fired else
                                band_verdict(list(per_seed.values()), band))}
        out[set_name] = res
        print(set_name, json.dumps({c: {m: v["verdict"] for m, v in d.items()}
                                    for c, d in res["comparisons"].items()}),
              "fired", res["falsifier_fired"], flush=True)
    p, thr = arms["quantum_kernel_seed0"]
    metrics, conf = bl.score_sets(y, p, sets, thr)
    doc = {
        "card": "F18", "design": "docs/adr/0014-quantum-approach.md",
        "protocol": "docs/PROTOCOL_SPLIT.md",
        "rule": "docs/sprints/SPRINT_2_PLAN.md, Task D redesign note "
                "(2026-12-02), committed before this run",
        "first_run": "commit 34952de: the row-bootstrap-only falsifier fired "
                     "on the full test set",
        "arms": {a: {"validation_threshold": t} for a, (_, t) in arms.items()},
        "sources": sources,
        "bootstrap": {"kind": "paired Poisson bootstrap over test rows",
                      "replicates": REPLICATES, "level": LEVEL, "seed": SEED},
        "results": out,
        "reported_arm": "quantum_kernel_seed0",
        "test_metrics": metrics, "confusion": conf,
        "not_an_advantage": "8 qubits are classically simulable; this "
                            "prototype shows a working hybrid, not a "
                            "quantum advantage (ADR-0014)",
        "runtime_seconds": round(time.perf_counter() - t0),
    }
    provenance.write_result(OUT, doc, __file__, seeds=list(SEEDS),
                            run_id=provenance.new_run_id(),
                            replace=args.replace)
    print(f"wrote {OUT.relative_to(ROOT)}", flush=True)
    return 0


def check_order(frame, split):
    if not np.array_equal(frame["split"].to_numpy(), split):
        raise SystemExit("REFUSING: a scores file is not in this split's row "
                         "order")


if __name__ == "__main__":
    raise SystemExit(main())
