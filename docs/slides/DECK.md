# Slide Deck: Quantum-Augmented Detection of Illicit High-Value Payments

**Purpose**: The deck for the 2026 Quantum Applications Hackathon, Challenge 3 (Northern Trust): a cover and the 7 content slides below, 8 in all. This file is the source text; every number on a slide is traced in its "Sources" line to a committed result file in this repository. The designed slides, built from this text, are in `docs/slides/deck_source/` (HTML for the Slides artifact, which exports to .pptx and PDF).
**Audience**: The judges.
**Status**: DRAFT for submission, 2026-12-02 (master plan F20). It draws on `docs/slides/ADVANTAGE_ARGUMENT.md` (question 1) and `docs/slides/ROADMAP.md` (question 3). The submission format (Discord instructions, Sprint 1 item A3) was not read by this session.

---

## Cover

- Title: Quantum-augmented detection of illicit high-value payments.
- Byline: Team: JustMe · Harold Kimmey · Kimmey Consulting, LLC.

---

## Slide 1. The problem: rare, costly and hidden in the network

- Illicit payments are rare: 5,177 of 5,078,345 payments in the IBM AML data we used (HI-Small, synthetic, every laundering payment labeled).
- Each missed case is high in value; each false alert costs an investigator's time.
- The signal sits in patterns across accounts (fan-out, fan-in, cycles, rapid layering), not in one payment.
- The question: can a quantum component make a transaction-monitoring pipeline better, and how would we know?

Sources: `experiments/results/data_profile.json`.

---

## Slide 2. Our approach: quantum only where the rarity is concentrated

- **Stage 1 (classical):** gradient-boosted trees on graph features score every payment.
- **Stage 2 (quantum):** the 2,000 highest-scored payments per period are re-scored by a support vector machine on an 8-qubit quantum kernel. Among the 2,000 test candidates, 1,027 are illicit (seed 0): stage 1 raises the illicit share from about 1 in 1,000 to about 1 in 2.
- **Why this shape:** the quantum cost grows with the alert volume, not the payment volume.
- **Fair test:** the same candidates are re-scored by classical controls (a tuned classical kernel and five classical models), on a time-based split, at two seeds, with each decision rule committed before its run.

Sources: `experiments/results/hybrid_f17.json`, `experiments/results/data_profile.json`.

---

## Slide 3. Where a quantum advantage could come from

- **Similarity a classical computer cannot compute.** A quantum kernel helps only if its state overlaps are hard to simulate (Cerezo et al. 2023). A proven case exists: a quantum-kernel classifier learns a problem class no efficient classical learner can (Liu et al. 2021).
- **Scale, not small-width accuracy.** On quantum-process data, the published certified advantage is a resource crossover: the matching classical model's cost grows exponentially, crossing at about 13 to 19 qubits (Mancilla and Tagliani 2026).
- **Conditions:** structure in the data that the circuit matches; no kernel concentration; for the proven case, a fault-tolerant machine (Liu et al. 2021).
- **For payments,** no exponential advantage is known on classical data; a polynomial one is plausible (Cerezo et al. 2023).

Sources: `docs/slides/ADVANTAGE_ARGUMENT.md` (full citations and References).

---

## Slide 4. What we measured (PR-AUC on the test period, seeds 0 and 1)

- **Stage 1 alone:** 0.575 and 0.586.
- **Untuned quantum kernel:** 0.464 and 0.473. It saw nearly every pair of payments as unrelated (mean similarity 0.006).
- **Tuned quantum kernel** (angle scale chosen on validation): 0.581 and 0.593. It ties a tuned classical kernel (0.586 and 0.594) and beats stage 1 on the period without its final days.
- **Classical additive model** (chosen on validation): 0.593 and 0.600. It beats the tuned quantum kernel by 0.013 on the period without its final days; the published decisive gate refuses the quantum kernel at both seeds.
- **Positive control:** on data with a known quantum edge, a kernel given the true process scored 0.895 (ROC-AUC) against 0.799 for the best classical model. Our kernel, which guesses the process, scored 0.776.

Sources: `experiments/results/benchmark_f18.json`, `experiments/results/bandwidth_f29.json`, `experiments/results/classical_bar_f30.json`, `experiments/results/positive_control_f27.json`.

---

## Slide 5. What it means

- **No quantum advantage at 8 qubits.** The prototype runs on a laptop simulator; we claim none.
- **The loss was a tuning problem first.** Tuning one setting removed a 0.12 PR-AUC gap to the classical kernel.
- **Our candidates are additive.** Trees did not beat an additive model on them, so an entangling kernel has little interaction to use. This is the feature-engineering target for Stage 1.
- **A quantum model must match the process.** The positive control shows that the edge exists for a matched model, and that a generic one misses it.
- **A classical gain ships now:** the additive second stage beats stage 1 by about 0.025 PR-AUC on the period without its final days.

Sources: `experiments/results/bandwidth_f29.json`, `experiments/results/tier1_screen_f28.json`, `experiments/results/classical_bar_f30.json`, `experiments/results/positive_control_f27.json`.

---

## Slide 6. Real-world impact

- **Adds to existing monitoring;** it does not replace it. Stage 1 is a standard gradient-boosted model; the second stage re-ranks only its alerts.
- **Measured gain today:** a better-ranked alert queue from the classical second stage, about 0.025 PR-AUC over stage 1.
- **Quantum cost is bounded** by the alert volume, which is what makes a hardware second stage affordable at bank scale.
- **Cross-bank layering:** sharing the transaction graph across banks raised F1 in the dataset authors' experiments (Altman et al. 2024); multi-account features are where interaction, and any quantum gain, would live.
- **Caveat:** results on synthetic data may not transfer one-to-one to real data (Altman et al. 2024).

Sources: `experiments/results/classical_bar_f30.json`, `docs/slides/ROADMAP.md`.

---

## Slide 7. Roadmap: develop, validate, scale, with stop rules

- **Develop (weeks 0 to 3):** ship the classical gain; build multi-account interaction features; screen each feature set; learn the circuit's couplings.
- **Validate on hardware (weeks 2 to 6):** a 10-circuit qBraid kernel check ran on Rigetti Cepheus and passed its rule only just (off-diagonal error 0.523 against 0.532 for full noise; measured values 1 to 4 percent of exact); then 8 to 16 qubits with error mitigation.
- **Validate on real data (weeks 12 to 14):** the bank data agreement starts in week 0 and runs in parallel (about 12 weeks: legal, vendor risk and privacy review, an anonymized extract); then partner payments with incomplete labels, same harness and rules.
- **Scale (weeks 14 to 23):** widths across the 13 to 19 qubit crossover, where exact simulation becomes costly.
- **Stop rules:** no interaction found, so stop the classifier path and move to quantum subgraph search; hardware at noise level, so wait and keep the classical gain; classical matches quantum at equal cost, so stop.

Sources: `docs/slides/ROADMAP.md`, `experiments/results/hardware_kernel_f25_aer_falsifier.json`, `experiments/results/hardware_kernel_f34_aws_rigetti_qpu_cepheus-1-108q.json`.
