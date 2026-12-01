# Troubleshooting: symptoms, causes, and where the answer already lives

**What this is.** A symptom index. Every entry names something that went wrong, what actually caused it, and **where the authoritative answer lives**. Adapted 2026-11-24 from hsbc-qfraud-phase2 (created there 2026-10-03, IMP-2, Sprint 20 retrospective). Entries marked *(inherited)* happened in hsbc-qfraud-phase2 or spamfilter-multi; sprint numbers in them are that repository's. They are kept because the same tools, shells and workstation are used here.

**Why it exists.** The retrospective's category 9 asked for a "troubleshooting note" for nine retrospectives before one existed, so each finding was rediscovered by a later session.

**The rule this document follows.** It does **not** restate what another file owns -- that is the defect CLAUDE.md bans. Each entry is a pointer with just enough symptom text to be findable by search. If an entry and its target ever disagree, the target is right.

**How to use it.** Search this file for the symptom before debugging. A one-line lookup is cheaper than a rediscovery.

---

## Environment and interpreter

**Symptom: `ModuleNotFoundError` for a package that is installed.** *(inherited)*
A bare `python` on this machine is a different interpreter from the project's.
→ `docs/ENVIRONMENT.md` is the single place the interpreter is recorded.

**Symptom: a test passes locally and fails in CI, or the reverse.** *(inherited)*
CI runs ubuntu-latest; the workstation is Windows. Path separators, `fork` availability and installed tools all differ.
→ `docs/ENVIRONMENT.md` "CI"; `hooklib.normalize()` in `.claude/hooks/hooklib.py` for path separators.

---

## Tests that pass when they should not

**Symptom: a guard is green and the thing it guards is broken.** *(inherited)*
The most frequent defect class in hsbc-qfraud-phase2. Presence is not correctness: asserting a string exists is not asserting the thing it describes is true.
→ `experiments/src/injection.py` provides `Mutation`, `injected()` and `assert_can_fail()`. Break the thing, confirm red, restore.

Measured instances: a `--force` grep that matched the comment saying the flag must not exist; a `"270"` presence check that passed after the figure was deleted from the table that owned it, because seven prose mentions remained; a figure check that passed while the value was wrong by a factor of ten.

