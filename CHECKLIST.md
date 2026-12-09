# Challenge Deliverable Ledger

**Purpose**: The live ledger of what the challenge requires and its status. Reconciled at every sprint close (`docs/SPRINT_CHECKLIST.md` Phase 7). `docs/ALL_SPRINTS_MASTER_PLAN.md` is the sprint-scoping view over it; this file wins on deliverable truth.
**Audience**: The team lead; Claude Code sessions.
**Last Updated**: 2026-11-30 (Sprint 1 Task B, F1; the challenge facts are from `docs/challenge/challenge_page.txt`)

Challenge: 2026 Quantum Applications Hackathon (qBraid, NQAC, Polsky Center), Challenge 3 (partner: Northern Trust), "Detecting illicit money movement in high-value payments".

## Deadline

- [ ] Submit by **December 3, 2026, 11:59 PM CT** (December 4, 12:59 AM Eastern), after the one-day extension (team lead, 2026-12-03; originally December 2). Submission instructions are posted in the qBraid Discord; the team lead posts them here before submission (Task A item A3, deferred by the team lead 2026-11-30).

## Deliverables

- [ ] **Slide deck, 5 to 8 slides** that (a) proposes an application approach to the selected problem, (b) justifies why a quantum or quantum-AI hybrid approach offers potential advantage over classical methods, and (c) sets out a research roadmap: how the approach will be developed, validated and scaled. Draft outline: `docs/slides/OUTLINE_DRAFT.md`. Cards: F19, F20, F21. Format: PENDING the Discord instructions (A3, before submission). Status 2026-12-02: 8 slides ready (`docs/slides/DECK.md`); submission steps in `docs/SUBMISSION.md`.
- [ ] **Application prototype in a private GitHub repository**, shared with the judges. This repository is PUBLIC (`gh repo view`, 2026-12-04), so anyone, the judges included, can read it; whether that meets the "private" wording is the team lead's call. Cards: F15, F17, F22. Sharing method: PENDING the Discord instructions (A3, before submission). Status 2026-12-03: ready on `feature/20261201_Sprint_2` (README "For judges"). The judges read `main`: the team lead merges PR #18 into `develop`, then `develop` into `main` (D8 answer).
- [x] Benchmarking results that show application performance: optional ("welcome but not required"). Card: F18. Done 2026-12-02: F18 and F27 to F33 in `experiments/results/`.

## Judging questions (each deliverable is checked against all three)

- [ ] Quantum advantage: a plausible approach to show how quantum would have an advantage over classical methods for this problem.
- [ ] Real-world impact: how the approach would have a meaningful impact on the real-world problem.
- [ ] Realistic roadmap: a realistic roadmap for assessing the approach.

## Eligibility and submission requirements

- [x] The lead entrant is a quantum startup, pre-seed through Series C, and a legal entity. Team partners (academia, students, other companies) are allowed. Confirmed by the team lead 2026-11-30 (Task A, F10).
- [x] Every team member registered on the qBraid Discord (#hackathon-registration, private form per member). Done, team lead 2026-11-30.
- [x] One person posted the team: name, members and GitHub usernames. Done, team lead 2026-11-30.
- [ ] One challenge only, one proposal: Challenge 3.
- [ ] The judges can view the solution for grading; the team keeps its IP.
- [x] qBraid credits: OPT IN (team lead 2026-11-30, Task A); recorded in `docs/ENVIRONMENT.md` "Quantum providers and metered resources".

## Data

- [x] IBM Transactions for AML, HI-Small, downloaded and traced in `data/MANIFEST.md` (license CDLA-Sharing-1.0). Sprint 1 Task D, F11.
