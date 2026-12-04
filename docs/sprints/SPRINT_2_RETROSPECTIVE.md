# Sprint 2 Retrospective: Baseline, Quantum Prototype and the Evidence Guards

**Sprint**: 2. **PR**: #18. **Held**: 2026-12-04, after Manual Validation. The Phase 6 review did not run first: the team lead's D8 answer merges PR #18 before it, and i9 asks when it runs.

The team lead gave one combined line per category for the Product Owner, Scrum Master and Lead Developer roles (2026-12-04, opening "Manual Validation complete"). It is recorded verbatim under each role. Claude's lines come from the step 2 draft, `docs/sprints/drafts/SPRINT_2_RETROSPECTIVE_claude_draft.md`.

## Sprint 2 Retrospective Feedback

### 1. Effective while as Efficient as Reasonably Possible

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: Every deliverable exists: the 8-slide deck, the prototype with its "For judges" README, the advantage argument, the roadmap, F27 to F33 with results, and the F25 script for qBraid. Rework: CI was red on 5 pushes (`8194f15`, `cd7d2bb`, `482690d`, `ec109ef`, `4af13f7`), each fixed by a further commit and gate run (i2). The employer-name question took three decisions (D9, D10, D11) where one should have done (i4).

### 2. Testing Approach

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: Each new refusal and rule was proven red. The fresh-eyes review found the score-scale defect (Task I) before any figure was reported. Four proofs first failed as vacuous or stale and were caught before commit. The local gate does not run two checks that CI runs, the device-store guard and diff coverage, which is why CI found those 5 defects and the gate did not (i2).

### 3. Effort Accuracy

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: The actuals cannot be used as they stand: 9 of the 21 estimated tasks recorded under a fifth of their estimate (for example, R, the deck: 90 minutes estimated, 3 recorded), and the status file flags each one. The cause is not measured (i5).

### 4. Planning Quality

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: Tasks O to W were ordered by dependency (the write-up before the experiments), and each experiment card was committed before its run (`7953f1a`). Scope added after approval (K to N, O to W, X, Y) went through cards, issues and timers.

### 5. Model Assignments

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: One model (Opus) ran the main loop. The one review agent (fresh eyes, Phase 5) found a real defect and two latent ones. No escalation was needed.

### 6. Communication

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: D9 described "your employer" without showing the value, so the team lead answered on a condition that could not be checked from the question. I also wrote "names your employer" from the scanner rule's label, as if it were a fact about the team lead (i4).

### 7. Requirements Clarity

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: Late requirements were all met the same day: the entrant name, company and team on the title slide, the roadmap in weeks with the bank's lead time, the one-day extension, the merge-to-main plan.

### 8. Documentation

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: The decisions file, `docs/SUBMISSION.md` and `CHANGELOG.md` changed with each change. The deck exists in three copies (`DECK.md`, `docs/slides/deck_source/`, the artifact), kept in step by hand (i6).

### 9. Process Issues

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: The security-guidance plugin's prompt hook timed out at 30 seconds (i1). The confidentiality scanner crashed on a Windows console encoding (i3). A finished task's timer could not restart, so a CI fix became its own task, X (i8). A deck republish replaced a version saved from the page seconds before (i6).

### 10. Risk Management

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: The deadline risk materialized and was met by an extension. No metered run was made by Claude; F25 goes to the team lead with a typed-back confirmation and the device store. The pre-share review (F23) found the employer name, and D11 removed it from the current files.

### 11. Next Sprint Readiness

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: PR #18 is ready and CI is green. The Phase 6 review did not run (D8 answer), see i9. Open: the team lead's F25 run, and the F24 hashes and tag after submission.

### 12. Architecture Maintenance

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: The device store now covers the F25 qBraid path. Every result file carries its provenance. Two latent defects found in review change no current number and are not fixed (i7).

### 13. Minor Function Updates for the Next Sprint Plan

- **Product Owner**: none
- **Scrum Master**: none
- **Lead Developer**: none
- **Claude Code Development Team**: [DEV] Scanner writes UTF-8 to any console (i3) -- target: Sprint 3 plan, est: 15m.

### 14. Function Updates for the Future Backlog

- **Product Owner**: none
- **Scrum Master**: none
- **Lead Developer**: none
- **Claude Code Development Team**: [DEV] Items i2, i5, i7 and i8 as cards F34 to F37, per the team lead's answers.

