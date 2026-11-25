# ADR-0001: Branch and carry-forward model for sprint work

## Status

Accepted (adopted 2026-11-24 from hsbc-qfraud-phase2 ADR-0004, accepted there 2026-08-30; carried over by the team lead's direction to reuse that repository's sprint process)

## Date

2026-11-24

## Context

The project runs the sprint process adapted from hsbc-qfraud-phase2 (itself from spamfilter-multi), across many AI sessions, with a solo team lead holding release authority. Process decisions evaporate fastest in exactly this setup; the source repositories' experience (spamfilter-multi ADR-0015, hsbc-qfraud-phase2 ADR-0004) shows that writing the branch policy down is what keeps an AI-assisted workflow safe.

## Decision

- Three tiers: `main` (stable; team-lead-only merges from develop), `develop` (integration, repository default; all PRs target it), `feature/YYYYMMDD_Sprint_N` (one per sprint).
- One DRAFT PR per sprint, created when the plan is drafted, kept draft through the retrospective, marked ready at exactly one point (workflow Phase 7.7). Draft status suppresses per-commit Copilot review noise.
- Carry-forward: on PR-merge notification, the next sprint branch is created FROM the just-merged branch's head, never from develop; post-merge work commits there. Stash is banned; recovery is cherry-pick. Both clauses are hook-enforced (`.claude/hooks/block_carry_forward_stash.py`, `.claude/hooks/block_branch_from_develop.py`).
- Sprint branches are never deleted.
- Once a protocol is frozen, its frozen files change only with an amendment line, on any branch.
- Scope is DEFINED, never additive: the team lead's selection list is the complete sprint scope (SPRINT_PLANNING.md defined-scope rule).
- Team-lead-owned tasks blocked at sprint close carry per stopping Criterion 2 without holding the sprint.

## Alternatives Considered

### Trunk-based development (commit to main)
- **Description**: Commit directly to main.
- **Pros**: Less ceremony for a solo project.
- **Cons**: No integration buffer, no PR surface for Copilot review, no draft/ready lifecycle, diverges from the team lead's established practice.
- **Why Rejected**: The team lead's proven model transfers wholesale and its guard rails caught real mistakes in both source repositories.

## Consequences

### Positive
- Every sprint has an auditable PR trail; nothing strands on merged branches.
### Negative
- Solo-project ceremony overhead, accepted deliberately for auditability.
### Neutral
- The repository is private (2026-11-24); if a public reproducibility package is needed, it is decided separately.

## Preregistration touchpoints

None directly. If a preregistration is frozen later, its freeze procedure interacts with the "frozen files" clause above.

## References

`docs/SPRINT_PROCESS.md`; `docs/SPRINT_EXECUTION_WORKFLOW.md` 3.3.1 and 6.6; `docs/SPRINT_PLANNING.md` defined-scope rule; hsbc-qfraud-phase2 ADR-0004; spamfilter-multi ADR-0015.
