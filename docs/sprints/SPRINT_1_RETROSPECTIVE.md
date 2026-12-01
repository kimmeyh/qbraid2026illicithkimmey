# Sprint 1 Retrospective: Entry, Data and Split

**Sprint**: 1 (F10, F1, F2, F11, F12, F14). **PR**: #8. **Held**: 2026-11-30 to 2026-12-01, after the Phase 6 reviews (pr-review-toolkit and Copilot) and their fixes (`e72ecf9`).

The team lead gave one combined line per category for the Product Owner, Scrum Master and Lead Developer roles (2026-11-30). It is recorded verbatim under each role. Categories 13, 14 and 16 had no entry in that feedback; by the team lead's answer to item i8 (option a), they read `No issues -- expectations met.` Claude's lines come from the step 2 draft, which was written in `wip/` (gitignored) rather than `docs/sprints/drafts/` because a pre-push gate was running and the gate rule forbids new files in the tree.

## Sprint 1 Retrospective Feedback

### 1. Effective while as Efficient as Reasonably Possible

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: All six tasks met their acceptance criteria, and the split protocol was committed before any model score. Rework: the profile was recorded three times before commit (pattern regex, raw timestamp, fresh-eyes findings); each rerun took about 2 minutes, but each proof run took 20 to 25 minutes. The sprint ran about 6.5 hours of wall clock against the 1 to 2 hour target. Most of the gap was test time: 11 pre-push gate runs were started (`gate_run` to `gate_run11` in the session scratchpad); the last ran its tests in 12 minutes 49 seconds, the longest took about 39 minutes, and two were interrupted (drive loss, session end).

### 2. Testing Approach

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: Proofs caught real defects before anything was recorded. But untested or unproven refusals reached review three times: CI's diff-coverage gate found the scanner's unreadable-file refusal (`83dbe40`) and three more refusals (`4fa463e`), and pr-review-toolkit found the t2 tie rule and the malformed run-id refusal without a proof (`e72ecf9`). The per-term rule required those tests in the commits that added them. The local gate does not run the diff-coverage check, so each miss surfaced only on CI or in review (item i1).

### 3. Effort Accuracy

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: Estimate and actual active minutes (`SPRINT_1_PLAN.md`, `sprint_status.json` `task_actuals`): B 30/8 (paused 3.5 hours waiting on A), C 30/19, D 30/11, E 45/26, F 45/62; A (20) is the team lead's and not timed. Claude's tasks: 180 estimated, 126 active, 0.70 of estimate, at the top of the plan's expected 0.5 to 0.7. F alone ran 1.38 of its estimate (the fresh-eyes rework). Review tasks: R 15/3, R2 20/4, R3 30/2. The R3 figure is wrong: its timer was started after the work was done, so it recorded 2 minutes for work that took about 40 (reconstructed from tool times, not measured by the timer; item i4). Wall-clock test time is not in task actuals, which is why the totals look small against the elapsed day.

### 4. Planning Quality

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: The acceptance criteria were specific enough to walk line by line. F's criterion "each split at least 1 illicit per 1,000, or say why" was the right trigger: it forced the explanation that found the test tail (1,108 rows, 655 illicit, all ACH; `experiments/results/data_profile.json`).

### 5. Model Assignments

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: The fresh-eyes reviewer (a separate agent with no access to my reasoning) found the wrong causal claim and the tail. Both would have shaped every later score. Worth repeating for every protocol or result document.

### 6. Communication

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: The Manual Validation handover listed actions only, with full paths. I reported the drive outage with what was pushed and what was at risk. Gaps: the CI red on `9fd05fa` was found only at Phase 5, not at the 3.3.2 checkpoint, because that push came late in execution; and two replies ended without the generated footer (item i3).

### 7. Requirements Clarity

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: The submission instructions (A3) are still unknown; the team lead will post them before submission. Slide format and the judge-sharing method depend on them.

### 8. Documentation

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: The protocol, manifest and validation document passed the outward-readability check. The protocol was rewritten before its first commit, so no amendment was needed. One stale line reached review: the plan's status still read "draft" after approval (Copilot; fixed in `e72ecf9`).

