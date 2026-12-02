# ADR-0014: Quantum approach: a quantum-kernel second stage that re-scores the baseline's alerts

## Status

Proposed (written 2026-12-01, Sprint 2 Task A, master plan F16). Awaiting the team lead's approval before F17 is built (Sprint 2 D2 option 1).

## Date

2026-12-01

## Context

The challenge (Challenge 3, `docs/challenge/challenge_page.txt`) asks for an idea that shows potential quantum advantage for detecting illicit money movement where such events are extremely rare. It welcomes hybrids in which a quantum component augments a classical transaction-monitoring pipeline, and names three lanes: quantum classifiers for rare-event detection; quantum generative models that augment scarce positive examples; and quantum optimization for locating suspicious subgraph patterns. The judges score three questions: a plausible advantage, real-world impact, and a realistic roadmap (`CHECKLIST.md`).

Forces:

- **The data.** IBM AML HI-Small: 5,078,345 transactions, 5,177 illicit (about 1 per 1,000); train 3,046,861 rows (2,297 illicit), validation 1,015,602 (1,082), test 1,015,882 (1,798) (`experiments/results/data_profile.json`). The classical baseline (F15, Task B) scores every row in seconds (Sprint 2 pre-flight).
- **The simulator.** A statevector simulation doubles in memory with each qubit. A prototype that must run in minutes on a laptop cannot touch 5 million rows with a quantum circuit; it must work on a small, chosen subset.
- **The evidence.** On classical tabular data, a quantum component has so far added nothing measurable: a quantum kernel blended with every classical baseline on a public fraud benchmark got blend weight 0.00 (EDB: qubit-lab-baf-fraud-no-complementary-signal); quantum feature selection matched classical selection on AUC (EDB: fraud-qsvm-feature-selection-vs-classical-features); a variational classifier was at best on par with logistic regression across 360 trainings (EDB: qubit-lab-qml-sensitivity-map-credit-ql-st-009); and an end-to-end advantage for finance ML is unproven (EDB: herman-end-to-end-quantum-advantage-for-finance-unproven). Where advantage is proven, it is for structured problems and needs fault tolerance: a quantum-kernel SVM provably learns a concept class no classical learner can, but its feature map calls Shor's algorithm (EDB: qml-svm-qke-learns-dlp-concept-class). A quantum kernel can only help if its inner products are hard to simulate classically (EDB: cerezo-embedding-property-hard-to-simulate).
- **Metered resources.** The entry opted in to qBraid credits, but no metered run is planned in Sprint 2 (Criterion H).

## Decision

**Lane: a quantum classifier for rare-event detection, built as a quantum-kernel second stage.**

1. **Stage 1 (classical, F15):** the XGBoost baseline scores every transaction.
2. **Stage 2 (quantum, F17):** the transactions the baseline ranks highest (its alert candidates) are re-scored by a support vector machine with a quantum fidelity kernel. The kernel is k(x, y) = |<psi(x)|psi(y)>|^2, where psi(x) is a ZZ-feature-map state of a few standardized features (the stage-1 score and the strongest graph features). The second stage is fitted on validation-period candidates only (stage 1 is fitted on train), so test is never used to choose anything (`docs/PROTOCOL_SPLIT.md`).
3. **A classical control arm with the same second stage:** the same SVM with a classical RBF kernel on the same candidates and features. Without it, any gain could come from having a second stage at all, not from the quantum kernel. F18 compares stage 1 alone, stage 1 + classical kernel, and stage 1 + quantum kernel, on the same rows.
4. **Size:** 8 qubits (8 features), and at most about 2,000 training candidates, so the kernel matrix is computed exactly from statevectors in seconds to minutes. F17 pilots on 1,000 rows before any larger run.
5. **SDK and simulators:** Qiskit 2.6.2 for the circuits and exact statevectors (`qiskit.quantum_info.Statevector`), and Qiskit Aer 0.18.4 (`AerSimulator`) for a finite-shot check of the kernel at a small size. Both install from Python 3.14 wheels (Sprint 2 pre-flight). The prototype accepts only these two local simulators and refuses any other backend (F17 acceptance criterion), so no qBraid device or other metered resource can be reached from it.
6. **qBraid:** not a dependency in Sprint 2. The pre-flight showed `qbraid` 0.13.1 transpiles the same circuits to OpenQASM 3; it is added when a hardware run (F25, HOLD) is approved.

