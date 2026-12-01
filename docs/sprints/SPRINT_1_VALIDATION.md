# Sprint 1 Manual Validation

**Sprint**: 1, "Entry, Data and Split" (plan: `docs/sprints/SPRINT_1_PLAN.md`; PR #8, draft)
**Written**: 2026-11-30, at the Phase 5 handover. This file is the durable copy; the same items were listed on screen.

## Your actions

1. **Task A (F10), eligibility.** State whether the lead entrant is an eligible startup: a legal entity, pre-seed through Series C. Answer `A1. yes` or `A1. no`. If no, the entry cannot be submitted as planned and Claude raises it as a decision.
2. **Task A, Discord registration.** Register every team member (#hackathon-registration form) and post the team (name, members, GitHub usernames). Answer `A2. done` with the date, or `A2. not yet`.
3. **Task A, submission instructions.** Paste the posted submission instructions from the qBraid Discord, or summarize: where and how the slides are submitted, the accepted format, and how the repository is shared with the judges.
4. **Task A, qBraid credits.** Answer `A4. opt in` or `A4. no opt in`.
5. **Judge the split protocol.** Open `D:\Data\Harold\github\qbraid2026illicithkimmey\docs\PROTOCOL_SPLIT.md`. It fixes the rules every later score follows. Confirm it, or name a change. The rules most worth your judgment, each fixed before any score:
   - The split copies the dataset authors' 60-20-20 temporal split, so the Sprint 2 baseline can be placed against their published 63.23 F1.
   - Every model is also scored on test without the post-2022-09-10 tail (36% of test's positives sit in 1,108 near-empty, ACH-only rows).
   - Bank IDs stay in as features (the authors excluded only account IDs), and every baseline is also scored without them.
6. **Spot-check the data manifest.** Open `D:\Data\Harold\github\qbraid2026illicithkimmey\data\MANIFEST.md`. Confirm the source and the license (CDLA-Sharing-1.0) are acceptable for a judged entry.

## Answers (team lead, 2026-11-30)

`a1. yes a2. done a3. will post at a later time, before submission a4. opt in a5. ok a6. ok`

- A1: the lead entrant is eligible. A2: registration and the team post are done.
- A3: deferred by the team lead; the submission instructions are posted before submission. `CHECKLIST.md` keeps the slide format and the judge-sharing method PENDING until then.
- A4: opt in to qBraid credits, recorded in `docs/ENVIRONMENT.md`. Criterion H still applies to every metered run.
- A5: the split protocol is confirmed as written. A6: the data source and license are confirmed.

## For information (no action needed)

### Acceptance criteria, walked line by line

- A (F10, #2): every item waits on your answers above (items 1 to 4). NOT DONE.
- B (F1, #3): `CHECKLIST.md` lists both deliverables, the deadline, the three judging questions and the eligibility items, each with a status: DONE (`9fd05fa`). `docs/SPRINT_PROCESS.md` calendar names the deadline in CT and Eastern and the planned Sprints 2 to 5: DONE. `docs/ENVIRONMENT.md` metered-resource section: DONE except the credits choice (PENDING item 4). `test_us_english`, `test_no_em_dashes`, `test_sprint_documents`: passed before the commit.
- C (F2, #4): `experiments/requirements.txt` with the test packages and numpy, pandas, pyarrow, networkx: DONE (`31295fe`). Clean install into the 3.14 venv from wheels only, each package imported: DONE. Both CI jobs install from it (plus a pip cache keyed on it): DONE; CI's install is shown by the PR's CI runs. `test_ci_workflow.py`: passed.
- D (F11, #5): files under `data/raw/ibm_aml/`, the `data/raw/*` rule written and `git check-ignore` run BEFORE the download: DONE (`e12053a`). `data/MANIFEST.md` with source, license, date, bytes and SHA-256: DONE; the bytes match Kaggle's listing, and the fresh-eyes reviewer re-hashed all three files. `test_data_manifest.py` with its red proof: DONE. No `.env` or Kaggle credential file was read: the Kaggle CLI read its own credentials.
- E (F12, #6): `write_result` adds generator, commit, clean-tree flag, seeds, Python and library versions, UTC time and run id: DONE (`43e0018`). Deviation from the plan's signature: it keeps the source's `write_result(path, doc, generator, seeds, run_id, replace=None)`, with the run id that guards against overwriting another run, so the later F6 port lines up. A scored result without confusion counts is refused: DONE. One test per required field and per refusal, each proven red: DONE (19 passed, the proof included). The hsbc-qfraud-phase2 module was read first, read-only: DONE.
- F (F14, #7): `docs/PROTOCOL_SPLIT.md` committed before any model score (no model exists yet): DONE (`2bc000d`). `profile_data.py` writes `data_profile.json` through `write_result` from a clean commit (`2f983b3`): DONE. Each split at least 1 illicit row per 1,000, or the protocol says why: train is 0.754; the protocol states the measured causes (section 5). The boundaries reproduce from the raw file in a test: DONE. Every figure in the protocol is cited by key path from the result: DONE.

- Task results: C (F2) requirements file and CI install; D (F11) HI-Small downloaded with the Kaggle CLI, traced by SHA-256; E (F12) provenance writer; F (F14) profile and protocol. B (F1) is done except the items that wait on your Task A answers.
- The fresh-eyes review of the profile (30 observations) found the protocol's first explanation of train's low illicit rate wrong, and found the test tail. Both were fixed before the protocol was committed, and the reviewer's independent recompute matched every count.
- Two defects found by checking the profile before trusting it, both fixed before anything was recorded: the pattern reader missed 3 of 8 laundering types; the raw timestamp was listed as a feature.
- CI was red twice, both times on the diff-coverage refusal gate, which fails a changed refusal line no test runs:
  - On `2675da4`: one refusal from the #1 fix (the scanner's unreadable file). Fixed in `83dbe40`.
  - On `9fd05fa`: three refusals added this sprint (two in `provenance.py`, one in `profile_data.py`). Fixed in `4fa463e`, each proven red. The per-term rule asked for them in the commits that added them; this goes to the retrospective.
  - Both were fixed inline, not by a background agent, because an agent would have shared this working tree.
- CI's first full-job run took about 3.5 minutes, 37 proofs included, against its 20-minute limit. This answers most of F13 (not in this sprint); the next refinement can close or shrink it.
- Local Phase 5 suite: 603 passed, 2 skipped (parallel); 131 passed (serial).
- Actual minutes per task: C 19, D 11, E 26, F 62, CI fixes 3 and 4; B paused at Task A. The F estimate was 45; its fresh-eyes rework took the difference.
