# All Sprints Master Plan

Structure adapted 2026-11-24 from hsbc-qfraud-phase2's ALL_SPRINTS_MASTER_PLAN.md (itself from spamfilter-multi). This document is IN THE REPOSITORY and persists across conversations. Read it before every sprint (Phase 1/2), update it after every sprint (Phase 7.7/8.2). This repository starts at Sprint 1; F# numbering starts at F1.

## Maintenance Guide

- **After each sprint (Phase 7.7 / 8.2)**: update "Last Completed Sprint"; add the sprint's row to "Past Sprint Summary" once its SUMMARY doc exists; prune shipped items from "Next Sprint Candidates" BY HAND (never with a script; `SPRINT_EXECUTION_WORKFLOW.md` 8.2); add retro Category-14 items with new F#s.
- **During Sprint N+1 planning (Phase 3.2.1)**: create `docs/sprints/SPRINT_N_SUMMARY.md` for the just-finished sprint and link it here.
- **IDs**: F# for all features/process/tech-debt items; next available number; never reuse. Next available: **F35**.
- **Estimates**: minutes/hours from recorded actuals (`docs/VELOCITY_LOG.md`, including its inherited rows); `[no-history]` where uncalibrated.
- Repo-root `CHECKLIST.md` is the LIVE deliverable ledger; this document is the sprint-scoping view over it. Keep them consistent; the checklist wins on deliverable truth, this file wins on sprint sequencing.

## Challenge facts (from `docs/challenge/challenge_page.txt`, read at the Sprint 1 refinement, 2026-11-30)

