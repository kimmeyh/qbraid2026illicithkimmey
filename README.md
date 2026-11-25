# qbraid2026illicithkimmey

Team lead's entry for the qBraid 2026 quantum computing challenge ("illicit" track). Challenge facts, deadlines and deliverables: TBD, recorded in `docs/ALL_SPRINTS_MASTER_PLAN.md` "Challenge facts" at the first backlog refinement.

Remote: https://github.com/kimmeyh/qbraid2026illicithkimmey (private).

## How work is run

Work runs in sprints under the process carried over from the team lead's hsbc-qfraud-phase2 repository. Start with `CLAUDE.md`, then `docs/SPRINT_PROCESS.md`. The current sprint and phase are in `.claude/sprint_status.json`; `scripts/status_footer.py` prints them.

## Activation steps (once per clone)

Run from the repository root. Each step is one line.

```
git init -b main
git remote add origin https://github.com/kimmeyh/qbraid2026illicithkimmey.git
git config core.hooksPath .githooks
```

Then:

- Copy `.secrets-patterns.txt` into the repository root from the primary clone of another repository (it is gitignored and never committed). Without it, or with it empty, every commit is blocked.
- Create the venv (`docs/ENVIRONMENT.md`) and install `pytest pytest-xdist` until `experiments/requirements.txt` exists.
- Make the first commit on `main`, push it, then create `develop` from it, push it, and set `develop` as the GitHub default branch (`gh repo edit --default-branch develop`).
- Create the `sprint` and `card` labels (`gh label create sprint`, `gh label create card`).
- Sprint 1's branch is `feature/20261124_Sprint_1`, cut from `develop`. This is the only sprint branch cut from develop; every later one is cut from the previous sprint branch (workflow 6.6). The cut needs the token `allow_branch_from_base` because `block_branch_from_develop.py` blocks it otherwise.

## Layout

- `docs/` -- sprint process, planning, standards, ADRs (`docs/adr/`), agent prompts (`docs/agent_prompts/`), sprint records (`docs/sprints/`).
- `experiments/src/` -- code and tests. At present only the tests of the process tooling, and `injection.py` (`assert_can_fail`).
- `scripts/` -- process tooling (status, CI checks, commit-message gate, scans).
- `.claude/` -- Claude Code hooks and settings; `.githooks/` -- git hooks.
