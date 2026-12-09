"""The tier-1 gates and verdict do what tier1_screen.py says (master plan
F28, Sprint 2 Task L). Each rule is proven red by `test_each_rule_can_fail`.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
THIS = Path(__file__).resolve()
TS = SRC / "tier1_screen.py"
sys.path.insert(0, str(SRC))
import tier1_screen as t1  # noqa: E402


def _draws(**centers):
    rng = np.random.default_rng(0)
    return {k: v + 0.001 * rng.normal(size=200) for k, v in centers.items()}


# A dense-substrate signature (p. 8): interaction loud, residual silent.
CANDIDATE = dict(gam=0.55, ga2m=0.58, hgb=0.70, joint=0.58, joint_int=0.55)


def _gates(d=7, **change):
    c = {**CANDIDATE, **change}
    return t1.gates(_draws(**c), c, d)


def test_a_dense_signature_is_a_candidate():
    assert t1.verdict(_gates()) == "candidate"


def test_on_grid_structure_fails_g1():
    g = _gates(joint_int=0.58)
    assert not g["g1_off_grid"]["pass"] and t1.verdict(g) == "refuse"


def test_no_periodic_signal_fails_g2():
    g = _gates(gam=0.5, ga2m=0.5, joint=0.5, joint_int=0.45)
    assert not g["g2_periodic"]["pass"]


def test_additive_structure_fails_g3():
    g = _gates(hgb=0.55)
    assert not g["g3_interaction"]["pass"] and t1.verdict(g) == "refuse"


def test_a_loud_residual_fails_g4():
    g = _gates(joint=0.95)
    assert not g["g4_enumeration"]["pass"] and t1.verdict(g) == "refuse"


def test_too_many_features_fails_g5():
    g = _gates(d=15)
    assert not g["g5_feasibility"]["pass"] and t1.verdict(g) == "refuse"


def test_the_screen_refuses_to_run_without_stage_one(monkeypatch, tmp_path):
    monkeypatch.setattr(t1.bl, "SCORES", tmp_path / "absent.parquet")
    with pytest.raises(SystemExit, match="REFUSING"):
        t1.aml_phases()


def test_each_rule_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", ROOT)

    for old, new, target in [
            ('        "joint_minus_integer_joint_lo"] > 0\n',
             '        "joint_minus_integer_joint_lo"] > -1\n',
             "test_on_grid_structure_fails_g1"),
            ('        "best_fourier_minus_chance_lo"] > 0\n',
             '        "best_fourier_minus_chance_lo"] > -1\n',
             "test_no_periodic_signal_fails_g2"),
            ('    g["g3_interaction"]["pass"] = g["g3_interaction"]'
             '["hgb_minus_gam_lo"] > 0\n',
             '    g["g3_interaction"]["pass"] = True\n',
             "test_additive_structure_fails_g3"),
            ('    g["g4_enumeration"]["pass"] = residual < '
             'ENUMERATION_LIMIT\n',
             '    g["g4_enumeration"]["pass"] = True\n',
             "test_a_loud_residual_fails_g4"),
            ('    g["g5_feasibility"]["pass"] = d <= MAX_FEATURES\n',
             '    g["g5_feasibility"]["pass"] = True\n',
             "test_too_many_features_fails_g5"),
            ('    return "candidate" if all(v["pass"] for v in g.values()) '
             'else "refuse"\n',
             '    return "candidate"\n',
             "test_a_loud_residual_fails_g4"),
            ("    if not bl.SCORES.exists():\n", "    if False:\n",
             "test_the_screen_refuses_to_run_without_stage_one")]:
        assert_can_fail([Mutation(TS, old, new, expect_occurrences=1)],
                        test(target), f"{target} not guarded")
