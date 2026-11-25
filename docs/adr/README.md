# Architecture Decision Records

**Purpose**: Record engineering decisions for this repository so they survive context loss across sessions and reviewers can audit why things are the way they are.
**Audience**: Claude Code sessions; the team lead; eventual challenge reviewers.
**Last Updated**: 2026-11-24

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

Candidates to adopt from hsbc-qfraud-phase2 when this project reaches them (read the source first; adopt as new ADRs, never by reference): ADR-0001 preregistration freeze governance, ADR-0003 dataset provenance and storage, ADR-0005 leakage enforcement in code paths, ADR-0006 feature recipe registry, ADR-0007 training discipline (checkpointed, resumable), ADR-0008 single results store, ADR-0009 one metrics implementation, ADR-0010 splits and seeds provider.