- Challenge: 2026 Quantum Applications Hackathon (qBraid, the National Quantum Algorithm Center and the Polsky Center), Challenge 3, partner Northern Trust: "Detecting illicit money movement in high-value payments". Propose an idea that demonstrates potential quantum advantage for detecting payment fraud and money laundering, where such events are extremely rare. Hybrid approaches, where a quantum part augments a classical transaction-monitoring pipeline, are welcome. The page frames detection as a graph problem (fan-out, fan-in, cycles, rapid layering) with extreme class imbalance and incomplete labels.
- Deadline: submissions are due **December 2, 11:59 PM CT** (December 3, 12:59 AM Eastern). Extended by one day (team lead, 2026-12-03): due **December 3, 2026, 11:59 PM CT** (December 4, 12:59 AM Eastern); the Discord notice was not read by Claude. Submission instructions are posted in the qBraid Discord (not read yet; F10). The winner presents at Quantum Developer Day on December 7.
- Deliverables: (1) a 5 to 8 slide presentation that proposes the approach, justifies the potential quantum advantage over classical methods, and sets out a research roadmap (develop, validate, scale); (2) an application prototype in a private GitHub repository, shared with the judges. Benchmarking results are welcome but not required.
- Judging: three questions: plausible quantum advantage approach; meaningful real-world impact; realistic roadmap.
- Eligibility: quantum startups from pre-seed through Series C; the submitting startup must be a legal entity and is the lead entrant. Teams register on the qBraid Discord (#hackathon-registration, a form per member, one team post with members and GitHub usernames). One challenge per team. Status for this entry: unverified (F10).
- Quantum resources: teams can opt in to qBraid licenses and credits for QPUs, GPUs and CPUs; any tools are allowed. This entry opts in (team lead, 2026-11-30; `docs/ENVIRONMENT.md`); the credit amount is not known yet. Criterion H applies to every metered run.
- Dataset: IBM Transactions for Anti-Money Laundering (AML), the synthetic AMLworld data of Altman et al. 2023 (EDB: altman-2024-realistic-synthetic-financial-transactions-anti). The page says datasets and references are illustrative; others are allowed. License: CDLA-Sharing-1.0, as the Kaggle metadata states it (`data/MANIFEST.md`, F11).
- Page references: Altman et al. 2023; Grossi et al. 2022 (EDB: grossi-2022-mixed-quantum-classical-method-fraud); Herman et al. 2023 (EDB: herman-2023-quantum-computing-finance).

## Past Sprint Summary

| Sprint | Summary doc | Status | Duration |
|---|---|---|---|
| 1 | `docs/sprints/SPRINT_1_SUMMARY.md` | Merged (PR #8, main PR #9) | 2026-11-24 to 2026-12-01 |

## Last Completed Sprint

**Sprint 1, Entry, Data and Split** (F10, F1, F2, F11, F12, F14), PR #8 merged to develop, PR #9 merged develop to main (2026-12-01); retrospective `docs/sprints/SPRINT_1_RETROSPECTIVE.md`. The summary doc is created at Sprint 2 planning (3.2.1). Shipped cards pruned at 8.2 (2026-12-01), and F13 with them: CI's full job measured about 3.5 minutes against its 20-minute limit (CHANGELOG 2026-11-30).

## Tracked, not scheduled (Sprint 1 retrospective)

Option e, "skip for this sprint, but track it, in case it recurs" (team lead, 2026-12-01). If one recurs, it comes back to a retrospective with the new occurrence as evidence. Full items: `docs/sprints/SPRINT_1_RETROSPECTIVE.md`.

- i1. Run the diff-coverage refusal check in the local pre-push gate (3 occurrences in Sprint 1). RECURRED in Sprint 2 (2 more; Sprint 2 retrospective i2), tracked again there.
- i2. A missing hook file is named instead of blocking every tool silently (1, drive loss).
- i3. The Stop hook holds back a reply that has no generated footer (2).
- i4. A task timer is started before the task's work (1, R3).
- i5. Push at task boundaries, not after every fix (11 gate runs in Sprint 1).
- i6. Repository-relative paths in committed documents (2 Copilot findings, PR 8). F23's pre-share review does not check for local paths today.

## Tracked, not scheduled (Sprint 2 retrospective)

Option e for every item (team lead, 2026-12-04, verbatim: "e for all improvements"). Same rule: an item that recurs comes back to a retrospective with the new occurrence as evidence. Full items: `docs/sprints/SPRINT_2_RETROSPECTIVE.md`.

- i1. The security-guidance prompt hook does less work per prompt (1 timeout; parts measured 2026-12-04).
- i2. The local gate runs the checks that turned CI red (5 red pushes in Sprint 2; the class of Sprint 1 i1).
- i3. The confidentiality scanner writes UTF-8 to any console (1 crash).
- i4. A decision about a specific value shows the value (1; D9 to D11).
- i5. Task actuals count the time spent in runs (9 of 21 tasks under a fifth of estimate).
- i6. Re-read the live deck file before each republish (1).
- i7. The two latent defects from the fresh-eyes review (2; no current number affected).
- i8. A finished task's timer can be reopened (1; Task X).
- i9. The Phase 6 review of PR #18 (not run).

Sprint 2 scope (Sprint 1 retrospective i7): asked at Sprint 2 backlog refinement as `docs/sprints/SPRINT_2_DECISIONS.md` D1.

## Next Sprint Candidates

**Sprint 2 selection** (team lead, 2026-12-01; `docs/sprints/SPRINT_2_DECISIONS.md` D1): F15, F16, F17, F18, F19, F3, F6, F7. Plan: `docs/sprints/SPRINT_2_PLAN.md`.

Refined 2026-12-01 (Sprint 2 Phase 1): Sprint 1's cards pruned, F13 closed as measured, dependencies on shipped cards cleared, F15 re-estimated from Sprint 1's actuals. First refined 2026-11-30 (Sprint 1 Phase 1). The deadline (December 2, 11:59 PM CT) reorders everything: items that produce the two deliverables come first, and process items that guard evidence come only where a deliverable needs them. Estimates use the inherited hsbc-qfraud-phase2 rows in `docs/VELOCITY_LOG.md` (docs and tooling ran at about 0.5 to 0.7 of estimate there); the experiment cards are `[no-history]` for this dataset.

### Foundations

**F3. Evidence-immutability guard in the root conftest.py (~45m) Priority 90**
- Phase: Foundations
- Platform: N/A
- Port hsbc-qfraud-phase2's root `conftest.py` session guard (hashes committed evidence before and after every pytest session) and CI's clean-tree step, pointed at this repository's results folder.
- Trigger: the first committed result file. Reached in Sprint 1 (`experiments/results/data_profile.json`, refinement 2026-12-01). Prevents a test silently rewriting evidence. Lower than the deliverables because CI's clean-tree step already catches the same defect at push time.
- Depends on: none (F12 shipped in Sprint 1).

**F6. Results store, provenance and outcome records, part 2 (~75m) Priority 100**
- Phase: Foundations
- Platform: N/A
- After F12: the results-store ADR, resumable runs (`provenance.start`), per-row score hashes (`outcome_record.py`), `device_store.py` (never resend a metered call), and their required-block tests, ported from hsbc-qfraud-phase2.
- `device_store.py` moves up to the front of the queue if F25 (a metered hardware run) leaves HOLD.
- Depends on: none (F12 shipped in Sprint 1).

**F7. Learning documents and their guard (~60m) Priority 110**
- Phase: Foundations
- Platform: docs
- Create `docs/learning/` with the three reader-level documents (laymen, ML expert, QC expert) in the hsbc-qfraud-phase2 format, and port `test_learning_docs.py`. EvidenceBasedDB tools were ported 2026-11-25 (SPRINT_1_DECISIONS D2 group A), so only the documents and their guard remain.
- Not a deliverable; F19 and F20 reuse the same evidence.
- Depends on: none (F1 shipped in Sprint 1).

### Experiments

**F15. Classical baseline with graph features (~110m) Priority 42** `[no-history]`
- Phase: Experiments
- Platform: dataset (IBM AML, HI-Small)
- Graph features (fan-in, fan-out, degree, simple cycles, time-windowed counts) plus a gradient-boosted classifier; report minority-class F1 and PR-AUC on the F14 test split. The dataset paper's best HI-Small minority F1 was 63.23 (GFP+XGBoost; EDB: altman-baseline-f1-far-below-perfect-no-ceiling), which places this baseline. Reuse hsbc-qfraud-phase2's baseline harness where it fits (read on request).
- This is the classical pipeline the quantum part augments; the challenge's "hybrid" framing needs it.
- Before the first scored result is written: `provenance.write_result` refuses a scored result that lacks confusion counts at both operating points (0.5 and the validation-chosen threshold) on both test sets (full test and test without the tail), as `docs/PROTOCOL_SPLIT.md` section 4 requires; one test per missing point and set, each proven red. (Sprint 1 PR 8 review: today's check is narrower.)
- Estimate, refined 2026-12-01: about 20m for the `write_result` check (Sprint 1 code cards ran 0.58 to 0.63 of estimate) plus 90m for the baseline. The baseline is `[no-history]`: Sprint 1's only analysis card on this dataset (F14) ran 1.38 of its estimate, and the graph-feature runtime on 5,078,345 rows is not measured. Timebox the cycle features; if they exceed it, ship the baseline without them and say so.
- Depends on: none (F14 and F12 shipped in Sprint 1).

**F16. Quantum approach decision, ADR (~45m) Priority 44**
- Phase: Experiments
- Platform: docs
- Compare the challenge's three lanes against the evidence and choose one: (a) a quantum classifier for rare events; (b) a quantum generative model that adds scarce positives; (c) quantum optimization that finds suspicious subgraph patterns. Evidence to weigh: a quantum kernel blended with classical baselines on a public fraud benchmark gave no complementary signal (EDB: qubit-lab-baf-fraud-no-complementary-signal); quantum feature selection gave a small accuracy gain and equal AUC on an under-sampled subset (EDB: fraud-qsvm-feature-selection-vs-classical-features); an end-to-end advantage for finance ML is unproven (EDB: herman-end-to-end-quantum-advantage-for-finance-unproven). Name the SDK and simulator.
- The judges score a plausible advantage argument, so the choice drives the slides more than the score does.
- Depends on: none (F14 shipped in Sprint 1; `experiments/results/data_profile.json` gives the problem sizes). Can run in parallel with F15.

**F17. Quantum component prototype on a simulator (~120m) Priority 50** `[no-history]`
- Phase: Experiments
- Platform: simulator (named at F16)
- Build the F16 component at a size a simulator runs in minutes, wired into the F15 pipeline as the hybrid; a working, runnable prototype is a required deliverable. Timebox 120 minutes; at the timebox, ship the smallest working version.
- Depends on: F16, F15.

**F18. Hybrid against classical benchmark (~60m) Priority 52** `[no-history]`
- Phase: Experiments
- Platform: simulator, dataset
- The same split, seeds and operating points for F15 and F17; confusion counts at the stated operating points and an interval for the difference. Benchmarks are optional for the judges, so a null result is reported as one, not hidden.
- Depends on: F17.

### Experiments after F18 (team lead, 2026-12-02, Sprint 2 Phase 5)

Carded in the order the team lead gave (6, 3, 1, 4, 5 of the follow-up list); F27 to F30 run in Sprint 2 as Tasks K to N, in that order. Each card fixes its metric, comparison, rule and falsifier here, committed before its run (Sprint 2 retrospective item: the F18 rule was redesigned after numbers were seen). Paper references: "The Fourier Wall" is Mancilla and Tagliani 2026, arXiv:2607.15815 (EDB paper `mancilla-2026-fourier-wall-spectra`), on disk at `D:\Data\Harold\EvidenceBasedDB\Papers\fourier-wall-2607.15815.pdf`.

**F27. Positive control: quantum-process labels on real covariates (~90m) Priority 53** `[no-history]`
- Phase: Experiments
- Platform: simulator (exact statevector, numpy and Qiskit), dataset (SPECTRA Energy release, real UCI 851 covariates)
- Purpose: show whether this repository's harness finds a quantum-model edge on data where one is known to exist. This is the "quantum-enhanced data" follow-up.
- Data: the full SPECTRA Energy release file (`spectra_energy_steel.csv`, CC BY 4.0), copied from the team lead's local copy, with its SHA-256 recorded in `data/MANIFEST.md`. The Kaggle slug and the copy's identity with the Kaggle file are unverified (the Kaggle CLI was not available to this session). The released `target` column is NOT used: its construction is withheld (EDB: spectra-construction-withheld, high).
- Labels: rebuilt from the paper's own construction of the dense substrate (Fourier Wall p. 8, Section 6.4).
  - The seven continuous fields become rank phases, PCA-whitened and re-ranked.
  - The phases set the local Z fields of a 7-site disordered Heisenberg chain, with couplings J_k drawn from U[0.5, 1.5] at generator seed 0.
  - The chain starts in |+>^7 and evolves for t = 3 in three Trotter steps. The label is y = 1[<sum Z_i Z_(i+1)> > median], on n = 6,000 rows sampled at seed 0, with a stratified 60/20/20 split.
  - The Trotter gate order is ours; the paper does not state it.
- Lanes, all on the same phases and the same rows:
  - Q1: a fidelity-kernel SVM whose feature map is the same chain family. Its couplings are drawn at seed 1, never the generator's, and its time is chosen from {1, 2, 3, 4} by validation ROC-AUC.
  - Q1-off: Q1 with all couplings set to 0 (the mechanism ablation).
  - Q0: the generic 7-qubit ZZ fidelity kernel used in F17.
  - The complete classical bar: logistic regression, trained-frequency GAM, trained-frequency GA2M, gradient-boosted trees (HGB) and the order-matched JOINT twin (Fourier Wall p. 3, Section 3). Our GAM, GA2M and JOINT are reconstructions from that text: frequencies come from a coarse-to-fine supervised periodogram scan, with three per feature, and JOINT has up to six 3-way terms.
- Metric: ROC-AUC on test, as in the paper; PR-AUC is also reported.
- Rule, the paper's decisive gate g6: "certify" if the paired bootstrap 95% lower bound (1,000 replicates) of delta = AUC(Q) - max over the five bar members of AUC(k), both on test, is above 0. Otherwise the verdict is "refuse". Mechanism check: the lower bound of Q1 - Q1-off is above 0.
- Falsifier, a check on the harness: the paper reports that its dynamics-matched model certifies on this construction (0.994 against 0.699; EDB: fourier-wall-certified-gap-0-699-vs-0-994). If Q1 refuses, the result is "the harness, or our reconstruction, did not find a known edge". It is NOT evidence that no edge exists.
- What it cannot show:
  - At 7 qubits the Q lanes ARE exact classical simulations. The paper's own exact-simulator twin ties its quantum model at this width (EDB: spectra-seven-site-simulator-ties). A certify verdict is therefore about inductive bias, not about quantum hardware. The hardware claim is the published resource crossover at about 13 to 19 sites (EDB: fourier-wall-advantage-is-resource-scaling-crossover-13-19), which is not tested here; testing it needs F25 and Criterion H.
  - The labels are semi-synthetic. Nothing here is a finding about energy, or about payments (EDB: spectra-target-not-real-findings).
- Depends on: none. Builds the classical-bar module that F28 and F30 reuse.

**F28. Tier-1 structural screen of our features, calibrated (~60m) Priority 54** `[no-history]`
- Phase: Experiments
- Platform: CPU only (no quantum simulation)
- Purpose: code the published tier-1 gates (Fourier Wall p. 4, Algorithm 1; p. 5, C1 to C5), because the SPECTRA tool itself is in private beta (EDB: spectra-private-beta-vendor). Run the screen on this entry's features.
- Gates, thresholds fixed here and never per dataset. Each AUC is a held-out ROC-AUC on a stratified 70/30 split of the screened rows, with a paired bootstrap of 1,000 replicates.
  - g1, off-grid spectrum (C1), our proxy: the paper's rho_off needs the label spectrum below integer resolution, which a finite sample on [-pi, pi] does not give. g1 passes if the trained-frequency JOINT beats the same model with its frequencies rounded to integers, with the lower bound above 0. This is the paper's reading (c): an integer-frequency surrogate reproduces on-grid structure.
  - g2, periodic niche: the best of GAM, GA2M and JOINT, with the lower bound of AUC - 0.5 above 0.
  - g3, interaction (C2): HGB - GAM, with the lower bound above 0.
  - g4, enumeration (C5): refuse if JOINT - GA2M >= 0.05.
    - **Why we depart from Algorithm 1:** Algorithm 1 writes g4 as a gate to pass. The worked text (p. 8, Section 6.3) reads a loud residual (+0.37) as handing the pocket to the classical twin, and a silent one (+0.00) with strong interaction as the cue for tier 2. We follow the worked text and record the disagreement.
  - g5, feasibility: d <= 14 encoded features.
  - C3 is reported, not gated: the largest absolute Spearman correlation between encoded phases after whitening.
  - Verdict: "refuse" if any of g1 to g5 fails; otherwise "candidate".
- Calibration, run first with the same thresholds: the real peak-load target (paper: refuse), the sparse pocket rebuilt from Eq. 6 (paper: refuse, loud residual) and the F27 dense substrate (paper: candidate), each on 6,000 SPECTRA Energy rows. If any calibration verdict differs from the paper's, the AML verdict is reported as "screen not calibrated", not as a refusal.
- AML rows: the seed-0 validation candidates (2,000 rows; test candidates untouched). Two encodings:
  - (a) the eight F17 kernel inputs as rank phases;
  - (b) (a) plus time-of-day and day-of-week phases from the timestamp, the cyclic re-encoding the paper recommends (EDB: fourier-wall-is-a-feature-engineering-target).

  Both are whitened.
- Expected: refuse (EDB: fourier-wall-public-tabular-refuses-qml).
- Depends on: F27 (the bar module and the dense substrate).

**F29. Quantum-kernel bandwidth, tuned on validation with a tuned RBF control (~45m) Priority 55** `[no-history]`
- Phase: Experiments
- Platform: simulator (exact statevector)
- Purpose: test whether F17's near-identity kernel (mean off-diagonal value 0.006) caused its loss. The bandwidth effect exceeded quantum-versus-classical differences in Bhalgami 2026 (EDB: bandwidth-exceeds-quantum-classical-diffs).
- Grid, the same size for both kernels:
  - quantum angle scale s in {0.05, 0.1, 0.2, 0.35, 0.5, 1.0}, times F17's [0, pi] angles;
  - RBF gamma multiplier m in {0.03, 0.1, 0.3, 1, 3, 10}, times F17's gamma.

  s = 1 and m = 1 reproduce F17. Each is chosen per seed by out-of-fold validation PR-AUC on the validation candidates. SVM C stays 1, and stage 1, the candidates and the lift are F17's.
- Comparisons on the full test set and on the test set without its final days, at seeds 0 and 1, under the F18 rule unchanged (`benchmark.band_verdict`, stage-1 noise band, falsifier):
  - tuned quantum - tuned RBF;
  - tuned quantum - stage 1;
  - tuned quantum - F17 quantum.
- The mean off-diagonal kernel value is reported for each s.
- Writes `experiments/results/bandwidth_f29.json` and its per-row scores. F17 and F18 results are not replaced.
- Depends on: F17.

**F30. Complete classical bar as the second stage on our candidates (~45m) Priority 56** `[no-history]`
- Phase: Experiments
- Platform: CPU, simulator results from F29
- Purpose: an advantage claim needs the complete bar, including the order-matched twin. Without that twin, a quantum model was credited with an advantage that the twin dissolved (0.758 against 0.968; EDB: fourier-wall-incomplete-bar-manufactures-advantage).
- Design: the F27 bar members (logistic regression, GAM, GA2M, HGB, JOINT) are fitted as second stages. They use the same validation candidates, the same eight inputs, out-of-fold thresholds and the F17 lift.
- Comparisons:
  - Primary, under the F18 rule unchanged: F29's tuned quantum minus the bar member chosen by out-of-fold validation PR-AUC, on test PR-AUC at both seeds.
  - Secondary, the paper's gate: the lower bound of quantum minus the largest bar PR-AUC on test is above 0.
  - Also: each bar member minus stage 1.
- Depends on: F29, F27.

**F31. Route and blend instead of replacing stage 1 (~60m) Priority 57** `[no-history]`
- Phase: Experiments
- Platform: CPU, simulator
- Design (Fourier Wall p. 11, Algorithm 2): a router sends rows to the specialist. The specialist re-ranks those rows only within a band of the stage-1 score, so global calibration is kept. Every other row keeps its stage-1 score.
- Two requirements are load-bearing (EDB: fourier-wall-route-and-blend-two-requirements):
  - the router's gate is independent of the specialist's features;
  - the specialist is the configuration that won its rows.
- It replaces F17's design, which gives every candidate a score above every non-candidate.
- Trigger: F28 returns "candidate", or F30 shows a specialist that beats the bar on its own rows. Otherwise it is not run, because blending a specialist that loses its rows cannot help (the paper's undertrained variant turned the blend negative, -0.043).
- Depends on: F28, F30.

### Experiments after F30 (team lead, 2026-12-02 evening, Sprint 2 Phase 5)

The team lead's words: "convert these to sprint cards (like in sprint planning), determine the order and execute them - I approve", and "also include this so I can run it on the qbraid system: F25". "These" are the follow-ups of the F27 to F30 report: fold the results into the write-up, a learned-coupling kernel, a narrower bandwidth grid, and the hardware block. Run order and task letters: `docs/sprints/SPRINT_2_PLAN.md`, "Added at Phase 5, evening: Tasks O to V". The write-up path to submission runs before the two new experiments, because the submission closes at 12:59 AM Eastern and neither experiment can change the write-up's conclusion.

**F25. Hardware kernel check on a qBraid QPU (~40m to build; the run is the team lead's) Priority 58**
- Phase: Experiments
- Platform: quantum device through qBraid, RUN BY THE TEAM LEAD. Claude never calls a device (Criterion H).
- Moved out of HOLD 2026-12-02: the team lead asked for a script to run on qBraid. The question is narrow: does a real device reproduce the tuned quantum kernel's values on a few payments, or does noise erase them?
- Points: the k = 4 seed-0 validation candidates with the highest stage-1 scores. No test row is read. Inputs are the F17 kernel inputs times F29's tuned scale 0.05. At scale 1 (F17), the mean off-diagonal value is 0.006, next to the fully depolarized value 1/256 = 0.0039, so hardware noise and signal could not be told apart.
- Circuits: one compute-uncompute circuit per pair, U(x_j)^dagger U(x_i) on 8 qubits (the F17 ZZ map, 2 repetitions), measuring the probability of all zeros. There are k(k-1)/2 = 6 off-diagonal circuits and k = 4 diagonal circuits, whose exact value is 1.0 (a direct noise measure). That makes **10 circuits at 1,000 shots each: 10 tasks and 10,000 shots**.
- Cost: the per-task and per-shot price depends on the device. It is NOT stated here, because it was not read from qBraid (unverified). The script prints the task and shot counts, and the team lead reads the device's price on qBraid before running. The run needs `--run` and the exact task and shot counts typed back; without them the script only builds and prints the circuits.
- Metric, on the 10 entries: the mean absolute deviation (MAD) of the hardware value from the exact statevector value. Also reported: the mean of the diagonal entries, and the Spearman rank agreement on the 6 off-diagonal entries.
- Rule: "signal survives" if the hardware MAD is below the MAD of the fully depolarized reference (1/256 for every entry). Otherwise "noise dominates".
- Falsifier, a check on the harness: the same script on the local noiseless Aer simulator (shots only) must give "signal survives" with MAD under 0.05, before any device run. If it does not, the circuits or the scoring are wrong.
- What it cannot show: an advantage. 8 qubits are classically simulable, and 4 points train no model. It measures whether today's hardware can reproduce this kernel at all.
- Writes `experiments/results/hardware_kernel_f25.json` through `write_result`, from the counts file the run saves.
- Depends on: F17, F29.

**F34. Shallower hardware kernel check, judged on the off-diagonal entries (~45m; the Garnet run needs the team lead's approval) Priority 58** `[no-history]`
- Phase: Experiments
- Platform: local Garnet noise model (`experiments/src/fake_garnet.py`) first; then, only with the team lead's approval, `aws:iqm:qpu:garnet` through qBraid.
- Why: decision D14 (Sprint 2, answered 1). The F25 rehearsal on IQM's Garnet noise model (`experiments/results/hardware_kernel_f25_fake_garnet.json`) passed the F25 rule only through its four diagonal circuits, which compile to depth 3. Its six off-diagonal entries read 0.003 to 0.017 against exact 0.076 to 0.714.
- Points: F25's, unchanged (`experiments/f25/points.json`: k = 4, scale 0.05, no test row).
- Circuits: F25's, with the F17 ZZ map at **1 repetition** instead of 2. The same 10 circuits (4 diagonal, 6 off-diagonal) at 1,000 shots each: 10 tasks and 10,000 shots.
- Exact values: the statevector fidelity of the 1-repetition map on the same inputs, computed in the scoring step.
- Metric, on the 6 off-diagonal entries only: the MAD of the measured value from the exact value. Also reported: the F25 metric on all 10 entries, the diagonal mean, the off-diagonal Spearman rank agreement, and the depth after transpiling.
- Rule: "signal survives" if the off-diagonal MAD is below the off-diagonal MAD of the fully depolarized reference (1/256 for every entry). Otherwise "noise dominates".
- Falsifier, a check on the harness: the local noiseless Aer run must give "signal survives" with an off-diagonal MAD under 0.05.
- Gate to the paid run: the Garnet run (10 tasks, 10,000 shots, 1,750 credits at the 2026-12-04 price) is asked for only if the Garnet-noise rehearsal of F34 gives "signal survives". If it does not, there is no paid run and the entry reports both rehearsals.
- What it cannot show: an advantage, as F25. A changed map at 1 repetition is a different kernel from the F29 tuned one; F34 tests whether hardware can reproduce kernel values, not the tuned model's.
- Writes `experiments/results/hardware_kernel_f34_<backend>.json` through `write_result`.
- Depends on: F25, Sprint 2 Task AC (the Garnet noise model).

**F32. Narrower bandwidth grid for the quantum kernel (~30m) Priority 59** `[no-history]`
- Phase: Experiments
- Platform: simulator (exact statevector)
- Purpose: F29 chose s = 0.05, the smallest value on its grid, at both seeds, so the best scale may be smaller.
- Grid: s in {0.005, 0.01, 0.02, 0.035, 0.05}, chosen per seed by out-of-fold validation PR-AUC, exactly as in F29. The F29 code, candidates and C are unchanged.
- Comparisons, under the F18 rule unchanged: the newly tuned quantum kernel minus F29's tuned RBF kernel, and minus F29's tuned quantum kernel, at both seeds, on both test sets.
- Expected: no change to the F30 conclusion, because the bar's best member beat tuned quantum by 0.013.
- Depends on: F29.

**F33. Learned-coupling kernel on the positive control (~60m) Priority 60** `[no-history]`
- Phase: Experiments
- Platform: simulator (numpy Trotter simulation, as in F27)
- Purpose: F27's Q1 drew its chain couplings at random and lost to its own zero-coupling ablation. The paper's dynamics-matched model learns its couplings. This card tests whether learning them recovers the edge the leaked oracle showed (0.895).
- Design: the six couplings J_k and the time t of the F27 Q1 feature map are fitted by kernel-target alignment on the training rows only (scipy L-BFGS-B, J in [0, 2], t in [0.5, 4]), starting from the seed-1 draw. Then the SVM C is chosen on validation, as in F27. The rows, splits and bar are F27's.
- Rule: F27's rule unchanged (gate g6: certify if the lower bound of AUC(Q) minus the best bar member is above 0, else refuse). Mechanism check: the learned kernel minus F27's Q1-off.
- Falsifier: if the learned couplings do not move toward the generator's (the mean absolute error of J does not fall below the seed-1 draw's), the fit is not finding the process, and a refusal says nothing about the edge.
- What it cannot show: hardware advantage. At 7 qubits this is an exact classical simulation.
- Depends on: F27.

### Write-up

**F19. Quantum advantage argument with cited evidence (~45m) Priority 60**
- Phase: Write-up
- Platform: docs
- The slide text for judging question 1: where the advantage could come from at scale, the conditions it needs, and what is not yet shown, each claim cited as `EDB: <id>` or to a committed result.
- Depends on: F16; F18 if its result exists.

**F20. Slide deck, 5 to 8 slides (~120m) Priority 62**
- Phase: Write-up
- Platform: docs
- Approach, quantum advantage (F19), real-world impact for high-value payments, research roadmap (F21), and the prototype and results. Format per the Discord instructions (F10). Every number traced to a committed result file.
- Depends on: F19, F21; the submission instructions (Sprint 1 Task A item A3, which the team lead posts before submission) for the format.

**F21. Research roadmap: develop, validate, scale (~30m) Priority 64**
- Phase: Write-up
- Platform: docs
- Judging question 3: staged milestones, the validation each stage needs (real labeled data, a hardware run, a scale test), and what would stop the approach.
- Depends on: F16.

**F22. Judge-facing README and run instructions (~45m) Priority 70**
- Phase: Write-up
- Platform: docs
- A README section a judge reads first: what the prototype does, how to run it from a clean clone in a few commands, where the results and slides are, and a note that the sprint-process files are tooling.
- Depends on: F17.

**F23. Pre-share repository review (~30m) Priority 72**
- Phase: Write-up
- Platform: docs
- Before the repository is shared: the confidentiality scan over all tracked files, the outward-readability check on the README and slides, and a check that no team-lead `0*` file or private note is tracked.
- This prevents sharing a private file with outside judges.
- Depends on: F22, F20.

### Finalize

**F24. Submit, share and tag the submission (~30m) Priority 80**
- Phase: Finalize
- Platform: docs
- Per the Discord instructions: submit the slides, give the judges read access to this repository, record the submitted file hashes, and add a protected tag for the submitted commit to `block_frozen_history_rewrite.py`. Sharing and submitting are outward-facing: each step waits for the team lead's go-ahead.
- Depends on: F23; the submission instructions (A3).
- **Status (team lead, 2026-12-08): not submitting.** No hashes or tag are recorded; F5 and F26, whose triggers depend on a submission, stay on HOLD.

### HOLD Items (trigger not reached yet)

**F26. Quantum Developer Day presentation (~unknown) Priority HOLD**
- Phase: External
- Platform: docs
- Trigger: the entry wins; the presentation is on December 7.

**F5. Submitted-document and frozen-protocol edit hooks (~45m) Priority HOLD**
- Phase: Foundations
- Platform: N/A
- Port `block_unapproved_submission_edit.py` (Class 4) and `block_reactive_amendment.py` (frozen protocol, single-use token) with this repository's guarded paths, plus their tests, and register them in `.claude/settings.json` only after the files exist.
- Trigger: the first submitted document (F24).

**F9. Document tooling for page-limited deliverables (~60m) Priority HOLD**
- Phase: Write-up
- Platform: docs
- Port `render_pdf.py`, `render_all.py`, `check-page-limits.py`, `page-fill-report.py` and ADR-0012's toolchain decision.
- Trigger re-read 2026-11-30: the deliverable is a 5 to 8 slide deck, not a page-limited PDF, so only a slide-count check may be needed, inside F20. Stays HOLD unless the Discord instructions add a page-limited document.
