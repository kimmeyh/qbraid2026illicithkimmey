# ADR-0002: Secrets and credential handling

## Status

Accepted (adopted 2026-11-24 from hsbc-qfraud-phase2 ADR-0011, accepted there 2026-08-30)

## Date

2026-11-24

## Context

The project will touch several credentialed services: a quantum provider or platform (for example qBraid, with metered device access; TBD), dataset sources, GitHub (gh CLI), and the challenge portal. A leaked key is both a security and a budget incident (device time and credits are money). The employer-confidentiality constraint adds strings that must never appear in any commit.

## Decision

- Credentials NEVER live in the repository. Locations of record: OS user environment or OAuth caches in the user profile (gh keyring, provider config files in the user profile); project `.env` (gitignored) only for run-scoped variables, loaded via python-dotenv.
- `.gitignore` pins the credential file names (`.env`, `kaggle.json`, `credentials.json`, and any provider config file once known); the pre-commit hook hard-blocks staged `.env` files and content matching `.secrets-patterns.txt` (itself gitignored so patterns never enter history). A missing or empty patterns file blocks every commit, because an unscanned commit is not a clean one.
- Credential VALUES are never pasted into chat, logs, commit messages, or results files; scripts log key NAMES and presence booleans only.
- One credential system per service: legacy and new-style credentials must not coexist (hsbc-qfraud-phase2's Kaggle env-var-shadowing incident, where legacy `KAGGLE_USERNAME`/`KAGGLE_KEY` silently overrode the working OAuth cache, cost two failed download cycles).
- `scripts/confidentiality_scan.py` re-verifies all of this repository-wide before anything is sent outside or made public.

## Alternatives Considered

### Committed encrypted secrets (git-crypt or SOPS)
- **Description**: Store encrypted credentials in the repository.
- **Pros**: Reproducible environments from clone.
- **Cons**: Key management burden for a solo maintainer; encrypted blobs invite scrutiny if the repository is ever public; no need since only one machine runs the work.
- **Why Rejected**: Out-of-repo storage is simpler and strictly safer for this project's shape.

## Consequences

### Positive
- A snapshot of the repo at any commit contains zero credential material by construction, not by cleanup.
### Negative
- Fresh-environment setup requires manual credential provisioning (documented per service in `docs/ENVIRONMENT.md`).
### Neutral
- The hook's text patterns need occasional curation.

## Preregistration touchpoints

None; pure engineering.

## References

`.gitignore`; `.githooks/pre-commit`; `scripts/confidentiality_scan.py`; hsbc-qfraud-phase2 ADR-0011; spamfilter-multi ADR-0008 and ADR-0027; stopping Criterion H (hardware approvals).
