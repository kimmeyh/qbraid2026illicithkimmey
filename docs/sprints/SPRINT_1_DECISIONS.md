# Sprint 1 Decisions

Each decision is written here in full before it is shown. A decision shown again is pasted from this file unchanged. Facts that change after asking go in a dated "Changed since asked" note below the original. The answer is recorded under the entry.

## D1. How to make this folder a git repository (2026-11-24)

**What.** The folder `D:\Data\Harold\github\qbraid2026illicithkimmey` is not a git repository yet. It contains a nested folder, `qbraid2026illicithkimmey\qbraid2026illicithkimmey\`, which holds only a `.git` folder. That `.git` is a clone of the empty remote `https://github.com/kimmeyh/qbraid2026illicithkimmey` (branch `main`, no commits), created at 01:44. Who created it is unverified; no setup script or test creates it. While it exists, `git add -A` at the root fails ("does not have a commit checked out").

**Why it matters.** Seven ported tests (six in `test_ci_status.py`, one in `test_pre_commit_hook.py`) need a git repository and fail until one exists. They pass in a git-initialized scratch copy. The nested clone must be resolved before the first commit.

**Scope.** This decision covers the repository only. It does NOT include the first commit or the push. The pre-commit hook blocks every commit until the team lead copies `.secrets-patterns.txt` into the root (README step), so the commit and push are asked separately (D2) after D1 is answered and the file is in place.

**Options.**

1. Move the nested `.git` up to the root, then delete the empty nested folder. This keeps the clone's `origin` setting. Then run `git config core.hooksPath .githooks`. Kind: Prevention. Cost: about 1 minute, 1 folder moved, 1 folder deleted.
2. Delete the nested folder with its `.git`. Then run `git init -b main`, `git remote add origin https://github.com/kimmeyh/qbraid2026illicithkimmey.git` and `git config core.hooksPath .githooks`. Kind: Prevention. Cost: about 1 minute, 1 folder deleted.
3. Do nothing now. The team lead resolves the nested clone and runs the README activation steps. Kind: Workaround. Cost: 0 minutes for Claude.

**Recommendation.** Option 1. It ends in the same state as option 2 and keeps any setting already in the clone. Both delete a folder whose origin is unverified, so neither runs without an answer.

**Answer.** 1 (team lead, 2026-11-25). Done: the nested `.git` moved to the root, the empty folder deleted, `core.hooksPath` set to `.githooks`. `origin` is `https://github.com/kimmeyh/qbraid2026illicithkimmey.git`. `git check-ignore` confirms `.env`, `.secrets-patterns.txt` and `.claude/settings.local.json` are ignored.

## D2. What else to port from hsbc-qfraud-phase2 (2026-11-25)

**What.** The team lead asked whether more memories, architecture docs and tests applied. A triage of the source (173 test files, 15 ADRs, 27 memories) found that more applies. The team lead also confirmed that this challenge uses EvidenceBasedDB, so master plan F7 is no longer on hold.

**Why it matters.** The first port took only the tests for the copied hooks and scripts. Tests for six copied scripts, and the repository-wide guards (no em dashes, no control characters, proof discipline), were left out. Without the pre-push chain, CI runs every proof (68 minutes locally against a 20-minute limit). Without `edb_query.py`, a session has no read-only path into the EvidenceBasedDB store.

