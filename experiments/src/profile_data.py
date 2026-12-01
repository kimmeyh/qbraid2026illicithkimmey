"""Profile the IBM AML HI-Small data and fix its split (master plan F14,
Sprint 1 Task F; protocol in docs/PROTOCOL_SPLIT.md).

The split follows the dataset authors' baseline (Altman et al., arXiv
2306.16424 v3, Section 4 "Data Split"): order the transactions by timestamp
and split the indices 60-20-20 into train, validation and test. The split
is defined by two timestamps, t1 and t2, read at the 60% and 80% positions
of the timestamp-sorted rows. A row whose timestamp equals a boundary goes
to the later split, so a timestamp never straddles two splits.

Account IDs are never features (the authors' rule, Section 4): a model that
learns account IDs recognizes laundering accounts, not laundering. Sprint 2
takes its feature columns from `feature_columns`.

Run:  .venv\\Scripts\\python.exe experiments/src/profile_data.py
Writes experiments/results/data_profile.json through provenance.write_result.
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "ibm_aml"
TRANS = RAW / "HI-Small_Trans.csv"
PATTERNS = RAW / "HI-Small_Patterns.txt"
OUT = ROOT / "experiments" / "results" / "data_profile.json"

LABEL = "Is Laundering"
TIME = "Timestamp"
TIME_FORMAT = "%Y/%m/%d %H:%M"
# pandas names the second `Account` column `Account.1` on read.
EXCLUDED = ("Account", "Account.1")
TRAIN_END = 0.6
VALID_END = 0.8
SPLITS = ("train", "validation", "test")
# Three of the eight types (BIPARTITE, SCATTER-GATHER, STACK) have no `:`
# detail after the type; a colon-anchored pattern missed them (found in the
# first profile run, 2026-11-30, before it was committed).
BEGIN = re.compile(r"^BEGIN LAUNDERING ATTEMPT - ([A-Z-]+)")
END = "END LAUNDERING ATTEMPT"
# A pattern transaction line has the transaction CSV's 11 fields; any other
# non-blank line is counted apart, so a stray line cannot pass as one
# (fresh-eyes review O26, 2026-11-30).
FIELDS = 11
# The tail: from this time on, the generator's background activity has
# stopped and only laundering-pattern continuations remain, all in test
# (docs/PROTOCOL_SPLIT.md section 5; fresh-eyes review O6, O14). Test is
# also scored without it.
TAIL_START = pd.Timestamp("2022-09-11 00:00")


def load(path: Path = TRANS) -> pd.DataFrame:
    """The transactions, IDs and banks as text, `ts` parsed, in file order."""
    df = pd.read_csv(path, dtype={"From Bank": str, "To Bank": str,
                                  "Account": str, "Account.1": str})
    df["ts"] = pd.to_datetime(df[TIME], format=TIME_FORMAT)
    return df


def boundaries(ts: pd.Series) -> tuple[pd.Timestamp, pd.Timestamp]:
    """t1 and t2: the timestamps at the 60% and 80% positions of the
    timestamp-sorted rows."""
    ordered = ts.sort_values(kind="stable").reset_index(drop=True)
    n = len(ordered)
    if n < 3:
        raise ValueError("a split needs at least 3 rows")
    return ordered[int(n * TRAIN_END)], ordered[int(n * VALID_END)]


def assign(ts: pd.Series, t1, t2) -> pd.Series:
    """Each row's split: train before t1, validation from t1 to before t2,
    test from t2 on."""
    out = pd.Series("validation", index=ts.index)
    out[ts < t1] = "train"
    out[ts >= t2] = "test"
    return out


# The raw timestamp is not a feature value either (docs/PROTOCOL_SPLIT.md
# section 5): laundering runs on after legitimate activity falls off, so a
# model given the date would learn "late means illicit". Time enters only
# through ordering and features computed from it.
NOT_VALUES = (TIME, LABEL)
# Columns `load` adds. `ts` is the raw timestamp parsed, so it is excluded
# for the same reason (PR 8 review: `feature_columns(load().columns)` let
# it through).
DERIVED = ("ts",)


def feature_columns(columns) -> list[str]:
    """The columns a model may use as values: all but the account IDs, the
    raw or parsed timestamp and the label. Accepts `load()`'s columns."""
    return [c for c in columns
            if c not in EXCLUDED and c not in NOT_VALUES and c not in DERIVED]