### 15. Assigned Coding Agents Quality

- **Product Owner**: Very Good
- **Scrum Master**: Very Good
- **Lead Developer**: Very Good
- **Claude Code Development Team**: The fresh-eyes review agent's three findings were all real; its false-positive rate is not measured.

### 16. Questions to be discussed before ending the sprint

- **Product Owner**: none
- **Scrum Master**: none
- **Lead Developer**: none
- **Claude Code Development Team**: Was the entry submitted, and with which link? The extended deadline (December 3, 11:59 PM CT) has passed, and `main` does not yet have this sprint's work.

## Summary (step 4)

- The team lead rates every category Very Good, with no new function updates and no open questions.
- Claude's lines name four themes: checks that run in CI but not locally (i2); tooling friction on this machine (i1, i3); actuals that cannot be used (i5); and one decision asked without its value (i4).
- One open question from Claude: whether the entry was submitted, and with which link, since `main` does not yet have this sprint's work.

## Improvement items (step 5)

Written 2026-12-04 from the combined feedback, the review findings and the measurements named in each item. Card numbers start at F34, the next free number in `docs/ALL_SPRINTS_MASTER_PLAN.md`.

### i1. The security-guidance prompt hook does less work per prompt

- **What it is:** reduce the time the security-guidance plugin's `UserPromptSubmit` hook (`bash sg-python.sh security_reminder_hook.py`, plugin 2.0.21) takes on this machine, so it ends far below its 30-second limit and the limit could be lowered. Raising the limit is excluded (team lead, 2026-12-04). The plugin's own files cannot be edited: they sit in `~/.claude/plugins/cache/` and are replaced on each update.
- **What it prevents and/or catches:** prevents the timeout, at the development-environment stage: a hook that ends in a few seconds cannot reach 30.
- **Long-term value:** the hook runs on every prompt, in every repository on this machine. Every second saved is saved on each prompt, and the same Python start cost hits every test run and every hook of this repository too.
- **Evidence:** measured 2026-12-04 on an idle machine (`scratchpad/time_hook_parts.py` and `time_hook_parts2.py`, read-only):
  - starting Python alone (`python -c pass`, `C:\python312`): 1.04 s. The launcher starts Python twice per prompt, once to probe and once to run.
  - importing the hook module: 2.2 to 4.0 s; of that, `urllib.request` 0.86 s, `http.client` 0.52 s, `email.parser` 0.37 s.
  - `git status` in this repository: 0.49 to 0.72 s; with the untracked cache and FSMonitor: 0.41 to 0.44 s after the first call.
  - a working-tree snapshot (`git stash create`, close to what the hook takes as its baseline): 1.6 s.
  - The full hook was not timed. Its parts add to about 6 to 8 s idle, which is an estimate. The 30-second timeout happened once in this session (2026-12-04); what else was running then is not measured.
  - A 1-second Python start is slow for Python 3.12. Antivirus scanning of each started program is a likely cause, but that is an inference: Defender's exclusion list cannot be read without admin rights.
- **Pros and cons:** pro: shorter waits on every prompt, and on every local test run. Con: antivirus exclusions reduce scanning of the excluded folders.
- **Prevention or control:** Prevention. **Extends:** `docs/TROUBLESHOOTING.md` (the symptom and the fix get an entry) and this clone's local git configuration. **Effort:** 20 to 30 minutes, 1 file and local configuration.
- **Options for implementing:**
  - a. Now: the team lead adds Windows Defender exclusions (admin, about 5 minutes) for `C:\python312`, `C:\Users\kimme\.claude\plugins` and this repository's `.venv`; Claude sets `core.untrackedCache=true` and `core.fsmonitor=true` in this clone's local git configuration, reruns the timing scripts, and records before and after in `docs/TROUBLESHOOTING.md`. Pro: removes the start cost from every hook and test run. Con: less scanning in three folders.
  - b. Option a, and Claude drafts a report for the plugin's maintainers (anthropics/claude-plugins-official) asking that the prompt hook import `urllib.request` and `http.client` only on the paths that send requests (1.4 s of the 2.2 s import measured here); the team lead posts it. Pro: fixes the largest single part, for every user. Con: an outward post; the fix is not in our control. (Recommendation)
  - c. Turn the plugin off for this repository only (`"enabledPlugins"` in `.claude/settings.json`). Pro: no hook time at all. Con: loses the plugin's review of edits and commits; this repository's own hooks cover confidentiality only.
  - e. Skip for this sprint, but track it, in case it recurs.
  - f. Skip.

