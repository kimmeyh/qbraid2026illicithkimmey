# All Sprints Master Plan

Structure adapted 2026-11-24 from hsbc-qfraud-phase2's ALL_SPRINTS_MASTER_PLAN.md (itself from spamfilter-multi). This document is IN THE REPOSITORY and persists across conversations. Read it before every sprint (Phase 1/2), update it after every sprint (Phase 7.7/8.2). This repository starts at Sprint 1; F# numbering starts at F1.

## Maintenance Guide

- **After each sprint (Phase 7.7 / 8.2)**: update "Last Completed Sprint"; add the sprint's row to "Past Sprint Summary" once its SUMMARY doc exists; prune shipped items from "Next Sprint Candidates" BY HAND (never with a script; `SPRINT_EXECUTION_WORKFLOW.md` 8.2); add retro Category-14 items with new F#s.
- **During Sprint N+1 planning (Phase 3.2.1)**: create `docs/sprints/SPRINT_N_SUMMARY.md` for the just-finished sprint and link it here.
- **IDs**: F# for all features/process/tech-debt items; next available number; never reuse. Next available: **F27**.
- **Estimates**: minutes/hours from recorded actuals (`docs/VELOCITY_LOG.md`, including its inherited rows); `[no-history]` where uncalibrated.
- Repo-root `CHECKLIST.md` is the LIVE deliverable ledger; this document is the sprint-scoping view over it. Keep them consistent; the checklist wins on deliverable truth, this file wins on sprint sequencing.

## Challenge facts (from `docs/challenge/challenge_page.txt`, read at the Sprint 1 refinement, 2026-11-30)