def pattern_types(path: Path = PATTERNS) -> dict:
    """Laundering attempts per type, and the transactions they hold."""
    types: Counter = Counter()
    rows = other = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        m = BEGIN.match(line)
        if m:
            types[m.group(1)] += 1
        elif not line.strip() or line.startswith(END):
            continue
        elif len(line.split(",")) == FIELDS:
            rows += 1
        else:
            other += 1
    return {"attempts_by_type": dict(sorted(types.items())),
            "attempts": sum(types.values()),
            "transactions_in_attempts": rows,
            "unrecognized_lines": other}


def _rate(illicit: int, rows: int):
    """Illicit per 1,000 rows; None for no rows (O27)."""
    return round(1000 * illicit / rows, 3) if rows else None


def _counts(part: pd.DataFrame) -> dict:
    k = int(part[LABEL].sum())
    return {"rows": int(len(part)), "illicit": k,
            "illicit_per_1000": _rate(k, len(part))}


def profile(df: pd.DataFrame) -> dict:
    t1, t2 = boundaries(df["ts"])
    split = assign(df["ts"], t1, t2)
    n = len(df)
    illicit = int(df[LABEL].sum())
    per_split = {}
    for name in SPLITS:
        part = df[split == name]
        per_split[name] = {
            **_counts(part),
            "first": str(part["ts"].min()),
            "last": str(part["ts"].max()),
            # O4, O5: a format can sit in one split only, and its illicit
            # rate can shift across splits.
            "by_payment_format": {
                f: _counts(g) for f, g in part.groupby("Payment Format")}}
    test = df[split == "test"]
    tail = test[test["ts"] >= TAIL_START]
    self_transfer = ((df["From Bank"] == df["To Bank"])
                     & (df["Account"] == df["Account.1"]))
    per_day = df.groupby(df["ts"].dt.date)[LABEL].agg(["size", "sum"])
    return {
        "dataset": "IBM AML HI-Small (data/MANIFEST.md)",
        "rows": n,
        "illicit": illicit,
        "illicit_per_1000": _rate(illicit, n),
        "first": str(df["ts"].min()),
        "last": str(df["ts"].max()),
        "rows_per_day": {str(d): int(r) for d, r in per_day["size"].items()},
        "illicit_per_day": {str(d): int(k) for d, k in per_day["sum"].items()},
        "payment_formats": {k: int(v) for k, v in
                            df["Payment Format"].value_counts().items()},
        "payment_currencies": int(df["Payment Currency"].nunique()),
        "receiving_currencies": int(df["Receiving Currency"].nunique()),
        "split_rule": {"order": "timestamp, stable", "train_end": TRAIN_END,
                       "validation_end": VALID_END,
                       "ties": "a boundary timestamp goes to the later split"},
        "t1": str(t1),
        "t2": str(t2),
        "splits": per_split,
        "tail_start": str(TAIL_START),
        "test_tail": {**_counts(tail),
                      "payment_formats": sorted(tail["Payment Format"].unique())},
        "test_without_tail": _counts(test[test["ts"] < TAIL_START]),
        "self_transfers": _counts(df[self_transfer]),
        "duplicate_rows": int(df.drop(columns="ts").duplicated().sum()),
        "distinct_from_banks": int(df["From Bank"].nunique()),
        "distinct_to_banks": int(df["To Bank"].nunique()),
        # O9, O30: every column that never enters a model as a value.
        "excluded_features": list(EXCLUDED) + list(NOT_VALUES),
        "feature_columns": feature_columns(df.columns),
    }


def main() -> int:
    if not TRANS.exists():
        raise SystemExit(f"REFUSING: {TRANS} is absent; download it as "
                         "data/MANIFEST.md describes")
    doc = profile(load())
    if PATTERNS.exists():
        doc["patterns"] = pattern_types()
    # No randomness: the profile and split are deterministic. The seed
    # field records 0 because a result always states its seeds.
    provenance.write_result(OUT, doc, __file__, seeds=[0],
                            run_id=provenance.new_run_id())
    print(f"wrote {OUT.relative_to(ROOT)}: {doc['rows']} rows, "
          f"{doc['illicit']} illicit, t1 {doc['t1']}, t2 {doc['t2']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
