# Where a Quantum Advantage Could Come From

**Purpose**: The slide text for judging question 1, "Does the approach show a plausible quantum advantage?" It says where an advantage could come from at scale, the conditions it needs, and what this entry has not shown.
**Audience**: The judges; the team lead, who builds the slide deck from it.
**Status**: DRAFT, 2026-12-02. Every number comes from a committed result file named beside it, or from an evidence record cited as `EDB: <id>` (the public EvidenceBasedDB store).

## The claim in one sentence

A quantum kernel could help detect rare illicit payments only where its similarity measure is hard to compute classically and still informative; our 8-qubit prototype is neither, it scored below a classical kernel on the same candidates, and we report that as it is.

## Where an advantage could come from at scale

- **Sample efficiency with scarce labels.** Illicit payments are about 1 in 1,000 rows in this data (`experiments/results/data_profile.json`). A classical first stage narrows about one million test payments to 2,000 candidates, where illicit cases are far denser, and a kernel method then needs only a small labeled set. A learning advantage in sample complexity can be proven without later being "dequantized" (EDB: cerezo-sample-advantage-provable-not-dequantizable). This prototype does not exercise that argument: its second stage trains on 2,000 validation candidates, of which about 600 are illicit, so labels are not scarce there (`experiments/results/hybrid_f17.json`).
- **Similarity a classical computer cannot compute.** A quantum kernel can only add something if the overlaps between its encoded states are hard to simulate classically (EDB: cerezo-embedding-property-hard-to-simulate). A proven case exists: a quantum-kernel support vector machine learns a class of problems that no efficient classical learner can (EDB: qml-svm-qke-learns-dlp-concept-class).

## The conditions it needs

- **Fault tolerance.** The proven kernel separation uses a feature map that runs Shor's algorithm, so it needs a fault-tolerant quantum computer (EDB: qml-svm-qke-learns-dlp-concept-class).
- **Structure that matches the data.** The proven separation is for a problem built around discrete logarithms. No one has shown that payment networks hold structure of that kind.
- **No concentration.** As circuits grow, quantum kernel values can concentrate toward a constant and lose the power to discriminate (EDB: thanasilp-concentration-cited; EDB: related-kernel-concentration-cited). A larger kernel must be checked for this before it is trusted.

## What this entry has shown

A working hybrid, measured against a fair classical control, with a negative result for the quantum part.

- **The pipeline runs.** A gradient-boosted classifier on graph features (stage 1) scores every payment. Its 2,000 highest-scored test payments are re-scored by a support vector machine on an 8-qubit quantum kernel, run on a local simulator. The control re-scores the same 2,000 payments with a classical (RBF) kernel. (`experiments/results/hybrid_f17.json`, `experiments/results/hybrid_f17_seed1.json`.)
- **The rarity is real, and stage 1 concentrates it.** 5,177 of 5,078,345 payments are illicit (`experiments/results/data_profile.json`). Among the 2,000 test candidates, 1,027 are illicit at seed 0 and 1,041 at seed 1 (`experiments/results/hybrid_f17.json`, `experiments/results/hybrid_f17_seed1.json`).
- **The quantum kernel scored lower.** On the full test set, the area under the precision-recall curve (PR-AUC) was 0.464 and 0.473 for the quantum kernel at the two seeds, against 0.586 and 0.596 for the classical kernel and 0.575 and 0.586 for stage 1 alone (`experiments/results/benchmark_f18.json`).
- **The gap is not noise.** Quantum minus classical kernel, PR-AUC: -0.122 (95% interval -0.138 to -0.106) at seed 0 and -0.123 (-0.138 to -0.106) at seed 1. The only retraining difference we measured, between two baseline seeds, was 0.011, so the gap is about ten times that one observed difference. On PR-AUC the verdict is "lower" on both test sets. For F1 (the balance of precision and recall), the method's own noise check fired on the full test set, and at the validation threshold on the test set without the final days, so those F1 verdicts are marked unreadable rather than called (`experiments/results/benchmark_f18.json`).
- **The classical kernel did not clearly help either.** Classical kernel minus stage 1, PR-AUC, is "no difference shown" on the full test set, and "higher" on the test set without the final days, as is F1 at a 0.5 threshold there (`experiments/results/benchmark_f18.json`).
- **A scoring defect was found and fixed before these figures.** An independent review found that re-scored candidates had been mixed with other rows on a different score scale; they now always rank above the rows stage 1 did not pass on. The figures above are from the corrected run (`CHANGELOG.md`, 2026-12-02).
- **The method was checked before it was trusted.** The first comparison method failed its own noise check: two retrained baselines differed by more than it allowed. The rule was rewritten and committed before the rerun; the first run is kept (`docs/sprints/SPRINT_2_PLAN.md`, Task D).
- **A likely cause, not yet tested.** The quantum kernel's mean value between two different payments was 0.006 at both seeds (`experiments/results/hybrid_f17.json`, `experiments/results/hybrid_f17_seed1.json`): to this kernel, almost every pair of payments looks unrelated. That is consistent with the concentration failure the evidence warns about, though a mean alone does not show it, and here the cause is more likely the wide angle range of this encoding than the qubit count. A narrower angle range would likely reduce it; we did not test that.

## What this entry has not shown

- **Any quantum advantage.** At 8 qubits the kernel is classically simulable; that is how the prototype runs on a laptop.
- **That the gap belongs to quantum kernels in general.** The classical control's bandwidth was set by a standard heuristic; the quantum feature map (a ZZ map, two repetitions) was not tuned at all. Also, on the candidates the second stage's score replaces stage 1's, so a kernel that tells payments apart poorly also discards stage 1's ranking; that alone can put it below stage 1. The measured gap belongs to this untuned kernel in this design.
- **A threshold that transfers.** The share of illicit payments among the candidates rises from validation to test, and the threshold is chosen on validation; the F1 figures carry that shift.
- **An end-to-end advantage anywhere in finance.** It is unproven for stochastic modeling, optimization and machine learning on practical problems (EDB: herman-end-to-end-quantum-advantage-for-finance-unproven).
- **Agreement with other fraud studies, either way.** On a public card-fraud benchmark a quantum kernel blended with classical models got a blend weight of 0.00 (EDB: qubit-lab-baf-fraud-no-complementary-signal), and quantum feature selection matched classical selection on AUC (EDB: fraud-qsvm-feature-selection-vs-classical-features). Our result is consistent with them; it is one more data point, not a general law.

## What would change this answer

- First, a cheap test: a quantum kernel whose mean off-diagonal value is not near 0 (a narrower angle range), compared again under the same rule.
- A kernel whose overlaps are provably or empirically hard to simulate, at a size where its values have not concentrated, that beats a tuned classical kernel on the same candidates at both seeds and beyond the seed noise band (the rule in `docs/sprints/SPRINT_2_PLAN.md`, Task D).
- If no such kernel appears at any size the hardware allows, the classifier path stops, and the quantum effort moves to the network-search step of the roadmap.
