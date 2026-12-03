# ML, QML and QC Understandings about Quantum Advantage: ML Expert

**Version 1.2**, 2026-12-02

**Purpose**: What this entry has learned, for a reader who knows machine learning and evaluation but not quantum computing.
**Audience**: Machine learning practitioners. Plain-terms definitions are in the [laymen version](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md); this document defines only what that one lacks.

**How to read this document.** As in the laymen version: [SIM] marks a run on a classical computer (the quantum part simulated), [PROJ] a projection, and each result ends with its source file.

## Setup

The task is ranking each [illicit transaction](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#ml-illicit-transaction) above the legitimate ones in the [IBM](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-ibm) synthetic laundering data, under a [time-based split](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#ml-time-based-split) into train, validation and test periods. The [classical baseline](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#ml-classical-baseline) is XGBoost on causal graph features: for each payment, only counts of the accounts' earlier payments. Metrics are [PR-AUC](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-pr-auc) and the [F1 score](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#ml-f1-score) at two [operating points](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#ml-operating-point): 0.5 and a threshold chosen on validation.

The [second stage](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#ml-second-stage) is an [SVM](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-svm) with a precomputed kernel, fitted on the top 2,000 validation candidates; its threshold comes from [out-of-fold](#ml2-out-of-fold) validation predictions. The control is the same [SVM](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-svm) with an [RBF](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-rbf) kernel on the same candidates and features.

Differences carry a [paired bootstrap](#ml2-paired-bootstrap) interval over test rows. A difference is called only if it holds at both seeds and exceeds the [noise band](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#ml-noise-band).

## What our experiments showed

- [SIM] Baseline [PR-AUC](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-pr-auc) on the full test period was 0.575 at seed 0 and 0.586 at seed 1; on the test period without its final days it was 0.399 (`experiments/results/baseline_f15.json`).
- [SIM] A row bootstrap alone could not separate the two baseline seeds from noise: the seed difference in [PR-AUC](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-pr-auc) had an interval from 0.002 to 0.021 that excludes 0, because a row bootstrap has no term for retraining variance (`experiments/results/benchmark_f18.json`).
- [SIM] Under the rule fixed before the rerun, quantum minus [RBF](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-rbf) was "lower" on every readable metric: [PR-AUC](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-pr-auc) -0.122 at seed 0 and -0.123 at seed 1 (`experiments/results/benchmark_f18.json`).
- [SIM] The [RBF](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-rbf) second stage showed no difference from the baseline on the full test period; on the period without its final days it was higher on [PR-AUC](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-pr-auc), by 0.022 and 0.016 at the two seeds (`experiments/results/benchmark_f18.json`).
- [SIM] The falsifier fired for both F1 metrics on the full test period, and for F1 at the validation threshold on the period without its final days: a second stage's own seed difference passed the rule, so those verdicts are marked unreadable (`experiments/results/benchmark_f18.json`).
- [SIM] Second-stage scores are lifted above the split's highest non-candidate stage-1 score, so the [PR-AUC](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-pr-auc) ranks one scale; an earlier run mixed the two scales, and a review found it before these figures (`CHANGELOG.md`).
- [SIM] Tuning bandwidth on validation, with equal grids for both kernels, closed the quantum-minus-[RBF](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-rbf) gap: test [PR-AUC](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-pr-auc) 0.581 and 0.593 against 0.586 and 0.594, "no difference shown" on the period without its final days; the chosen angle scale, 0.05, is the edge of the grid (`experiments/results/bandwidth_f29.json`).
- [SIM] A trained-frequency additive model, chosen on validation from five classical second stages, beat the tuned [quantum kernel](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#qc-quantum-kernel): test [PR-AUC](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#acr-pr-auc) 0.593 and 0.600 against 0.581 and 0.593, "lower" for quantum at -0.013 on the period without its final days (`experiments/results/classical_bar_f30.json`).
- [SIM] On the validation candidates, gradient-boosted trees did not beat the additive model on held-out area under the curve, 0.883 against 0.878 with a lower bound of -0.016, so the candidates show little interaction; the screen matched its paper on one of three calibration sets and is reported as not calibrated (`experiments/results/tier1_screen_f28.json`).

## What outside research says

- Quantum feature selection for fraud matched classical feature selection on area under the curve on an under-sampled subset (Grossi et al. 2022, Table 6, p. 8; EvidenceBasedDB `fraud-qsvm-feature-selection-vs-classical-features`, low).
- A [quantum kernel](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20Laymen%20terms.md#qc-quantum-kernel) blended with every classical baseline on a public fraud benchmark got a blend weight of 0.00 (qubit-lab.ch evidence page, run 5, read 2026-11-21; EvidenceBasedDB `qubit-lab-baf-fraud-no-complementary-signal`, low).
- For data of purely classical origin no exponential quantum advantage is known; a polynomial advantage is reasonable to expect. The provable sample-complexity advantages are for data from quantum experiments (Cerezo et al. 2023, p. 9; EvidenceBasedDB `cerezo-no-known-exponential-advantage-classical-data`, moderate).

## Change list

- 1.2, 2026-12-02: the bandwidth, complete-bar and interaction-screen results (Sprint 2 Task O).
- 1.1, 2026-12-02: each outside claim now names its paper and where in it the claim is, and the classical-data limit on quantum advantage is added (Sprint 2 Task J, decision D7).
- 1.0, 2026-12-02: first version (master plan F7).

## Appendix: Terms this document adds

- <a id="ml2-out-of-fold"></a>**Out-of-fold**: predictions on each fold from a model fitted without that fold, so a threshold is chosen on scores the model did not train on.
- <a id="ml2-paired-bootstrap"></a>**Paired bootstrap**: resampling test rows with replacement and scoring both models on the same resample, so the interval is for their difference.