- Challenge: 2026 Quantum Applications Hackathon (qBraid, the National Quantum Algorithm Center and the Polsky Center), Challenge 3, partner Northern Trust: "Detecting illicit money movement in high-value payments". Propose an idea that demonstrates potential quantum advantage for detecting payment fraud and money laundering, where such events are extremely rare. Hybrid approaches, where a quantum part augments a classical transaction-monitoring pipeline, are welcome. The page frames detection as a graph problem (fan-out, fan-in, cycles, rapid layering) with extreme class imbalance and incomplete labels.
- Deadline: submissions are due **December 2, 11:59 PM CT** (December 3, 12:59 AM Eastern). Submission instructions are posted in the qBraid Discord (not read yet; F10). The winner presents at Quantum Developer Day on December 7.
- Deliverables: (1) a 5 to 8 slide presentation that proposes the approach, justifies the potential quantum advantage over classical methods, and sets out a research roadmap (develop, validate, scale); (2) an application prototype in a private GitHub repository, shared with the judges. Benchmarking results are welcome but not required.
- Judging: three questions: plausible quantum advantage approach; meaningful real-world impact; realistic roadmap.
- Eligibility: quantum startups from pre-seed through Series C; the submitting startup must be a legal entity and is the lead entrant. Teams register on the qBraid Discord (#hackathon-registration, a form per member, one team post with members and GitHub usernames). One challenge per team. Status for this entry: unverified (F10).
- Quantum resources: teams can opt in to qBraid licenses and credits for QPUs, GPUs and CPUs; any tools are allowed. This entry opts in (team lead, 2026-11-30; `docs/ENVIRONMENT.md`); the credit amount is not known yet. Criterion H applies to every metered run.
- Dataset: IBM Transactions for Anti-Money Laundering (AML), the synthetic AMLworld data of Altman et al. 2023 (EDB: altman-2024-realistic-synthetic-financial-transactions-anti). The page says datasets and references are illustrative; others are allowed. License: CDLA-Sharing-1.0, as the Kaggle metadata states it (`data/MANIFEST.md`, F11).
- Page references: Altman et al. 2023; Grossi et al. 2022 (EDB: grossi-2022-mixed-quantum-classical-method-fraud); Herman et al. 2023 (EDB: herman-2023-quantum-computing-finance).

## Past Sprint Summary

| Sprint | Summary doc | Status | Duration |
|---|---|---|---|

## Last Completed Sprint

**Sprint 1, Entry, Data and Split** (F10, F1, F2, F11, F12, F14), PR #8, retrospective 2026-12-01 (`docs/sprints/SPRINT_1_RETROSPECTIVE.md`). Merge is the team lead's action. The summary doc is created at Sprint 2 planning (3.2.1); shipped cards are pruned from the list below at 8.2.

## Tracked, not scheduled (Sprint 1 retrospective)

Option e, "skip for this sprint, but track it, in case it recurs" (team lead, 2026-12-01). If one recurs, it comes back to a retrospective with the new occurrence as evidence. Full items: `docs/sprints/SPRINT_1_RETROSPECTIVE.md`.

- i1. Run the diff-coverage refusal check in the local pre-push gate (3 occurrences in Sprint 1).
- i2. A missing hook file is named instead of blocking every tool silently (1, drive loss).
- i3. The Stop hook holds back a reply that has no generated footer (2).
- i4. A task timer is started before the task's work (1, R3).
- i5. Push at task boundaries, not after every fix (11 gate runs in Sprint 1).
- i6. Repository-relative paths in committed documents (2 Copilot findings, PR 8). F23's pre-share review does not check for local paths today.

Sprint 2 scope (Sprint 1 retrospective i7): decided at Sprint 2 backlog refinement. Options recorded there: F15 and F16 together, F15 alone, or F15, F16 and F21.

## Next Sprint Candidates

**Sprint 1 selection** (D8 option 2, team lead, 2026-11-30): F10, F1, F2, F11, F12, F14. Plan: `docs/sprints/SPRINT_1_PLAN.md`.

Refined 2026-11-30 (Sprint 1 Phase 1). The deadline (December 2, 11:59 PM CT) reorders everything: items that produce the two deliverables come first, and process items that guard evidence come only where a deliverable needs them. Estimates use the inherited hsbc-qfraud-phase2 rows in `docs/VELOCITY_LOG.md` (docs and tooling ran at about 0.5 to 0.7 of estimate there); the experiment cards are `[no-history]` for this dataset.

### Foundations

**F10. Entry eligibility, registration and submission instructions (~20m) Priority 10**
- Phase: Foundations
- Platform: docs
- Team-lead actions: confirm the lead entrant is an eligible startup (a legal entity, pre-seed to Series C); register on the qBraid Discord (#hackathon-registration form, then the team post with members and GitHub usernames); read the posted submission instructions; get the judges' GitHub accounts or the sharing method; decide whether to opt in to qBraid credits. Claude records the answers in `CHECKLIST.md` and the facts above.
- This prevents building an entry that cannot be submitted. Eligibility is the one fact that can end the entry.
- Depends on: the team lead (Discord access).

**F1. Record the challenge facts in the ledger documents (~30m) Priority 12**
- Phase: Foundations
- Platform: docs
- The facts above were read at the Sprint 1 refinement. Remaining: `CHECKLIST.md` deliverables and eligibility items, the sprint calendar to the deadline in `docs/SPRINT_PROCESS.md`, and the metered-resource section of `docs/ENVIRONMENT.md`.
- This enables every later estimate and Criterion H.
- Depends on: F10 for the submission instructions and credits.

**F2. Requirements file and CI install from it (~30m) Priority 14**
- Phase: Foundations
- Platform: N/A
- The venv exists (Python 3.14, Sprint 1 D5). Create `experiments/requirements.txt` with the test packages and the project libraries (data, gradient boosting, a graph library, and the quantum SDK chosen at F16, added there), and switch both CI jobs and `docs/ENVIRONMENT.md` to install from it.
- This prevents a CI run and a local run using different libraries.
- Depends on: none for the first libraries; F16 adds the quantum SDK.

**F11. Get the IBM AML dataset and record it (~30m) Priority 16**
- Phase: Foundations
- Platform: dataset (IBM Transactions for AML)
- Download the smallest high-illicit file set first (HI-Small) into a gitignored data folder; record its source URL, license, file sizes and SHA-256 in a committed manifest. The download may need a Kaggle account (team-lead action if so; Claude never reads `.env`).
- This enables every experiment; the manifest prevents a result that no one can trace to its input.
- Depends on: none.

**F12. Minimum results provenance, F6 part 1 (~45m) Priority 20**
- Phase: Foundations
- Platform: N/A
- A small `write_result` that stamps every result file with generator, git commit, clean-tree flag, seeds and library versions, and records confusion counts at the stated operating points, with one test per required field, each proven red. The rest of F6 stays below.
- This is the standing rule "every reported number originates in a committed results file"; without it the slides cannot cite a number.
- Depends on: F2.

**F13. Measure CI's full-job time and fit the limit (~30m) Priority 30**
- Phase: Foundations
- Platform: N/A
- The full job's 20-minute limit is not measured here, and locally the 35 proofs took about 96 minutes on a loaded machine. Measure it on the first ready-for-review run (or a `workflow_dispatch` run), then raise the limit or narrow the selection, with the measured time in the commit.
- This prevents a red CI at Phase 7.7 that blocks the close-out on a timeout, not a defect.
- Depends on: a draft PR (Sprint 1 Phase 3).

**F3. Evidence-immutability guard in the root conftest.py (~45m) Priority 90**
- Phase: Foundations
- Platform: N/A
- Port hsbc-qfraud-phase2's root `conftest.py` session guard (hashes committed evidence before and after every pytest session) and CI's clean-tree step, pointed at this repository's results folder.
- Trigger: the first committed result file (F15). Prevents a test silently rewriting evidence. Lower than the deliverables because CI's clean-tree step already catches the same defect at push time.
- Depends on: F12.

**F6. Results store, provenance and outcome records, part 2 (~75m) Priority 100**
- Phase: Foundations
- Platform: N/A
- After F12: the results-store ADR, resumable runs (`provenance.start`), per-row score hashes (`outcome_record.py`), `device_store.py` (never resend a metered call), and their required-block tests, ported from hsbc-qfraud-phase2.
- `device_store.py` moves up to the front of the queue if F25 (a metered hardware run) leaves HOLD.
- Depends on: F12.

**F7. Learning documents and their guard (~60m) Priority 110**
- Phase: Foundations
- Platform: docs
- Create `docs/learning/` with the three reader-level documents (laymen, ML expert, QC expert) in the hsbc-qfraud-phase2 format, and port `test_learning_docs.py`. EvidenceBasedDB tools were ported 2026-11-25 (SPRINT_1_DECISIONS D2 group A), so only the documents and their guard remain.
- Not a deliverable; F19 and F20 reuse the same evidence.
- Depends on: F1.

### Experiments

**F14. Data profile, split and leakage protocol (~45m) Priority 40**
- Phase: Experiments
- Platform: dataset (IBM AML, HI-Small)
- Profile row count, illicit rate, time span and the laundering pattern types; fix a temporal train, validation and test split; exclude account IDs from the features, as the dataset authors did (EDB: altman-account-ids-excluded-leakage-guard). Commit the protocol before any score is seen.
- This prevents a leaked or tuned-on-test score reaching the slides.
- Depends on: F11, F2.

**F15. Classical baseline with graph features (~90m) Priority 42**
- Phase: Experiments
- Platform: dataset (IBM AML, HI-Small)
- Graph features (fan-in, fan-out, degree, simple cycles, time-windowed counts) plus a gradient-boosted classifier; report minority-class F1 and PR-AUC on the F14 test split. The dataset paper's best HI-Small minority F1 was 63.23 (GFP+XGBoost; EDB: altman-baseline-f1-far-below-perfect-no-ceiling), which places this baseline. Reuse hsbc-qfraud-phase2's baseline harness where it fits (read on request).
- This is the classical pipeline the quantum part augments; the challenge's "hybrid" framing needs it.
- Before the first scored result is written: `provenance.write_result` refuses a scored result that lacks confusion counts at both operating points (0.5 and the validation-chosen threshold) on both test sets (full test and test without the tail), as `docs/PROTOCOL_SPLIT.md` section 4 requires; one test per missing point and set, each proven red. (Sprint 1 PR 8 review: today's check is narrower.)
- Depends on: F14, F12.

**F16. Quantum approach decision, ADR (~45m) Priority 44**
- Phase: Experiments
- Platform: docs
- Compare the challenge's three lanes against the evidence and choose one: (a) a quantum classifier for rare events; (b) a quantum generative model that adds scarce positives; (c) quantum optimization that finds suspicious subgraph patterns. Evidence to weigh: a quantum kernel blended with classical baselines on a public fraud benchmark gave no complementary signal (EDB: qubit-lab-baf-fraud-no-complementary-signal); quantum feature selection gave a small accuracy gain and equal AUC on an under-sampled subset (EDB: fraud-qsvm-feature-selection-vs-classical-features); an end-to-end advantage for finance ML is unproven (EDB: herman-end-to-end-quantum-advantage-for-finance-unproven). Name the SDK and simulator.
- The judges score a plausible advantage argument, so the choice drives the slides more than the score does.
- Depends on: F14 (the problem sizes the data allows).

**F17. Quantum component prototype on a simulator (~120m) Priority 50** `[no-history]`
- Phase: Experiments
- Platform: simulator (named at F16)
- Build the F16 component at a size a simulator runs in minutes, wired into the F15 pipeline as the hybrid; a working, runnable prototype is a required deliverable. Timebox 120 minutes; at the timebox, ship the smallest working version.
- Depends on: F16, F15.

**F18. Hybrid against classical benchmark (~60m) Priority 52** `[no-history]`
- Phase: Experiments
- Platform: simulator, dataset
- The same split, seeds and operating points for F15 and F17; confusion counts at the stated operating points and an interval for the difference. Benchmarks are optional for the judges, so a null result is reported as one, not hidden.
- Depends on: F17, F12.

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
- Depends on: F19, F21, F10.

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
- Depends on: F23, F10.

### HOLD Items (trigger not reached yet)

**F25. Hardware run on a qBraid QPU (~unknown) Priority HOLD**
- Phase: Experiments
- Platform: quantum device (via qBraid credits)
- One small, approved block of the F17 component on hardware, with call count and expected cost stated before the run (Criterion H).
- Trigger: the team lead opts in to qBraid credits (F10; done, opted in 2026-11-30) and F18 shows a result worth a hardware check.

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