**Symptom: a source-scanning guard fails on a module that does not do what the guard says it does.** *(inherited)*
The guard matched a call pattern as text, and the module named the call in a docstring or comment. CI ran red on eight commits.
→ Scan code with comments and docstrings blanked, line numbers kept (hsbc-qfraud-phase2's source_scan module under experiments/src, `code_text(src)`; port it with the first source-scan guard).

**Symptom: a test skips instead of failing, and the suite reads green.** *(inherited)*
"Could not check" rendering as "clean". A skip is legitimate only when the fixture is genuinely unavailable, and the message must say nothing was checked. `pytest.ini` sets `-rs` so every skip reason prints.

**Symptom: a test fails for days during planning, then passes.** *(inherited)*
It is reading live sprint state rather than a pinned payload. Tests pass their own status payloads (see `experiments/src/test_closeout_plan_gate.py`).

**Symptom: an injection proof passes, then the next run's baseline is already red, and the file on disk is correct.** *(inherited)*
A same-size mutation ("= 2" to "= 1") and its restore in the same second match the cached bytecode's mtime and size, so a reload ran the mutated module.
→ `injection._drop_bytecode`, called on every write.

**Symptom: `check_ci_status.py` prints "gh timed out after 3s" while `gh run list` answers at once.** *(inherited)*
The 3 s limit is the Stop hook's budget.
→ From the command line it is 20 s with one retry (the docstring of `_run` in `scripts/check_ci_status.py`).

**Symptom: a suite run reports "1 failed" and no test name.** *(inherited)*
The output was piped to a tail, which cut off the `FAILED` line.
→ `SPRINT_CHECKLIST.md` Phase 5, the full-suite item: run with `-rf`, write the whole output to a file, then read its summary.

**Symptom: a parallel suite run (`-n auto`) fails many unrelated files with MemoryError or crashed xdist workers.** *(inherited)*
The workers together use more memory than this workstation has.
→ Rerun only the failed files serially (`-p no:xdist`). Treat a failure as a code fault only if it also fails there.

**Symptom: a `fix:` or `feat:` commit is BLOCKED with "needs a task timer running" right after the task was finished.** *(inherited)*
The timer was finished before the commit. Commit first, then `--finish-task`; a finished task cannot be resumed.
→ `scripts/check_commit_issue.py`.

---

## Escapes eaten in transit

**Symptom: a file contains a real newline where `backslash-n` was written, or a `.replace()` reports success and changes nothing.** *(inherited)*
Two different layers produce this, and the fix differs:

- An **unquoted** heredoc lets bash expand the body first.
- A **quoted** heredoc is safe from bash, and then Python interprets the escape itself because the string literal is not raw. A `b""` literal does this too; only `r""`, `rb""` and `br""` are exempt.

→ `.claude/hooks/block_heredoc_escape_loss.py` blocks both, with the fix list in its block message. **Preferred fix: do not use a heredoc. Use the Write tool to create the file (a script goes to the scratchpad and runs by path) or the Edit tool to change one.** No shell, no escape layer. `docs/QUALITY_STANDARDS.md` makes this absolute: a heredoc containing a backslash is a defect.

**Symptom: a JSON config key points at a file that does not exist, and the hook never runs.** *(inherited)*
A single backslash in a JSON string is an escape. `\b` is a backspace.
→ CLAUDE.md, "don't let a shell or a JSON parser eat an escape".

**Symptom: a PowerShell command fails with a parse error near `'@`.** *(inherited)*
A here-string closer was indented. It must sit at column 0.
→ `docs/WINDOWS_POWERSHELL_GUIDE.md` item 5. Prefer a file written with the Write tool for anything multi-line.

---

## Hooks

**Symptom: EVERY Edit/Write (or every Bash) call is blocked right after `.claude/settings.json` changed.** (2026-11-24, this repository's setup)
A hook registered in `.claude/settings.json` points at a file that does not exist. `python <missing file>` exits 2, which is the hook BLOCK code, so the missing hook blocks every matching tool call. Claude Code reloads `.claude/settings.json` live, so this bites in the same session.
→ Register a hook only after its file exists; `experiments/src/test_hook_registration.py` checks every registered path. To recover, fix `.claude/settings.json` with a tool the broken matcher does not cover.

**Symptom: a reply is held back with "The closing footer line was typed, not generated".** *(inherited)*
The reply ended with a status-footer line that no `status_footer.py` run in the same turn printed -- typed by hand, carried forward from an earlier turn, or edited after generation.
→ Run `scripts/status_footer.py` in this turn and end with its exact output. The check is in `.claude/hooks/sprint_auto_advance.py`; tests in `experiments/src/test_footer_generated.py`.

**Symptom: a Stop hook does not block when it should.** *(inherited)*
A hook killed at its configured timeout produces **no exit code**, so it cannot block -- a timeout fails OPEN.
→ `.claude/hooks/verify_closeout_complete.py` carries the budget arithmetic at the point of ordering, and `test_ci_status.py` enforces that the sum of internal subprocess timeouts fits the configured budget.

**Symptom: a hook passes on a detached HEAD and fails in a normal clone, or the reverse.** *(inherited)*
`git branch --show-current` returns empty on the detached HEAD that `actions/checkout` leaves. A hook gating on the branch name returns ALLOW before reaching any check.
→ Supply `branch_override` in the payload in tests.

**Symptom: "BLOCKED: cross-repository write" on a command that only edits this repository, or only reads from another.** *(inherited)*
`block_cross_repo_write.py` matches a forbidden repository's name anywhere in a write command, not only in its destination. A `sed -i` whose expression mentions a forbidden repository is blocked, and so is a `cp` whose SOURCE is a folder with that name. Deliberate, and not to be worked around by hiding the name.
→ Edit text with the Edit tool. For a copy from such a folder, ask the team lead to run it (`! cp ...`).

---

## Quantum hardware and cost (lessons inherited from hsbc-qfraud-phase2)

**Symptom: a cost estimate disagrees with another record of the same block.**
Estimates were written at different times against different knowledge, and none was retired when the next arrived.
→ The read list in the capability pre-flight (`docs/SPRINT_PLANNING.md`). Give each balance and estimate one owning file.

**Symptom: the provider rejects a job with a malformed-request error.**
The request was built by hand instead of by the provider's library.
→ Submit through the provider SDK, and copy the proven runner once one exists (capability pre-flight).

**Symptom: the cost ledger shows hardware calls nobody launched.**
A test invoked a metered runner and checked for a refusal only after the subprocess returned; once the window opened, the run went ahead.
→ Metered runners must refuse inside any pytest process; a refusal test stubs the action it blocks (`SPRINT_CHECKLIST.md` Phase 4).

**Symptom: something is reported "not defined here" or "blocked on the team lead", and it exists.**
Absence was asserted without a search.
→ The absence rule in the capability pre-flight (`docs/SPRINT_PLANNING.md`).

**Symptom: a simulator or classical-proxy result is read as a device result.**
A proxy solving the identical problem is easy to treat as a device prediction. It is not. Rows carry `evidence_tag: PROJ` or `SIM` with zero metered cost.

---

## Shell, paths and tooling on this workstation *(inherited)*

**Symptom: a grep or ripgrep pattern containing a Windows path matches nothing.**
Backslashes in the pattern are read as escape characters.
→ Use forward slashes in patterns on every platform, including Windows: `grep -r "D:/Data/Harold/github" .` rather than `D:\Data\...`. Relative paths (`grep -r "docs/SPRINT" .`) avoid the question entirely.

**Symptom: `git push` or `git fetch` fails with "SSL peer certificate or SSH remote key was not OK", having worked the day before with no config change.**
Norton's encrypted-connections scanning intercepts the TLS connection to GitHub and re-signs it with a Norton root. Git-for-Windows validates against a bundled CA file that does not contain that root, so validation fails. A silent Norton LiveUpdate can re-enable interception, which is why it breaks unpredictably.

Diagnose by reading the issuer:

```
echo | openssl s_client -connect github.com:443 -servername github.com 2>/dev/null | openssl x509 -noout -issuer
```

A Norton issuer confirms interception; Sectigo or DigiCert is GitHub's real CA. Durable fix: `git config --global http.sslBackend schannel`. Do **not** set `http.sslVerify false` -- that disables the check that would reveal a real interception.

**Symptom: a long background Python job's output file stays empty.**
Python buffers stdout when it is redirected.
→ Always pass `-u` (`docs/WINDOWS_POWERSHELL_GUIDE.md`).

**Symptom: a command the team lead copies from the terminal breaks when pasted.**
The terminal wraps long lines, and the copy keeps the wrap.
→ Commands for the team lead to run: every line 80 characters or fewer, multi-line where needed.

---

## Documents of record *(inherited)*

**Symptom: a submitted or sent artifact's bytes changed.**
Re-rendering a PDF changes its `/ID` trailer even when the content is identical, so the file is no longer the one that was filed.
→ CLAUDE.md, "don't re-render a SUBMITTED artifact". Pin filed artifacts by sha256 in a test once any exist.

**Symptom: a figure in one document disagrees with the document that owns it.**
A number restated in a second place drifts.
→ CLAUDE.md, "don't restate a number that another file owns". Suite counts are never restated anywhere.

---

## Adding to this file

Add an entry when a category-9 finding has an authoritative home. One symptom line, one cause line, one pointer. If there is no home yet, the entry is premature: write the fix first, then point at it.