### 9. Process Issues

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: (a) Drive D: disappeared during a gate run; every hook then blocked every tool call, because a missing hook file exits 2 (item i2). (b) The local gate and CI disagree about diff coverage (item i1). (c) Proof runs that mutate a source file block any edit to that file for 20 to 25 minutes. (d) One gate run had two failures in `test_closeout_plan_gate.py` (`ModuleNotFoundError: check_ci_status`) that pass alone; the cause is not verified (drive slowness is an inference).

### 10. Risk Management

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: The protocol fixes four leakage controls before any score: account IDs, the raw timestamp, market-wide volume features, and test scored without the tail. Review found a fifth path, the parsed `ts` column, now excluded and tested (`e72ecf9`). Remaining risk: about 1.5 days remain for a baseline, a quantum component and the slides.

### 11. Next Sprint Readiness

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: Ready for the baseline (F15) on the fixed split. Deadline December 2, 11:59 PM CT. The Sprint 2 scope is item i7.

### 12. Architecture Maintenance

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: `provenance.py` keeps the hsbc-qfraud-phase2 signature, so the F6 port lines up later. F15 completes `write_result`'s check that a scored result carries both operating points on both test sets (master plan F15).

### 13. Minor Function Updates for the Next Sprint Plan

- **Product Owner**: No issues -- expectations met. (recorded by item i8, option a, 2026-12-01)
- **Scrum Master**: No issues -- expectations met. (recorded by item i8, option a, 2026-12-01)
- **Lead Developer**: No issues -- expectations met. (recorded by item i8, option a, 2026-12-01)
- **Claude Code Development Team**: [DEV] Run the diff-coverage refusal check in the local pre-push gate -- target: Sprint 2 plan, est: 45m (item i1).

### 14. Function Updates for the Future Backlog

- **Product Owner**: No issues -- expectations met. (recorded by item i8, option a, 2026-12-01)
- **Scrum Master**: No issues -- expectations met. (recorded by item i8, option a, 2026-12-01)
- **Lead Developer**: No issues -- expectations met. (recorded by item i8, option a, 2026-12-01)
- **Claude Code Development Team**: [DEV] A missing hook file is named instead of blocking every tool silently -- estimated: 30m, priority: 90, depends on: none (item i2).

### 15. Assigned Coding Agents Quality

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: The fresh-eyes agent's 30 observations were all checkable, and its recompute matched every count. pr-review-toolkit's four findings were all real and fixed in `e72ecf9`. Copilot's four findings: one real (the stale plan status), one that did not reproduce (`cd` after `&&` or `||`; pinned by two guard cases anyway), and two that conflict with the team lead's full-path rule (item i6).

### 16. Questions to be discussed before ending the sprint

- **Product Owner**: No issues -- expectations met. (recorded by item i8, option a, 2026-12-01)
- **Scrum Master**: No issues -- expectations met. (recorded by item i8, option a, 2026-12-01)
- **Lead Developer**: No issues -- expectations met. (recorded by item i8, option a, 2026-12-01)
- **Claude Code Development Team**: With about 1.5 days left, should Sprint 2 take the quantum approach ADR (F16) beside the baseline (F15), so the advantage argument and roadmap (F19, F21) can start sooner? (Item i7.)

## Review findings by class

Phase 6 reviews: pr-review-toolkit (4 findings), Copilot (4 findings), CI's diff-coverage gate (2 failures).

- **Untested or unproven refusal (RECURRING, 3 occurrences this sprint):** `83dbe40` (scanner unreadable file), `4fa463e` (three refusals), `e72ecf9` (t2 tie rule, malformed run id). Root cause: the per-term test rule is applied by reading, and the one automatic check (diff coverage) runs only on CI. Improvement: item i1.
- **A derived column passed the feature filter (single):** `feature_columns(load().columns)` returned `ts`. Root cause: the exclusion list named source columns only and was written before `load` added `ts`. Fixed with `DERIVED` and a proven test (`e72ecf9`).
- **Stale plan status line (single):** the plan read "draft" after approval. Root cause: no step updates the plan's status line after Phase 3.7. Fixed in `e72ecf9`.
- **Absolute local paths in committed documents (2 findings, one review):** `docs/EDB_PROPOSALS.md` line 5, `docs/sprints/SPRINT_1_VALIDATION.md` lines 12 and 16. Not fixed; item i6.
- **`cd` after `&&` or `||` (did not reproduce):** checked with a script against the hook; two guard cases added and proven red (`e72ecf9`).

## Improvements (step 5)

