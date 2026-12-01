# Environment: creating the venv and invoking the interpreter

**Purpose**: The one place this repository records how to build its environment and how to run Python in it. Everything else references this file rather than restating a path.
**Audience**: Claude Code sessions; the team lead.
**Last Updated**: 2026-11-24 (adapted from hsbc-qfraud-phase2; sprint and IMP numbers below refer to that repository's history)

**Why one place.** In hsbc-qfraud-phase2 the interpreter path was written out in 21 places across 16 files, and it is not discoverable from the environment: a bare `python` on this machine is a different interpreter from the one the project uses. A session got that wrong in Sprint 15, reported nine test modules as failing for a missing `sklearn`, and the dependency was installed all along. The wrong interpreter produces a plausible wrong answer rather than an error (Sprint 15 retrospective, IMP-4).

## Create the environment

**Windows**

```
py -3.14 -m venv .venv
.venv\Scripts\python.exe -m pip install -r experiments/requirements.txt
```

**Linux, including WSL**

```
python3.14 -m venv .venv
.venv/bin/python -m pip install -r experiments/requirements.txt
```

`experiments/requirements.txt` (master plan F2, Sprint 1 Task C) holds the test packages and the project libraries. Both CI jobs install from the same file with `pip install -r experiments/requirements.txt`, so a CI run and a local run use the same libraries. A card that adds a library adds it to this file in the same commit.

Python version: 3.14 (team lead, Sprint 1 D5, 2026-11-29). The Windows venv was made from `C:\Python314\python.exe` on 2026-11-29. CI runs 3.14 too (see "CI" below). When a result depends on library versions, add a pinned lock file (`experiments/requirements-lock.txt`) and record here which pins are load-bearing.

**Then enable the tracked git hooks, once per clone, on any OS:**

```
git config core.hooksPath .githooks
```

`.githooks/pre-commit` blocks a staged `.env`, staged text matching the local `.secrets-patterns.txt`, and a commit that changes code without changing `CHANGELOG.md`. `.githooks/commit-msg` refuses a `feat:` or `fix:` commit on a sprint branch that names no sprint issue or whose task timer is not running (`scripts/check_commit_issue.py`). Git does not run a tracked hook until `core.hooksPath` is set (IMP-3, Sprint 22 retrospective). `.secrets-patterns.txt` is gitignored and is copied by hand to each clone and worktree. Without it, or with it empty, every commit is blocked, because an unscanned commit is not a clean one (F134, Sprint 24).

`.githooks/pre-push` refuses a push whose tree no passing `scripts/select_proofs.py --tests` run tested, with the tree committed (only `.claude/sprint_status.json` may differ) and a base the remote branch already contains. Run `select_proofs.py --tests --base origin/<branch>` after the last commit, then push; for a branch's first push, use the default base, `origin/develop`. A push of commits already on the remote branch or on `origin/develop` (a tag, for example) needs no run (hsbc-qfraud-phase2 Sprint 32 i2; `scripts/check_pre_push.py`; ported 2026-11-28). There is no override flag.

`experiments/src/test_refusal_coverage.py` runs `coverage` and `diff-cover`, which CI installs and the venv has. An interpreter without `diff-cover`, or with `coverage` older than 7.10 (which ignores `.coveragerc`'s `patch = subprocess`), fails that file: use the venv.

**A venv is per-OS and is NOT shared.** A Windows `.venv` has `Scripts/` and `python.exe`; a Linux one has `bin/` and `python`. They are not interchangeable, so anyone moving between Windows and WSL builds a second one. `.venv/` is gitignored for that reason.

## Invoke the interpreter

| OS | Interpreter |
|---|---|
| Windows | `.venv\Scripts\python.exe` |
| Linux, WSL | `.venv/bin/python` |

So a test run is:

```
.venv\Scripts\python.exe -m pytest experiments/src -q      # Windows
.venv/bin/python -m pytest experiments/src -q              # Linux
```

**Do not use a bare `python`** once the venv exists. It resolves to whatever is first on PATH, which on a developer machine is usually a system install with none of the pinned dependencies. The failure is a plausible import error that reads like a broken checkout.

## Quantum providers and metered resources

Every metered run stops for approval with its call count and expected cost stated (Criterion H, `docs/SPRINT_STOPPING_CRITERIA.md`). Credentials never live in the repository (ADR-0002).

- **Provider offered by the challenge**: qBraid. Teams can opt in to qBraid licenses and credits for QPUs, GPUs and CPUs (challenge page). This entry OPTS IN (team lead, 2026-11-30, Sprint 1 Task A, F10). The credit amount is not known yet; it is recorded here when qBraid grants it. The opt-in is not approval to run: every metered run still stops for approval per block (Criterion H). F25 stays on HOLD until F18 shows a result worth a hardware check.
- **SDK and simulator**: chosen by the F16 ADR (Sprint 3), and added to `experiments/requirements.txt` by that card. Simulator runs on this machine are not metered.
- **Default device**: none; set when the F16 ADR names one and the opt-in exists.
- **Data source credentials**: the Kaggle CLI reads the team lead's local Kaggle credentials (outside the repository; never read by Claude). Kaggle downloads are not metered.

## CI

`.github/workflows/ci.yml` runs on `ubuntu-latest` with `python-version: 3.14`, the local venv's version (Sprint 1 D7, 2026-11-29). Both jobs install from `experiments/requirements.txt` (Sprint 1 Task C), so a green CI run and a green local run are the same run.

The hooks in `.claude/hooks/` are Python, not PowerShell, so they run on the Linux CI runner as well as on Windows (hsbc-qfraud-phase2 F78).
