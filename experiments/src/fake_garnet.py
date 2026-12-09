"""A local noise model of IQM Garnet for the F25 rehearsal (Sprint 2 Task
AC, #40; decision D13).

The error profile is IQM's own, copied from `IQMFakeGarnet` in
iqm-client 37.1.0 (`iqm/qiskit_iqm/fake_backends/fake_garnet.py`,
Copyright 2022 IQM Quantum Computers Oyj, Apache License 2.0). The noise
channels follow that package's `IQMFakeBackend._create_noise_model`: each
`r` gate (IQM's prx) gets thermal relaxation for its 20 ns composed with a
one-qubit depolarizing channel; each CZ, both qubit orders, gets the two
qubits' relaxation for 40 ns composed with a two-qubit depolarizing
channel; each measurement gets the qubit's readout error.

The package itself is not installed: version 37.1.0 requires qiskit 2.1.2,
and this repository requires qiskit 2.6.2 or later
(experiments/requirements.txt). The numbers are a static calibration that
IQM ships with the package, not today's Garnet calibration, so a result
here is a prediction, not a measurement.

Qubits QB1..QB20 are indices 0..19.
"""
from __future__ import annotations

SOURCE = ("iqm-client 37.1.0, iqm/qiskit_iqm/fake_backends/fake_garnet.py "
          "(IQMFakeGarnet), Apache-2.0")
QUBITS = 20
PRX_NS = 20.0
CZ_NS = 40.0
BASIS = ["r", "cz"]

# Times in ns, QB1..QB20.
T1 = [37741.0, 32584.0, 24468.0, 11555.0, 34257.0, 40051.0, 35708.0,
      25686.0, 34113.0, 37391.0, 25809.0, 60725.0, 44802.0, 48137.0,
      39052.0, 43968.0, 36670.0, 38151.0, 50012.0, 54911.0]
T2 = [9180.0, 10040.0, 10950.0, 9670.0, 8960.0, 10130.0, 8590.0, 9050.0,
      9380.0, 9820.0, 9460.0, 9940.0, 10070.0, 9030.0, 9590.0, 9710.0,
      10180.0, 9250.0, 8270.0, 11930.0]
PRX = [0.00085, 0.00183, 0.00165, 0.00111, 0.00114, 0.00384, 0.00265,
       0.00084, 0.00122, 0.00113, 0.00274, 0.00076, 0.00089, 0.00074,
       0.00278, 0.00067, 0.00085, 0.00061, 0.00069, 0.00088]
# (QBa, QBb): depolarizing parameter, as IQM lists them (1-based).
CZ = {(1, 2): 0.00578, (1, 4): 0.00804, (2, 5): 0.00749, (3, 4): 0.00809,
      (8, 3): 0.00599, (4, 5): 0.00431, (9, 4): 0.00650, (5, 6): 0.00474,
      (10, 5): 0.00339, (6, 7): 0.00527, (11, 6): 0.01401, (12, 7): 0.00294,
      (8, 9): 0.00399, (8, 13): 0.00485, (9, 10): 0.00638, (9, 14): 0.00548,
      (10, 11): 0.00682, (10, 15): 0.00961, (11, 12): 0.00899,
      (16, 11): 0.00712, (17, 12): 0.00407, (13, 14): 0.00251,
      (14, 15): 0.00506, (18, 14): 0.00420, (16, 15): 0.00771,
      (19, 15): 0.00711, (16, 17): 0.00643, (16, 20): 0.00562,
      (18, 19): 0.00507, (19, 20): 0.00578}
# P(read 1 | 0), P(read 0 | 1), QB1..QB20.
READ0 = [0.0255, 0.0245, 0.0285, 0.0245, 0.0250, 0.0265, 0.0255, 0.0290,
         0.0260, 0.0220, 0.0280, 0.0255, 0.0265, 0.0240, 0.0230, 0.0220,
         0.0240, 0.0245, 0.0250, 0.0280]
READ1 = [0.0260, 0.0240, 0.0245, 0.0240, 0.0255, 0.0275, 0.0260, 0.0250,
         0.0245, 0.0245, 0.0245, 0.0250, 0.0255, 0.0245, 0.0245, 0.0255,
         0.0240, 0.0260, 0.0255, 0.0285]


def coupling() -> list[list[int]]:
    """Garnet's CZ couplings, both directions, 0-based."""
    edges = []
    for a, b in CZ:
        edges += [[a - 1, b - 1], [b - 1, a - 1]]
    return edges


def noise_model():
    """The Aer noise model, built as IQMFakeBackend builds it."""
    from qiskit_aer.noise import (NoiseModel, ReadoutError,
                                  depolarizing_error,
                                  thermal_relaxation_error)

    def relax(q, ns):
        return thermal_relaxation_error(T1[q], T2[q], ns)

    nm = NoiseModel(basis_gates=BASIS)
    for q in range(QUBITS):
        nm.add_quantum_error(relax(q, PRX_NS).compose(
            depolarizing_error(PRX[q], 1)), "r", [q])
        nm.add_readout_error(ReadoutError(
            [[1 - READ0[q], READ0[q]], [READ1[q], 1 - READ1[q]]]), [q])
    for (a, b), p in CZ.items():
        for x, y in ((a - 1, b - 1), (b - 1, a - 1)):
            nm.add_quantum_error(relax(x, CZ_NS).tensor(relax(y, CZ_NS))
                                 .compose(depolarizing_error(p, 2)),
                                 "cz", [x, y])
    return nm


def run(circuits, shots: int, seed: int):
    """Transpile to Garnet's gates and layout, then run with its noise.
    Returns the counts per circuit and the depth after transpiling."""
    from qiskit import transpile
    from qiskit.transpiler import CouplingMap
    from qiskit_aer import AerSimulator
    tc = transpile(circuits, basis_gates=BASIS,
                   coupling_map=CouplingMap(coupling()),
                   optimization_level=3, seed_transpiler=seed)
    sim = AerSimulator(noise_model=noise_model(), seed_simulator=seed)
    res = sim.run(tc, shots=shots).result()
    return ([res.get_counts(i) for i in range(len(tc))],
            [c.depth() for c in tc])