**What this prototype can and cannot show.** At 8 qubits the kernel is classically simulable, which is how the prototype runs at all; so the prototype cannot show a quantum advantage, and the write-up must say so (F19). What it shows is a working hybrid, measured against a fair classical control on the real split. The advantage argument (F19) rests on where the kernel could become hard to simulate as it grows, on the proven separations and their conditions, and on what has not been shown.

**Why this lane fits the problem.** The rare-event structure suits a second stage: stage 1 narrows about a million test rows to a few thousand candidates, where positives are far denser, and a kernel method needs only a small labeled set. Sample efficiency with scarce labels is where a quantum learning advantage can be proven without later dequantization (EDB: cerezo-sample-advantage-provable-not-dequantizable).

## Alternatives Considered

### Quantum optimization for suspicious subgraph patterns (QAOA)
- **Description**: encode a pattern search (dense subgraph, cycle or fan-in cluster around an account) as a QUBO and solve it with QAOA on a simulator.
- **Pros**: matches the challenge's statement that detection is a graph problem; laundering patterns are subgraphs.
- **Cons**: a simulator runs about 20 graph nodes, against 437,073 accounts on the largest day (Sprint 2 pre-flight); turning a found subgraph into per-transaction scores and the protocol's F1 and PR-AUC needs a further design; QAOA's locality and symmetry limit its performance (EDB: abstract-locality-argument), and the classical Goemans-Williamson algorithm beats it on some MaxCut instances at any constant depth (EDB: abstract-gw-vs-qaoa).
- **Why Rejected**: no measurable comparison is reachable in the 120-minute prototype timebox. It stays in the roadmap (F21) as a later stage.

### Quantum generative model to augment scarce positives (QCBM)
- **Description**: train a quantum circuit Born machine on the illicit rows and add generated positives to the training set.
- **Pros**: targets the imbalance directly.
- **Cons**: the features are continuous graph statistics, so a Born machine needs a discretization that loses information; the evidence that QCBMs generalize to useful new samples is a first study (EDB: gili-claim-first-formal-qcbm-generalization-study); and the fair control (classical oversampling) is strong on tabular data.
- **Why Rejected**: weaker evidence and an indirect path to the metric.

### Variational quantum classifier as the second stage
- **Description**: the same two-stage design, with a trained parameterized circuit in place of the kernel SVM.
- **Pros**: one of the original quantum-enhanced feature-space classifiers (EDB: havlicek-variational-success-rises-with-depth).
- **Cons**: training can hit barren plateaus (EDB: cerezo-barren-plateau-causes) and noise (EDB: cerezo-noise-undermines-qml-claims); on credit data it was at best on par with logistic regression (EDB: qubit-lab-qml-sensitivity-map-credit-ql-st-009). A kernel SVM's training is a convex problem once the kernel is computed.
- **Why Rejected**: more training risk for the same lane.

### PennyLane instead of Qiskit
- **Description**: build the circuits with PennyLane 0.45.1 and `lightning.qubit` (pre-flight passed).
- **Pros**: convenient differentiation for variational circuits.
- **Cons**: the kernel needs no gradients; Qiskit circuits transpile through qBraid for a later hardware run with no rewrite.
- **Why Rejected**: no gain for a kernel method.

## Consequences

### Positive
- A runnable hybrid on the real data, measured against both the baseline and a classical second stage, so any claim the slides make has a fair control.
- The design generalizes: a larger, harder-to-simulate kernel can replace the 8-qubit one without changing the pipeline.
- No metered resource can be reached from the prototype.

### Negative
- The expected result is a null or a small difference: the evidence above says so, and at 8 qubits the kernel cannot hold an advantage. The slides must present that honestly.
- The second stage sees only the candidates stage 1 ranks highest, so it cannot recover a positive that stage 1 ranks low.

### Neutral
- `qiskit` and `qiskit-aer` are added to `experiments/requirements.txt` by F17, the card that first uses them.

## Preregistration touchpoints

`docs/PROTOCOL_SPLIT.md` (sections 3 to 5): the split, the excluded features, the two operating points and the two test sets apply to every arm. This ADR changes none of them.

## References

- Challenge text: `docs/challenge/challenge_page.txt`; judging questions: `CHECKLIST.md`.
- Master plan cards F15 to F19, F21, F25: `docs/ALL_SPRINTS_MASTER_PLAN.md`.
- Sprint 2 plan, pre-flight results: `docs/sprints/SPRINT_2_PLAN.md`.
- Evidence records as cited above (`scripts/edb_query.py show <id>`).
