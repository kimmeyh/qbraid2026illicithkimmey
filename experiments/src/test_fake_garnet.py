"""Tests for fake_garnet.py, the local IQM Garnet noise model (Sprint 2
Task AC, #40). No device is called."""
from __future__ import annotations

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
import fake_garnet as fg  # noqa: E402


def test_the_profile_covers_all_twenty_qubits_and_thirty_couplers():
    for values in (fg.T1, fg.T2, fg.PRX, fg.READ0, fg.READ1):
        assert len(values) == fg.QUBITS
    assert len(fg.CZ) == 30
    assert {q for pair in fg.CZ for q in pair} == set(range(1, 21))


def test_the_coupling_map_has_both_directions_zero_based():
    edges = fg.coupling()
    assert len(edges) == 60 and [0, 1] in edges and [1, 0] in edges
    assert all(0 <= q < fg.QUBITS for e in edges for q in e)


def test_the_noise_model_puts_an_error_on_every_gate_and_readout():
    nm = fg.noise_model()
    assert set(nm.noise_instructions) >= {"r", "cz", "measure"}
    assert len(nm.noise_qubits) == fg.QUBITS


def test_a_bell_pair_on_garnet_shows_noise_but_keeps_its_signal():
    """The model must add noise (a noiseless model would give only 00 and
    11) and must not drown a two-qubit circuit (IQM's Garnet errors are
    near 1 percent)."""
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure_all()
    counts, depth = fg.run([qc], 4000, seed=0)
    good = counts[0].get("00", 0) + counts[0].get("11", 0)
    assert 0.85 * 4000 < good < 4000
    assert depth[0] >= 3


def test_the_noise_test_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest
    root = SRC.parents[1]
    this = Path(__file__).resolve()
    target = "test_a_bell_pair_on_garnet_shows_noise_but_keeps_its_signal"
    assert_can_fail(
        [Mutation(SRC / "fake_garnet.py",
                  "    sim = AerSimulator(noise_model=noise_model(), ",
                  "    sim = AerSimulator(noise_model=None, ",
                  expect_occurrences=1)],
        lambda: run_pytest(f"{this}::{target}", root), target)
