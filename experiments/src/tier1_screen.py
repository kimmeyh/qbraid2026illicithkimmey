"""Tier-1 structural screen, calibrated on known substrates (master plan
F28, Sprint 2 Task L). The card in docs/ALL_SPRINTS_MASTER_PLAN.md fixes
the gates and thresholds; it was committed (4923809) before this ran.

The gates code the published tier-1 conditions (Mancilla and Tagliani
2026, arXiv:2607.15815, p. 4 Algorithm 1, p. 5 C1 to C5); the authors'
SPECTRA tool is proprietary and was not used. For each screened set, a
stratified 70/30 split; each model is tuned on a holdout of the 70% and
refitted on it (spectral_bar.fit_selected); ROC-AUC on the 30% with a
paired stratified bootstrap.

  g1 off-grid (C1, our proxy): lower bound of JOINT - integer JOINT > 0
  g2 periodic niche: lower bound of max(GAM, GA2M, JOINT) - 0.5 > 0
  g3 interaction (C2): lower bound of HGB - GAM > 0
  g4 enumeration (C5): passes unless JOINT - GA2M >= 0.05 (the worked
     text, p. 8 Section 6.3; Algorithm 1 writes it the other way round)
  g5 feasibility: d <= 14
  C3 (reported): largest absolute Spearman correlation between phases.
Verdict: "refuse" if any gate fails, else "candidate".

Calibration first (same thresholds): the real peak-regime target (paper:
refuse), the sparse pocket of Eq. 6 (paper: refuse) and the F27 dense
substrate (paper: candidate). If any differs, the AML verdicts are
reported as "screen not calibrated".

AML rows: the seed-0 validation candidates of F17 (2,000 rows; no test
row is read). (a) the eight F17 kernel inputs as rank phases; (b) (a) plus
time-of-day and day-of-week phases. Both whitened.

Run (after baseline.py):
    .venv\\Scripts\\python.exe experiments/src/tier1_screen.py
Writes experiments/results/tier1_screen_f28.json.
"""
from __future__ import annotations

import argparse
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
import spectral_bar as sb  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiments" / "results" / "tier1_screen_f28.json"
ROWS = 6000
SEED = 0
REPS = 1000
ENUMERATION_LIMIT = 0.05
MAX_FEATURES = 14
MODELS = ("gam", "ga2m", "hgb", "joint", "joint_int")
EXPECTED = {"real_peak_target": "refuse", "sparse_pocket": "refuse",
            "dense_substrate": "candidate"}


def gates(draws: dict, point: dict, d: int) -> dict:
    """The five gates from paired bootstrap draws and point AUCs."""
    def lo(x):
        return sb.lower_upper(x)[0]
    fourier = np.max([draws[k] for k in ("gam", "ga2m", "joint")], axis=0)
    residual = point["joint"] - point["ga2m"]
    g = {
        "g1_off_grid": {"joint_minus_integer_joint_lo":
                        round(lo(draws["joint"] - draws["joint_int"]), 6)},
        "g2_periodic": {"best_fourier_minus_chance_lo":
                        round(lo(fourier - 0.5), 6)},
        "g3_interaction": {"hgb_minus_gam_lo":
                           round(lo(draws["hgb"] - draws["gam"]), 6),
                           "hgb_minus_gam": round(point["hgb"]
                                                  - point["gam"], 6)},
        "g4_enumeration": {"joint_minus_ga2m": round(residual, 6)},
        "g5_feasibility": {"features": d},
    }
    g["g1_off_grid"]["pass"] = g["g1_off_grid"][
        "joint_minus_integer_joint_lo"] > 0
    g["g2_periodic"]["pass"] = g["g2_periodic"][
        "best_fourier_minus_chance_lo"] > 0
    g["g3_interaction"]["pass"] = g["g3_interaction"]["hgb_minus_gam_lo"] > 0
    g["g4_enumeration"]["pass"] = residual < ENUMERATION_LIMIT
    g["g5_feasibility"]["pass"] = d <= MAX_FEATURES
    return g


def verdict(g: dict) -> str:
    return "candidate" if all(v["pass"] for v in g.values()) else "refuse"


