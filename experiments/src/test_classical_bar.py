"""The classical-bar second stage reads the paper's gate correctly and
refuses missing or misaligned inputs (master plan F30, Sprint 2 Task N).
Each rule is proven red by `test_each_rule_can_fail`.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
THIS = Path(__file__).resolve()
CB = SRC / "classical_bar.py"
sys.path.insert(0, str(SRC))
import classical_bar as cb  # noqa: E402


def _arms(q, bar):
    rng = np.random.default_rng(0)
    centers = {"tuned_quantum_seed0": q,
               **{f"{k}_seed0": v for k, v in zip(cb.sb.BAR, bar)}}
    draws = {k: {"pr_auc": v + 0.002 * rng.normal(size=300)}
             for k, v in centers.items()}
    point = {k: {"pr_auc": v} for k, v in centers.items()}
    return draws, point


def test_the_gate_compares_against_the_largest_bar_member():
    draws, point = _arms(0.60, [0.40, 0.45, 0.50, 0.62, 0.55])
    c = cb.certificate(draws, point, "pr_auc", 0)
    assert c["verdict"] == "refuse" and c["best_on_test"] == "hgb_seed0"
    assert c["difference_vs_best_on_test"] == pytest.approx(-0.02)


def test_the_gate_certifies_only_a_clear_win_over_every_member():
    draws, point = _arms(0.70, [0.40, 0.45, 0.50, 0.62, 0.55])
    assert cb.certificate(draws, point, "pr_auc", 0)["verdict"] == "certify"


def test_the_run_refuses_without_its_inputs(monkeypatch, tmp_path):
    monkeypatch.setattr(cb.bw, "SCORES", tmp_path / "absent.parquet")
    with pytest.raises(SystemExit, match="REFUSING: .* is absent"):
        cb.main([])


def test_each_rule_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", ROOT)

    for old, new, target in [
            ("    d = draws[q][metric] - np.max([draws[k][metric] for k in "
             "bar], axis=0)\n",
             "    d = draws[q][metric] - np.min([draws[k][metric] for k in "
             "bar], axis=0)\n",
             "test_the_gate_compares_against_the_largest_bar_member"),
            ('            "verdict": "certify" if lo > 0 else "refuse"}\n',
             '            "verdict": "refuse"}\n',
             "test_the_gate_certifies_only_a_clear_win_over_every_member"),
            ("        if not path.exists():\n", "        if False:\n",
             "test_the_run_refuses_without_its_inputs")]:
        assert_can_fail([Mutation(CB, old, new, expect_occurrences=1)],
                        test(target), f"{target} not guarded")
