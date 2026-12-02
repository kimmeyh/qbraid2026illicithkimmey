"""The quantum-kernel second stage reaches only local simulators, and its
kernel is the fidelity it claims to be (master plan F17, Sprint 2 Task C).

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
QK = SRC / "quantum_kernel.py"
sys.path.insert(0, str(SRC))
import quantum_kernel as qk  # noqa: E402


@pytest.mark.parametrize("backend", ["qbraid", "ibm_brisbane", "aer"])
def test_a_backend_that_is_not_a_named_local_simulator_is_refused(backend):
    with pytest.raises(ValueError, match="not an allowed local simulator"):
        qk.statevectors(np.zeros((1, qk.QUBITS)), backend=backend)


def test_the_kernel_is_one_on_the_diagonal_and_symmetric():
    X = np.random.default_rng(0).uniform(0, np.pi, (4, qk.QUBITS))
    S = qk.statevectors(X)
    K = qk.fidelity_kernel(S, S)
    assert np.allclose(np.diag(K), 1.0)
    assert np.allclose(K, K.T)
    assert np.all((K >= -1e-12) & (K <= 1 + 1e-12))


def test_aer_and_the_exact_statevector_agree():
    X = np.random.default_rng(1).uniform(0, np.pi, (2, qk.QUBITS))
    assert np.allclose(qk.statevectors(X, "aer_simulator"),
                       qk.statevectors(X), atol=1e-8)


def test_a_finite_shot_entry_matches_the_exact_kernel():
    X = np.random.default_rng(2).uniform(0, np.pi, (2, qk.QUBITS))
    S = qk.statevectors(X)
    exact = qk.fidelity_kernel(S, S)[0, 1]
    assert abs(qk.shot_kernel_entry(X[0], X[1], 20000, 0) - exact) < 0.02


def test_kernel_angles_are_fitted_on_the_fit_rows_only():
    import pandas as pd
    F = pd.DataFrame({c: [0.0, 1.0, 100.0] for c in qk.KERNEL_FEATURES})
    s1 = np.array([0.1, 0.5, 0.9])
    fit = np.array([True, True, False])
    Z = qk.kernel_inputs(F, s1, fit)
    # Row 1 is the top of the fit rows' range, so it maps to pi; fitted on
    # all rows it would map below pi. Row 2 lies outside it and is clipped.
    assert np.allclose(Z[1], np.pi)
    assert np.allclose(Z[2], np.pi)
    assert np.allclose(Z[0], 0.0)


def test_the_second_stage_refuses_to_run_without_stage_one(monkeypatch,
                                                           tmp_path):
    monkeypatch.setattr(qk.bl, "SCORES", tmp_path / "absent.parquet")
    monkeypatch.setattr(qk.pdx, "load", lambda: (_ for _ in ()).throw(
        AssertionError("the refused run started")))
    with pytest.raises(SystemExit, match="REFUSING"):
        qk.main([])


def test_each_rule_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", ROOT)

    for old, new, target in [
            ("    if backend not in ALLOWED:\n", "    if False:\n",
             "test_a_backend_that_is_not_a_named_local_simulator_is_refused"),
            ("    return np.abs(A.conj() @ B.T) ** 2\n",
             "    return np.abs(A.conj() @ B.T)\n",
             "test_a_finite_shot_entry_matches_the_exact_kernel"),
            ("    lo, hi = Z[fit_rows].min(axis=0), Z[fit_rows].max(axis=0)\n",
             "    lo, hi = Z.min(axis=0), Z.max(axis=0)\n",
             "test_kernel_angles_are_fitted_on_the_fit_rows_only"),
            ("    if not bl.SCORES.exists():\n", "    if False:\n",
             "test_the_second_stage_refuses_to_run_without_stage_one")]:
        assert_can_fail([Mutation(QK, old, new, expect_occurrences=1)],
                        test(target), target)
