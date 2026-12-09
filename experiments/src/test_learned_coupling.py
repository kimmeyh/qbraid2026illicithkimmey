"""Tests for the F33 learned-coupling kernel (Sprint 2 Task W)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
THIS = Path(__file__).resolve()
sys.path.insert(0, str(SRC))
import learned_coupling as lc  # noqa: E402
import spectral_bar as sb  # noqa: E402


def test_alignment_is_one_for_the_ideal_kernel_and_lower_for_noise():
    y = np.array([0, 1] * 20)
    s = 2.0 * y - 1
    assert lc.centered_alignment(np.outer(s, s), y) == pytest.approx(1.0)
    K = np.random.default_rng(0).uniform(size=(40, 40))
    assert lc.centered_alignment(K @ K.T, y) < 0.5


def test_the_fit_raises_alignment_on_a_small_chain():
    rng = np.random.default_rng(3)
    P = rng.uniform(-np.pi, np.pi, (160, 4))
    J_true = np.array([1.4, 0.6, 1.1])
    obs = sb.zz_chain_observable(sb.chain_states(P, J_true, 2.0), 4)
    y = (obs > np.median(obs)).astype(int)
    J, t, opt = lc.fit_couplings(P, y, np.array([0.5, 1.5, 0.5]), 1.0,
                                 maxiter=15)
    assert opt["end_alignment"] > opt["start_alignment"]
    assert all(lc.J_BOUNDS[0] <= j <= lc.J_BOUNDS[1] for j in J)
    assert lc.T_BOUNDS[0] <= t <= lc.T_BOUNDS[1]


def test_the_falsifier_fires_unless_the_fit_moves_toward_the_generator():
    true = np.array([1.0, 1.0])
    assert lc.falsifier([1.0, 1.1], [0.5, 1.5], true)["fired"] is False
    assert lc.falsifier([0.5, 1.5], [0.5, 1.5], true)["fired"] is True
    assert lc.falsifier([0.0, 2.0], [0.5, 1.5], true)["fired"] is True


def test_f27_scores_that_are_not_the_recorded_file_are_refused(
        tmp_path, monkeypatch):
    scores = tmp_path / "s.parquet"
    pd.DataFrame({"a": [1.0]}).to_parquet(scores)
    doc = tmp_path / "f27.json"
    doc.write_text(json.dumps({"per_row_scores": {
        "path": scores.name, "sha256": "0" * 64}}), encoding="utf-8")
    monkeypatch.setattr(lc, "ROOT", tmp_path)
    monkeypatch.setattr(lc, "F27", doc)
    with pytest.raises(SystemExit, match="not the file F27 recorded"):
        lc.f27_scores()


def test_absent_f27_scores_are_refused(tmp_path, monkeypatch):
    doc = tmp_path / "f27.json"
    doc.write_text(json.dumps({"per_row_scores": {
        "path": "missing.parquet", "sha256": "0" * 64}}), encoding="utf-8")
    monkeypatch.setattr(lc, "ROOT", tmp_path)
    monkeypatch.setattr(lc, "F27", doc)
    with pytest.raises(SystemExit, match="is absent"):
        lc.f27_scores()


def test_test_rows_that_differ_from_f27s_are_refused():
    rows = np.array([4, 7, 9])
    lc.check_rows(rows, rows.copy())
    with pytest.raises(SystemExit, match="test rows differ"):
        lc.check_rows(rows, rows[::-1])


def test_each_rule_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest
    src = SRC / "learned_coupling.py"

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", ROOT)

    for old, new, target in [
            ('            "fired": not mae < mae0}\n',
             '            "fired": False}\n',
             "test_the_falsifier_fires_unless_the_fit_moves_toward_the_"
             "generator"),
            ("            doc[\"per_row_scores\"][\"sha256\"]:\n",
             "            hashlib.sha256(path.read_bytes()).hexdigest():\n",
             "test_f27_scores_that_are_not_the_recorded_file_are_refused")]:
        assert_can_fail([Mutation(src, old, new, expect_occurrences=1)],
                        test(target), target)
