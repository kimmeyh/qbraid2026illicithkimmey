# Changelog

**Policy.** An entry is written in the SAME commit as the change it describes. `.githooks/pre-commit` blocks a commit that changes code (`*.py`, `scripts/`, `.claude/hooks/`, `.githooks/`) without changing this file. Phase 8.1.1 of `docs/SPRINT_EXECUTION_WORKFLOW.md` reconciles it against git history every delivery cycle, because a same-commit policy lapsed silently for eight days in hsbc-qfraud-phase2. Newest first. US English.

## 2026-11-25

- D1 option 1 executed (nested clone's `.git` moved to the root); D3 option 1 executed (seed commit on `main`, `develop` created and set as the default branch); Sprint 1 branch `feature/20261124_Sprint_1` cut from `develop`.
- Security review of the seed commit, finding 1 (#1): `block_cross_repo_write.py` now blocks any write that runs after a `cd`, `pushd` or `Set-Location` into a forbidden repository, up to the next directory change. Seven new guard cases (4 BLOCK, 3 ALLOW); the pre-fix hook allows the 4 BLOCK cases, so they can fail. A script's own writes stay out of reach; the hook documents this as a known limit.
- Security review finding 2 (#1): `scripts/confidentiality_scan.py` decodes UTF-16 only on a BOM or a UTF-16 NUL pattern; otherwise strict UTF-8, then cp1252, then latin-1. The pre-fix scanner reported 0 HIGH on a BOM-less UTF-16 file holding an API key. New `test_confidentiality_decode.py`.
- EvidenceBasedDB tools ported (D2 group A; master plan F7): `scripts/edb_query.py` (read-only store reader, unchanged except a provenance note) and `scripts/verify_claim.py` (the HSBC-only `QPU_RECONCILIATION.md` dropped from its authoritative list), with `test_edb_query.py` (the live-store probe no longer searches an HSBC record) and a rewritten `test_verify_claim.py` (the source tests asserted HSBC records; each case is rebuilt in a fixture git repository). New `docs/EDB_PROPOSALS.md` (the hand-over pattern, empty, with a public-repository check).

## 2026-11-24

- Repository set up from the team lead's hsbc-qfraud-phase2 sprint process, at Sprint 1 Phase 1 (Backlog Refinement).
- Carried over, adapted only where a reference was false here: `CLAUDE.md`; the sprint docs (`SPRINT_PROCESS`, `SPRINT_CHECKLIST`, `SPRINT_EXECUTION_WORKFLOW`, `SPRINT_STOPPING_CRITERIA`, `SPRINT_PLANNING`, `SPRINT_RETROSPECTIVE`, `BACKLOG_REFINEMENT`); `QUALITY_STANDARDS`, `TESTING_STRATEGY`, `STATISTICAL_REVIEW_CHECKLIST`, `TROUBLESHOOTING`, `WINDOWS_POWERSHELL_GUIDE`, `ENVIRONMENT`, `VELOCITY_LOG` (with the inherited rows as calibration); ADR-0001 (branch model, from ADR-0004) and ADR-0002 (secrets, from ADR-0011); the agent prompts; the Claude Code hooks and settings; the git `pre-commit` and `commit-msg` hooks; the process scripts and their tests; the sprint card template, Copilot review instructions and CI workflow.
- New: `docs/ALL_SPRINTS_MASTER_PLAN.md` skeleton with F1-F9 (the HSBC items not yet ported, each with its trigger), `CHECKLIST.md`, `README.md`, `.claude/sprint_status.json` at Sprint 1.
- `CLAUDE.md` gains a "Shell and file editing" section: never a heredoc or here-string to create a file, use the Write tool; Edit for changes (team lead, 2026-11-24).
- All text files normalized to LF, and `.gitattributes` gains `eol=lf` rules for `*.md`, `*.yml`, `*.json` and `*.ini`. Edits on Windows had saved some files as CRLF, and `test_agent_prompts.py` reads the prompts as LF.
- `.gitignore` gains `.claude/settings.local.json` (the source repository ignored it only through a global ignore file).
- `scripts/confidentiality_scan.py` names generic `*_TOKEN`, `*_API_KEY`, `*_SECRET` and `*_API_URL` variables in place of the source's vendor-specific names.
- CI `full` job runs every proof test, because `select_proofs.py` is not ported yet (master plan F4). Its 20-minute limit is not yet measured on a runner. Locally the 8 proof tests took 68 minutes serially on a loaded machine, so the first ready-for-review push may time out.
- `docs/sprints/SPRINT_1_DECISIONS.md` created with D1 (how to make this folder a git repository).