def screen(P, y, seed=SEED, reps=REPS) -> dict:
    from sklearn.metrics import roc_auc_score
    fit, hold = sb.stratified_split(y, (0.7, 0.3), seed)
    scores = {}
    for name in MODELS:
        m = sb.fit_selected(name, P[fit], y[fit], seed, roc_auc_score)
        scores[name] = m.score(P[hold])
    point = {k: float(roc_auc_score(y[hold], s)) for k, s in scores.items()}
    draws = sb.paired_auc_draws(y[hold], scores, reps, seed, roc_auc_score)
    g = gates(draws, point, P.shape[1])
    return {"rows": len(y), "positives": int(y.sum()),
            "holdout_rows": len(hold),
            "holdout_auc": {k: round(v, 6) for k, v in point.items()},
            "c3_max_abs_spearman": round(sb.max_abs_spearman(P), 6),
            "gates": g, "verdict": verdict(g)}


def aml_phases():
    """The seed-0 validation candidates' kernel inputs as rank phases, and
    their time-of-day and day-of-week phases. No test row is read."""
    if not bl.SCORES.exists():
        raise SystemExit(f"REFUSING: {bl.SCORES} is absent; run baseline.py "
                         "first")
    df = pdx.load()
    t1, t2 = pdx.boundaries(df["ts"])
    split = pdx.assign(df["ts"], t1, t2).to_numpy()
    val = split == "validation"
    y = df[pdx.LABEL].to_numpy(np.int8)
    s1 = pd.read_parquet(bl.SCORES)[qk.STAGE1_FMT.format(0)].to_numpy(float)
    F = bl.features(df, split == "train")
    vc = qk.top(s1, val, qk.CANDIDATES)
    fit_mask = np.zeros(len(df), bool)
    fit_mask[vc] = True
    Z = qk.kernel_inputs(F, s1, fit_mask)[vc]
    base = np.column_stack([sb.rank_phase(Z[:, j])
                            for j in range(Z.shape[1])])
    ts = df["ts"].iloc[vc]
    minute = (ts.dt.hour * 60 + ts.dt.minute).to_numpy(float)
    cyclic = np.column_stack([2 * np.pi * minute / 1440 - np.pi,
                              2 * np.pi * ts.dt.day_of_week.to_numpy(float) / 7
                              - np.pi])
    return base, cyclic, y[vc]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--replace", metavar="REASON",
                    help="replace a committed result; the reason is recorded")
    args = ap.parse_args(argv)
    t0 = time.perf_counter()
    energy = sb.sample(sb.load_energy(), ROWS, SEED)
    sets = {"real_peak_target": sb.real_target(energy),
            "sparse_pocket": sb.sparse_pocket(energy, SEED),
            "dense_substrate": sb.dense_substrate(energy, SEED, 3.0)}
    out = {}
    for name, (P, y) in sets.items():
        out[name] = screen(P, y)
        out[name]["paper_verdict"] = EXPECTED[name]
        print(name, out[name]["verdict"], out[name]["holdout_auc"],
              flush=True)
    calibrated = all(out[n]["verdict"] == EXPECTED[n] for n in EXPECTED)
    base, cyclic, y = aml_phases()
    aml = {"a_kernel_inputs": sb.whiten(base),
           "b_with_cyclic_phases": sb.whiten(np.hstack([base, cyclic]))}
    aml_out = {}
    for name, P in aml.items():
        aml_out[name] = screen(P, y)
        if not calibrated:
            aml_out[name]["reported_verdict"] = "screen not calibrated"
        print(name, aml_out[name]["verdict"], aml_out[name]["holdout_auc"],
              flush=True)
    doc = {
        "card": "F28", "rule": "docs/ALL_SPRINTS_MASTER_PLAN.md F28, "
                               "committed in 4923809 before this run",
        "source": "Mancilla and Tagliani 2026, The Fourier Wall, "
                  "arXiv:2607.15815, p. 4 Algorithm 1, p. 5 C1 to C5, "
                  "p. 8 Section 6.3; a reconstruction, not SPECTRA itself",
        "energy_data": {"file": "data/raw/spectra/spectra_energy_steel.csv",
                        "sha256": sb.ENERGY_SHA256, "rows_sampled": ROWS,
                        "sample_seed": SEED},
        "aml_rows": "seed-0 validation candidates of F17 (no test row)",
        "thresholds": {"enumeration_limit": ENUMERATION_LIMIT,
                       "max_features": MAX_FEATURES, "level": 0.95,
                       "replicates": REPS},
        "calibration": out, "calibrated": calibrated, "aml": aml_out,
        "no_test_rows": "holdout_auc is a screen gate on a 30% holdout of "
                        "the screened rows; no protocol test row is read",
        "runtime_seconds": round(time.perf_counter() - t0),
    }
    provenance.write_result(OUT, doc, __file__, seeds=[SEED],
                            run_id=provenance.new_run_id(),
                            replace=args.replace)
    print(f"wrote {OUT.relative_to(ROOT)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
