# Proposed Changes to the Evidence Library, Found From This Repository

**Living list** | **Started**: 2026-11-25, Sprint 1 | Pattern carried over from hsbc-qfraud-phase2 (`docs/phase2/EDB_PROPOSALS.md` there, F147)

The evidence library is the team lead's EvidenceBasedDB repository and its database (`D:\Data\Harold\EvidenceBasedDB\store\evidence.db`). This challenge uses it. This repository never writes to it (CLAUDE.md standing rules; `.claude/hooks/block_cross_repo_write.py`). When work here finds a record that looks wrong, stale or missing, it is listed below for a session running **in that repository** to review, accept or reject under its own process. The team lead carries each item there as a prompt.

**Find records with** `python scripts/edb_query.py search <text>` (read-only: the store is opened `mode=ro` with `PRAGMA query_only = ON`). Cite a record as `EDB: <id>`. Before stating that a figure is wrong, run `python scripts/verify_claim.py <figure>` to see which files here have already spoken about it.

**EvidenceBasedDB is a PUBLIC repository** (checked with `gh repo view` on 2026-11-25), and this repository is private. Whatever a proposal carries into it is published. Before adding an item, check that it holds no credentials, private correspondence, commercial terms, unpublished challenge results the team lead has not cleared, or personal details. Point to the file here that owns a figure rather than restating the figure when in doubt.

## Item format

Each item has a stable ID (P1, P2, ...) and:

- **Record(s)**: the record id and its context, or "none" for a missing record, with the search terms used and the date searched.
- **Found**: what is wrong, stale, unscoped or missing, in one or two sentences.
- **Evidence**: the file in THIS repository that owns the fact, with its evidence tag (HW, SIM, PROJ or N/A).
- **Proposed**: the change, stated so a session there can act on it without asking.

Status values: **open** (not yet reviewed there), **accepted**, **rejected**. Only a session in that repository changes a status; a re-search here adds a dated note under the item and never edits it.

## Open

None yet.

## Reviewed

None yet.