### i1. Run the diff-coverage refusal check in the local pre-push gate

- **What it is:** `scripts/select_proofs.py --tests` runs the suite under coverage, then `diff-cover` and `scripts/refusal_coverage.py` against the same base, as CI's push job does (`.github/workflows/ci.yml` lines 153 to 162). Rule: a push whose changed refusal lines no test runs is refused locally.
- **What it prevents and/or catches:** prevents an untested refusal from reaching CI or review, at the development stage (before push). It catches at push time, not at commit time; prevention at the card stage already exists (the per-term rule) and failed three times, so an automatic check is needed.
- **Long-term value:** every later sprint adds refusals (F15 adds the operating-point check); each miss costs a CI round and a fix commit.
- **Evidence:** 3 occurrences in Sprint 1 (`83dbe40`, `4fa463e`, `e72ecf9`). Fix time: R 3 and R2 4 active minutes, plus a gate run each (13 to 39 minutes); R3 not measured (timer started late).
- **Pros and cons:** pro: local and CI agree, so a red CI on refusals stops happening. Con: coverage adds run time to every gate (not measured).
- **Prevention or control:** Control (automatic detection before push). **Extends:** the existing `select_proofs.py --tests` gate and `refusal_coverage.py`; no new tool. **Effort:** about 45 minutes, 3 files (`select_proofs.py`, its test, `docs/ENVIRONMENT.md`).
- **Options for implementing:**
  - a. Do it now, on the Sprint 1 branch, about 45 minutes. Pro: Sprint 2's F15 refusals are checked from the start. Con: delays Sprint 1's close by about an hour, with the deadline about 1.5 days away.
  - b. Fold it into the Sprint 2 plan as a minor item (category 13), about 45 minutes. Pro: does not delay Sprint 1's close, and lands before F15's refusals are pushed if done first. Con: Sprint 2 grows by 45 minutes. (Recommendation)
  - c. Add a Phase 4 checklist step "run refusal_coverage.py on the task's diff" in `docs/SPRINT_EXECUTION_WORKFLOW.md`, 10 minutes. Pro: cheap. Con: a manual step, the same kind that failed three times.
  - e. Skip for this sprint, but track it.
  - f. Skip.

### i2. A missing hook file is named instead of blocking every tool silently

- **What it is:** each hook in `.claude/settings.json` is launched through a small launcher on the system drive that checks the hook file exists. If it is missing, the launcher still blocks (exit 2) but prints "hook file missing: <path>; is drive D: present?". Rule: a guard fails closed, and says why.
- **What it prevents and/or catches:** catches a lost drive or a missing hook file at the first tool call, at the development stage. Prevention is not possible: a drive can vanish at any time.
- **Long-term value:** a lost drive or a moved hook otherwise looks like every tool failing, and costs diagnosis time each time.
- **Evidence:** 1 occurrence (Sprint 1, drive D: lost during a gate run); time lost not measured. hsbc-qfraud-phase2 setup had the same class once (2026-11-24, `CLAUDE.md` "Never register a hook ... before its file exists").
- **Pros and cons:** pro: the cause is named at once. Con: one more file outside the repository, which is not versioned with it.
- **Prevention or control:** Control. **Extends:** the `CLAUDE.md` hook-registration rule. **Effort:** about 30 minutes, 2 files plus `settings.json`.
- **Options for implementing:**
  - a. Do it now, about 30 minutes. Pro: next outage is named at once. Con: delays Sprint 1's close.
  - b. Backlog as F27, priority 90 (after the deliverables), about 30 minutes. Pro: no deadline cost. Con: the next outage before then costs diagnosis time again.
  - e. Skip for this sprint, but track it, in case it recurs. (Recommendation: one occurrence, and the drive loss was obvious once seen.)
  - f. Skip.

### i3. The Stop hook holds back a reply that has no generated footer