**Candidate set (all of option 1).**
- A. EvidenceBasedDB tools: `scripts/edb_query.py` and `scripts/verify_claim.py` with their tests, and an `EDB_PROPOSALS.md` pattern doc (changes wanted in EvidenceBasedDB are written here and handed over as a prompt).
- B. Tests for scripts already here: `test_agent_status`, `test_confidentiality_scan`, `test_env_check`, `test_suite_times`, `test_outlook_htm_to_md`, `test_outward_readability`, `test_us_english` (F8), `test_hooklib`, `test_injection`.
- C. Repository guards: `test_no_control_characters`, `test_no_em_dashes`, `test_no_proofs_under_xdist`, `test_no_duplicate_proofs`, `test_guard_discipline`, `test_troubleshooting_index`, `test_changelog_currency`, `test_sprint_documents`, `test_skip_conditions`.
- D. Pre-push chain (F4): `check_pre_push.py`, `select_proofs.py`, `refusal_coverage.py`, `test_inventory.py`, their tests, `test_ci_workflow`, the `pre-push` git hook, and `select_proofs` restored in CI.
- E. ADRs, each with status "Proposed" until this challenge's code adopts it: preregistration freeze governance (source 0001), dataset provenance and storage (0003), leakage enforcement (0005), feature recipe registry (0006), training discipline (0007), results store (0008), single metrics implementation (0009), splits and seeds provider (0010), PDF rendering toolchain (0012), Evidence Based DB (0014), reference library (0015). These become ADR-0003 to ADR-0013 here.

**Not in any option** (each needs a module that does not exist yet, numpy or scipy, or is HSBC-only): the metrics, sample-size, strict-JSON, metered-call and results-store library tests (F2 and F6, after the venv exists); `test_learning_docs` (until learning docs exist); the ADRs for the CVQBoost proxy (0002) and the QFE twin (0013); every dataset, hardware, QCi, paper and submission test.

**Options.**

1. Port A, B, C, D and E. Kind: Prevention. Cost: about 90 to 120 minutes, about 45 files; the local suite grows by about 30 test files.
2. Port A, B and C. Leave D and E on the master plan. Kind: Workaround (CI keeps running every proof). Cost: about 45 minutes, about 25 files.
3. Port A only (EvidenceBasedDB tools). Kind: Workaround. Cost: about 20 minutes, about 6 files.

**Recommendation.** Option 1. D removes the CI timeout risk, and E records design rules (leakage, splits, single metrics) that are cheaper to adopt before the first experiment than after.

**Answer.** "d2/ a" (team lead, 2026-11-25). The options were numbered 1 to 3, so "a" has two readings: group A only (option 3), or the first option (option 1, all groups). Group A is in both, so it was done first: `edb_query.py`, `verify_claim.py`, their tests and `docs/EDB_PROPOSALS.md`. Groups B to E wait for D4.

## D4. Which reading of the D2 answer "a" (2026-11-25)

**What.** The D2 answer "a" maps to two different scopes. Group A is done. The rest depends on which was meant.

**Why it matters.** The two readings differ by about 40 files and 70 to 100 minutes. Groups B to E are listed in full under D2 above.

**Options.**

1. "a" meant option 1: port groups B, C, D and E now. Kind: Prevention. Cost: about 70 to 100 minutes, about 40 files.
2. "a" meant group A only: stop here. B to E stay on the master plan (F3, F4, F8 and new ADR candidates in `docs/adr/README.md`). Kind: Workaround (CI keeps running every proof). Cost: about 5 minutes to record them.

**Recommendation.** Option 1, for the reasons under D2.

**Answer.** 1 (team lead, 2026-11-28). Groups B, C, D and E are ported on `feature/20261124_Sprint_1`.

## D5. Where the diff-coverage test packages are installed (2026-11-28)

