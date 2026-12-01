# Sprint 1 Plan: Entry, Data and Split

**Sprint**: 1
**Branch**: `feature/20261124_Sprint_1`
**Scope**: D8 option 2 (team lead, 2026-11-30): F10, F1, F2, F11, F12, F14. Defined scope: nothing else is in this sprint (`docs/SPRINT_PLANNING.md` "Defined-scope rule").
**Status**: APPROVED by the team lead 2026-11-30 (Phase 3.7), "as amended"; executed; Manual Validation answered 2026-11-30.

## Objective

Confirm the entry can be submitted, then get the IBM AML data on disk with a traced manifest, a provenance-stamped results writer, and a committed time-based split, so Sprint 2 starts the classical baseline on data that is already profiled. The deadline is December 2, 11:59 PM CT (December 3, 12:59 AM Eastern).

## Card estimates and dependencies (recorded first)

| Task | Card | Owner | Est | Runtime | Depends on |
|---|---|---|---|---|---|
| A | F10 Entry eligibility, registration and submission instructions | Team lead (Claude records) | 20m | none | none |
| B | F1 Record the challenge facts in the ledger documents | Claude | 30m | none | A (submission instructions, credits) |
| C | F2 Requirements file and CI install from it | Claude | 30m | pip install about 2 to 5 min | none |
| D | F11 Get the IBM AML dataset and record it | Claude (team lead if Kaggle sign-in is needed) | 30m | download, size unverified (see risks) | none |
| E | F12 Minimum results provenance, F6 part 1 | Claude | 45m | none | C |
| F | F14 Data profile, split and leakage protocol | Claude | 45m | one HI-Small read and profile, about 1 to 5 min (row count measured at D) | C, D, E |

**Total, derived from the cards: 200 minutes estimated** (20 + 30 + 30 + 30 + 45 + 45). A runs in parallel with Claude's work; B waits on A. The critical path for Claude is C, then E, then F (120 minutes), with D beside C. The inherited hsbc-qfraud-phase2 rows for docs and tooling ran at about 0.5 to 0.7 of estimate (`docs/VELOCITY_LOG.md`), so the expected actual is about 100 to 140 minutes; F is `[no-history]` for this dataset.

Order of work: C, D (with A in parallel), E, B (once A reports), F.

## Tasks and acceptance criteria

### A. F10 Entry eligibility, registration and submission instructions (team lead)

Team-lead actions; Claude verifies and records, never executes them (`docs/SPRINT_PLANNING.md` card standards).

- [ ] The team lead states whether the lead entrant is an eligible startup (a legal entity, pre-seed to Series C). Recorded in `CHECKLIST.md` as yes or no with the date. If no, Claude stops and raises it as a decision: the entry cannot be submitted as planned.
- [ ] Discord registration done (the member form, and the team post with members and GitHub usernames): recorded with the date.
- [ ] The posted submission instructions are summarized in `CHECKLIST.md`: where and how the slides are submitted, the accepted format, and how the repository is shared with the judges.
- [ ] The qBraid credits opt-in choice is recorded (opted in or not). If opted in, F25 is re-read against its trigger at the next refinement.

### B. F1 Record the challenge facts in the ledger documents

- [ ] `CHECKLIST.md` lists the two deliverables (the 5 to 8 slide deck; the prototype in this private repository shared with the judges), the deadline, the three judging questions and the eligibility items, each as a checkbox with its status.
- [ ] `docs/SPRINT_PROCESS.md` "Sprint calendar" names the deadline in CT and Eastern and the planned Sprints 2 to 5 from D8.
- [ ] `docs/ENVIRONMENT.md` "Quantum providers and metered resources" records the credits choice from A and that every metered run stops for approval (Criterion H).
- [ ] `test_us_english.py`, `test_no_em_dashes.py` and `test_sprint_documents.py` pass.

### C. F2 Requirements file and CI install from it

- [ ] `experiments/requirements.txt` exists with the four test packages at CI's pins, plus the data libraries this sprint uses: `pandas`, `numpy`, `pyarrow` (Parquet for the split), and `networkx`. Gradient boosting and the quantum SDK are added by the cards that use them (F15, F16).
- [ ] A clean install into the Python 3.14 venv succeeds (`.venv\Scripts\python.exe -m pip install -r experiments/requirements.txt`), and each package imports. Each library has a 3.14 wheel or the card records the pin that has one.
- [ ] Both CI jobs install with `pip install -r experiments/requirements.txt`; the ruff install stays separate in the test job. `docs/ENVIRONMENT.md` shows the same command.
- [ ] `test_ci_workflow.py` passes.