- **What it is:** `.claude/hooks/sprint_auto_advance.py` today holds back a reply whose footer was typed. It also holds back a reply in a sprint repository that ends with no footer line at all. Rule: every final reply ends with the line `scripts/status_footer.py` printed in the same turn.
- **What it prevents and/or catches:** prevents a reply without a footer from reaching the team lead, at the development stage.
- **Long-term value:** the footer is how the team lead tracks time and phase across a long session; the team lead asked for the hook to do this (2026-11-30).
- **Evidence:** 2 replies without a footer in Sprint 1; the team lead asked about it. Time lost not measured.
- **Pros and cons:** pro: the rule is enforced, not remembered. Con: a short reply mid-task also needs a footer, which adds one tool call per reply.
- **Prevention or control:** Prevention. **Extends:** the existing typed-footer check in `sprint_auto_advance.py` (lines 164 to 194). **Effort:** about 30 minutes, 2 files (the hook and its test), with a proof.
- **Options for implementing:**
  - a. Do it now, on the Sprint 1 branch, about 30 minutes. Pro: Sprint 2 runs under it. Con: about 30 minutes plus a gate before Sprint 1 closes. (Recommendation)
  - b. Fold it into the Sprint 2 plan, about 30 minutes. Pro: Sprint 1 closes sooner. Con: Sprint 2 runs part of its time without it.
  - e. Skip for this sprint, but track it.
  - f. Skip.

### i4. A task timer is started before the task's work

- **What it is:** `.claude/hooks/log_task_activity.py` prints a reminder when a tracked file under `experiments/` or `scripts/` is edited while no task timer runs. Rule: start the timer first.
- **What it prevents and/or catches:** catches a missing timer at the first edit, at the development stage, so the actual is recorded from the start.
- **Long-term value:** velocity figures feed every later estimate; a wrong actual misleads them.
- **Evidence:** 1 occurrence (R3: 2 minutes recorded for about 40, not measured). The commit-msg hook checks a timer only at commit time, which is why R3 passed.
- **Pros and cons:** pro: a reminder at the moment it matters. Con: edits outside tasks (retrospective fixes, docs) get a reminder too.
- **Prevention or control:** Prevention. **Extends:** `log_task_activity.py`, which already runs on every edit. **Effort:** about 20 minutes, 2 files.
- **Options for implementing:**
  - a. Do it now, about 20 minutes. Pro: Sprint 2's actuals are complete. Con: delays Sprint 1's close.
  - b. Backlog as F28, priority 90, about 20 minutes. Pro: no deadline cost. Con: Sprint 2 may repeat it.
  - e. Skip for this sprint, but track it, in case it recurs. (Recommendation: one occurrence; the R3 figure is corrected in this file.)
  - f. Skip.

### i5. Push at task boundaries, not after every fix

- **What it is:** `docs/SPRINT_PROCESS.md` "Branch and push model": pushes stay automatic, but a push happens at the end of a task or a review round, not after each fix commit inside one. Rule: one gate run per task or round.
- **What it prevents and/or catches:** prevents gate time from dominating the sprint, at the sprint process stage.
- **Long-term value:** each gate takes 13 to 39 minutes; with a 1 to 2 hour sprint target, fewer gates is the largest time saving available.
- **Evidence:** 11 gate runs started in Sprint 1; the sprint took about 6.5 hours of wall clock against the 1 to 2 hour target. Gate time per run is in the scratchpad `gate_run*.txt` files; the total is not measured.
- **Pros and cons:** pro: hours saved per sprint. Con: CI sees fixes later, so a red CI is found later.
- **Prevention or control:** Prevention. **Extends:** the existing push model rule (team lead, 2026-11-29). **Effort:** about 10 minutes, 1 file.
- **Options for implementing:**
  - a. Do it now, about 10 minutes. Pro: Sprint 2 starts with it. Con: changes a rule the team lead set on 2026-11-29. (Recommendation)
  - c. Keep the push model; instead speed the gate (parallel pytest), backlog as F29, priority 50, about 60 minutes. Pro: every push stays fast. Con: parallel runs may break tests that share files (not measured).
  - e. Skip for this sprint, but track it.
  - f. Skip.

### i6. Repository-relative paths in committed documents (Copilot findings not fixed)

