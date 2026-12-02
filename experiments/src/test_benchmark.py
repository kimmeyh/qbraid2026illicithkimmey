"""The benchmark's metrics match sklearn, its rule calls a difference only
when it holds at both seeds beyond the seed noise band, and its falsifier
can fire (master plan F18, Sprint 2 Task D; the rule is the Task D redesign
note in docs/sprints/SPRINT_2_PLAN.md). Each rule is proven red by
`test_each_rule_can_fail`.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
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


def _iv(diff, lo, hi):
    return {"difference": diff, "ci95": [lo, hi],
            "contains_zero": lo <= 0 <= hi}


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
    assert iv["contains_zero"]
    assert bm.band_verdict([iv], 0.0) == "no difference shown"


def test_a_clear_difference_is_called_at_both_seeds():
    y, p = _data(4)
    worse = np.random.default_rng(5).random(len(y))  # no signal
    arms = {"a": bm.Sorted(y, worse), "b": bm.Sorted(y, p)}
    point, draws = bm.replicates(arms, {"a": 0.5, "b": 0.5},
                                 np.random.default_rng(0), reps=50)
    iv = bm.interval(point["b"]["pr_auc"] - point["a"]["pr_auc"],
                     draws["b"]["pr_auc"] - draws["a"]["pr_auc"])
    assert not iv["contains_zero"]
    assert bm.band_verdict([iv, iv], 0.01) == "higher"


@pytest.mark.parametrize("ivs, band, want", [
    ([_iv(0.05, 0.02, 0.08), _iv(0.04, 0.01, 0.07)], 0.03, "higher"),
    ([_iv(-0.05, -0.08, -0.02), _iv(-0.04, -0.07, -0.01)], 0.03, "lower"),
    # Within the noise band at one seed.
    ([_iv(0.05, 0.02, 0.08), _iv(0.02, 0.01, 0.03)], 0.03,
     "no difference shown"),
    # Lower, but within the noise band at one seed.
    ([_iv(-0.05, -0.08, -0.02), _iv(-0.02, -0.03, -0.01)], 0.03,
     "no difference shown"),
    # The interval contains 0 at one seed.
    ([_iv(0.05, 0.02, 0.08), _iv(0.04, -0.01, 0.09)], 0.03,
     "no difference shown"),
    # The seeds disagree in direction.
    ([_iv(0.05, 0.02, 0.08), _iv(-0.05, -0.08, -0.02)], 0.03,
     "no difference shown"),
])
def test_the_band_rule_needs_both_seeds_beyond_the_band(ivs, band, want):
    assert bm.band_verdict(ivs, band) == want


def test_the_falsifier_fires_when_a_within_family_difference_is_called():
    noise = _iv(0.001, -0.004, 0.006)
    called = _iv(0.05, 0.03, 0.07)
    assert not bm.falsifier_fires([noise, noise], 0.01)
    assert bm.falsifier_fires([noise, called], 0.01)


def test_a_scores_file_out_of_row_order_is_refused():
    split = np.array(["train", "test", "validation"])
    bm.check_order(pd.DataFrame({"split": split}), split)
    with pytest.raises(SystemExit, match="REFUSING"):
        bm.check_order(pd.DataFrame({"split": split[::-1]}), split)


def test_the_benchmark_refuses_to_run_without_its_inputs(monkeypatch, tmp_path):
    monkeypatch.setattr(bm, "F15", tmp_path / "absent.json")
    monkeypatch.setattr(bm.pdx, "load", lambda: (_ for _ in ()).throw(
        AssertionError("the refused run started")))
    with pytest.raises(SystemExit, match="REFUSING"):
        bm.main([])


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
            ("    if all(iv[\"ci95\"][0] > 0 and iv[\"difference\"] > band "
             "for iv in ivs):\n",
             "    if any(iv[\"ci95\"][0] > 0 for iv in ivs):\n",
             "test_the_band_rule_needs_both_seeds_beyond_the_band"),
            ("    if all(iv[\"ci95\"][1] < 0 and iv[\"difference\"] < -band "
             "for iv in ivs):\n",
             "    if all(iv[\"ci95\"][1] < 0 for iv in ivs):\n",
             "test_the_band_rule_needs_both_seeds_beyond_the_band"),
            ("    return any(band_verdict([iv], band) != \"no difference "
             "shown\"\n",
             "    return False and any(band_verdict([iv], band) != \"no "
             "difference shown\"\n",
             "test_the_falsifier_fires_when_a_within_family_difference_is_called"),
            ("    if not np.array_equal(frame[\"split\"].to_numpy(), split):\n",
             "    if False:\n",
             "test_a_scores_file_out_of_row_order_is_refused"),
            ("        if not path.exists():\n", "        if False:\n",
             "test_the_benchmark_refuses_to_run_without_its_inputs")]:
        assert_can_fail([Mutation(BM, old, new, expect_occurrences=1)],
                        test(target), target)
