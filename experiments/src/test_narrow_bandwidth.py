"""Tests for the F32 narrower bandwidth grid (Sprint 2 Task V)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
THIS = Path(__file__).resolve()
sys.path.insert(0, str(SRC))
import bandwidth as bw  # noqa: E402
import narrow_bandwidth as nb  # noqa: E402


def _f29(tmp_path, digest):
    scores = tmp_path / "s.parquet"
    pd.DataFrame({"a": [1.0]}).to_parquet(scores)
    doc = tmp_path / "f29.json"
    doc.write_text(json.dumps({"thresholds": {}, "per_row_scores": {
        "path": scores.name, "sha256": digest(scores)}}), encoding="utf-8")
    return doc


def test_f29_scores_that_are_not_the_recorded_file_are_refused(
        tmp_path, monkeypatch):
    import hashlib
    monkeypatch.setattr(nb, "ROOT", tmp_path)
    monkeypatch.setattr(nb, "F29", _f29(tmp_path, lambda p: "0" * 64))
    with pytest.raises(SystemExit, match="not the file F29 recorded"):
        nb.f29_arms()
    monkeypatch.setattr(nb, "F29", _f29(
        tmp_path, lambda p: hashlib.sha256(p.read_bytes()).hexdigest()))
    thresholds, frame = nb.f29_arms()
    assert list(frame.columns) == ["a"]


def test_absent_f29_scores_are_refused(tmp_path, monkeypatch):
    doc = tmp_path / "f29.json"
    doc.write_text(json.dumps({"thresholds": {}, "per_row_scores": {
        "path": "missing.parquet", "sha256": "0" * 64}}), encoding="utf-8")
    monkeypatch.setattr(nb, "ROOT", tmp_path)
    monkeypatch.setattr(nb, "F29", doc)
    with pytest.raises(SystemExit, match="is absent"):
        nb.f29_arms()


def test_a_split_that_differs_from_f29s_is_refused():
    import numpy as np
    a = np.array(["train", "test"])
    nb.check_split(a, a.copy())
    with pytest.raises(SystemExit, match="split differs"):
        nb.check_split(a, a[::-1])


def test_the_grid_is_the_cards_and_ends_at_f29s_choice():
    assert nb.S_GRID == (0.005, 0.01, 0.02, 0.035, 0.05)


def test_compare_defaults_are_still_f29s():
    assert set(bw.CROSS) == {"tuned_quantum_minus_tuned_rbf",
                             "tuned_quantum_minus_stage1",
                             "tuned_quantum_minus_f17_quantum"}
    assert bw.FALSIFIER_FAMILIES == ("tuned_quantum", "tuned_rbf")


def test_the_refusal_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest
    name = "test_f29_scores_that_are_not_the_recorded_file_are_refused"
    assert_can_fail(
        [Mutation(SRC / "narrow_bandwidth.py",
                  '    if digest != doc["per_row_scores"]["sha256"]:\n',
                  "    if False:\n", expect_occurrences=1)],
        lambda: run_pytest(f"{THIS}::{name}", ROOT), name)