### i2. The local gate runs the checks that turned CI red

- **What it is:** `scripts/select_proofs.py` adds `experiments/src/test_device_store.py` to `ALWAYS`, because it checks every module that imports a device SDK, whichever file changed. The local gate also runs the diff-coverage refusal check that CI runs (`scripts/refusal_coverage.py`) against the push base. Rule: a check that can turn CI red runs before the push.
- **What it prevents and/or catches:** prevents a red CI from a known check, at the development stage (the pre-push gate), instead of finding it after the push.
- **Long-term value:** each CI-only miss costs a fix commit, a gate run and a CI wait, and leaves the branch red until fixed.
- **Evidence:** 5 red pushes this sprint: diff coverage on `8194f15` (2 refusal lines) and `4af13f7` (5 lines); the device-store guard on `cd7d2bb`, `482690d` and `ec109ef` (`hardware_kernel.py`). Sprint 1 had the diff-coverage miss twice. A recurring class: 7 across two sprints. Gate runs took 1.5 to 3.3 minutes (`gate_run34` to `gate_run38`); total time lost not measured.
- **Pros and cons:** pro: the gate and CI agree on these two checks. Con: a coverage run makes the gate slower (not measured).
- **Prevention or control:** Prevention. **Extends:** the `ALWAYS` list in `scripts/select_proofs.py`, which already holds the guards over the whole repository. **Effort:** 5 minutes for the device-store line; about 45 minutes for local diff coverage (not measured), 2 files plus a test.
- **Options for implementing:**
  - a. Both now, about 50 minutes. Pro: Sprint 3 starts with both checks local. Con: delays the sprint's close by about an hour.
  - b. The device-store line now (5 minutes); local diff coverage as F34, priority 20, about 45 minutes. Pro: the larger class of the two is closed today at small cost. Con: diff coverage can still turn CI red until F34. (Recommendation)
  - c. Both as F34, priority 20. Pro: no cost now. Con: both misses can recur in Sprint 3.
  - e. Skip for this sprint, but track it.
  - f. Skip.

### i3. The confidentiality scanner writes UTF-8 to any console

- **What it is:** `scripts/confidentiality_scan.py` sets its output to UTF-8, with unknown characters replaced, before it prints. A test in `experiments/src/test_confidentiality_scan.py` runs it with `PYTHONIOENCODING=cp1252` on a file that holds an arrow and a HIGH finding, and asserts exit 1 with a verdict, not a traceback. Rule: a guard that crashes is a guard that certified nothing.
- **What it prevents and/or catches:** prevents a crash at the development stage; the test catches its return.
- **Long-term value:** the scanner is the last check before a document leaves the repository; a crash part-way hides every finding after the crash.
- **Evidence:** 1 occurrence (2026-12-04, the full rescan after D11): `UnicodeEncodeError: 'charmap' codec can't encode character '\u2192'` with output redirected on Windows. A rerun with `PYTHONIOENCODING=utf-8` finished: 203 files, 2 HIGH, 15 REVIEW.
- **Pros and cons:** pro: the scan finishes on any console. Con: none found.
- **Prevention or control:** Prevention. **Extends:** the UTF-16 test in `test_confidentiality_scan.py`, which closed the input side of the same class. **Effort:** 15 minutes, 2 files.
- **Options for implementing:**
  - a. Now, 15 minutes. Pro: the next pre-share scan cannot crash. Con: one more gate run before close. (Recommendation)
  - b. In the Sprint 3 plan, 15 minutes. Pro: no cost now. Con: a scan before then can crash again.
  - e. Skip for this sprint, but track it.
  - f. Skip.

### i4. A decision about a specific value shows the value