**What.** The ported `experiments/src/test_refusal_coverage.py` runs `coverage` and `diff-cover`. CI installs both (`coverage>=7.17`, `diff-cover>=11.0`, the source's pins). This machine's interpreter, `C:\python312`, has `coverage` 7.9.2 and no `diff-cover`, so one test in that file fails locally. `.coveragerc`'s `patch = subprocess` is also not read by 7.9.2: measured, it prints `CoverageWarning: Unrecognized option '[run] patch='`. This repository has no venv yet (master plan F2).

**Why it matters.** The ported `.githooks/pre-push` refuses a push whose tree no passing `scripts/select_proofs.py --tests` run tested. This branch's first push selects `test_refusal_coverage.py`, because the file is new. While the test fails locally, the gate refuses that push. This is one of three push blockers. The other two are the test inventory document, which Claude generates after the full suite run, and the untracked file in D6. Another session was running pytest on `C:\python312` when this was written.

**Options.**

1. Create `.venv` in this repository with `C:\python312\python.exe -m venv .venv`. Install `pytest>=8.0`, `pytest-xdist>=3.8`, `coverage>=7.17` and `diff-cover>=11.0` into it. Record `.venv\Scripts\python.exe` as the interpreter in `docs/ENVIRONMENT.md`. F2 keeps the requirements file and the project libraries. Kind: Prevention (this repository's tools stop depending on a shared interpreter). Cost: about 5 minutes, 1 doc.
2. Install `diff-cover>=11.0` and upgrade `coverage` to 7.17 or later in `C:\python312`. Kind: Workaround (it changes a shared interpreter, which other repositories and sessions use). Cost: about 2 minutes, no files.
3. Install nothing. `test_refusal_coverage.py` fails locally, and the pre-push gate refuses this branch's first push until F2. Kind: Workaround. Cost: 0 minutes now.

**Recommendation.** Option 1. It is the first step of F2, it leaves the shared interpreter alone, and it removes one of the three push blockers.

**Changed since written (2026-11-29).** The test inventory blocker is gone: `docs/testing/F180_TEST_INVENTORY.md` was generated and committed in `f588737`. Two push blockers remain: this decision and D6.

**Answer.** 1, with Python 3.14 (team lead, 2026-11-29): the venv is made from `C:\Python314\python.exe`, not `C:\python312`.

## D6. The untracked challenge file at the root (2026-11-28)

**What.** `Link to 2026 Quantum Applications H.txt` appeared untracked at the repository root after 2026-11-25. Its first lines hold the qBraid 2026 Quantum Applications Hackathon page link and the team lead's notes on the chosen challenge (Challenge 3). It is the input to master plan F1. Claude has read only its first 600 characters.

**Why it matters.** `scripts/select_proofs.py --tests` refuses to record a run while any file other than `.claude/sprint_status.json` is changed or untracked. So while this file stays untracked, the pre-push gate refuses every push. Each option below ends that state. The file is the team lead's, so where it goes is their choice.

**Options.**

1. Commit it unchanged at the root, under its current name. Kind: Prevention. Cost: about 1 minute.
2. Move it to `docs/challenge/challenge_page.txt` and commit it there. F1 cites it at that path. Kind: Prevention (a path with no spaces for commands). Cost: about 1 minute.
3. Add its exact name to `.gitignore`. It stays on this machine only, and F1 cannot cite it. Kind: Workaround. Cost: about 1 minute.

**Recommendation.** Option 2. The repository is private, the pre-commit scan checks the file, and F1 and later sprints can cite a stable path.

**Answer.** 2 (team lead, 2026-11-29). Done: moved, and cited from master plan F1.

## D7. Which Python version CI runs (2026-11-29)

**What.** D5 was answered with Python 3.14 for the local venv. `.github/workflows/ci.yml` runs `python-version: "3.12"` in both jobs. `docs/ENVIRONMENT.md` says a green CI run and a green local run are the same run, and with two versions that is not true.

**Why it matters.** A test that passes on 3.14 and fails on 3.12, or the reverse, reads as a CI-only or local-only defect. In hsbc-qfraud-phase2, a gap between CI and local runs kept CI red for all of Sprint 18. The fix is cheapest now, before the first push and before any library is pinned (F2).

**Options.**

1. Change `python-version` to `"3.14"` in both CI jobs, and change the `ENVIRONMENT.md` CI line to match. Kind: Prevention (one version everywhere). Cost: about 3 minutes, 2 files. Risk: a 3.14 wheel may be missing for a library F2 adds later; F2 finds that out at install time.
2. Keep CI on 3.12, and record in `ENVIRONMENT.md` that local is 3.14 and CI is 3.12. Kind: Workaround. Cost: about 2 minutes, 1 file.
3. Run both CI jobs on 3.12 and 3.14 (a version matrix). Kind: Prevention. Cost: about 5 minutes, 2 files, and double the CI minutes on every push.

**Recommendation.** Option 1. It gives one version locally and in CI at no extra CI cost, and F2 can change both together if a library needs it.

**Answer.** 1 (team lead, 2026-11-29). Done: both CI jobs and `docs/ENVIRONMENT.md` name 3.14.

## D8. Sprint 1 scope (2026-11-30)

**What.** Phase 1 refinement is done; the backlog is in `docs/ALL_SPRINTS_MASTER_PLAN.md` (committed in `33ed62a`). The team lead selects the Sprint 1 items. Submissions are due December 2, 11:59 PM CT (December 3, 12:59 AM Eastern), about 72 hours after this was written.

**Why it matters.** The two deliverables (a 5 to 8 slide deck and a working prototype) sit behind F10, F11, F14 and F15. The total estimate for F10 to F24 is about 815 minutes (13.6 hours) before calibration; the inherited rows ran at about 0.5 to 0.7 of estimate, so about 7 to 10 hours of work, plus each sprint's process overhead. Five sprints of 1 to 2 hours fit before the deadline only if each one starts soon after the last closes. F10 is first because eligibility (a startup legal entity as lead entrant) is the one fact that can end the entry.

**Options.**

1. Sprint 1 = F10, F1, F2, F11 (about 110 minutes estimated). Sprint 2 = F12, F14, F15; Sprint 3 = F16, F17, F18; Sprint 4 = F19, F20, F21; Sprint 5 = F22, F23, F24. Kind: Prevention (eligibility and data are settled before any experiment). Cost: about 110 minutes, 1 to 2 hours actual.
2. Sprint 1 = F10, F1, F2, F11, F12, F14 (about 200 minutes estimated), so Sprint 1 ends with the data profiled and the split committed. Later sprints as option 1, without F12 and F14. Kind: Prevention. Cost: about 200 minutes, over the 1 to 2 hour sprint target.
3. Sprint 1 = F10, F11, F14, F15 (about 185 minutes estimated): straight to data and the classical baseline; F1 and F2 move to Sprint 2. Kind: Workaround (libraries are installed by hand until F2, and CI and local runs can differ). Cost: about 185 minutes.

**Recommendation.** Option 1. It fits the 1 to 2 hour sprint target, settles the entry risk first, and Sprint 2 starts on data that is already in place.

**Answer.** 2 (team lead, 2026-11-30). Sprint 1 = F10, F1, F2, F11, F12, F14.

## D3. First commit and push (2026-11-25)

**What.** The tree is ready for its first commit. `.secrets-patterns.txt` is in place, so the pre-commit hook can run. README activation steps 6 and 7 make a first commit on `main`, then `develop` as the default branch.

**Why it matters.** A baseline commit before more porting keeps the D2 port as a separate, reviewable diff. Pushing and changing the default branch are outward-facing actions on the private remote.

**Options.**

1. Run `git status --short` and account for every entry. Commit the current tree to `main` with the message `chore: seed sprint process from hsbc-qfraud-phase2`. Push `main`. Create `develop` from it and push it. Set `develop` as the GitHub default branch. Kind: Prevention. Cost: about 5 minutes.
2. Commit to `main` locally only. No push, no `develop`. Kind: Workaround. Cost: about 2 minutes.
3. No commit until the D2 port is done. Kind: Workaround. Cost: 0 minutes now; one larger first diff.

**Recommendation.** Option 1. The repository is private, the scan hook is active, and a baseline makes the D2 diff reviewable.

**Answer.** 1 (team lead, 2026-11-25). Done: commit `6c1c293` on `main` (76 files, every entry accounted for, the pre-commit scan passed), `main` and `develop` pushed, `develop` set as the GitHub default branch (confirmed with `gh repo view`).
