# ML, QML and QC Understandings about Quantum Advantage: QC Expert

**Version 1.2**, 2026-12-02

**Purpose**: What this entry has learned, for a reader who knows quantum computing but not fraud detection.
**Audience**: Quantum computing researchers. Plain-terms definitions are in the [laymen version](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md), evaluation terms in the [machine learning version](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20ML%20Expert.md); this document defines only what both lack.

**How to read this document.** [SIM] marks a run on a classical computer, the quantum circuits simulated; [PROJ] a projection. Each result ends with its source file.

## The quantum component

The [second stage](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#ml-second-stage) uses a [fidelity kernel](#qc3-fidelity-kernel): each payment's eight features are angles in a [ZZ](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-zz) feature map on 8 [qubits](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#qc-qubit) with two repetitions, and the kernel entry for two payments is the squared overlap of their states. The states are exact statevectors from Qiskit; a finite-shot estimate on Qiskit Aer checks a few entries. Only these two local simulators are allowed: the code refuses any other backend, so no metered device can be reached.

At 8 qubits every state has 256 amplitudes, so the [quantum kernel](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#qc-quantum-kernel) is classically simulable by construction. This prototype therefore cannot show a quantum advantage; it tests whether the kernel carries useful similarity at all.

## What our experiments showed

- [SIM] The finite-shot check agreed with the exact kernel: the largest error over 10 entries at 4,000 shots was 0.0017 (`experiments/results/hybrid_f17.json`).
- [SIM] [Kernel concentration](#qc3-kernel-concentration) appeared: the mean off-diagonal entry over the validation candidates was 0.006 at seed 0 and at seed 1 (`experiments/results/hybrid_f17.json`, `experiments/results/hybrid_f17_seed1.json`).
- [SIM] With that kernel the second stage ranked worse than the classical one: its [PR-AUC](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-pr-auc) on the test period was 0.464 at seed 0 and 0.473 at seed 1 (`experiments/results/hybrid_f17.json`, `experiments/results/hybrid_f17_seed1.json`).
- [SIM] The [RBF](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-rbf) control on the same candidates reached 0.586 and 0.596 (`experiments/results/hybrid_f17.json`, `experiments/results/hybrid_f17_seed1.json`).
- [SIM] The quantum-minus-classical gap was -0.122 at seed 0, with an interval from -0.138 to -0.106, about ten times the [noise band](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#ml-noise-band) (`experiments/results/benchmark_f18.json`).
- [SIM] A narrower angle range removed the concentration: at angle scale 0.05, chosen on validation, the mean off-diagonal entry was 0.32 at seed 0 and 0.35 at seed 1 (`experiments/results/bandwidth_f29.json`).
- [SIM] On a rebuilt quantum-process dataset (labels from a simulated 7-site Heisenberg chain on real covariates), a fidelity kernel using the generator's own couplings reached test area under the curve 0.895, above the best classical model at 0.799; the same kernel family with couplings drawn at another seed reached 0.776, below its own zero-coupling ablation at 0.831 (`experiments/results/positive_control_f27.json`).

## What outside research says

- A quantum kernel can only add something if the overlaps of its encoded states are hard to simulate classically (Cerezo et al. 2023, p. 6; EvidenceBasedDB `cerezo-embedding-property-hard-to-simulate`, low).
- A quantum-kernel classifier provably learns a concept class no efficient classical learner can (Liu et al. 2021, abstract and Theorem 2; EvidenceBasedDB `qml-svm-qke-learns-dlp-concept-class`, moderate).
- Its feature states are prepared by a circuit that uses Shor's algorithm, on a fault-tolerant quantum computer (Liu et al. 2021, p. 4; EvidenceBasedDB `liu-feature-state-preparation-uses-shor-fault-tolerant`, low). The proof is robust to shot noise, which more shots reduce, and the paper notes that this noise remains on a fully error-corrected machine (p. 6); it does not cover gate errors.
- Error mitigation without error correction has a sampling overhead that, for common noise models, grows exponentially with circuit depth (Ehrlich et al. 2026, p. 25; EvidenceBasedDB `ehrlich-pec-unbiased-exponential-overhead`, low), and most mitigation methods raise the variance exponentially in qubits and layers (Tilly et al. 2022, Section 8.7, after Takagi et al.; EvidenceBasedDB `tilly-error-mitigation-variance-exponential-in-qubits-and-layers`, low).
- Under certain conditions, quantum kernel values concentrate exponentially in the number of qubits toward a fixed value, so a model trained with polynomially many measurements ignores its input (Thanasilp et al. 2024, abstract; EvidenceBasedDB `kernel-exponential-concentration`, low).

## Change list

- 1.2, 2026-12-02: the narrower angle range was tested, and the quantum-process positive control is added (Sprint 2 Task O).
- 1.1, 2026-12-02: each outside claim now names its paper and where in it the claim is. The fault-tolerance claim now separates shot noise, which the proof covers, from gate errors, which it does not, and adds the cost of error mitigation. The concentration claim now cites the primary paper (Sprint 2 Task J, decisions D6 and D7).
- 1.0, 2026-12-02: first version (master plan F7).

## Appendix: Terms this document adds

- <a id="qc3-fidelity-kernel"></a>**Fidelity kernel**: k(x, y) = |<psi(x)|psi(y)>|^2, the squared overlap of the two encoded states.
- <a id="qc3-kernel-concentration"></a>**Kernel concentration**: kernel values between different inputs crowding toward one constant, here near 0, so the kernel no longer tells inputs apart.
