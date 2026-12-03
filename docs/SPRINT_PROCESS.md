# Sprint Process (one-page overlay)

**Provenance.** Adapted 2026-11-24 from hsbc-qfraud-phase2, which adapted it from spamfilter-multi. Sprint, F#, IMP, i# and PR numbers in rationale notes across the sprint docs refer to the hsbc-qfraud-phase2 history unless they say otherwise. This repository restarts at Sprint 1.

The full sprint execution doc set is authoritative: **SPRINT_EXECUTION_WORKFLOW.md** (phases 1-8), **SPRINT_CHECKLIST.md** (per-boundary single-pager), **SPRINT_STOPPING_CRITERIA.md**, **SPRINT_RETROSPECTIVE.md** (16x4 protocol), **SPRINT_PLANNING.md**, **BACKLOG_REFINEMENT.md** (two passes + presentation format), **ALL_SPRINTS_MASTER_PLAN.md** (backlog + history). This page keeps only the always-loaded essentials.

## Branch and push model

```
main      (stable; team lead merges develop -> main during Phase 8)
  ^
develop   (integration + repository default; every sprint PR targets it)
  ^
feature/YYYYMMDD_Sprint_N   (one branch per sprint; DRAFT PR from creation; ready only at Phase 7.7)
```

**Pushes are automatic, in every phase** (team lead, 2026-11-29, Sprint 1). After a commit on the sprint branch, run the pre-push gate (`select_proofs.py --tests`, `docs/ENVIRONMENT.md`) and push. Do not ask first, and do not wait to be asked. `SPRINT_EXECUTION_WORKFLOW.md` rule 1 already puts pushes within standing approval inside the auto-advance window; this extends it to the phases before and after the window. It does not cover merges, `gh pr ready` before 7.7, force pushes, or pushes to `main` or `develop`. (In Sprint 1 Phase 1, a session held five commits locally because it read "push only when asked" into the rules, which never said that.)

**Merges are team-lead-only, at every level**: Claude never merges any PR -- feature to develop included. Claude's responsibility ends at ready-for-review plus notification; the team lead merges and says when done.

**Carry-forward (workflow 6.6):** on PR-merge notification, create the next sprint branch FROM the just-merged branch's head, never from develop; commit post-merge work there; never stash; recovery is cherry-pick. Sprint branches are never deleted. (ADR-0001; hook-enforced.)

Remote: `kimmeyh/qbraid2026illicithkimmey` (https://github.com/kimmeyh/qbraid2026illicithkimmey), private, created 2026-11-24. If it is ever made public, every push, PR and comment is published from then on.

## The window and the override

Auto-advance (no permission-asking) runs from Phase 3.7 plan approval to the start of Phase 5 team-lead validation. **Criterion H overrides it always: every metered quantum hardware run (or any run that spends limited credits) stops for explicit approval with call count and expected cost stated.** Which devices and credits are metered for this challenge is TBD and is recorded in `docs/ENVIRONMENT.md` when known.

**CI is checked at exactly two points, and NEITHER blocks the sprint** (`scripts/check_ci_status.py`): ~5 minutes after the draft PR exists (3.3.2), and on the final HEAD before `gh pr ready` (7.0). A red check at either point is handed to a background agent and the sprint continues. The close-out hook is the backstop, blocking the completion claim if CI is not green by 7.7 -- so nothing ships red, and nothing waits. A failure seen ONLY on CI is Criterion 4, not the "single test failure" Criterion 10 says to fix and move past.

## Decision classes (never covered by sprint approval)

1. Frozen-protocol amendments (once a preregistration or protocol is frozen: gates, budgets, splits, arms, statistics).
2. Evidence-claim changes (beyond-tag promotion, headline reframing, unprotocoled comparisons).
3. Scope changes (de-scoping/deferring approved work).
4. Submitted-document changes (once the challenge has submitted documents: approval BEFORE the edit).
Surface with the template phrasing; wait.

## Standing rules

- `--no-verify` is banned; the pre-commit confidentiality hook stays active.
- Repo-root `CHECKLIST.md` is the challenge deliverable ledger, reconciled at every sprint close; ALL_SPRINTS_MASTER_PLAN.md is the sprint-scoping view.
- Every reported number originates in a committed results file with an evidence tag.
- Team-lead `0*` working files at repo root: commit neutrally, never read.

## Sprint calendar

| Sprint | Dates | Theme |
|---|---|---|
| 1 | 2026-11-24 to 2026-11-30 | Entry, Data and Split (F10, F1, F2, F11, F12, F14) |
| 2 (planned) | 2026-12-01 | Classical baseline (F15; F12 and F14 done in Sprint 1) |
| 3 (planned) | 2026-12-01 | Quantum approach ADR, simulator prototype, benchmark (F16, F17, F18) |
| 4 (planned) | 2026-12-02 | Advantage argument, slide deck, roadmap (F19, F20, F21) |
| 5 (planned) | 2026-12-02 | Judge README, pre-share review, submit (F22, F23, F24) |

Planned rows follow D8 option 2 (SPRINT_1_DECISIONS.md); each sprint's own Phase 1 refinement confirms its scope.

Challenge deadlines (from `docs/challenge/challenge_page.txt`; the master plan's "Challenge facts" hold the full list):
- Submission: **December 2, 2026, 11:59 PM CT** (December 3, 12:59 AM Eastern). Extended by one day (team lead, 2026-12-03): due **December 3, 2026, 11:59 PM CT** (December 4, 12:59 AM Eastern); the Discord notice was not read by Claude. Slides and a working prototype in a private GitHub repository shared with the judges; instructions are posted in the qBraid Discord (F10).
- Quantum Developer Day, where the winning team presents: December 7, 2026.

Keep this table reconciled with ALL_SPRINTS_MASTER_PLAN.md at every sprint close; the master plan wins on scope, this table only mirrors it.
