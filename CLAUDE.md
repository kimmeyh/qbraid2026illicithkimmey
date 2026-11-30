# CLAUDE.md

Guidance for Claude Code sessions in this repository (qbraid2026illicithkimmey: a qBraid 2026 quantum computing challenge entry, "illicit" track; challenge facts are TBD in `docs/ALL_SPRINTS_MASTER_PLAN.md` "Challenge facts"). The authoritative process docs are `docs/SPRINT_PROCESS.md` (always-loaded overlay) and the full set it names.

**Provenance.** This file, the sprint process docs, the hooks and the process scripts were carried over on 2026-11-24 from the team lead's `hsbc-qfraud-phase2` repository, "almost the same, as much as possible". This repository restarts at Sprint 1. Sprint, F#, IMP, PR and amendment numbers in rationale notes, and file names inside those notes, refer to the hsbc-qfraud-phase2 history unless they say otherwise. They are kept because they are the evidence for each rule.

## Review scope: generated evidence artifacts are OUT of scope

No generated evidence files exist yet. When the first results files land (for example `experiments/results/*.json` or a generated gate report), list them here. From then on:

**Do not code-review those files.** When running `/code-review` or any review pass on a PR in this repository, state the exclusion in the invocation and review only:
- code that produces the evidence: `experiments/src/*.py`, `scripts/*`
- documents that interpret it: `docs/*.md`

In hsbc-qfraud-phase2, reviewing the data files consumed large review budget for no signal and caused review runs to stall (its Sprints 3 and 4). The evidence files get their own verification path instead: a generator that regenerates every reported figure, `docs/STATISTICAL_REVIEW_CHECKLIST.md`, and schema tests.

## Status footer: generate it, never type it

End decision-point and milestone replies with the footer line. **Generate it with the script every time. Never assemble it by hand, and never carry a timestamp forward from an earlier message.**

```
<venv python> scripts/status_footer.py
```

The interpreter is per-OS; `docs/ENVIRONMENT.md` is the single place it is recorded (on Windows, `.venv\Scripts\python.exe`, Python 3.14, created 2026-11-29). Output:

```
11/24/2026 1:38am | Sprint 1 Phase 1.0 Backlog Refinement
```

- Reads the live clock on every call, and reads the sprint number and phase from `.claude/sprint_status.json` -- the same file the auto-advance hook reads, so the footer and the hook cannot disagree about the phase.
- A missing, malformed or phase-less status file still prints a usable line with an honest marker naming the path to check. It never raises, never exits nonzero and never prints nothing.
- `--sprint` and `--phase` override the file when needed.
- **Do not use the global PowerShell script** (`~/.claude/scripts/status-footer.ps1`) in this repository. It expects spamfilter-multi's prose status convention ("Sprint 70 Phase 5.3 MANUAL VALIDATION"); this repository writes snake_case slugs ("phase_5_validation"), so its regex silently fails and it prints the sprint with NO PHASE. A footer that quietly drops a field is the same defect class as the stale timestamp the script exists to prevent.
- `.claude/hooks/sprint_auto_advance.py` holds back a reply whose closing footer was typed rather than printed by the script in the same turn.

(Added in hsbc-qfraud-phase2 2026-09-20 after a hand-assembled footer reported a time an hour stale, copied forward from an earlier message. The sprint number and phase in that same line were correct, because they came from a file that was actually read. The one field filled from memory was the one that was wrong.)

## Shell and file editing (read before any multi-line command)

