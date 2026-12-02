"""The bandwidth run keeps F17 reachable and chooses on validation only
(master plan F29, Sprint 2 Task M). Each rule is proven red by
`test_each_rule_can_fail`.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
THIS = Path(__file__).resolve()
BW = SRC / "bandwidth.py"
sys.path.insert(0, str(SRC))
import bandwidth as bw  # noqa: E402


def test_both_grids_hold_f17s_own_setting_and_are_the_same_size():
    assert 1.0 in bw.S_GRID and 1.0 in bw.M_GRID
    assert len(bw.S_GRID) == len(bw.M_GRID)


def test_the_rbf_gamma_is_f17s():
    Z = np.random.default_rng(0).uniform(0, np.pi, (50, 8))
    assert bw.rbf_gamma(Z) == pytest.approx(1.0 / (8 * Z.var()))


def test_the_choice_is_the_best_out_of_fold_value_and_ties_go_first():
    rows = {0.1: {"oof_pr_auc": 0.4}, 0.2: {"oof_pr_auc": 0.6},
            0.5: {"oof_pr_auc": 0.6}, 1.0: {"oof_pr_auc": 0.5}}
    assert bw.choose(rows) == 0.2


def test_the_run_refuses_without_stage_one(monkeypatch, tmp_path):
    monkeypatch.setattr(bw.bl, "SCORES", tmp_path / "absent.parquet")
    with pytest.raises(SystemExit, match="REFUSING"):
        bw.main([])


def test_each_rule_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", ROOT)

    for old, new, target in [
            ("S_GRID = (0.05, 0.1, 0.2, 0.35, 0.5, 1.0)\n",
             "S_GRID = (0.05, 0.1, 0.2, 0.35, 0.5, 0.75)\n",
             "test_both_grids_hold_f17s_own_setting_and_are_the_same_size"),
            ("    return 1.0 / (Z_fit.shape[1] * Z_fit.var())\n",
             "    return 1.0 / Z_fit.var()\n",
             "test_the_rbf_gamma_is_f17s"),
            ('    best = max(rows.values(), key=lambda r: r["oof_pr_auc"])\n',
             '    best = min(rows.values(), key=lambda r: r["oof_pr_auc"])\n',
             "test_the_choice_is_the_best_out_of_fold_value_and_ties_go_"
             "first"),
            ("    if not bl.SCORES.exists():\n", "    if False:\n",
             "test_the_run_refuses_without_stage_one")]:
        assert_can_fail([Mutation(BW, old, new, expect_occurrences=1)],
                        test(target), f"{target} not guarded")