### D. F11 Get the IBM AML dataset and record it

- [ ] The HI-Small files of the IBM Transactions for Anti-Money Laundering dataset are on disk under `data/raw/ibm_aml/`, and `git check-ignore` reports that path as ignored BEFORE the files are moved there (`CLAUDE.md`: write the rule at the destination first).
- [ ] `data/MANIFEST.md` (tracked) records for each file: source URL, license as stated at the source, download date, size in bytes and SHA-256.
- [ ] A test reads the manifest and, when the files are present, checks each SHA-256; when absent it skips with the reason (CI has no data). Proven red: a changed hash in the manifest fails it.
- [ ] If the download needs a Kaggle sign-in, the team lead downloads the files and Claude records them; Claude never reads `.env` or `kaggle.json`.

### E. F12 Minimum results provenance, F6 part 1

- [ ] `experiments/src/provenance.py` has `write_result(path, payload, *, generator, seeds)` that adds: generator, git commit, clean-tree flag, seeds, Python version, versions of the libraries in `experiments/requirements.txt`, and the UTC time.
- [ ] A result that holds a test score must carry confusion counts at its stated operating points; `write_result` refuses one that does not.
- [ ] One test per required field, in which only that field is missing, each proven red with `assert_can_fail` in the same commit (`docs/SPRINT_PLANNING.md`, Sprint 28 IMP-5). The refusal tests replace the write with a stub that fails at once.
- [ ] hsbc-qfraud-phase2's `provenance.py` is read first (through the scratchpad, read-only) and its field names are kept where they fit, so later ports line up.

### F. F14 Data profile, split and leakage protocol

- [ ] `docs/PROTOCOL_SPLIT.md` is committed BEFORE any model score exists. It fixes: a time-based train, validation and test split by transaction timestamp (boundaries stated as timestamps); the features excluded for leakage (account IDs, as the dataset authors did; EDB: altman-account-ids-excluded-leakage-guard); and the metrics Sprint 2 reports (minority-class F1 and PR-AUC on the test split).
- [ ] `experiments/src/profile_data.py` writes `experiments/results/data_profile.json` through `write_result`: row count, illicit count and rate, time span, payment formats and currencies, the laundering pattern types if the pattern file is present, and per split the row and illicit counts.
- [ ] Each split holds at least 1 illicit row per 1,000 of its rows or the protocol states why not; the split boundaries are reproducible from the protocol alone (a test recomputes them from the raw file when present and skips when absent).
- [ ] The profile's figures are cited in the protocol from the result file, never typed.

## Plan-to-branch-state verification (3.2.2.1)

Checked 2026-11-30 against branch head `33ed62a`:

- No `experiments/requirements.txt`, `experiments/src/provenance.py`, `experiments/src/profile_data.py`, `data/` or `docs/PROTOCOL_SPLIT.md` exists: nothing is already shipped.
- `.gitignore` already ignores `kaggle.json`; it has no data rule yet (D adds it before the download).
- The venv (Python 3.14.10) has no `pandas`, `numpy`, `pyarrow` or `networkx`; C installs them. Their 3.14 wheels are checked at install, not assumed.
- `test_ci_workflow.py` asserts no install line, so C's CI change needs no test edit there.
- `injection.assert_can_fail` exists (`experiments/src/injection.py`) for E's proofs.
- Premise falsifiers: the only threshold in this plan is F's illicit floor per split. No data is on disk yet, so it cannot be run on a reference now; the first run that shows whether it can fire is F's profile, and the plan records that here as required.
- Re-estimate after verification: none needed.

## Risks

- **Eligibility (A).** If the lead entrant is not an eligible startup, the entry cannot be submitted as planned. A is first so this is known before the deadline work.
- **Dataset access and size (D).** The download may need a Kaggle sign-in (a team-lead step), and the HI-Small size is unverified here; it is measured at D before F's runtime is trusted.
- **Python 3.14 wheels (C).** A library without a 3.14 wheel would force a pin or a version change; C records it.
- **Deadline.** Four sprints follow this one before December 2, 11:59 PM CT; each sprint's process overhead counts against that.
- **CI full job (not in scope).** The full job's 20-minute limit is unmeasured (F13, not selected). If it times out at 7.7, the close-out hook blocks the completion claim; it is raised then, not fixed in this sprint.

## Model assignments

All Claude tasks: this session's model (Opus). No subagents planned except the Phase 5 fresh-eyes review of `data_profile.json`.