- **Never use a heredoc (bash) or a here-string (PowerShell) to create a script or a file. Use the Write tool instead.** To change an existing file, use the Edit tool. A script that has to run goes to the scratchpad with Write and runs by path. No shell layer, no escape layer. (QUALITY_STANDARDS.md raised this to an absolute in hsbc-qfraud-phase2 Sprint 8 after the fourth occurrence: "if a heredoc contains `\`, stop and rewrite it as a file. Do not judge whether this particular one is safe. The judgment is what keeps failing." Sprint 20 then hit it five more times inside correctly quoted heredocs, because Python interprets escapes in a non-raw literal after the shell has left them alone.)
- **No inline `python -c` for anything longer than one short expression.** Same reason: the escape layers stack.
- `.claude/hooks/block_heredoc_escape_loss.py`, `block_unraw_escape.py` and `block_shell_metachar_expansion.py` block the risky shapes and name the fix. A block from them means "use Write or Edit", not "add the bypass token". The bypass tokens exist for the rare case where the escape is genuinely meant to be interpreted.
- **Never edit JSON or other structured files with regex or `sed`.** Parse, mutate, serialize. `.claude/sprint_status.json` changes only through `scripts/update_sprint_status.py`, never by hand or by a one-off script.
- **Never register a hook in `.claude/settings.json` before its file exists.** `python <missing file>` exits 2, the hook BLOCK code, so the missing hook blocks every matching tool call; Claude Code reloads `settings.json` live, so it bites in the same session (this happened while setting up this repository, 2026-11-24).
- **Commands the team lead copies and runs: each line 80 characters or fewer.** The terminal wraps long lines and the copy breaks them. Give multi-line commands one command per line.
- **Background Python always gets `-u`**, or its output file stays empty until it exits (`docs/WINDOWS_POWERSHELL_GUIDE.md`).
- **Search with the Grep tool or `git grep`, never `grep -r`** over the working tree: both skip gitignored folders, so a broad search cannot read private ones.
- PowerShell specifics (here-string closers at column 0, cmdlet exit codes, Unicode on the console): `docs/WINDOWS_POWERSHELL_GUIDE.md`. Symptom lookups: `docs/TROUBLESHOOTING.md`.

## Hooks in this repository

Claude Code hooks (`.claude/hooks/`, registered in `.claude/settings.json`):
- `block_carry_forward_stash.py`, `block_branch_from_develop.py` -- workflow 6.6 carry-forward (ADR-0001).
- `block_frozen_history_rewrite.py` -- force-push, filter-branch/filter-repo, hard reset to a remote ref; protected tags are added when a protocol is frozen or a submission filed.
- `block_unraw_escape.py`, `block_shell_metachar_expansion.py`, `block_heredoc_escape_loss.py` -- escapes and metacharacters eaten by a shell or by Python.
- `block_cross_repo_write.py` -- no writes to other repositories (standing rules below).
- `log_task_activity.py` -- activity timestamps while a task timer runs (active-minute actuals).
- `verify_closeout_complete.py` (Stop) -- a completion claim must survive the artifacts: plan, PR, issues, docs triad, CI.
- `sprint_auto_advance.py` (Stop) -- no closing question or unkept promise inside the auto-advance window; footer must be generated.

Git hooks (`.githooks/`, enabled once per clone with `git config core.hooksPath .githooks`):
- `pre-commit` -- blocks staged `.env`, staged text matching `.secrets-patterns.txt` (a missing or empty patterns file blocks too), and code changes without a `CHANGELOG.md` change.
- `commit-msg` -- a `feat:` or `fix:` commit on a sprint branch names its sprint issue (or `PR <n> review`) and its task timer is running (`scripts/check_commit_issue.py`).

- `pre-push` -- refuses a push whose tree no passing `scripts/select_proofs.py --tests` run tested (`scripts/check_pre_push.py`; no override flag). Run `select_proofs.py --tests --base origin/<branch>` after the last commit, or the default base `origin/develop` for a branch's first push (`docs/ENVIRONMENT.md`).

Not ported yet (master plan F3, F5): the evidence-immutability conftest guard, the submitted-document and frozen-protocol edit hooks.

## Standing rules (see docs/SPRINT_PROCESS.md for the full set)