- **What it is:** committed documents use repository-relative paths; full absolute paths stay in terminal output, where the team lead's rule asks for them. Changes `docs/EDB_PROPOSALS.md` line 5 and `docs/sprints/SPRINT_1_VALIDATION.md` lines 12 and 16, and adds the rule to `CLAUDE.md`.
- **What it prevents and/or catches:** prevents local machine paths from reaching the judges, at the development stage. The repository is shared with the judges at submission (F22, F23).
- **Long-term value:** the repository is outward-facing from submission on; local paths do not work for any other reader.
- **Evidence:** 2 Copilot findings in one review (PR 8). The team lead's full-path rule (memory "Full file paths") is about files the team lead opens; whether it covers committed documents is the team lead's call.
- **Pros and cons:** pro: documents work for every reader. Con: the team lead opens the validation document by path and loses a copyable path there.
- **Prevention or control:** Prevention. **Extends:** the full-path rule, by stating where it applies. **Effort:** about 10 minutes, 3 files.
- **Options for implementing:**
  - a. Do it now, about 10 minutes. Pro: fixed before the repository is shared. Con: the validation document loses copyable paths. (Recommendation)
  - c. Leave the paths; F23 (pre-share review) removes local paths before sharing. Pro: no change now. Con: depends on F23 catching every path.
  - f. Skip: keep absolute paths in committed documents.

### i7. Sprint 2 scope

- **What it is:** the Sprint 2 selection. The calendar (`docs/SPRINT_PROCESS.md`) plans Sprint 2 = F15 (90m) and Sprint 3 = F16, F17, F18.
- **What it prevents and/or catches:** prevents the deliverables from bunching at the deadline, at the sprint process stage. F19 and F21 depend on F16, not on F15.
- **Long-term value:** for this challenge only; the deadline is December 2, 11:59 PM CT.
- **Evidence:** Sprint 1 took about 6.5 hours of wall clock for 200 estimated minutes; about 1.5 days remain for F15 to F24 (about 615 estimated minutes).
- **Pros and cons:** pro of moving F16 earlier: the quantum lane is chosen while the baseline runs, and the slides can start sooner. Con: Sprint 2 grows to about 135 estimated minutes.
- **Prevention or control:** Prevention. **Extends:** D8's sprint calendar. **Effort:** about 5 minutes, 2 files (calendar and master plan).
- **Options for implementing:**
  - a. Sprint 2 = F15 and F16 (about 135 minutes); Sprint 3 = F17, F18; later sprints as planned. Pro: F19 and F21 can start in Sprint 3. Con: a longer Sprint 2. (Recommendation)
  - b. Keep the calendar: Sprint 2 = F15 only (about 90 minutes). Pro: short sprint. Con: the quantum choice waits a sprint.
  - c. Sprint 2 = F15, F16 and F21 (about 165 minutes). Pro: one slide's content exists after Sprint 2. Con: about 2.75 hours estimated, over the sprint target.

### i8. How to record categories 13, 14 and 16 for the team lead's roles

- **What it is:** the rule requires all 16 categories from all 4 roles; the team lead's feedback had no entry for 13, 14 and 16.
- **What it prevents and/or catches:** prevents an incomplete retrospective, at the sprint process stage.
- **Long-term value:** the record is complete and the rule is kept.
- **Evidence:** 3 categories without an entry (2026-11-30 feedback).
- **Pros and cons:** pro: one answer settles it. Con: none.
- **Prevention or control:** Control. **Extends:** the retrospective rule. **Effort:** 2 minutes, 1 file.
- **Options for implementing:**
  - a. Record `No issues -- expectations met.` for the Product Owner, Scrum Master and Lead Developer in categories 13, 14 and 16. Pro: complete now. Con: none. (Recommendation)
  - b. The team lead supplies text for those categories, recorded verbatim. Pro: his own words. Con: one more round.

## Improvement Decisions

Team lead's answer, verbatim (2026-12-01): "i1. e i2. e i3. e i4. e i5. e i6. e i7. will decide at backlog refinement i8. a"

| # (i1-in) | Title | Alternative taken (a-z) | Effort | Decision (now/backlog/skip) |
|---|---|---|---|---|
| i1 | Run the diff-coverage refusal check in the local pre-push gate | e | 0 | skip, tracked (master plan "Tracked, not scheduled") |
| i2 | A missing hook file is named instead of blocking every tool silently | e | 0 | skip, tracked |
| i3 | The Stop hook holds back a reply that has no generated footer | e | 0 | skip, tracked |
| i4 | A task timer is started before the task's work | e | 0 | skip, tracked |
| i5 | Push at task boundaries, not after every fix | e | 0 | skip, tracked |
| i6 | Repository-relative paths in committed documents | e | 0 | skip, tracked |
| i7 | Sprint 2 scope | none | 0 | decided at Sprint 2 backlog refinement |
| i8 | How to record categories 13, 14 and 16 for the team lead's roles | a | 2m | now (applied in this file) |
