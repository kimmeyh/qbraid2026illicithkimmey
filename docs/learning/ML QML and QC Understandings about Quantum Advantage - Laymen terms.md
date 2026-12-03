# ML, QML and QC Understandings about Quantum Advantage: Laymen Terms

**Version 1.2**, 2026-12-02

**Purpose**: What this entry has learned about catching illicit payments with machine learning and with a quantum computer, in plain words.
**Audience**: Anyone; no machine learning or quantum background is needed. The [machine learning version](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20ML%20Expert.md) and the [quantum computing version](ML%20QML%20and%20QC%20Understandings%20about%20Quantum%20Advantage%20-%20QC%20Expert.md) go deeper.

**How to read this document.** Each term or abbreviation links to its definition in the appendix the first time it appears. Each result is a bullet that starts with a tag and ends with the repository file it comes from. [SIM] means the result was run on an ordinary computer (the quantum part on a simulator); [PROJ] means a projection, not a measurement.

## The problem

Banks must find money laundering, which is called anti-money laundering ([AML](#acr-aml)) work. Laundering hides in ordinary payments: an [illicit transaction](#ml-illicit-transaction) is rare, so a tool that flags too much wastes investigators' time, and one that flags too little misses crime. The challenge asks whether a quantum computer could help.

## The data and the fair test

We used a public, synthetic set of payments published by International Business Machines ([IBM](#acr-ibm)), where every laundering payment is labeled. We trained on the earliest days and tested on the latest days, a [time-based split](#ml-time-based-split), so no model sees the future. We report the precision-recall area under the curve ([PR-AUC](#acr-pr-auc)), which rewards ranking the rare illicit payments near the top, and the [F1 score](#ml-f1-score) at an [operating point](#ml-operating-point).

## What we built

A [classical baseline](#ml-classical-baseline) scores every payment from facts about the accounts' past payments. Its 2,000 most suspicious test payments then go to a [second stage](#ml-second-stage). The second stage is a support vector machine ([SVM](#acr-svm)) that compares payments using a [quantum kernel](#qc-quantum-kernel) computed on 8 [qubits](#qc-qubit) in a simulator. A fair control does the same with a classical radial basis function ([RBF](#acr-rbf)) kernel instead.

## What our experiments showed

- [SIM] The classical baseline reached a [PR-AUC](#acr-pr-auc) of 0.575 on the test days, and an F1 score of 0.565 at the threshold chosen on earlier days (`experiments/results/baseline_f15.json`).
- [SIM] The quantum second stage made the ranking worse: [PR-AUC](#acr-pr-auc) 0.464, against 0.586 for the classical kernel on the same payments (`experiments/results/hybrid_f17.json`).
- [SIM] The gap between the quantum and the classical kernel was -0.122, with a 95% interval from -0.138 to -0.106, far outside the [noise band](#ml-noise-band) of 0.011 between two retrained baselines (`experiments/results/benchmark_f18.json`).
- [SIM] The quantum kernel saw almost every pair of payments as unrelated: its average similarity between two different payments was 0.006 (`experiments/results/hybrid_f17.json`).
- [SIM] The first comparison method failed its own check for noise, so it was replaced by a stricter rule written down before the rerun (`docs/sprints/SPRINT_2_PLAN.md`).
- [SIM] Shrinking the angles the quantum kernel uses fixed most of that: its average similarity rose to 0.32, and its [PR-AUC](#acr-pr-auc) rose to 0.581, against 0.586 for the tuned classical kernel (`experiments/results/bandwidth_f29.json`).
- [SIM] A simple classical model that adds up one curve per input still beat the tuned quantum kernel: [PR-AUC](#acr-pr-auc) 0.593 against 0.581 (`experiments/results/classical_bar_f30.json`).
- [SIM] On data built so that a quantum model should win, a quantum kernel given the true settings of the process scored 0.895, above the best classical model at 0.799, but our kernel, which guesses those settings, scored 0.776 (`experiments/results/positive_control_f27.json`).

## What this means

At this size the quantum part does not help, and a quantum computer is not needed to run it: an ordinary computer simulates 8 qubits easily. Any advantage would need a quantum kernel that ordinary computers cannot compute and that still tells payments apart. That has not been shown here.

## What outside research says

- A quantum kernel added nothing to classical models on a public card-fraud benchmark (qubit-lab.ch evidence page, run 5, read 2026-11-21; EvidenceBasedDB `qubit-lab-baf-fraud-no-complementary-signal`, low).
- No one has shown an end-to-end quantum advantage on practical finance problems (Herman et al. 2023, "Quantum computing for finance", Conclusion, p. 20; EvidenceBasedDB `herman-end-to-end-quantum-advantage-for-finance-unproven`, low).
- The dataset's authors' best score on this set leaves much room to improve (Altman et al. 2024, "Realistic Synthetic Financial Transactions for Anti-Money Laundering Models", Section 4 and Table 2; EvidenceBasedDB `altman-baseline-f1-far-below-perfect-no-ceiling`, low).

## Change list

- 1.2, 2026-12-02: the tuned kernel, the complete classical comparison and the quantum-process test (Sprint 2 Task O).
- 1.1, 2026-12-02: each outside claim now names its source and where in it the claim is (Sprint 2 Task J, decision D7).
- 1.0, 2026-12-02: first version (master plan F7).

## Appendix A: Terms

- <a id="ml-illicit-transaction"></a>**Illicit transaction**: a payment that is part of money laundering. In this data about 1 in 1,000 payments is illicit.
- <a id="ml-time-based-split"></a>**Time-based split**: training on earlier days and testing on later ones, so a model is judged on payments it could not have seen.
- <a id="ml-f1-score"></a>**F1 score**: one number that balances how many flagged payments were really illicit and how many illicit payments were flagged; 1 is perfect.
- <a id="ml-operating-point"></a>**Operating point**: the score threshold above which a payment is flagged.
- <a id="ml-classical-baseline"></a>**Classical baseline**: the ordinary-computer model every other model is compared with; here, gradient-boosted decision trees.
- <a id="ml-second-stage"></a>**Second stage**: a model that re-scores only the payments the first model found most suspicious.
- <a id="ml-noise-band"></a>**Noise band**: how much a score moves when the same model is simply retrained with a different random seed; a smaller difference cannot be told apart from chance.
- <a id="qc-quantum-kernel"></a>**Quantum kernel**: a similarity score between two data points, computed by encoding each into a quantum state and measuring how much the two states overlap.
- <a id="qc-qubit"></a>**Qubit**: the basic unit of a quantum computer; 8 qubits can still be simulated on a laptop.

## Appendix B: Abbreviations

- <a id="acr-ml"></a>**ML**: machine learning. Computer programs that learn patterns from examples.
- <a id="acr-qml"></a>**QML**: quantum machine learning. Machine learning in which part of the model runs on a quantum computer.
- <a id="acr-qc"></a>**QC**: quantum computing. Computing with qubits, which can hold and combine many states at once.
- <a id="acr-zz"></a>**ZZ**: Name, not an acronym. The name of a standard way to load data into qubits, after the two-qubit Z-Z interactions it uses.
- <a id="acr-aml"></a>**AML**: anti-money laundering. The work of finding and stopping laundered money.
- <a id="acr-ibm"></a>**IBM**: International Business Machines. The company whose researchers published the synthetic payments data.
- <a id="acr-pr-auc"></a>**PR-AUC**: precision-recall area under the curve. A ranking score for rare events; higher is better.
- <a id="acr-svm"></a>**SVM**: support vector machine. A classifier that separates two groups using a similarity measure, its kernel.
- <a id="acr-rbf"></a>**RBF**: radial basis function. A standard classical similarity measure that falls off with distance.
