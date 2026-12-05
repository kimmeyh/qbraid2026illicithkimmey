"""Phases, substrates and the classical bar do what spectral_bar.py says
(master plan F27, Sprint 2 Task K).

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
SB = SRC / "spectral_bar.py"
sys.path.insert(0, str(SRC))
import spectral_bar as sb  # noqa: E402


def _matrix_trotter(phi, J, t, steps):
    """The same Trotter product built from explicit matrices."""
    from scipy.linalg import expm
    n = len(phi)
    I2, X = np.eye(2), np.array([[0, 1], [1, 0]], complex)
    Y = np.array([[0, -1j], [1j, 0]])
    Z = np.diag([1.0, -1.0]).astype(complex)

    def op(single, i):
        out = np.array([[1.0 + 0j]])
        for q in range(n):
            out = np.kron(out, single if q == i else I2)
        return out

    dt = t / steps
    field = expm(-1j * dt * sum(phi[i] * op(Z, i) for i in range(n)))
    bonds = [expm(-1j * dt * J[k] * (op(X, k) @ op(X, k + 1)
                                     + op(Y, k) @ op(Y, k + 1)
                                     + op(Z, k) @ op(Z, k + 1)))
             for k in range(n - 1)]
    psi = np.full(2 ** n, 2 ** (-n / 2), complex)
    for _ in range(steps):
        psi = field @ psi
        for B in bonds:
            psi = B @ psi
    return psi


def test_chain_states_match_the_matrix_trotter_product():
    rng = np.random.default_rng(0)
    P = rng.uniform(-np.pi, np.pi, (3, 4))
    J = rng.uniform(0.5, 1.5, 3)
    S = sb.chain_states(P, J, 2.0, steps=3)
    for row in range(3):
        assert np.allclose(S[row], _matrix_trotter(P[row], J, 2.0, 3),
                           atol=1e-10)
    assert np.allclose(np.linalg.norm(S, axis=1), 1.0)


def test_the_chain_observable_is_sum_of_neighbor_zz():
    psi = np.zeros((1, 8), complex)
    psi[0, 0b010] = 1.0  # Z eigenvalues +1, -1, +1: Z0Z1 + Z1Z2 = -2
    assert sb.zz_chain_observable(psi, 3)[0] == pytest.approx(-2.0)


def test_rank_phases_span_the_circle_uniformly():
    p = sb.rank_phase(np.arange(1000.0) ** 3)
    assert p.min() > -np.pi and p.max() < np.pi
    assert np.allclose(np.diff(np.sort(p)), 2 * np.pi / 1000)


def test_whitening_removes_a_strong_correlation():
    rng = np.random.default_rng(1)
    a = rng.normal(size=4000)
    P = np.column_stack([a, a + 0.1 * rng.normal(size=4000),
                         rng.normal(size=4000)])
    assert sb.max_abs_spearman(P) > 0.9
    assert sb.max_abs_spearman(sb.whiten(P)) < 0.1


def test_the_1d_scan_finds_a_planted_off_grid_frequency():
    rng = np.random.default_rng(2)
    phi = rng.uniform(-np.pi, np.pi, 4000)
    r = np.cos(3.73 * phi + 0.3)  # between coarse grid points
    assert sb.scan_1d(phi, r, k=1)[0] == pytest.approx(3.73, abs=0.015)


def test_the_joint_scan_finds_a_planted_joint_frequency():
    rng = np.random.default_rng(3)
    P3 = rng.uniform(-np.pi, np.pi, (4000, 3))
    r = np.cos(P3 @ np.array([3.7, -5.1, 6.8]) + 0.2)
    f, _ = sb.scan_joint(P3, r)
    assert np.allclose(np.abs(f), [3.7, 5.1, 6.8], atol=0.1)


def test_the_integer_surrogate_has_only_integer_frequencies():
    rng = np.random.default_rng(4)
    P = rng.uniform(-np.pi, np.pi, (600, 3))
    y = (np.cos(P @ np.array([3.7, 5.1, 6.8])) > 0).astype(int)
    basis = sb.Fourier("joint", P, y, integer=True)
    every = [f for fs in basis.freqs for f in fs] + \
        [f for _, fs in basis.joint for f in fs]
    assert every and all(float(f).is_integer() and f != 0 for f in every)


def test_joint_reads_an_order_3_target_that_ga2m_cannot():
    from sklearn.metrics import roc_auc_score
    rng = np.random.default_rng(5)
    P = rng.uniform(-np.pi, np.pi, (3000, 3))
    y = (np.cos(P @ np.array([3.7, 5.1, 6.8])) > 0).astype(int)
    tr, va, te = sb.stratified_split(y, (0.6, 0.2, 0.2), 0)
    auc = {}
    for name in ("ga2m", "joint"):
        m = sb.tune(name, P[tr], y[tr], P[va], y[va], 0, roc_auc_score)
        auc[name] = roc_auc_score(y[te], m.score(P[te]))
    assert auc["joint"] > 0.9 and auc["ga2m"] < 0.65, auc


def test_a_stratified_split_keeps_the_class_shares():
    y = np.array([0] * 80 + [1] * 20)
    parts = sb.stratified_split(y, (0.6, 0.2, 0.2), 0)
    assert sorted(np.concatenate(parts).tolist()) == list(range(100))
    assert [int(y[p].sum()) for p in parts] == [12, 4, 4]


def test_an_unknown_bar_member_is_refused():
    with pytest.raises(ValueError, match="unknown bar member"):
        sb.tune("svm", np.zeros((4, 2)), np.array([0, 1, 0, 1]),
                np.zeros((2, 2)), np.array([0, 1]), 0, None)


def test_an_absent_energy_file_is_refused(tmp_path):
    with pytest.raises(SystemExit, match="REFUSING: .* is absent"):
        sb.load_energy(tmp_path / "missing.csv")


def test_an_energy_file_with_another_hash_is_refused(tmp_path):
    f = tmp_path / "spectra_energy_steel.csv"
    f.write_text("NSM,target_real\n0,0\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="not the one data/MANIFEST.md"):
        sb.load_energy(f)


def test_each_rule_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", ROOT)

    for old, new, target in [
            ("            psi = np.exp(1j * a) * (np.cos(2 * a) * psi\n",
             "            psi = np.exp(1j * a) * (np.cos(a) * psi\n",
             "test_chain_states_match_the_matrix_trotter_product"),
            ("    o = (z[:, :-1] * z[:, 1:]).sum(axis=1)\n",
             "    o = z.sum(axis=1)\n",
             "test_the_chain_observable_is_sum_of_neighbor_zz"),
            ("    return 2 * np.pi * (r - 0.5) / len(r) - np.pi\n",
             "    return np.pi * (r - 0.5) / len(r) - np.pi\n",
             "test_rank_phases_span_the_circle_uniformly"),
            ("    Z = X @ vecs\n", "    Z = X\n",
             "test_whitening_removes_a_strong_correlation"),
            ("        fine = np.arange(coarse[i] - 0.1, coarse[i] + 0.1 + "
             "1e-9, 0.01)\n",
             "        fine = np.array([coarse[i]])\n",
             "test_the_1d_scan_finds_a_planted_off_grid_frequency"),
            ("    both = np.concatenate([-pos[::-1], pos])\n",
             "    both = pos\n",
             "test_the_joint_scan_finds_a_planted_joint_frequency"),
            ("            self.joint = [(S, [float(round(v)) or 1.0 for v in "
             "f])\n",
             "            self.joint = [(S, list(f))\n",
             "test_the_integer_surrogate_has_only_integer_frequencies"),
            ("            self.joint = [(S, f) for _, S, f in "
             "found[:JOINT_TERMS]]\n",
             "            self.joint = []\n",
             "test_joint_reads_an_order_3_target_that_ga2m_cannot"),
            ("        idx = rng.permutation(np.flatnonzero(y == cls))\n",
             "        idx = rng.permutation(len(y))[:int((y == cls).sum())]\n",
             "test_a_stratified_split_keeps_the_class_shares"),
            ("    if name not in BAR + (\"joint_int\",):\n",
             "    if False:\n",
             "test_an_unknown_bar_member_is_refused"),
            ("    if not path.exists():\n", "    if False:\n",
             "test_an_absent_energy_file_is_refused"),
            ("    if digest != ENERGY_SHA256:\n", "    if False:\n",
             "test_an_energy_file_with_another_hash_is_refused")]:
        assert_can_fail([Mutation(SB, old, new, expect_occurrences=1)],
                        test(target), f"{target} not guarded")
