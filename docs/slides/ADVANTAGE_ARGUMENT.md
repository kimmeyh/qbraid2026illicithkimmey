# Where a Quantum Advantage Could Come From

**Purpose**: The slide text for judging question 1, "Does the approach show a plausible quantum advantage?" It says where an advantage could come from at scale, the conditions it needs, and what this entry has not shown.
**Audience**: The judges; the team lead, who builds the slide deck from it.
**Status**: DRAFT, 2026-12-02. Every number comes from a committed result file named beside it. Every outside claim cites a paper by author, year and location; the References section lists each paper in full with its record in EvidenceBasedDB, the public evidence store that holds the quoted passage.

## The claim in one sentence

A quantum kernel could help detect rare illicit payments only where its similarity measure is hard to compute classically and still informative; our 8-qubit prototype is neither, it scored below a classical kernel on the same candidates, and we report that as it is.

## Where an advantage could come from at scale

- **Similarity a classical computer cannot compute.** A quantum kernel can only add something if the overlaps between its encoded states are hard to simulate classically (Cerezo et al. 2023, Section III.A, p. 6). A proven case exists: a quantum-kernel support vector machine learns a class of problems that no efficient classical learner can, assuming the discrete logarithm is classically hard (Liu et al. 2021, abstract and Theorem 2).
- **A modest speed-up on classical data, later.** For data of purely classical origin, such as payments, no exponential quantum advantage is known. A polynomial advantage is reasonable to expect, and a quadratic one can be proven, with impact likely once fault-tolerant machines exist (Cerezo et al. 2023, Section IV.B, p. 9). The larger, provable sample-complexity advantages in the same section are for data that comes from quantum experiments, so they do not apply here.
- **Where the rarity helps.** Illicit payments are about 1 in 1,000 rows in this data (`experiments/results/data_profile.json`). A classical first stage narrows about one million test payments to 2,000 candidates, where illicit cases are far denser, so a costly quantum kernel needs to run only on a small set. This prototype's second stage trains on 2,000 validation candidates, of which about 600 are illicit (`experiments/results/hybrid_f17.json`).

## The conditions it needs

- **Fault tolerance.** The proven kernel separation prepares its feature states with a circuit that uses Shor's algorithm, and the paper assumes a fault-tolerant quantum computer to run it (Liu et al. 2021, abstract and p. 4). Its proof is robust to shot noise, the error from estimating each kernel value with finitely many measurements, which more shots reduce; the paper notes that this noise remains "even when the quantum computer is fully error corrected" (p. 6). Gate errors are a different source. Error mitigation can correct them without error correction only at a sampling cost that grows exponentially with circuit depth (Ehrlich et al. 2026, Section II.H.3, p. 25) and with qubits and layers (Tilly et al. 2022, Section 8.7, after Takagi et al.). A Shor-sized circuit is out of that range.
- **Structure that matches the data.** The proven separation is for a problem built around discrete logarithms. No one has shown that payment networks hold structure of that kind.
- **No concentration.** Under certain conditions, quantum kernel values concentrate exponentially in the number of qubits toward a fixed value, so with a practical number of measurements the trained model ignores its input (Thanasilp et al. 2024, abstract). The paper names four causes: an expressive data embedding, global measurements, entanglement and noise. A larger kernel must be checked for this before it is trusted.

## What this entry has shown

A working hybrid, measured against a fair classical control, with a negative result for the quantum part.

- **The pipeline runs.** A gradient-boosted classifier on graph features (stage 1) scores every payment. Its 2,000 highest-scored test payments are re-scored by a support vector machine on an 8-qubit quantum kernel, run on a local simulator. The control re-scores the same 2,000 payments with a classical (RBF) kernel. (`experiments/results/hybrid_f17.json`, `experiments/results/hybrid_f17_seed1.json`.)
- **The rarity is real, and stage 1 concentrates it.** 5,177 of 5,078,345 payments are illicit (`experiments/results/data_profile.json`). Among the 2,000 test candidates, 1,027 are illicit at seed 0 and 1,041 at seed 1 (`experiments/results/hybrid_f17.json`, `experiments/results/hybrid_f17_seed1.json`).
- **The quantum kernel scored lower.** On the full test set, the area under the precision-recall curve (PR-AUC) was 0.464 and 0.473 for the quantum kernel at the two seeds, against 0.586 and 0.596 for the classical kernel and 0.575 and 0.586 for stage 1 alone (`experiments/results/benchmark_f18.json`).
- **The gap is not noise.** Quantum minus classical kernel, PR-AUC: -0.122 (95% interval -0.138 to -0.106) at seed 0 and -0.123 (-0.138 to -0.106) at seed 1. The only retraining difference we measured, between two baseline seeds, was 0.011, so the gap is about ten times that one observed difference. On PR-AUC the verdict is "lower" on both test sets. For F1 (the balance of precision and recall), the method's own noise check fired on the full test set, and at the validation threshold on the test set without the final days, so those F1 verdicts are marked unreadable rather than called (`experiments/results/benchmark_f18.json`).
- **The classical kernel did not clearly help either.** Classical kernel minus stage 1, PR-AUC, is "no difference shown" on the full test set, and "higher" on the test set without the final days, as is F1 at a 0.5 threshold there (`experiments/results/benchmark_f18.json`).
- **A scoring defect was found and fixed before these figures.** An independent review found that re-scored candidates had been mixed with other rows on a different score scale; they now always rank above the rows stage 1 did not pass on. The figures above are from the corrected run (`CHANGELOG.md`, 2026-12-02).
- **The method was checked before it was trusted.** The first comparison method failed its own noise check: two retrained baselines differed by more than it allowed. The rule was rewritten and committed before the rerun; the first run is kept (`docs/sprints/SPRINT_2_PLAN.md`, Task D).
- **A likely cause, not yet tested.** The quantum kernel's mean value between two different payments was 0.006 at both seeds (`experiments/results/hybrid_f17.json`, `experiments/results/hybrid_f17_seed1.json`): to this kernel, almost every pair of payments looks unrelated. That is consistent with the concentration failure described above, though a mean alone does not show it, and here the cause is more likely the wide angle range of this encoding (an expressive embedding) than the qubit count. A narrower angle range would likely reduce it; we did not test that.

