# Research Roadmap: Develop, Validate, Scale

**Purpose**: The slide text for judging question 3, "Is the roadmap realistic?" It sets out staged milestones, the test each stage must pass, and the result that stops the quantum path.
**Audience**: The judges; the team lead, who builds the slide deck from it.
**Status**: DRAFT, 2026-12-02 (master plan F21). Every number comes from a committed result file named beside it. Outside claims cite their paper; the References section of `docs/slides/ADVANTAGE_ARGUMENT.md` lists each in full.

## The roadmap in one sentence

Keep the classical gains now, test on hardware early and cheaply, and spend quantum effort only where a screen shows structure a classical model cannot reach, with a written stop rule at every stage.

## Where we start (done, December 2026)

- A two-stage pipeline runs end to end on a laptop: gradient-boosted trees on graph features score every payment, and a second stage re-scores the 2,000 most suspicious (`experiments/results/hybrid_f17.json`).
- A fair test harness: a time-based split, two seeds, a noise band from retrained baselines, and a rule committed before each run (`docs/ALL_SPRINTS_MASTER_PLAN.md`).
- Measured: a tuned 8-qubit quantum kernel ties a tuned classical kernel and beats stage 1 alone, but loses to a classical additive model (`experiments/results/bandwidth_f29.json`, `experiments/results/classical_bar_f30.json`).
- A first hardware check ran on qBraid, on Rigetti Cepheus: 10 circuits, 10,000 shots, a shallower 1-repetition kernel (card F34). By the rule committed before the run it passed, but only just: the off-diagonal error was 0.523 against 0.532 for fully depolarized noise. The measured off-diagonal values were 1 to 4 percent of the exact ones (`experiments/results/hardware_kernel_f34_aws_rigetti_qpu_cepheus-1-108q.json`). The same check on a noiseless simulator gave an error of 0.013 (`experiments/results/hardware_kernel_f34_aer.json`). Today's hardware is close to the noise floor for this kernel.

## Stage 1. Develop (weeks 0 to 3)

- **Ship the classical gain.** The additive second stage beat stage 1 alone by about 0.025 PR-AUC on the test period without its final days (`experiments/results/classical_bar_f30.json`). It goes into the monitoring pipeline now, quantum or not.
- **Build features with interaction.** Our current candidates are additive: trees did not beat the additive model (`experiments/results/tier1_screen_f28.json`). The challenge's own patterns, fan-in, fan-out, cycles and rapid layering, are multi-account interactions. Encode them as subgraph features of each candidate.
- **Screen before building.** Run the interaction screen on each new feature set. A quantum model is built only where trees beat the additive model beyond noise. Published screening reaches the same view: on public tabular data, a tuned classical model reaches every low-order, on-grid target (Mancilla and Tagliani 2026, p. 13).
- **Learn the circuit, not only the angle.** Train the feature map's couplings end to end on the classification loss, first on the quantum-process dataset where the edge is known to exist (`experiments/results/positive_control_f27.json`). Fitting them by kernel alignment alone did not reach it (`experiments/results/learned_coupling_f33.json`).
- **Gate to Stage 2:** a quantum model beats the complete classical bar, including the additive model and its interaction twin, on the paper's gate, on at least one dataset.

## Stage 2. Validate on hardware (weeks 2 to 6)

- **First block, done (December 2026):** the F34 kernel check on Rigetti Cepheus through qBraid. Go if the hardware values sit closer to the exact kernel than to fully depolarized noise. Result: a pass by 0.009, with the off-diagonal values near the noise floor (`experiments/results/hardware_kernel_f34_aws_rigetti_qpu_cepheus-1-108q.json`). This is a thin pass, not evidence of a useful kernel. The next hardware block needs error mitigation or better hardware before it can show more; the stop rule "hardware at noise level, so wait" stays close.
- **Then:** the Stage 1 winner on hardware at 8 to 16 qubits, with error mitigation, re-scoring a few hundred candidates, under the same rule as on the simulator.
- **Cost control:** every metered block is approved in advance with its task and shot counts.
- **Gate to Stage 3:** hardware scores stay inside the simulator's noise band.

## Stage 3. Validate on real data (weeks 12 to 14)

- **Bank lead time:** the data agreement with a partner bank starts in week 0 and runs in parallel with Stages 1 and 2. Plan about 12 weeks for it: a nondisclosure and data-sharing agreement, the bank's third-party risk review, its privacy review, and an anonymized extract. This is a planning estimate, not a measured figure. The analysis itself takes days once the data arrives; the two weeks allow for the bank's analysts to review the alerts.

- **Partner data:** a bank's payments with incomplete labels and real drift. Results on synthetic data may not transfer one-to-one to real data (Altman et al. 2024, Appendix B, p. 18).
- **Same harness:** a time-based split, a complete classical bar, a rule committed before the run, and analyst review of the alerts.
- **Shared graph:** test across banks, where sharing the transaction graph raised F1 in the dataset authors' experiments (Altman et al. 2024, Section 4, p. 9).
- **Gate to Stage 4:** the quantum second stage beats the bar on partner data at both seeds.

## Stage 4. Scale (weeks 14 to 23)

- **Where the advantage could appear:** the published certified advantage is a resource-scaling claim. The only classical model that matches it pays a simulation cost that grows exponentially with width, with a measured crossover at about 13 to 19 sites (Mancilla and Tagliani 2026, Section 6.3, p. 7). Test widths across and beyond that range on hardware.
- **Throughput:** the second stage runs only on the candidates stage 1 passes (2,000 per period here), so the quantum cost grows with the alert volume, not with the payment volume (`experiments/results/hybrid_f17.json`).
- **Gate:** at a width where exact classical simulation costs more than the hardware run, the quantum model still beats the bar.

## Stop rules

- If no feature set passes the interaction screen, stop the quantum classifier path. The effort moves to the network-search lane: a quantum optimizer that searches each flagged neighborhood for the most suspicious subgraph (`docs/adr/0014-quantum-approach.md`).
- If hardware values sit at the depolarized level at the widths that matter, wait for better hardware. Stage 1's classical gains still ship.
- If classical models match the quantum model at every tested width for equal cost, stop.
