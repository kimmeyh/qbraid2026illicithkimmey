"""Classical baseline: causal graph features and one gradient-boosted
classifier on the committed split (master plan F15, Sprint 2 Task B).

Protocol: docs/PROTOCOL_SPLIT.md. The split is profile_data's 60-20-20
timestamp split. Account IDs are keys only, never values; the raw and
parsed timestamp are never values; no market-wide volume feature is used.

Causality. Every graph feature of a row counts only transactions strictly
before that row's timestamp (`_prior`, `_pair_first_before`, `_closes_triangle`),
so a later transaction can never change an earlier row's features
(`test_baseline.py` adds one and checks). The bank features are counts
fitted on train rows only.

Choices made before any test score: the hyperparameters in `PARAMS`; the
validation threshold is the one that maximizes minority-class F1 on
validation; test is scored once per arm and chooses nothing.

Run:  .venv\\Scripts\\python.exe experiments/src/baseline.py
Writes experiments/results/baseline_f15.json through provenance.write_result
and the per-row scores to data/processed/f15_scores.parquet (gitignored;
its SHA-256 is in the result).
"""
from __future__ import annotations

import hashlib
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import profile_data as pdx  # noqa: E402
import provenance  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiments" / "results" / "baseline_f15.json"
SCORES = ROOT / "data" / "processed" / "f15_scores.parquet"

SEEDS = (0, 1)  # seed 0 is the reported model; seed 1 feeds F18's reference
DAY = 1440  # minutes
BIG = 10 ** 7  # above any minute offset in the data (18 days = 25,938)
KEY_LIMIT = (2 ** 63 - 1) // BIG - 1  # largest key whose key * BIG + t fits
PARAMS = dict(n_estimators=400, max_depth=8, learning_rate=0.1,
              subsample=0.8, colsample_bytree=0.8, tree_method="hist",
              eval_metric="aucpr", n_jobs=-1)
BANK_FEATURES = ("from_bank_train_rows", "to_bank_train_rows", "same_bank")


def _prior(ev_key, ev_t, q_key, q_t, window=None):
    """For each query, the number of events with the same key strictly
    before the query time (and, with `window`, at or after time - window)."""
    ev_key = np.asarray(ev_key, np.int64)
    q_key = np.asarray(q_key, np.int64)
    if max(ev_key.max(initial=0), q_key.max(initial=0)) >= KEY_LIMIT:
        raise OverflowError("a key times BIG would not fit in 64 bits")
    ev = np.sort(ev_key * BIG + np.asarray(ev_t, np.int64))
    q_t = np.asarray(q_t, np.int64)
    hi = np.searchsorted(ev, q_key * BIG + q_t, side="left")
    start = q_t - window if window else np.zeros_like(q_t)
    lo = np.searchsorted(ev, q_key * BIG + np.maximum(start, 0), side="left")
    return hi - lo


def _pair_first(s, r, t):
    """The first time each (sender, receiver) pair occurs."""
    return pd.DataFrame({"s": s, "r": r, "t": t}).groupby(["s", "r"])["t"].min()


def _pair_first_before(first, a, b, t):
    """Whether pair (a, b) occurred strictly before t."""
    idx = pd.MultiIndex.from_arrays([a, b])
    seen = first.reindex(idx).to_numpy()
    return (~np.isnan(seen)) & (seen < t)


def _closes_triangle(first, s, r, t):
    """Whether some x has r -> x and x -> s both strictly before t, so the
    transaction s -> r closes a directed 3-cycle."""
    out_of, into = {}, {}
    for (u, v), ft in first.items():
        if u != v:
            out_of.setdefault(u, {})[v] = ft
            into.setdefault(v, {})[u] = ft
    res = np.zeros(len(s), dtype=bool)
    for i, (si, ri, ti) in enumerate(zip(s, r, t)):
        a, b = out_of.get(ri), into.get(si)
        if not a or not b:
            continue
        small, big = (a, b) if len(a) <= len(b) else (b, a)
        for x, ft in small.items():
            ft2 = big.get(x)
            if ft2 is not None and x != si and x != ri \
                    and ft < ti and ft2 < ti:
                res[i] = True
                break
    return res


