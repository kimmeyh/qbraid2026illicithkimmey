# ADR-0015: One file per result, written through write_result, with outcomes and provenance

## Status

Accepted (team lead, 2026-12-01, Sprint 2 D3 option 1). Supersedes ADR-0008 for this repository.

## Date

2026-12-02

## Context

ADR-0008 (ported from hsbc-qfraud-phase2, Proposed here) is one append-only `results.json` for every result row. This repository already wrote its results one file each through `experiments/src/provenance.py`'s `write_result`: `experiments/results/data_profile.json` (Sprint 1), and in Sprint 2 the baseline, the hybrid at two seeds and the benchmark. The protocol, the tests and the slide text cite those files by path. The team lead chose the per-file shape in Sprint 2 D3, before the scored results were written, so they would not move later.

## Decision

- Each result is one JSON file under `experiments/results/`, written only through `provenance.write_result`, which:
  - adds the provenance block (generator, its commit, whether the generator file matched that commit, seeds, library versions, run id, write time);
  - refuses a scored result (`test_metrics`) without integer confusion counts at both operating points on both test sets (`docs/PROTOCOL_SPLIT.md` section 4);
  - refuses to replace another run's result unless the call states why, and records the reason and the replaced run's id;
  - lets a stopped run resume into its own file (`provenance.start`, `run_id_for`), recording the number of resumes and any later commit.
- A scored result records its per-row scores as `per_row_scores` (path, SHA-256, row count; `experiments/src/outcome_record.py`), or, when it only scores files other results wrote, names their hashes in `sources`. The score files themselves are gitignored under `data/processed/`.
- `experiments/src/test_outcome_record.py` checks every committed result for these blocks and for a stale score hash, without rewriting any result.
- The root `conftest.py` fails a test session that changes any file under `experiments/results/` (master plan F3).
- A metered device response is stored under `experiments/results/device_store/` before it is read, and a job is never resent (`experiments/src/device_store.py`).

## Alternatives Considered

### ADR-0008 as ported: one append-only results.json
- **Description**: every result is a row in one file, schema-checked at write.
- **Pros**: one place to query; it served hsbc-qfraud-phase2's hundreds of rows across many runs.
- **Cons**: moving `data_profile.json` and changing `write_result`, `profile_data.py`, the protocol and their tests (about 30 more minutes, 5 more files), and it had to land before the first scored result.
- **Why Rejected**: this entry has a handful of results before its deadline, and per-file results were already cited (Sprint 2 D3).

## Consequences

### Positive
- Each cited result has a stable path; no result moves.
- The provenance, outcome and immutability checks apply to every file the same way.

### Negative
- No single file to query across results; a reader opens each file. Acceptable at this count.
- The per-row score files are local only (gitignored), so the stale-hash check runs only where they exist.

## References

- Sprint 2 D3: `docs/sprints/SPRINT_2_DECISIONS.md`.
- ADR-0008: `docs/adr/0008-results-store.md` (superseded here).
- Master plan F6, F3, F25: `docs/ALL_SPRINTS_MASTER_PLAN.md`.
