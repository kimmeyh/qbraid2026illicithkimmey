# Sprint 2 Decisions

Each decision is written here in full before it is shown. A decision shown again is pasted from this file unchanged. Facts that change after asking go in a dated "Changed since asked" note below the original. The answer is recorded under the entry.

## D1. Sprint 2 scope (2026-12-01)

**What.** Refinement Pass 2 (Phase 8.4) for Sprint 2. This is Sprint 1 retrospective item i7, which the team lead deferred to this refinement. The backlog is in `docs/ALL_SPRINTS_MASTER_PLAN.md` "Next Sprint Candidates" (refined 2026-12-01). The calendar (`docs/SPRINT_PROCESS.md`) plans Sprint 2 = F15 and Sprint 3 = F16, F17, F18.

**Why it matters.** The deadline is December 2, 11:59 PM CT (December 3, 12:59 AM Eastern), about 37 hours after this was written. The cards left before submission (F15 to F24) total 635 estimated minutes. Sprint 1 took about 6.5 hours of wall clock for 200 estimated minutes, so at the same rate they need about 20 hours. F16 (the quantum approach ADR) needs no result from F15, and three later cards wait on it: F17 (the prototype), F19 (the advantage argument) and F21 (the roadmap). Taking F16 in Sprint 2 lets that path start one sprint sooner. Taking F15 alone keeps Sprint 2 shortest, but the quantum choice then waits a sprint.

**Options.**

1. Sprint 2 = F15 and F16 (about 155 minutes estimated: F15 110, F16 45). F16 runs while F15's feature runs compute. Proposed calendar after this, decided at each refinement: Sprint 3 = F17, F18, F21; Sprint 4 = F19, F20, F22; Sprint 5 = F23, F24. Kind: Prevention (the deliverables do not all land on the last day). Cost: about 155 minutes estimated; files: `experiments/src/` (baseline and provenance), one ADR, the Sprint 2 plan.
2. Sprint 2 = F15 only (about 110 minutes estimated). The calendar stays as planned: Sprint 3 = F16, F17, F18. Kind: Workaround (keeps the planned order and accepts that the quantum choice, the prototype and the slides bunch nearer the deadline). Cost: about 110 minutes estimated; files: `experiments/src/` and the Sprint 2 plan.
3. Sprint 2 = F15, F16 and F21 (about 185 minutes estimated). The roadmap content (judging question 3) exists after Sprint 2. Kind: Prevention. Cost: about 185 minutes estimated, over the 1 to 2 hour sprint target; files: as option 1 plus one roadmap document.

**Recommendation.** Option 1. F16 does not wait on F15, so the two can run together, and it unblocks three later cards. Option 3 adds F21 for 30 more minutes, but it takes Sprint 2 further over the time target. F21 fits in Sprint 3 beside F17, which is timeboxed.

**Answer.** Pending.
