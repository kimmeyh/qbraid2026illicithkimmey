# Sprint 1 Summary: Entry, Data and Split

**Sprint**: 1 | **Dates**: 2026-11-24 to 2026-12-01
**Branch**: `feature/20261124_Sprint_1`
**PR**: #8 to `develop`, merged 2026-12-01. Released to `main` by PR #9.
**Issues**: #1 (seed security review), #2-#7 (Tasks A-F)
**Cards**: F10, F1, F2, F11, F12, F14
**Metered seconds**: **0**. No quantum resource was used.

Sources: `SPRINT_1_PLAN.md`, `SPRINT_1_VALIDATION.md`, `SPRINT_1_DECISIONS.md`, `SPRINT_1_RETROSPECTIVE.md`, git history `6c1c293..c75add8`, PR #8. Written at Sprint 2 planning (3.2.1). The master plan is not a source.

## The objective, and where it stands

**Confirm the entry can be submitted, then get the IBM AML data on disk with a traced manifest, a provenance-stamped results writer, and a committed time-based split.** Done.

- The lead entrant is eligible, the team is registered, and the entry opts in to qBraid credits (Task A, team lead). The submission instructions (A3) are deferred by the team lead to before submission.
- The HI-Small data (5,078,345 rows, 5,177 illicit) is on disk, traced by SHA-256 in `data/MANIFEST.md`.
- The split protocol (`docs/PROTOCOL_SPLIT.md`) was committed before any model score. It found a test tail: from 2022-09-11 the generator's background activity has stopped, and 1,108 rows (655 illicit, all ACH) hold 36% of test positives. Test is also scored without the tail (`experiments/results/data_profile.json`).

## What was delivered

- **Task A (F10, #2)**: eligibility, registration and the credits opt-in, recorded in `CHECKLIST.md`.
- **Task B (F1, #3)**: the challenge facts in `CHECKLIST.md`, the sprint calendar and `docs/ENVIRONMENT.md`.
- **Task C (F2, #4)**: `experiments/requirements.txt`; both CI jobs install from it.
- **Task D (F11, #5)**: the dataset, its manifest and a hash test.
- **Task E (F12, #6)**: `provenance.write_result`, which stamps generator, commit, clean-tree flag, seeds and library versions, and refuses a scored result without confusion counts.
- **Task F (F14, #7)**: `profile_data.py`, the 60-20-20 temporal split, `feature_columns`, the profile result and the protocol.
- **Seed work (#1)**: the port of the process, hooks and tests from hsbc-qfraud-phase2, and two fail-open paths closed in the ported guards.

## What the reviews found

- **Fresh-eyes review of the profile (Phase 5)**: a wrong causal claim and the test tail, fixed before the profile was committed.
- **CI's diff-coverage gate**: untested refusals, twice (`83dbe40`, `4fa463e`).
- **PR #8**: pr-review-toolkit (four findings, all fixed in `e72ecf9`, including the parsed `ts` column passing `feature_columns`) and Copilot (four: one fixed, one that did not reproduce and was pinned by two guard cases, two declined as retrospective item i6).
- **CI**: green on `c75add8`; the full job green on `7b85c92`.

## Decisions

- **Before and at planning**: D1-D8 (`SPRINT_1_DECISIONS.md`); D8 option 2 set the scope.
- **At Manual Validation**: "a1. yes a2. done a3. will post at a later time, before submission a4. opt in a5. ok a6. ok".
- **At the retrospective**: "i1. e i2. e i3. e i4. e i5. e i6. e i7. will decide at backlog refinement i8. a". i1-i6 are tracked in the master plan; i8 applied; i7 became Sprint 2 D1.

## Effort

The five timed tasks were estimated at 180 minutes (B 30, C 30, D 30, E 45, F 45); A (20) is the team lead's and untimed. Their recorded active minutes total 126 (0.70 of estimate); F ran 1.38 of its estimate. The review tasks R, R2 and R3 recorded 3, 4 and 2 minutes; R3's figure is wrong (timer started after the work, about 40 minutes reconstructed). Wall clock was about 6.5 hours against the 1 to 2 hour target, most of it pre-push gate runs. Rows are in `docs/VELOCITY_LOG.md`.

## Next sprint readiness

Sprint 2 runs on `feature/20261201_Sprint_2`, cut from the Sprint 1 branch (6.6). Its scope is the team lead's selection (Sprint 2 D1). The deadline is December 2, 11:59 PM CT.
