"""The benchmark's metrics match sklearn, and its interval says "no
difference shown" exactly when the interval contains 0 (master plan F18,
Sprint 2 Task D). Each rule is proven red by `test_each_rule_can_fail`.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
THIS = Path(__file__).resolve()
BM = SRC / "benchmark.py"
sys.path.insert(0, str(SRC))
import benchmark as bm  # noqa: E402


def _data(seed=0, n=4000):
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < 0.05).astype(np.int8)
    p = np.clip(0.3 * y + rng.random(n) * 0.7, 0, 1)
    return y, p


def test_weighted_pr_auc_matches_sklearn_with_ties():
    from sklearn.metrics import average_precision_score
    y, p = _data()
    p = np.round(p, 2)  # many tied scores
    w = np.random.default_rng(3).poisson(1.0, len(y)).astype(float)
    got = bm.Sorted(y, p).pr_auc(w)
    want = average_precision_score(y, p, sample_weight=w)
    assert got == pytest.approx(want, abs=1e-9)


def test_weighted_f1_matches_the_counts():
    import baseline as bl
    y, p = _data(1)
    got = bm.Sorted(y, p).f1(np.ones(len(y)), 0.4)
    assert got == pytest.approx(bl.f1(bl.counts(y, p, 0.4)), abs=1e-6)


def test_identical_arms_give_an_interval_at_zero():
    y, p = _data(2)
    arms = {"a": bm.Sorted(y, p), "b": bm.Sorted(y, p.copy())}
    point, draws = bm.replicates(arms, {"a": 0.5, "b": 0.5},
                                 np.random.default_rng(0), reps=50)
    iv = bm.interval(point["b"]["pr_auc"] - point["a"]["pr_auc"],
                     draws["b"]["pr_auc"] - draws["a"]["pr_auc"])
    assert iv["contains_zero"] and bm.verdict(iv) == "no difference shown"


def test_a_clear_difference_is_not_called_no_difference():
    y, p = _data(4)
    worse = np.random.default_rng(5).random(len(y))  # no signal
    arms = {"a": bm.Sorted(y, worse), "b": bm.Sorted(y, p)}
    point, draws = bm.replicates(arms, {"a": 0.5, "b": 0.5},
                                 np.random.default_rng(0), reps=50)
    iv = bm.interval(point["b"]["pr_auc"] - point["a"]["pr_auc"],
                     draws["b"]["pr_auc"] - draws["a"]["pr_auc"])
    assert not iv["contains_zero"]
    assert bm.verdict(iv) == "higher"


def test_the_benchmark_refuses_to_run_without_its_inputs(monkeypatch, tmp_path):
    monkeypatch.setattr(bm, "F15", tmp_path / "absent.json")
    monkeypatch.setattr(bm.pdx, "load", lambda: (_ for _ in ()).throw(
        AssertionError("the refused run started")))
    with pytest.raises(SystemExit, match="REFUSING"):
        bm.main()


def test_each_rule_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", ROOT)

    for old, new, target in [
            ("        self.ends = np.flatnonzero(np.r_[self.p[1:] != "
             "self.p[:-1], True])\n",
             "        self.ends = np.arange(len(self.p))\n",
             "test_weighted_pr_auc_matches_sklearn_with_ties"),
            ("        pred = self.p >= threshold\n",
             "        pred = self.p > threshold + 0.05\n",
             "test_weighted_f1_matches_the_counts"),
            ('            "contains_zero": bool(lo <= 0 <= hi)}\n',
             '            "contains_zero": False}\n',
             "test_identical_arms_give_an_interval_at_zero"),
            ('            "contains_zero": bool(lo <= 0 <= hi)}\n',
             '            "contains_zero": True}\n',
             "test_a_clear_difference_is_not_called_no_difference"),
            ("        if not path.exists():\n", "        if False:\n",
             "test_the_benchmark_refuses_to_run_without_its_inputs")]:
        assert_can_fail([Mutation(BM, old, new, expect_occurrences=1)],
                        test(target), target)
