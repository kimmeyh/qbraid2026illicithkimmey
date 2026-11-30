# Changelog

**Policy.** An entry is written in the SAME commit as the change it describes. `.githooks/pre-commit` blocks a commit that changes code (`*.py`, `scripts/`, `.claude/hooks/`, `.githooks/`) without changing this file. Phase 8.1.1 of `docs/SPRINT_EXECUTION_WORKFLOW.md` reconciles it against git history every delivery cycle, because a same-commit policy lapsed silently for eight days in hsbc-qfraud-phase2. Newest first. US English.

## 2026-11-30

- Sprint 1 Task E (F12, F6 part 1, #6): new `experiments/src/provenance.py`, ported from hsbc-qfraud-phase2 and cut to `record`, `new_run_id`, `write_result` and `problems` (resumable runs stay in F6 part 2). Every result carries generator, commit, clean-tree flag, seeds, library versions (from `experiments/requirements.txt`), UTC time and run id; `write_result` refuses a scored result (`test_metrics`) without integer tp, fp, tn, fn per operating point, another run's file without a stated reason, a copied run id and a malformed one. New `test_provenance.py`: one test per required field and per refusal, each proven red.

- Sprint 1 Task D (F11, #5): the IBM AML HI-Small files (transactions, accounts, patterns) downloaded with the Kaggle CLI into `data/raw/ibm_aml/`, ignored by a new `data/raw/*` rule written and checked before the download (`data/processed/*` too, for F14). New tracked `data/MANIFEST.md`: source, license (CDLA-Sharing-1.0, from the Kaggle metadata), paper, sizes and SHA-256. New `test_data_manifest.py` checks each file's size and hash where the data is present, with a red proof, and skips with the reason where it is absent. Test inventory regenerated.

- PR 8 review (CI): the diff-coverage gate failed `2675da4` on one untested refusal, `scripts/confidentiality_scan.py`'s UNREADABLE block from the #1 fix. New `test_an_unreadable_file_blocks` (a directory path raises OSError on Windows and Linux), with its red proof.

- Sprint 1 Task C (F2, #4): `experiments/requirements.txt` holds the four test packages and numpy, pandas, pyarrow and networkx, each with a Python 3.14 wheel and a floor at the version installed and tested. Both CI jobs install from it, with the pip cache keyed on it; `docs/ENVIRONMENT.md` says so.

- Sprint 1 Phase 1 backlog refinement: the master plan's challenge facts are filled from `docs/challenge/challenge_page.txt` (Challenge 3, Northern Trust; due December 2, 11:59 PM CT; a 5 to 8 slide deck and a prototype in a private repository). The backlog is reordered for the deadline, with new items F10 to F26; F6 is split (F12 is its first part), and the F9 trigger is re-read against the slide-deck deliverable.
- New `docs/slides/OUTLINE_DRAFT.md`: what the entry tries to show, the evidence behind the framing, and draft bullets for seven slides, the starting draft for F19 to F21 (team lead, 2026-11-30).
- D8 answered option 2: Sprint 1 is F10, F1, F2, F11, F12 and F14. Draft `docs/sprints/SPRINT_1_PLAN.md` (200 minutes estimated from the cards), awaiting approval.

## 2026-11-29

- `docs/testing/F180_TEST_INVENTORY.md` generated with `scripts/test_inventory.py --local`, from one local junit report merged from the parallel non-proof run, the serial non-proof run and two proof runs. The CI columns stay blank until a CI full-job report exists. `test_test_inventory.py` needs the document.
- D5 option 1, with Python 3.14 (team lead): `.venv` made from `C:\Python314\python.exe`, with CI's four test packages. `docs/ENVIRONMENT.md` and `CLAUDE.md` name it as the interpreter. D7 (which Python version CI runs) recorded.
- D7 option 1: both CI jobs run Python 3.14, the venv's version.
- Pushes are automatic in every phase (team lead): `docs/SPRINT_PROCESS.md` "Branch and push model" and `CLAUDE.md` say so. The workflow's rule 1 already put pushes within standing approval inside the auto-advance window; nothing on pushes was left behind in the port.
- D6 option 2: the challenge notes file moved from the root to `docs/challenge/challenge_page.txt`, and master plan F1 cites it.

## 2026-11-28

- D4 option 1 executed: D2 groups B to E ported from hsbc-qfraud-phase2. Each ported test keeps its source cases; a change is marked `PORTED 2026-11-28` in the file, with the reason.
- B, tests for scripts already here: `test_agent_status` (the folder settings, empty here, are set per case; a new case shows the shipped settings report nothing), `test_confidentiality_scan` (the submitted-documents case scans `README.md` and `docs/EDB_PROPOSALS.md`), `test_env_check`, `test_suite_times`, `test_outlook_htm_to_md`, `test_outward_readability` (the vendor-package cases use a clean scratch document; no outward document exists yet), `test_us_english` (master plan F8; the file-count floor is 20, not 50), `test_hooklib`, `test_injection`.
- C, repository guards: `test_no_control_characters`, `test_no_em_dashes`, `test_no_proofs_under_xdist`, `test_no_duplicate_proofs`, `test_guard_discipline`, `test_troubleshooting_index` (the pre-flight patterns name document kinds; two index pointers fixed in `docs/TROUBLESHOOTING.md`), `test_changelog_currency` (reads this file's `## YYYY-MM-DD` headings), `test_sprint_documents`, `test_skip_conditions` (the retired hook-parity exemption removed; the scanner floor is 30, not 50).
- `test_sprint_documents` found that `.claude/sprint_status.json` named `docs/sprints/SPRINT_1_PLAN.md` as `plan_doc` before the plan exists (Phase 3 writes it). `plan_doc` set to null with `update_sprint_status.py`.
- D, pre-push chain (master plan F4): `.githooks/pre-push`, `scripts/check_pre_push.py`, `scripts/select_proofs.py` (`test_evidence_immutability.py` left out of `ALWAYS`, master plan F3), `scripts/refusal_coverage.py`, `scripts/test_inventory.py`, their tests, `test_ci_workflow` (its proof-marking cases read the new `experiments/src/proof_marking_sample.py`), and `.coveragerc`. CI's push job again measures coverage and ends with the diff-coverage refusal gate. The full job runs the non-proof tests, then `select_proofs.py --sample --run`. Both install the source's four test-package pins. `docs/ENVIRONMENT.md`, `docs/SPRINT_CHECKLIST.md` and `CLAUDE.md` describe the gate; `.gitignore` gains `/wip/` and `diff-cover.json`. `conftest.py` `SERIAL_FILES` gains the three ported files that were serial in the source.
- E: ADR-0003 to ADR-0013 ported as Proposed from hsbc-qfraud-phase2 ADR-0001, 0003, 0005 to 0010, 0012, 0014 and 0015. Each has a porting note (the source history is kept as evidence; files it names are hsbc-qfraud-phase2's or a master plan F item), ADR cross-references renumbered, and US spelling. ADR-0012 and ADR-0013 are reference copies of EvidenceBasedDB ADR-0004 and ADR-0005; their notes say EvidenceBasedDB is public now. Source ADR-0002 and ADR-0013 are not ported. `docs/adr/README.md` index updated.
- CI fix after the port: `cache: pip` removed from both jobs again (setup-python keys it on a requirements file, which does not exist yet), and the full job installs `coverage` and `diff-cover` as well, because its non-proof run includes `test_refusal_coverage.py`. D6 (the untracked challenge file, which blocks the pre-push gate) recorded.
- Master plan F4 and F8 pruned (shipped). D4 answer and D5 (where the diff-coverage packages are installed) recorded in `docs/sprints/SPRINT_1_DECISIONS.md`.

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