## What this entry has not shown

- **Any quantum advantage.** At 8 qubits the kernel is classically simulable; that is how the prototype runs on a laptop.
- **That the gap belongs to quantum kernels in general.** The classical control's bandwidth was set by a standard heuristic; the quantum feature map (a ZZ map, two repetitions) was not tuned at all. Also, on the candidates the second stage's score replaces stage 1's, so a kernel that tells payments apart poorly also discards stage 1's ranking; that alone can put it below stage 1. The measured gap belongs to this untuned kernel in this design.
- **A threshold that transfers.** The share of illicit payments among the candidates rises from validation to test, and the threshold is chosen on validation; the F1 figures carry that shift.
- **An end-to-end advantage anywhere in finance.** It is unproven for stochastic modeling, optimization and machine learning on practical problems (Herman et al. 2023, Conclusion, p. 20).
- **Agreement with other fraud studies, either way.** On a public card-fraud benchmark a quantum kernel blended with classical models got a blend weight of 0.00 (qubit-lab.ch 2026, run 5), and quantum feature selection matched classical selection on AUC (Grossi et al. 2022, Section IV.B and Table 6). Our result is consistent with them; it is one more data point, not a general law.

## What would change this answer

- First, a cheap test: a quantum kernel whose mean off-diagonal value is not near 0 (a narrower angle range), compared again under the same rule.
- A kernel whose overlaps are provably or empirically hard to simulate, at a size where its values have not concentrated, that beats a tuned classical kernel on the same candidates at both seeds and beyond the seed noise band (the rule in `docs/sprints/SPRINT_2_PLAN.md`, Task D).
- If no such kernel appears at any size the hardware allows, the classifier path stops, and the quantum effort moves to the network-search step of the roadmap.

## References

Each entry ends with the EvidenceBasedDB records that hold the quoted claims.

- Cerezo, M., Verdon, G., Huang, H.-Y., Cincio, L., Coles, P. J. "Challenges and opportunities in quantum machine learning." Nature Computational Science (2022). arXiv:2303.09491, DOI 10.1038/s43588-022-00311-3. Records: `cerezo-embedding-property-hard-to-simulate`, `cerezo-no-known-exponential-advantage-classical-data`.
- Ehrlich, J., et al. "A Practical Introduction to VQE: Methods, Challenges, and Applications in Physics and Chemistry." arXiv:2610.06448 (2026). Record: `ehrlich-pec-unbiased-exponential-overhead`.
- Grossi, M., Ibrahim, N., Radescu, V., Loredo, R., Voigt, K., Von Altrock, C., Rudnik, A. "Mixed Quantum-Classical Method for Fraud Detection with Quantum Feature Selection." IEEE Transactions on Quantum Engineering (2022). arXiv:2208.07963, DOI 10.1109/TQE.2022.3213474. Record: `fraud-qsvm-feature-selection-vs-classical-features`.
- Herman, D., Googin, C., Liu, X., Sun, Y., Galda, A., Safro, I., Pistoia, M., Alexeev, Y. "Quantum computing for finance." Nature Reviews Physics (2023). arXiv:2307.11230, DOI 10.1038/s42254-023-00603-1. Record: `herman-end-to-end-quantum-advantage-for-finance-unproven`.
- Liu, Y., Arunachalam, S., Temme, K. "A rigorous and robust quantum speed-up in supervised machine learning." Nature Physics 17, 1013-1017 (2021). DOI 10.1038/s41567-021-01287-z. Records: `qml-svm-qke-learns-dlp-concept-class`, `liu-feature-state-preparation-uses-shor-fault-tolerant`.
- qubit-lab.ch. "Evidence, not promises: published runs and method studies." Web page, https://qubit-lab.ch/evidence, read 2026-11-21. Record: `qubit-lab-baf-fraud-no-complementary-signal`.
- Thanasilp, S., Wang, S., Cerezo, M., Holmes, Z. "Exponential concentration in quantum kernel methods." arXiv:2208.11060 (2024). Record: `kernel-exponential-concentration`.
- Tilly, J., et al. "The Variational Quantum Eigensolver: a review of methods and best practices." Physics Reports (2022). arXiv:2111.05176, DOI 10.1016/j.physrep.2022.08.003. Record: `tilly-error-mitigation-variance-exponential-in-qubits-and-layers`. It summarizes Takagi, R., Endo, S., Minagawa, S., Gu, M. "Fundamental limits of quantum error mitigation." arXiv:2109.04457 (2021).
