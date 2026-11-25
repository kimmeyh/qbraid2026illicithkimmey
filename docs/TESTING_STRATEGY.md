# Testing Strategy

**Purpose**: What gets tested, how, and why, for the experiment pipeline.
**Audience**: Claude Code sessions; reviewers auditing the statistics.
**Last Updated**: 2026-11-24 (adapted from hsbc-qfraud-phase2, which adapted it from spamfilter-multi; sprint numbers and module names in the worked examples are that repository's)

The product here is EVIDENCE, so tests exist to make numbers trustworthy, not to cover UI surface.

## The known-answer principle

Every statistical or numerical routine is tested against an INDEPENDENT reference, never against itself. Worked examples from hsbc-qfraud-phase2:

- BCa bootstrap vs `scipy.stats.bootstrap`; Wilson intervals vs `statsmodels`.
- A custom QP solver vs `scipy.optimize` SLSQP on the identical Hamiltonian; projection routines against hand-computable cases.
- Problem sizes vs a closed form, itself verified against the provider library's source AND measured hardware runs.

A new metric or solver enters the codebase only WITH its known-answer test (amendment-gated once a protocol is frozen).

## Guards as tests

Failure modes found in research become raising guards with tests (in hsbc-qfraud-phase2: a minimum-size schedule guard, a constructed-attribute round-trip assert that caught a silently dropped keyword argument, a label-encoding contract). A guard that cannot fire in a test does not exist.

## Injection verification: prove the guard fails

**Mandatory for any test whose purpose is to fail** (Sprint 12 improvement 2). Write the guard, then BREAK the thing it guards and confirm it goes red. Restore, confirm green. `experiments/src/injection.py` provides `Mutation`, `injected()` and `assert_can_fail()` for exactly this.

This is not ceremony. Three guards were written in that Sprint 12 and injection-tested; ONE of them passed vacuously on first write. It searched for a marker phrase that the markdown wrapped across a line break, so the literal substring never matched and the assertion could not fail. It would have shipped as false assurance.

The other two caught real defects when injected. A guard that has never been seen to fail is a guard nobody has tested. The cost is two minutes per guard; the alternative is a suite that is green for reasons nobody has checked.

## Smoke before scale

Every campaign entry point has a `--smoke` mode (minutes, small stratified sample, reduced trials/seeds) run BEFORE the full launch in the same session -- the capability pre-flight rule from SPRINT_PLANNING.md applied to our own code. Smoke artifacts are deleted before real runs when they share checkpoint files.

## Leakage controls as executable tests

A shuffled-label positive control runs with each pipeline: test scores must collapse to the base rate, else the pipeline leaks. Loader row/label asserts run on every import path. Deduplication-before-split counts are recorded in the results metadata and checked at gate review. For graph or transaction data, check also that no edge, neighbor aggregate or time-step feature crosses the train/test boundary.

## What is deliberately not tested

One-shot documents and plots. Results stores are validated by schema-shaped construction plus the `STATISTICAL_REVIEW_CHECKLIST.md` walk at gate review, not by a test double. (Sprint tooling scripts ARE tested here: `experiments/src/test_*.py` cover the hooks, the status scripts and the git hooks.)

## Running

The interpreter differs per OS and is NOT discoverable from the environment; **docs/ENVIRONMENT.md** is the one place it is written down. A bare `python` is usually the wrong one, and the failure looks like a broken checkout rather than a wrong interpreter.

```
<venv interpreter> -m pytest experiments/src -q          # full suite
```
