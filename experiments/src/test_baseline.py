"""The baseline's features are causal and correct on a known frame
(master plan F15, Sprint 2 Task B).

Each feature family has a known-answer check, and the causality test adds
later transactions built to change every family if it looked ahead. Each
rule is proven red by `test_each_rule_can_fail` (`docs/SPRINT_PLANNING.md`,
one test per term).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
THIS = Path(__file__).resolve()
BASE = SRC / "baseline.py"
sys.path.insert(0, str(SRC))
import baseline as bl  # noqa: E402

T0 = pd.Timestamp("2022-09-01 00:00")


def _frame(rows):
    """rows: (minutes after T0, sender, receiver, sender bank, receiver bank)."""
    return pd.DataFrame({
        "ts": [T0 + pd.Timedelta(minutes=m) for m, *_ in rows],
        "From Bank": [fb for *_, fb, _ in rows],
        "Account": [s for _, s, *_ in rows],
        "To Bank": [tb for *_, tb in rows],
        "Account.1": [r for _, _, r, *_ in rows],
        "Amount Paid": 100.0, "Amount Received": 100.0,
        "Payment Currency": "US Dollar", "Receiving Currency": "US Dollar",
        "Payment Format": "ACH",
    })


BASE_ROWS = [
    (0, "A", "B", "1", "1"),      # 0
    (10, "B", "C", "1", "2"),     # 1
    (20, "C", "A", "2", "1"),     # 2 closes A -> B -> C -> A
    (30, "B", "A", "1", "1"),     # 3 reverses row 0's pair
    (3000, "A", "D", "1", "3"),   # 4 more than 24h after row 0
]
LATER_ROWS = [
    (4000, "A", "B", "1", "1"),   # repeats row 0's pair
    (4001, "C", "B", "2", "1"),   # reverse of row 1's pair
    (4002, "A", "C", "1", "2"),   # with C -> A before it, closes a 2-cycle
    (4003, "B", "D", "1", "3"),
    (4004, "D", "A", "3", "1"),   # D closes A -> B -> D -> A if looked ahead
]


def _features(rows, train=None):
    df = _frame(rows)
    train = np.zeros(len(df), bool) if train is None else train
    return bl.features(df, train)


def test_counts_before_each_row_are_known():
    f = _features(BASE_ROWS)
    assert f["src_out_prior"].tolist() == [0, 0, 0, 1, 1]
    assert f["dst_in_prior"].tolist() == [0, 0, 0, 1, 0]
    assert f["src_distinct_receivers_prior"].tolist() == [0, 0, 0, 1, 1]
    assert f["pair_prior"].tolist() == [0, 0, 0, 0, 0]


def test_the_24_hour_window_drops_older_rows():
    f = _features(BASE_ROWS)
    assert f["src_out_prior"][4] == 1
    assert f["src_out_24h"][4] == 0


def test_a_reverse_payment_and_a_closed_cycle_are_found():
    f = _features(BASE_ROWS)
    assert f["reverse_pair_prior"].tolist() == [0, 0, 0, 1, 0]
    assert f["closes_3_cycle"].tolist() == [0, 0, 1, 0, 0]


def test_bank_counts_use_train_rows_only():
    train = np.array([True, True, False, False, False])
    f = _features(BASE_ROWS, train)
    # Bank "1" sends rows 0, 1 (train), 3, 4 (not train): 2 train rows.
    assert f["from_bank_train_rows"][3] == 2


def test_later_transactions_never_change_earlier_features():
    before = _features(BASE_ROWS)
    after = _features(BASE_ROWS + LATER_ROWS).iloc[:len(BASE_ROWS)]
    pd.testing.assert_frame_equal(before, after)


def test_a_key_too_large_for_64_bits_is_refused():
    import pytest
    with pytest.raises(OverflowError):
        bl._prior([bl.KEY_LIMIT], [0], [0], [1])


def test_the_validation_threshold_maximizes_validation_f1():
    y = np.array([0, 0, 1, 1, 0, 1])
    p = np.array([0.1, 0.4, 0.35, 0.8, 0.2, 0.9])
    thr = bl.validation_threshold(y, p)
    best = max(bl.f1(bl.counts(y, p, t)) for t in p)
    assert bl.f1(bl.counts(y, p, thr)) == best


def test_each_rule_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", ROOT)

    causal = "test_later_transactions_never_change_earlier_features"
    for old, new, target, label in [
            ('    hi = np.searchsorted(ev, q_key * BIG + q_t, side="left")\n',
             '    hi = np.searchsorted(ev, q_key * BIG + BIG - 1, side="left")\n',
             causal, "counts look ahead"),
            ("    return (~np.isnan(seen)) & (seen < t)\n",
             "    return ~np.isnan(seen)\n",
             causal, "a later reverse payment counts"),
            ("                    and ft < ti and ft2 < ti:\n",
             "                    and True:\n",
             causal, "a later edge closes a cycle"),
            ("    start = q_t - window if window else np.zeros_like(q_t)\n",
             "    start = np.zeros_like(q_t)\n",
             "test_the_24_hour_window_drops_older_rows", "no window"),
            ("        counts = df.loc[train, col].value_counts()\n",
             "        counts = df[col].value_counts()\n",
             "test_bank_counts_use_train_rows_only", "bank counts on all rows"),
            ("    if max(ev_key.max(initial=0), q_key.max(initial=0)) >= KEY_LIMIT:\n",
             "    if False:\n",
             "test_a_key_too_large_for_64_bits_is_refused", "key overflow"),
            ("    return float(thr[int(np.argmax(score))])\n",
             "    return float(thr[0])\n",
             "test_the_validation_threshold_maximizes_validation_f1",
             "the lowest threshold, not the best")]:
        assert_can_fail([Mutation(BASE, old, new, expect_occurrences=1)],
                        test(target), label)
