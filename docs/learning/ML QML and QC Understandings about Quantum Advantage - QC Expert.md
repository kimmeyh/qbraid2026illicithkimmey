# ML, QML and QC Understandings about Quantum Advantage: QC Expert

**Version 1.0**, 2026-12-02

**Purpose**: What this entry has learned, for a reader who knows quantum computing but not fraud detection.
**Audience**: Quantum computing researchers. Plain-terms definitions are in the [laymen version](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md), evaluation terms in the [machine learning version](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20ML%20Expert.md); this document defines only what both lack.

**How to read this document.** [SIM] marks a run on a classical computer, the quantum circuits simulated; [PROJ] a projection. Each result ends with its source file.

## The quantum component

The [second stage](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#ml-second-stage) uses a [fidelity kernel](#qc3-fidelity-kernel): each payment's eight features are angles in a [ZZ](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-zz) feature map on 8 [qubits](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#qc-qubit) with two repetitions, and the kernel entry for two payments is the squared overlap of their states. The states are exact statevectors from Qiskit; a finite-shot estimate on Qiskit Aer checks a few entries. Only these two local simulators are allowed: the code refuses any other backend, so no metered device can be reached.

At 8 qubits every state has 256 amplitudes, so the [quantum kernel](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#qc-quantum-kernel) is classically simulable by construction. This prototype therefore cannot show a quantum advantage; it tests whether the kernel carries useful similarity at all.

## What our experiments showed

- [SIM] The finite-shot check agreed with the exact kernel: the largest error over 10 entries at 4,000 shots was 0.0017 (`experiments/results/hybrid_f17.json`).
- [SIM] [Kernel concentration](#qc3-kernel-concentration) appeared: the mean off-diagonal entry over the validation candidates was 0.006 at seed 0 and at seed 1 (`experiments/results/hybrid_f17.json`, `experiments/results/hybrid_f17_seed1.json`).
- [SIM] With that kernel the second stage ranked worse than the classical one: its [PR-AUC](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-pr-auc) on the test period was 0.462 at seed 0 and 0.471 at seed 1 (`experiments/results/hybrid_f17.json`, `experiments/results/hybrid_f17_seed1.json`).
- [SIM] The [RBF](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-rbf) control on the same candidates reached 0.586 and 0.596 (`experiments/results/hybrid_f17.json`, `experiments/results/hybrid_f17_seed1.json`).
- [SIM] The quantum-minus-classical gap was -0.123 at seed 0, with an interval from -0.139 to -0.107, about ten times the [noise band](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#ml-noise-band) (`experiments/results/benchmark_f18.json`).
- [PROJ] A narrower angle range would likely raise the mean off-diagonal entry and reduce the concentration; this was not tested (`docs/slides/ADVANTAGE_ARGUMENT.md`).

## What outside research says

- A quantum kernel can only add something if the overlaps of its encoded states are hard to simulate classically (EvidenceBasedDB `cerezo-embedding-property-hard-to-simulate`, low).
- A quantum-kernel classifier provably learns a concept class no efficient classical learner can, but its feature map runs Shor's algorithm and needs fault tolerance (EvidenceBasedDB `qml-svm-qke-learns-dlp-concept-class`, moderate).
- Kernel values concentrate exponentially with system size (EvidenceBasedDB `thanasilp-concentration-cited`, low).

## Change list

- 1.0, 2026-12-02: first version (master plan F7).

## Appendix: Terms this document adds

- <a id="qc3-fidelity-kernel"></a>**Fidelity kernel**: k(x, y) = |<psi(x)|psi(y)>|^2, the squared overlap of the two encoded states.
- <a id="qc3-kernel-concentration"></a>**Kernel concentration**: kernel values between different inputs crowding toward one constant, here near 0, so the kernel no longer tells inputs apart.