def features(df: pd.DataFrame, train: np.ndarray) -> pd.DataFrame:
    """The feature matrix, one row per transaction, in `df`'s order."""
    t = ((df["ts"] - df["ts"].min()) // pd.Timedelta(minutes=1)).to_numpy(np.int64)
    acct, _ = pd.factorize(pd.concat([df["From Bank"] + ":" + df["Account"],
                                      df["To Bank"] + ":" + df["Account.1"]],
                                     ignore_index=True))
    n = len(df)
    s, r = acct[:n].astype(np.int64), acct[n:].astype(np.int64)
    first = _pair_first(s, r, t)
    pair_t = first.to_numpy(np.int64)
    pair_s = first.index.get_level_values(0).to_numpy(np.int64)
    pair_r = first.index.get_level_values(1).to_numpy(np.int64)
    f = pd.DataFrame(index=df.index)
    f["log_amount_paid"] = np.log1p(df["Amount Paid"].to_numpy())
    f["log_amount_received"] = np.log1p(df["Amount Received"].to_numpy())
    f["same_currency"] = (df["Payment Currency"] == df["Receiving Currency"]).to_numpy(int)
    f["payment_format"] = pd.factorize(df["Payment Format"], sort=True)[0]
    f["payment_currency"] = pd.factorize(df["Payment Currency"], sort=True)[0]
    f["receiving_currency"] = pd.factorize(df["Receiving Currency"], sort=True)[0]
    f["self_transfer"] = (s == r).astype(int)
    # Fan-out and fan-in: transactions and distinct counterparties before t.
    f["src_out_prior"] = _prior(s, t, s, t)
    f["src_in_prior"] = _prior(r, t, s, t)
    f["dst_in_prior"] = _prior(r, t, r, t)
    f["dst_out_prior"] = _prior(s, t, r, t)
    f["src_out_24h"] = _prior(s, t, s, t, window=DAY)
    f["dst_in_24h"] = _prior(r, t, r, t, window=DAY)
    f["src_distinct_receivers_prior"] = _prior(pair_s, pair_t, s, t)
    f["dst_distinct_senders_prior"] = _prior(pair_r, pair_t, r, t)
    pair = s * (int(acct.max()) + 1) + r  # unique per (sender, receiver)
    f["pair_prior"] = _prior(pair, t, pair, t)
    # Cycles: the reverse payment before t (2-cycle), and a closed 3-cycle.
    f["reverse_pair_prior"] = _pair_first_before(first, r, s, t).astype(int)
    f["closes_3_cycle"] = _closes_triangle(first, s, r, t).astype(int)
    # Bank features: counts on train rows only (protocol section 3).
    for col, name in (("From Bank", "from_bank_train_rows"),
                      ("To Bank", "to_bank_train_rows")):
        counts = df.loc[train, col].value_counts()
        f[name] = df[col].map(counts).fillna(0).to_numpy(np.int64)
    f["same_bank"] = (df["From Bank"] == df["To Bank"]).to_numpy(int)
    return f


def counts(y, p, threshold) -> dict:
    pred = p >= threshold
    y = y.astype(bool)
    return {"tp": int((pred & y).sum()), "fp": int((pred & ~y).sum()),
            "tn": int((~pred & ~y).sum()), "fn": int((~pred & y).sum())}


def f1(c: dict) -> float:
    d = 2 * c["tp"] + c["fp"] + c["fn"]
    return round(2 * c["tp"] / d, 6) if d else 0.0


def validation_threshold(y_val, p_val) -> float:
    """The threshold that maximizes minority-class F1 on validation only."""
    from sklearn.metrics import precision_recall_curve
    prec, rec, thr = precision_recall_curve(y_val, p_val)
    score = 2 * prec[:-1] * rec[:-1] / np.maximum(prec[:-1] + rec[:-1], 1e-12)
    return float(thr[int(np.argmax(score))])


def score_sets(y, p, sets: dict, thr: float):
    """test_metrics and confusion for each named row set."""
    from sklearn.metrics import average_precision_score
    metrics, conf = {}, {}
    for name, rows in sets.items():
        c = {"t=0.5": counts(y[rows], p[rows], 0.5),
             "t=validation": counts(y[rows], p[rows], thr)}
        conf[name] = c
        metrics[name] = {"f1_at_0.5": f1(c["t=0.5"]),
                         "f1_at_validation_threshold": f1(c["t=validation"]),
                         "pr_auc": round(float(average_precision_score(
                             y[rows], p[rows])), 6),
                         "rows": int(rows.sum()), "illicit": int(y[rows].sum())}
    return metrics, conf


def fit_predict(X, y, train, seed):
    import xgboost as xgb
    model = xgb.XGBClassifier(**PARAMS, random_state=seed)
    model.fit(X[train], y[train])
    return model.predict_proba(X)[:, 1]


def main() -> int:
    t0 = time.perf_counter()
    df = pdx.load()
    t1, t2 = pdx.boundaries(df["ts"])
    split = pdx.assign(df["ts"], t1, t2).to_numpy()
    train, val, test = (split == "train"), (split == "validation"), (split == "test")
    tail = df["ts"].to_numpy() >= np.datetime64(pdx.TAIL_START)
    sets = {"test": test, "test_without_tail": test & ~tail}
    y = df[pdx.LABEL].to_numpy(np.int8)
    X = features(df, train)
    print(f"features {X.shape} in {time.perf_counter() - t0:.0f}s", flush=True)
    arms, scores = {}, {}
    for arm, cols in (("with_bank_features", list(X.columns)),
                      ("without_bank_features",
                       [c for c in X.columns if c not in BANK_FEATURES])):
        for seed in SEEDS:
            p = fit_predict(X[cols].to_numpy(np.float32), y, train, seed)
            thr = validation_threshold(y[val], p[val])
            metrics, conf = score_sets(y, p, sets, thr)
            arms[f"{arm}/seed{seed}"] = {
                "features": cols, "seed": seed, "validation_threshold": thr,
                "validation_f1_at_threshold": f1(counts(y[val], p[val], thr)),
                "test_metrics": metrics, "confusion": conf}
            scores[f"{arm}/seed{seed}"] = p.astype(np.float32)
            print(f"{arm} seed {seed}: {metrics['test']} "
                  f"({time.perf_counter() - t0:.0f}s)", flush=True)
    SCORES.parent.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(scores)
    frame["split"] = split
    frame.to_parquet(SCORES, index=False)
    sha = hashlib.sha256(SCORES.read_bytes()).hexdigest()
    primary = arms["with_bank_features/seed0"]
    doc = {
        "card": "F15", "protocol": "docs/PROTOCOL_SPLIT.md",
        "model": "XGBoost", "params": PARAMS,
        "reported_arm": "with_bank_features/seed0",
        "test_metrics": primary["test_metrics"],
        "confusion": primary["confusion"],
        "arms": arms,
        "per_row_scores": {
            "path": SCORES.relative_to(ROOT).as_posix(),
            "sha256": sha, "rows": int(len(frame)),
            "note": "hand-built until F6 ports outcome_record (CLAUDE.md)"},
        "context": "best HI-Small minority F1 in the dataset paper: 63.23 "
                   "(EDB: altman-baseline-f1-far-below-perfect-no-ceiling)",
        "runtime_seconds": round(time.perf_counter() - t0),
    }
    provenance.write_result(OUT, doc, __file__, seeds=list(SEEDS),
                            run_id=provenance.new_run_id())
    print(f"wrote {OUT.relative_to(ROOT)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
