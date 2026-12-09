"""The complete classical bar as the second stage on our candidates (master
plan F30, Sprint 2 Task N). The card in docs/ALL_SPRINTS_MASTER_PLAN.md
fixes the comparisons; it was committed (4923809) before this ran.

The five bar members of spectral_bar.py (logreg, gam, ga2m, hgb, joint)
replace F17's SVM: the same stage 1, the same top-2,000 validation and
test candidates, the same eight kernel inputs, out-of-fold validation
scores for the threshold (5 folds), and F17's lift. Each member's setting
is chosen on a 25% holdout of the validation candidates by PR-AUC and
refitted on all of them. The quantum arm is F29's tuned quantum kernel
(data/processed/f29_scores.parquet).

Comparisons, at seeds 0 and 1, on both test sets:
  primary (F18 rule unchanged): tuned quantum - the bar member with the
    best out-of-fold validation PR-AUC;
  secondary (the paper's gate g6): lower bound of tuned quantum - the
    largest bar PR-AUC per bootstrap replicate > 0 -> "certify";
  also: each bar member - stage 1 (F18 rule).

Run (after bandwidth.py):
    .venv\\Scripts\\python.exe experiments/src/classical_bar.py
Writes experiments/results/classical_bar_f30.json and
data/processed/f30_scores.parquet (gitignored).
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
import spectral_bar as sb  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiments" / "results" / "classical_bar_f30.json"
SCORES = ROOT / "data" / "processed" / "f30_scores.parquet"
F15 = ROOT / "experiments" / "results" / "baseline_f15.json"
SEEDS = qk.SEEDS


def oof_and_test(member, P_fit, y_fit, P_test, seed):
    """Out-of-fold scores on the fit rows (the member's setting refitted
    per fold, frequency scan included) and test scores from the member
    fitted on all fit rows."""
    from sklearn.model_selection import StratifiedKFold
    oof = np.zeros(len(y_fit))
    for tr, te in StratifiedKFold(qk.FOLDS, shuffle=True,
                                  random_state=seed).split(P_fit, y_fit):
        oof[te] = sb.refit(member, P_fit[tr], y_fit[tr], seed).score(P_fit[te])
    return oof, member.score(P_test)


def certificate(draws: dict, point: dict, metric: str, seed: int) -> dict:
    """The paper's g6 on one seed: tuned quantum minus the largest bar
    member per replicate; "certify" only if the lower bound is above 0."""
    bar = [f"{k}_seed{seed}" for k in sb.BAR]
    q = f"tuned_quantum_seed{seed}"
    d = draws[q][metric] - np.max([draws[k][metric] for k in bar], axis=0)
    lo, hi = sb.lower_upper(d)
    best = max(bar, key=lambda k: point[k][metric])
    return {"difference_vs_best_on_test": round(point[q][metric]
                                                - point[best][metric], 6),
            "best_on_test": best, "ci95": [round(lo, 6), round(hi, 6)],
            "verdict": "certify" if lo > 0 else "refuse"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--replace", metavar="REASON",
                    help="replace a committed result; the reason is recorded")
    args = ap.parse_args(argv)
    for path in (bl.SCORES, bw.SCORES, bw.OUT):
        if not path.exists():
            raise SystemExit(f"REFUSING: {path} is absent; run baseline.py "
                             "and bandwidth.py first")
    from sklearn.metrics import average_precision_score
    t0 = time.perf_counter()
    df = pdx.load()
    t1, t2 = pdx.boundaries(df["ts"])
    split = pdx.assign(df["ts"], t1, t2).to_numpy()
    val, test = split == "validation", split == "test"
    tail = df["ts"].to_numpy() >= np.datetime64(pdx.TAIL_START)
    y = df[pdx.LABEL].to_numpy(np.int8)
    s15 = pd.read_parquet(bl.SCORES)
    f29 = pd.read_parquet(bw.SCORES)
    bm.check_order(f29, split)
    r29 = json.loads(bw.OUT.read_text(encoding="utf-8"))
    r15 = json.loads(F15.read_text(encoding="utf-8"))
    F = bl.features(df, split == "train")
    arms, chosen, scores = {}, {}, {"split": split}
    for seed in SEEDS:
        col = qk.STAGE1_FMT.format(seed)
        s1 = s15[col].to_numpy(float)
        arms[f"stage1_seed{seed}"] = (s1, r15["arms"][col]
                                      ["validation_threshold"])
        q = f"tuned_quantum_seed{seed}"
        arms[q] = (f29[q].to_numpy(float), r29["thresholds"][q])
        vc, tc = qk.top(s1, val, qk.CANDIDATES), qk.top(s1, test,
                                                        qk.CANDIDATES)
        fit_mask = np.zeros(len(df), bool)
        fit_mask[vc] = True
        Z = qk.kernel_inputs(F, s1, fit_mask)
        chosen[f"seed{seed}"] = {}
        for name in sb.BAR:
            t = time.perf_counter()
            member = sb.fit_selected(name, Z[vc], y[vc], seed,
                                     average_precision_score)
            oof, p_test = oof_and_test(member, Z[vc], y[vc], Z[tc], seed)
            p, thr = bw.arm_scores(s1, y, val, test, vc, tc, oof, p_test)
            arms[f"{name}_seed{seed}"] = (p, thr)
            scores[f"{name}_seed{seed}"] = p.astype(np.float32)
            chosen[f"seed{seed}"][name] = {
                "setting": str(member.setting),
                "oof_pr_auc": round(float(average_precision_score(y[vc],
                                                                  oof)), 6),
                "seconds": round(time.perf_counter() - t, 1)}
            print("seed", seed, name, chosen[f"seed{seed}"][name], flush=True)
        best = max(sb.BAR, key=lambda k: chosen[f"seed{seed}"][k]
                   ["oof_pr_auc"])
        chosen[f"seed{seed}"]["best_by_validation"] = best
    sets = {"test": test, "test_without_tail": test & ~tail}
    cross = {"tuned_quantum_minus_best_bar": ("best_bar", "tuned_quantum")}
    cross.update({f"{k}_minus_stage1": ("stage1", k) for k in sb.BAR})
    second = ("tuned_quantum", "best_bar") + sb.BAR
    results = {}
    for set_name, rows in sets.items():
        rng = np.random.default_rng(bm.SEED)
        srt = {a: bm.Sorted(y[rows], p[rows]) for a, (p, _) in arms.items()}
        point, draws = bm.replicates(srt, {a: t for a, (_, t) in
                                           arms.items()}, rng)
        for s in SEEDS:  # an alias, so its draws are the member's own
            best = chosen[f"seed{s}"]["best_by_validation"]
            point[f"best_bar_seed{s}"] = point[f"{best}_seed{s}"]
            draws[f"best_bar_seed{s}"] = draws[f"{best}_seed{s}"]

        def iv(a, b, m):
            return bm.interval(point[b][m] - point[a][m],
                               draws[b][m] - draws[a][m])

        res = {"arm_metrics": {a: {m: round(v, 6) for m, v in
                                   point[a].items()} for a in arms},
               "within_family": {f"{f}_seed1_minus_seed0": {
                   m: iv(f"{f}_seed0", f"{f}_seed1", m) for m in bm.METRICS}
                   for f in ("stage1",) + second},
               "noise_band": {}, "falsifier_fired": {}, "comparisons": {},
               "certificate_g6": {}}
        for m in bm.METRICS:
            band = abs(res["within_family"]["stage1_seed1_minus_seed0"][m]
                       ["difference"])
            fired = bm.falsifier_fires(
                [res["within_family"][f"{f}_seed1_minus_seed0"][m]
                 for f in second], band)
            res["noise_band"][m] = round(band, 6)
            res["falsifier_fired"][m] = fired
            for c, (a, b) in cross.items():
                per = {f"seed{s}": iv(f"{a}_seed{s}", f"{b}_seed{s}", m)
                       for s in SEEDS}
                res["comparisons"].setdefault(c, {})[m] = {
                    **per, "verdict": ("unreadable: falsifier fired" if fired
                                       else bm.band_verdict(list(per.values()),
                                                            band))}
            res["certificate_g6"][m] = {f"seed{s}": certificate(draws, point,
                                                                m, s)
                                        for s in SEEDS}
        results[set_name] = res
        print(set_name, json.dumps({c: {m: v["verdict"] for m, v in d.items()}
                                    for c, d in res["comparisons"].items()}),
              flush=True)
    SCORES.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(scores).to_parquet(SCORES, index=False)
    p, thr = arms[f"{chosen['seed0']['best_by_validation']}_seed0"]
    metrics, conf = bl.score_sets(y, p, sets, thr)
    doc = {
        "card": "F30", "rule": "docs/ALL_SPRINTS_MASTER_PLAN.md F30 and the "
                               "F18 rule unchanged; card committed in "
                               "4923809 before this run",
        "protocol": "docs/PROTOCOL_SPLIT.md",
        "sources": {"f29": bw.OUT.relative_to(ROOT).as_posix(),
                    "f29_scores_sha256": r29["per_row_scores"]["sha256"]},
        "bar": "spectral_bar.py reconstruction of the Fourier Wall bar "
               "(Mancilla and Tagliani 2026, arXiv:2607.15815, p. 3)",
        "chosen": chosen,
        "thresholds": {a: t for a, (_, t) in arms.items()},
        "bootstrap": {"kind": "paired Poisson bootstrap over test rows",
                      "replicates": bm.REPLICATES, "level": bm.LEVEL,
                      "seed": bm.SEED},
        "results": results,
        "reported_arm": "the seed-0 bar member chosen on validation "
                        "(chosen.seed0.best_by_validation)",
        "test_metrics": metrics, "confusion": conf,
        "per_row_scores": {
            "path": SCORES.relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256(SCORES.read_bytes()).hexdigest()},
        "runtime_seconds": round(time.perf_counter() - t0),
    }
    provenance.write_result(OUT, doc, __file__, seeds=list(SEEDS),
                            run_id=provenance.new_run_id(),
                            replace=args.replace)
    print(f"wrote {OUT.relative_to(ROOT)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
