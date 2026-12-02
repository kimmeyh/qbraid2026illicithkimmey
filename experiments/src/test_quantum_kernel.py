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


def test_each_seed_has_its_own_output_files_and_seed_0_keeps_its_names():
    r0, s0 = qk.outputs(0)
    r1, s1 = qk.outputs(1)
    assert (r0.name, s0.name) == ("hybrid_f17.json", "f17_scores.parquet")
    assert (r1.name, s1.name) == ("hybrid_f17_seed1.json",
                                  "f17_scores_seed1.parquet")
    with pytest.raises(ValueError, match="not one of"):
        qk.outputs(2)


def test_mean_off_diagonal_ignores_the_diagonal():
    K = np.array([[1.0, 0.2, 0.4], [0.2, 1.0, 0.6], [0.4, 0.6, 1.0]])
    assert qk.mean_off_diagonal(K) == pytest.approx(0.4)


def test_lifted_candidates_outrank_every_non_candidate_in_order():
    s1 = np.array([0.9, 0.8, 0.3, 0.2, 0.95])
    split = np.array([True, True, True, True, False])  # row 4: other split
    cand = np.array([0, 1])
    svm_p = np.array([0.0, 0.7])
    out = qk.lift(svm_p, s1, split, cand)
    assert np.all(out > 0.3)          # above the split's best non-candidate
    assert out[0] < 0.31              # the floor is the non-candidates', not
    #                                   the candidates' own stage-1 scores
    assert out[1] > out[0]            # the second stage's order is kept
    assert np.all(out <= 1.0)
    # The other split's 0.95 does not set this split's floor.
    assert out[0] < 0.95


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
             "test_the_second_stage_refuses_to_run_without_stage_one"),
            ('    suffix = "" if seed == 0 else f"_seed{seed}"\n',
             '    suffix = ""\n',
             "test_each_seed_has_its_own_output_files_and_seed_0_keeps_its_names"),
            ("    if seed not in SEEDS:\n", "    if False:\n",
             "test_each_seed_has_its_own_output_files_and_seed_0_keeps_its_names"),
            ("    return lo + (1.0 - lo) * np.clip(svm_p, 0.0, 1.0)\n",
             "    return np.clip(svm_p, 0.0, 1.0)\n",
             "test_lifted_candidates_outrank_every_non_candidate_in_order"),
            ("    rest[cand] = False\n", "    rest[:] = True\n",
             "test_lifted_candidates_outrank_every_non_candidate_in_order"),
            ("    return float((K.sum() - np.trace(K)) / (n * n - n))\n",
             "    return float(K.sum() / (n * n))\n",
             "test_mean_off_diagonal_ignores_the_diagonal")]:
        assert_can_fail([Mutation(QK, old, new, expect_occurrences=1)],
                        test(target), target)