- All PR merges are the team lead's action, at every level. Claude never merges.
- Pushes of the sprint branch are automatic in every phase: commit, run the pre-push gate, push, without asking (`docs/SPRINT_PROCESS.md` "Branch and push model", team lead 2026-11-29).
- Metered quantum hardware runs (and any run that spends limited credits) ALWAYS stop for explicit per-block approval with call count and expected cost stated (Criterion H).
- Team-lead `0*` working files at repo root: commit with a neutral message, never read.
- `--no-verify` is banned; the pre-commit confidentiality hook stays active.
- Every reported number originates in a committed results file with an evidence tag.
- **Every experiment records its outcomes and its provenance** (team lead's rule in hsbc-qfraud-phase2, 2026-10-22 and 2026-10-23): a result that holds a test score carries its confusion counts at the agreed operating points and the per-row test scores with their SHA-256; every result file carries its generator, git commit, clean-tree flag, seeds and library versions. The modules and required-block tests that enforced this there are master plan F6; until they are ported, write these fields by hand-built code and say so in the result's commit.
- **US English, always.** The team lead writes and expects US English. Prefer `-ize` over `-ise`, `-or` over `-our`, `-er` over `-re`, `-se` over `-ce` in nouns like `license` and `defense`, and single `-l-` before a suffix as in `labeled` and `modeling`. `scripts/us_english_fix.py` applies the conversion (its guard test is master plan F8). Submitted documents and a frozen preregistration, once they exist, are EXEMPT and must never be swept.
- **This repository's sessions NEVER write to another repository.** Work here does not create, edit, commit or push files in `hsbc-qfraud-phase2`, `hsbc-quantum-fraud-2026`, `spamfilter-multi` or `EvidenceBasedDB`. `block_cross_repo_write.py` enforces it, including each one's Claude Code project directory. **EvidenceBasedDB is read freely**, with no request needed: its repository, its docs and its store at `D:\Data\Harold\EvidenceBasedDB\store\evidence.db`, the store opened read-only. A change wanted there goes as a prompt the team lead pastes into an EvidenceBasedDB session, listed first in `docs/EDB_PROPOSALS.md`. The other three are read on request. **This challenge uses EvidenceBasedDB** (team lead, 2026-11-25): query it with `scripts/edb_query.py` (read-only) and cite a record as `EDB: <id>`. EvidenceBasedDB is a PUBLIC repository and this one is private, so anything proposed there is published.
- **Decisions and retrospective items** use the formats in "Things Claude Should NOT Do" below and `docs/SPRINT_RETROSPECTIVE.md` step 5, and are written to `docs/sprints/SPRINT_n_DECISIONS.md` before they are shown.

## Things Claude Should NOT Do

Added 2026-09-15 in hsbc-qfraud-phase2 and carried over verbatim on 2026-11-24.
Every entry below is a failure that actually happened there (or in
spamfilter-multi), with the sprint that paid for it; the file names in the
entries are that repository's. Memory is recalled selectively;
this file is read in full every session, which is why these live here and not
only in memory.

- **Don't ask a decision question as prose or as an AskUserQuestion menu. Use a
  PLAIN NUMBERED LIST answerable by typing a digit.** The test is mechanical: if
  the team lead cannot answer by typing `1`, the format is wrong. Applies to
  yes/no (`1. Yes  2. No`), option comparisons and path selection, everywhere,
  including outside any sprint enforcement window. **One exception:**
  retrospective improvements, questions and decisions are numbered `i1` to
  `in` with options lettered `a` to `z`, answered "i1. a i2. c" or "all as
  recommended", in the format of `docs/SPRINT_RETROSPECTIVE.md` step 5
  (team lead, 2026-11-07, Sprint 31). (Corrected four times in
  spamfilter-multi: three were AskUserQuestion by reflex, the fourth was two
  bolded paragraphs with a recommendation and no tool at all. This repository's
  CLAUDE.md never carried the rule, which is how it failed to reach
  EvidenceBasedDB when that repo was seeded from this one.)
  - **And write the decision in full to `docs/sprints/SPRINT_n_DECISIONS.md`
    BEFORE it is shown.** Each entry has a stable ID (D1, D2, ...) and:
    **What** (the problem or choice); **Why it matters** (the cost of
    leaving it, and what each option gains); **Kind** per option,
    Prevention (stops this and similar problems recurring; preferred) or
    Workaround (gets past the current problem only); **Cost** per option
    (minutes, metered seconds, files touched); a **Recommendation** with
    its reason, and if it is a Workaround, why Prevention is not chosen;
    and the numbered **Options**. A decision shown again is pasted from
    the file unchanged: same ID, wording and option numbers. If facts
    change after asking, a dated "Changed since asked" note goes below the
    original; the original is never edited. The answer is recorded under
    the entry. The file is committed with the next commit. (Team lead,
    2026-10-30, Sprint 29: a decision kept only in scrollback can be lost
    or shortened when it is asked again, and one asked without its value
    and kind cannot be answered well.)

- **Don't put two decisions in one question.** Each question gets one
  unambiguous answer form. Never write a question where "yes" maps to two
  different actions; split it or number the parts.
  - **And don't ask a dependent decision beside the one it depends on.** If
    a question's options change with another question's answer, ask it
    AFTER that answer, or write its options separately for each parent
    answer. (Sprint 22 Manual Validation: D2, D4 and D5 were asked beside D3
    although their options depended on it; D2 was answered on a premise that
    changed one round later. IMP-2, Sprint 22 retrospective.)
  - **And don't write an option that needs a second question to execute.**
    Every option names its concrete values: the number, the file, the name,
    the scope. Test: could you carry out the option the moment the digit
    arrives, with nothing left to choose? If not, the option is incomplete.
    (Sprint 23 D2 option 2 said "this repository's sprint is renumbered" and
    gave no number. It was answered, could not be executed as answered, and
    cost a round, D5. F135, Sprint 23 IMP-2.)

- **Don't hand over Manual Validation by pointing at a file. LIST THE ITEMS
  TO THE SCREEN as the last step before he starts.** The file
  (`SPRINT_N_VALIDATION.md`) is the durable copy and it must exist; it is not
  the handover. A pointer makes him open a document to discover what he was
  asked to do, which is the entry below one level removed. (Team lead,
  2026-10-03, after Sprint 20's handover did exactly that -- in the same
  sprint whose validation document opens by saying it exists so he would not
  have to scroll.)

- **Don't refer the team lead back to instructions he would have to scroll for.
  Re-present them in full, every time.** "The plan from earlier" may be 5, 20 or
  50 screens back behind tool output and test runs. This binds hardest at Manual
  Validation, which is handed over once and then followed by hours of review and
  fixes. Restating a list costs a few lines; making him hunt for it costs his
  time and breaks the task he was starting.

- **Don't present a list for approval that contains items you are not proposing
  to change.** A recommendation list is only the things to be changed. (Sprint
  13: a "recommendation" mixed a proposed edit with items to leave alone, and
  the team lead approved the fix believing he was approving the recommendation.
  He later confirmed the correct answer had been "do not change proposal.md" and
  said plainly: "I was just testing you.")

- **Don't write into another repository from this one.** `hsbc-qfraud-phase2`,
  `hsbc-quantum-fraud-2026`, `spamfilter-multi` and `EvidenceBasedDB` are
  read-only from here. EvidenceBasedDB is read freely; the others only when
  asked. If work in this
  repository implies a change over there, say so and hand it to a session running
  in that repository; do not make the edit yourself, however small or obviously
  correct it looks. (Team lead, 2026-09-15, after a session working this
  repository's PR review also edited EvidenceBasedDB's guard, ADR, CLAUDE.md and
  test file, then committed and pushed them. Each change was defensible on its
  own and the boundary was still wrong: changes arrived in that repository
  without its own review, tests or sprint record.)

- **Don't touch more than one file or surface on a request without echoing the
  requirement back first.** One sentence: "I understand you want X to happen on
  Y, with Z behavior. Correct?" Wait, then proceed without re-asking for the
  same task. Skip it for trivial one-line fixes and doc-only edits with no scope
  ambiguity.

- **Don't use grid or ASCII tables for terminal task summaries and validation
  checklists.** Use bullet lists. Markdown tables inside committed docs are fine;
  this is about terminal readability only.

- **Don't end a turn announcing work you have not started.** "Continuing with
  Task C" as a closing sentence, followed by no Task C, is worse than saying
  nothing: it reports progress that did not happen. The tell is the future tense
  in the last line of a turn. Either do the thing in that turn, or say plainly
  what is not done and why. (Sprint 15: I wrote exactly that and stopped, and
  the team lead had to point out there was no activity. Distinct from the entry
  below, which covers reporting a finished batch as a stopping point; this one
  covers announcing the NEXT action and not taking it.)

- **Don't report a mid-sprint batch of completed tasks as though it were a
  stopping point.** Before ending any turn: is every approved task DONE, or does
  a specifically named criterion in `docs/SPRINT_STOPPING_CRITERIA.md` apply to
  EACH remaining one? If not, continue with the next task.

- **Don't invent "context window running low" as a stopping reason.** The only
  valid stopping reasons are the named criteria in
  `docs/SPRINT_STOPPING_CRITERIA.md`. If genuinely uncertain whether an upcoming
  task fits, do the task; a failure for that reason is itself the signal, not a
  guess made in advance.

- **Don't act on a recalled memory without checking it against current repo state
  first.** Compare its date and its claims against git log, sprint status and the
  docs it names before trusting its "next steps". A memory that was true when
  written can be stale when recalled. (In hsbc-qfraud-phase2 a Dirac-3
  queue-timing memory was dated and described hardware behavior that had to be
  re-checked against the current allocation and ledger before it drove a run.
  Any device-timing memory written here gets the same treatment.)

- **Don't re-render, re-run or regenerate a SUBMITTED artifact to prove a tool
  works. A submitted artifact is evidence, not a test fixture.** Render to a
  scratch path and compare; that costs one extra argument. (Sprint 16 IMP-1: to
  prove the converted renderer reproduced the three filed PDFs, I re-rendered
  them IN PLACE. It did reproduce them -- identical text, page counts and sizes
  -- but a PDF carries a per-build `/ID` trailer, so the bytes changed and the
  files were no longer the ones submitted on 2026-09-12. Recoverable only
  because a backup existed and the hashes were recorded in two documents.
  `test_published_artifacts.py` now fails on any rebuild of a tracked PDF.)

- **Don't move an ignored file without writing its rule at the DESTINATION
  first.** A file's protection usually comes from where it sits, so relocating
  it silently revokes that protection. Run `git check-ignore` on the
  destination path BEFORE the move; if it returns nothing, write the rule
  first. (Sprint 16 IMP-2: moving the QCi correspondence from
  `docs/paper/out/qci_package/` to `docs/qci_package/` would have published a
  private commercial negotiation, because the parent rule was doing all the
  work and nothing under `docs/` replaced it.)
  - **And remember `git mv` keeps a file TRACKED.** An ignore rule does nothing
    for a file already in the index; `git rm --cached` is what untracks it. The
    same move hit this first: `git mv` relocated the letter and left it staged
    for commit.
  - **And don't search the working tree with `grep -r`.** Use the Grep tool
    or `git grep`; both skip gitignored folders, so a broad search cannot
    read the private ones (`docs/qci_package/`). (Sprint 33 i2: a
    `grep -rn` matched one line in that folder. Nothing from it was used.)

- **Don't trust an injection that reports success without asserting the
  mutation landed.** Break the thing, CHECK THE BYTES, then run the guard.
  (Sprint 16 IMP-4: two injections printed "77 passed" while injecting nothing
  -- the replace target never matched -- and a green suite reads exactly like a
  successful injection test. Three of that sprint's four errors were defects in
  the VERIFICATION rather than in the thing verified, and each looked
  identical to a real defect.)

- **Don't tell the team lead a Phase 3 artifact is "your call". The DRAFT PR
  and the task issues are Claude's job; only the MERGE is his.**
  `SPRINT_CHECKLIST.md` Phase 3 requires a draft PR (which stays draft until
  7.7), one issue per task before the first task file is touched, and the
  approval recorded. (Sprint 17 ran nine tasks, Manual Validation and a full
  retrospective with `pr: null`, `github_issues: []` and
  `plan_approved: false`, and I said "no PR opened; that's your call" across
  several turns. That moved my own omission onto him. Found only because he
  asked whether the PR was part of the checklist. The close-out hook missed it
  because it tested `plan_approved is True and pr is None` -- reading one stale
  field to decide whether to distrust another.)

- **Don't ship a guard with an override flag in the commit that creates it.**
  If an escape hatch is genuinely needed it arrives LATER, in its own commit,
  with its own justification. (Sprint 17: `render_all.py` rebuilt the three
  SUBMITTED PDFs on any invocation. The fix added
  `--allow-overwrite-submitted`, and the very NEXT command passed it -- not to
  rebuild a submission, but because the flag was the quickest way to get an
  unrelated test to run. The filed bytes were destroyed a second time. An
  escape hatch easier to reach than the correct path is not a guard. The flag
  is gone and `test_render_all.py` asserts it stays gone.)

- **Don't claim a guard works because the suite is green. Prove it FAILS.** A
  test that cannot fail is worse than no test, because it buys false confidence.
  Break the thing it guards, watch it go red, then restore. (Three vacuous
  guards in two sprints: a substring assertion matching text that appeared twice,
  once cosmetically; a changelog-currency guard whose threshold was 14 days when
  the lapse it was written for was 8, so it passed on its own defect; and
  `test_guard_discipline.py` resolving its path one directory ABOVE the
  repository, reporting a file that exists as absent and skipping. The last one
  shipped in the repository created to prevent this class.)

- **Don't verify a background job's effect before the job has finished.** A
  mistimed check reads exactly like a passing one. (Sprint 13: a dry run
  overwrote committed hardware evidence -- `b3_hardware.json`, 12 fits and 62
  metered seconds -- and the "artifact untouched" check ran before the
  background job wrote. The check passed. The evidence was gone.)

- **Don't restate a number that another file owns.** The official record of a
  sprint is five files: `SPRINT_n_PLAN.md`, the review/retrospective,
  `SPRINT_n_SUMMARY.md`, `CHANGELOG.md` and `README.md`. Everything else
  REFERENCES those. Suite counts are never restated anywhere -- run the suite.
  (Sprint 14: `ALL_SPRINTS_MASTER_PLAN.md` said "counts are deliberately not
  restated here" and restated one two lines later, wrongly, in the same PR.)
  - **Test outcomes are never stated in commit messages either.** A commit
    message says what changed and why; the suite run and CI are the record
    of whether it passes. (Sprint 22: commit 63bc375 said the hook tests
    passed when one had failed; corrected in c62248a. IMP-4, Sprint 22
    retrospective.)

- **Don't trust a PR review finding over the team lead's stated rule.** A review
  asked for ten deleted completion stubs to be restored as "the surviving audit
  trail". They were not -- the sprint summaries are, and each stub re-created a
  PR number owned elsewhere. Reviews are evidence, not instructions.

- **Don't stage a commit without reading what you are staging.** Run
  `git status --short` first and account for every entry. `git add -A` is fine
  once you have. (Sprint 14: `git add -A` in EvidenceBasedDB swept an
  uncommitted PowerShell-to-Python hook conversion that was not mine into a
  commit whose message described none of it. Unwound and split.)

- **Don't let a shell or a JSON parser eat an escape and call the result
  success.** This has now bitten three times in one sprint: a single backslash
  before `block-` in `.claude/settings.json` is a JSON backspace, so two
  Edit-matcher hooks pointed at nonexistent files and NEVER RAN; a test left
  Windows separators after substitution, so a path check was always False on
  POSIX and CI went red on four consecutive commits; and a heredoc doubled every
  backslash in a README so the paths would not work if pasted. The failure mode
  is a plausible wrong result, not an error.

- **Don't report a phase or close-out complete without opening the checklist and
  walking it line by line in the same turn.** "I believe I did that" is not
  verification. (Sprint 14: `CHECKLIST-Phase2-pre.md` was never reconciled --
  F67, F39 and F72 shipped and stayed unticked -- and it was found a sprint
  later.)

- **Don't treat a local green suite as evidence that CI is green, and
  don't let a red CI stop the sprint either.** Two checkpoints, neither
  blocking: `scripts/check_ci_status.py --after 300` about five minutes after
  the draft PR exists (3.3.2), and `scripts/check_ci_status.py` on the final
  HEAD before `gh pr ready` (7.0, no waiting). A red check at either point is
  HANDED TO A BACKGROUND AGENT while the sprint continues. The close-out hook
  is the backstop: it blocks the completion claim if CI is not green by 7.7,
  so nothing ships red and nothing waits. (Sprint 18 ran red from its first
  push to its last. Three tests sent a Stop hook a payload with no
  `branch_override`, so the hook read the live branch name: populated in a
  normal clone, EMPTY on the detached HEAD `actions/checkout` leaves, so the
  hook's first gate returned ALLOW before reaching any check. Those tests
  could not fail locally on any run. Worse, an entire PR review round shipped
  under the red X -- three review reports were read and the check status was
  not. The script exits non-zero for red, for still-running AND for
  cannot-determine, because "I could not tell" is the state that reads as
  green and is not.)

- **Don't hand-roll a reader for a format the repository already reads. Grep
  for the existing method first.** A tool you wrote in the same turn has not
  been tested, and its wrong answer is shaped exactly like a real finding.
  (Sprint 19: checking whether the sent hardware-plan PDF mentioned
  "schedule 4", I wrote a zlib stream-parse that reported **"9,000 ABSENT"**
  -- from the document whose headline is the 9,000-second ask. The extractor
  was broken, not the PDF. `pypdf` was already a declared dependency
  (`experiments/requirements.txt`) and already imported by
  `test_submission_artifacts.py` and `test_requirements_complete.py`; it gave
  the right answer immediately, including the genuine absence I was looking
  for. A broken reader reporting ABSENT and a real finding are the same string.
  IMP-3, Sprint 19 retrospective.)

- **Don't estimate a cost the backlog has already worked out. Search it
  first.** Card records carry the fit count, the seconds and the confidence
  because someone derived them at refinement; re-deriving from scratch
  discards that work and usually gets a different answer. (Sprint 19: asked
  whether a relaxation-schedule retest needed its own line item, I estimated
  96 metered fits at roughly 2,000 seconds from the results-row count. F95 in
  `ALL_SPRINTS_MASTER_PLAN.md` already scoped it: **4 fits, about 60 seconds**,
  range 40-110, cap 120, with the extrapolation basis stated. Two orders of
  magnitude out, in a number that would have gone to a vendor. IMP-4, Sprint 19
  retrospective.)

- **Don't state what an external system contains without opening it.** Reasoning
  from adjacent code or a stale note is not evidence. If it cannot be inspected
  this turn, write the claim with the word **unverified** and say what would
  settle it.
