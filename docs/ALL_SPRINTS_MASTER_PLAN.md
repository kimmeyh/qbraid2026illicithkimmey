# All Sprints Master Plan

Structure adapted 2026-11-24 from hsbc-qfraud-phase2's ALL_SPRINTS_MASTER_PLAN.md (itself from spamfilter-multi). This document is IN THE REPOSITORY and persists across conversations. Read it before every sprint (Phase 1/2), update it after every sprint (Phase 7.7/8.2). This repository starts at Sprint 1; F# numbering starts at F1.

## Maintenance Guide

- **After each sprint (Phase 7.7 / 8.2)**: update "Last Completed Sprint"; add the sprint's row to "Past Sprint Summary" once its SUMMARY doc exists; prune shipped items from "Next Sprint Candidates" BY HAND (never with a script; `SPRINT_EXECUTION_WORKFLOW.md` 8.2); add retro Category-14 items with new F#s.
- **During Sprint N+1 planning (Phase 3.2.1)**: create `docs/sprints/SPRINT_N_SUMMARY.md` for the just-finished sprint and link it here.
- **IDs**: F# for all features/process/tech-debt items; next available number; never reuse. Next available: **F10**.
- **Estimates**: minutes/hours from recorded actuals (`docs/VELOCITY_LOG.md`, including its inherited rows); `[no-history]` where uncalibrated.
- Repo-root `CHECKLIST.md` is the LIVE deliverable ledger; this document is the sprint-scoping view over it. Keep them consistent; the checklist wins on deliverable truth, this file wins on sprint sequencing.

## Challenge facts (fill in at the first refinement; TBD until read from the challenge documents)

- Challenge: qBraid 2026 challenge (the "illicit" track, per the repository name). Exact title, sponsor and problem statement: TBD.
- Deadlines: TBD.
- Deliverables and page or format limits: TBD.
- Quantum hardware, simulators and credits available, and which are metered: TBD (Criterion H applies to every metered run).
- Datasets and their licenses: TBD.

## Past Sprint Summary

| Sprint | Summary doc | Status | Duration |
|---|---|---|---|

## Last Completed Sprint

None yet. Sprint 1 is in Phase 1 (Backlog Refinement).

## Next Sprint Candidates

### Foundations (process tooling carried from hsbc-qfraud-phase2, not yet ported)

**F1. Read the challenge documents and record the challenge facts (~45m) Priority 10**
- Phase: Foundations
- Platform: docs
- Fill "Challenge facts" above, the sprint calendar in `docs/SPRINT_PROCESS.md`, `CHECKLIST.md` deliverables, and the metered-resource section of `docs/ENVIRONMENT.md`.
- This enables every later estimate and Criterion H; it prevents planning against invented deadlines.
- Depends on: the team lead providing or pointing at the challenge documents.

**F2. Python environment and requirements file (~30m) Priority 12**
- Phase: Foundations
- Platform: N/A
- Create `.venv`, `experiments/requirements.txt` (pytest, pytest-xdist, then project libraries); update `docs/ENVIRONMENT.md` and CI to install from it.
- Depends on: F1 (library choices).

**F3. Evidence-immutability guard in the root conftest.py (~45m) Priority 30**
- Phase: Foundations
- Platform: N/A
- Port hsbc-qfraud-phase2's root `conftest.py` session guard (hashes committed evidence before and after every pytest session) and CI's clean-tree step, pointed at this repository's results folder.
- Trigger: the first committed result file. Prevents a test silently rewriting evidence.
- Depends on: a results-store decision (see F6).

**F4. Pre-push gate and proof selection (~90m) Priority 40**
- Phase: Foundations
- Platform: N/A
- Port `.githooks/pre-push`, `scripts/check_pre_push.py`, `scripts/select_proofs.py` (with its `ALWAYS` list rewritten for this repository), `scripts/refusal_coverage.py` and `scripts/test_inventory.py` as one unit (the gate has no override, so a partial port refuses every push).
- Trigger: the suite takes more than a few minutes, so per-change test selection pays.
- Depends on: F2.

**F6. Results store, provenance and outcome records (~120m) Priority 50**
- Phase: Foundations
- Platform: N/A
- Decide (ADR) the results store and port the patterns from hsbc-qfraud-phase2: `provenance.write_result`/`provenance.start` (generator, commit, clean-tree flag, seeds, versions, resumable runs), `outcome_record.py` (confusion counts and per-row score hashes), `device_store.py` (never resend a metered call), and their required-block tests.
- Depends on: F1, F2.

**F7. Learning documents and their guard (~60m) Priority 60**
- Phase: Foundations
- Platform: docs
- Create `docs/learning/` with the three reader-level documents (laymen, ML expert, QC expert) in the hsbc-qfraud-phase2 format, and port `test_learning_docs.py`. The team lead confirmed on 2026-11-25 that this challenge uses EvidenceBasedDB; `scripts/edb_query.py`, `scripts/verify_claim.py` and `docs/EDB_PROPOSALS.md` were ported that day (SPRINT_1_DECISIONS D2 group A), so only the learning documents and their guard remain.
- Depends on: F1.

**F8. US English guard (~20m) Priority 70**
- Phase: Foundations
- Platform: docs
- Port `test_us_english.py` (the list `scripts/us_english_fix.py` applies), exempting submitted documents once they exist.

### HOLD Items (trigger not reached yet)

**F5. Submitted-document and frozen-protocol edit hooks (~45m) Priority HOLD**
- Phase: Foundations
- Platform: N/A
- Port `block_unapproved_submission_edit.py` (Class 4) and `block_reactive_amendment.py` (frozen protocol, single-use token) with this repository's guarded paths, plus their tests, and register them in `.claude/settings.json` only after the files exist.
- Trigger: the first submitted document, or a frozen preregistration. Until then they have nothing to guard.

**F9. Document tooling for page-limited deliverables (~60m) Priority HOLD**
- Phase: Write-up
- Platform: docs
- Port `render_pdf.py`, `render_all.py`, `check-page-limits.py`, `page-fill-report.py` and ADR-0012's toolchain decision if the challenge has page-limited PDF deliverables.
- Trigger: F1 shows a page-limited deliverable.
