# Architecture Decision Records

**Purpose**: Record engineering decisions for this repository so they survive context loss across sessions and reviewers can audit why things are the way they are.
**Audience**: Claude Code sessions; the team lead; eventual challenge reviewers.
**Last Updated**: 2026-11-28

Adopted from the hsbc-qfraud-phase2 ADR system (itself from spamfilter-multi) with one addition carried over: every ADR carries a **Preregistration touchpoints** section. If this project freezes a preregistration or protocol, it governs all methodology; ADRs record engineering decisions around it and may never restate or alter it. Until then, write "None" in that section.

## Conventions

- Sequential 4-digit numbering; file naming `NNNN-short-title.md`, lowercase, hyphens.
- Status lifecycle: Proposed -> Accepted -> Deprecated or Superseded by ADR-NNNN.
- **Immutability**: once Accepted, an ADR is never edited; a changed decision gets a new superseding ADR. (Sibling of the preregistration's amendment-only rule.)
- Dates exact where known, `~` prefix for estimates.
- New ADRs add a row to the index below and are committed with the related changes.
- Template: `template.md` in this directory.
- An ADR adopted from another repository says so in its Status line and names the source ADR.

## Index

| ADR | Title | Status | Date |
|---|---|---|---|
| [0001](0001-branch-and-carry-forward-model.md) | Branch and carry-forward model for sprint work (from hsbc-qfraud-phase2 ADR-0004) | Accepted | 2026-11-24 |
| [0002](0002-secrets-and-credential-handling.md) | Secrets and credential handling (from hsbc-qfraud-phase2 ADR-0011) | Accepted | 2026-11-24 |
| [0003](0003-preregistration-freeze-governance.md) | Preregistration freeze governance and amendment mechanics (from hsbc-qfraud-phase2 ADR-0001) | Proposed | 2026-11-28 |
| [0004](0004-dataset-provenance-and-storage.md) | Dataset acquisition, storage, and provenance handling (from hsbc-qfraud-phase2 ADR-0003) | Proposed | 2026-11-28 |
| [0005](0005-leakage-enforcement.md) | Leakage enforcement lives in code paths, not review vigilance (from hsbc-qfraud-phase2 ADR-0005) | Proposed | 2026-11-28 |
| [0006](0006-feature-recipe-registry.md) | Feature recipes are named, hashed, and recorded per row (from hsbc-qfraud-phase2 ADR-0006) | Proposed | 2026-11-28 |
| [0007](0007-training-discipline.md) | Training discipline: checkpointed stages, atomic rows, resumable by construction (from hsbc-qfraud-phase2 ADR-0007) | Proposed | 2026-11-28 |
| [0008](0008-results-store.md) | Single results.json store, append-only rows, schema-complete at write (from hsbc-qfraud-phase2 ADR-0008) | Superseded by ADR-0015 | 2026-11-28 |
| [0009](0009-metrics-single-implementation.md) | One metrics implementation, known-answer tested, used by every arm (from hsbc-qfraud-phase2 ADR-0009) | Proposed | 2026-11-28 |
| [0010](0010-splits-and-seeds-provider.md) | Splits and seeds come from one provider; seed lists are constants (from hsbc-qfraud-phase2 ADR-0010) | Proposed | 2026-11-28 |
| [0011](0011-pdf-rendering-toolchain.md) | PDF rendering toolchain (from hsbc-qfraud-phase2 ADR-0012) | Proposed | 2026-11-28 |
| [0012](0012-fact-database.md) | Evidence Based DB: storage, schema and repository boundary (from hsbc-qfraud-phase2 ADR-0014; live copy EvidenceBasedDB ADR-0004) | Proposed | 2026-11-28 |
| [0013](0013-reference-library.md) | Reference-paper library with retrieval (from hsbc-qfraud-phase2 ADR-0015; live copy EvidenceBasedDB ADR-0005) | Proposed | 2026-11-28 |
| [0014](0014-quantum-approach.md) | Quantum approach: a quantum-kernel second stage that re-scores the baseline's alerts (F16) | Accepted | 2026-12-01 |
| [0015](0015-results-one-file-per-result.md) | One file per result, written through write_result, with outcomes and provenance (F6; supersedes 0008) | Accepted | 2026-12-02 |

ADR-0003 to ADR-0013 were ported on 2026-11-28 (SPRINT_1_DECISIONS D2 group E, D4). Each is **Proposed** here, not adopted, until this challenge's code implements it. Each opens with a porting note: the rationale and every file, commit and sprint it names are hsbc-qfraud-phase2's, kept as the evidence for the rule. When one is adopted, write a new Accepted ADR that supersedes it with this repository's paths, rather than editing it (the immutability rule above applies once Accepted). ADR-0012 and ADR-0013 are reference copies: the live decisions are in EvidenceBasedDB, and changes go there through `docs/EDB_PROPOSALS.md`.

Not ported: hsbc-qfraud-phase2 ADR-0002 (CVQBoost proxy as structural control) and ADR-0013 (QFE twin design). Both are specific to that study's arms.