- **What it is:** `CLAUDE.md`, the decision-format entry, gains a rule: when a decision concerns a specific value (a name, a number, a file's text), the chat display quotes it, even when the decisions file must not, so the team lead can answer once. A statement about the team lead quotes its source ("the scanner labels this pattern 'Employer name'"), not an inference stated as fact.
- **What it prevents and/or catches:** prevents a decision round, at the sprint process stage.
- **Long-term value:** each extra round costs the team lead a reading and an answer; at Manual Validation that is the scarcest time in the sprint.
- **Evidence:** 1 occurrence, 3 decisions: D9 said "your employer" without the name; the answer was conditional; D10 and D11 followed, across 2026-12-03 and 2026-12-04, about 4 exchanges. The team lead had to ask "what company" and "what reference had it".
- **Pros and cons:** pro: one round where three were needed. Con: a sensitive value is shown in the terminal; it still never goes in a tracked file.
- **Prevention or control:** Prevention. **Extends:** the existing `CLAUDE.md` decision entry ("every option names its concrete values"). **Effort:** 10 minutes, 1 file.
- **Options for implementing:**
  - a. Now, 10 minutes. Pro: applies from the next decision. Con: none found. (Recommendation)
  - e. Skip for this sprint, but track it.
  - f. Skip.

### i5. Task actuals count the time spent in runs

- **What it is:** find why 9 of 21 timed tasks recorded under a fifth of their estimate, then fix the activity log. The likely cause (an inference, not measured): `.claude/hooks/log_task_activity.py` stamps edits, so long Bash runs (experiments, gates), artifact publishing and waits leave no stamps, and gaps over 30 minutes are subtracted.
- **What it prevents and/or catches:** prevents wrong velocity rows, at the development stage, so estimates rest on real figures.
- **Long-term value:** every later estimate uses `docs/VELOCITY_LOG.md`.
- **Evidence:** this sprint: A 3 of 45, B 12 of 110, E 2 of 45, P 4 of 40, Q 2 of 30, R 3 of 90, S 1 of 30, W 5 of 60, X 1 of 15 (minutes recorded of minutes estimated); `sprint_status.json` `task_actual_method` flags each. Sprint 1 had one such task (R3). True times not measured.
- **Pros and cons:** pro: usable actuals. Con: needs a short investigation before the fix.
- **Prevention or control:** Prevention. **Extends:** `log_task_activity.py`. **Effort:** about 45 minutes (not measured), 2 files.
- **Options for implementing:**
  - a. Now, about 45 minutes. Pro: Sprint 2's velocity rows are the last wrong ones. Con: about 45 minutes before close.
  - b. As F35, priority 30, about 45 minutes; this sprint's velocity rows carry the flag text. Pro: no cost now. Con: Sprint 3's actuals may be wrong too. (Recommendation)
  - e. Skip for this sprint, but track it.
  - f. Skip.

### i6. Re-read the live deck file before each republish

- **What it is:** `docs/slides/DECK.md` gains a short "Changing the deck" rule: before a slide is republished, read that file from the live artifact and compare it with `docs/slides/deck_source/`. If they differ, merge the live text first. All three copies (DECK.md, the deck source and the artifact) change in the same commit.
- **What it prevents and/or catches:** prevents overwriting an edit made in the slide editor, at the development stage.
- **Long-term value:** the team lead edits the deck in its page; Claude edits its source. Without the rule, either can silently undo the other.
- **Evidence:** 1 occurrence: the 2026-12-04 republish of `cover.html` (version 40) replaced a version saved from the page seconds earlier, and the publish tool warned. Whether an edit was lost is not known: the cover sent was the one read at version 36 plus the team name.
- **Pros and cons:** pro: no lost slide edits. Con: one read per republish.
- **Prevention or control:** Prevention. **Extends:** `docs/slides/DECK.md`, which already names its source folder. **Effort:** 10 minutes, 1 file.
- **Options for implementing:**
  - a. Now, 10 minutes. Pro: applies from the next slide change. Con: none found. (Recommendation)
  - e. Skip for this sprint, but track it.
  - f. Skip.

### i7. The two latent defects from the fresh-eyes review

- **What it is:** fix the two defects kept for the retrospective (`docs/sprints/SPRINT_2_VALIDATION.md`, "Defects found and fixed this phase"): score files are written before the overwrite refusal runs, and the row-order check compares only split labels. The fix writes after the refusal and compares row identifiers.
- **What it prevents and/or catches:** prevents a refused run from leaving a new score file, and a row reorder from passing the check, at the development stage.
- **Long-term value:** both guard the link between a result and its per-row scores, which every reported number depends on.
- **Evidence:** 2 findings, 1 review (Sprint 2 Phase 5). Neither changes a current number. Root cause: the write and the check were placed before the guard that should precede them.
- **Pros and cons:** pro: the guards do what they say. Con: touches the result writers, which needs care with committed evidence.
- **Prevention or control:** Prevention. **Extends:** the existing overwrite refusal and row-order check. **Effort:** about 45 minutes (not measured), the result writers plus tests.
- **Options for implementing:**
  - a. Now, about 45 minutes. Pro: closed with the sprint. Con: changes evidence writers at close.
  - b. As F36, priority 40, about 45 minutes. Pro: done with care in a planned task. Con: open until then. (Recommendation: no current number is affected)
  - e. Skip for this sprint, but track it.
  - f. Skip.

### i8. A finished task's timer can be reopened

- **What it is:** `scripts/update_sprint_status.py` gains `--reopen-task X`, which starts a second interval for a finished task and adds it to the same actual.
- **What it prevents and/or catches:** prevents a fix to a finished task from becoming a new task only to get a timer, at the development stage.
- **Long-term value:** task counts and actuals stay true to the work.
- **Evidence:** 1 occurrence: the CI fix to Task P became Task X (#34) because `--start-task P` refused a finished task.
- **Pros and cons:** pro: one task per piece of work. Con: one more flag to maintain.
- **Prevention or control:** Prevention. **Extends:** `update_sprint_status.py`'s existing pause and resume flags. **Effort:** about 20 minutes, 2 files.
- **Options for implementing:**
  - b. As F37, priority 60, about 20 minutes. Pro: no cost now. Con: a workaround task until then.
  - e. Skip for this sprint, but track it, in case it recurs. (Recommendation: one occurrence, and the workaround is honest)
  - f. Skip.

### i9. The Phase 6 review of PR #18

- **What it is:** the code review of PR #18 that Phase 6 requires, which D8's answer moved after the merge. Scope per `CLAUDE.md`: `experiments/src/*.py`, `scripts/*` and `docs/*.md`, not the generated results.
- **What it prevents and/or catches:** catches defects in this sprint's code (the F25 qBraid path, F32, F33, the scanner change) before they reach `main`, at the testing stage.
- **Long-term value:** `main` is what the judges and later sprints build on.
- **Evidence:** PR #18 holds 63 commits since `develop`. Phase 5's one review found a real defect (Task I). The Phase 6 review has not run.
- **Pros and cons:** pro: the process's review is done before `main`. Con: 60 to 90 minutes (not measured), and the merge waits.
- **Prevention or control:** Control: it catches; prevention for this class is the cards' acceptance criteria and proofs, which ran. **Extends:** the Phase 6 step of `docs/SPRINT_EXECUTION_WORKFLOW.md`. **Effort:** 60 to 90 minutes.
- **Options for implementing:**
  - a. Now, before the merge to `develop`: the pr-review-toolkit review of PR #18 in the scope above; findings fixed or carded. Pro: `main` gets reviewed code. Con: the merge waits 60 to 90 minutes. (Recommendation, if the submission does not depend on the merge time)
  - b. After the merge, on `develop`, with findings as Sprint 3 items. Pro: the merge is not held. Con: `main` may carry an unreviewed defect.
  - f. Skip.

## Improvement Decisions

Team lead's answer, verbatim (2026-12-04): "e for all improvements".

| # (i1-in) | Title | Alternative taken (a-z) | Effort | Decision (now/backlog/skip) |
|---|---|---|---|---|
| i1 | The security-guidance prompt hook does less work per prompt | e | 0 | skip, tracked (master plan "Tracked, not scheduled") |
| i2 | The local gate runs the checks that turned CI red | e | 0 | skip, tracked (master plan "Tracked, not scheduled") |
| i3 | The confidentiality scanner writes UTF-8 to any console | e | 0 | skip, tracked (master plan "Tracked, not scheduled") |
| i4 | A decision about a specific value shows the value | e | 0 | skip, tracked (master plan "Tracked, not scheduled") |
| i5 | Task actuals count the time spent in runs | e | 0 | skip, tracked (master plan "Tracked, not scheduled") |
| i6 | Re-read the live deck file before each republish | e | 0 | skip, tracked (master plan "Tracked, not scheduled") |
| i7 | The two latent defects from the fresh-eyes review | e | 0 | skip, tracked (master plan "Tracked, not scheduled") |
| i8 | A finished task's timer can be reopened | e | 0 | skip, tracked (master plan "Tracked, not scheduled") |
| i9 | The Phase 6 review of PR #18 | e | 0 | skip, tracked (master plan "Tracked, not scheduled") |
