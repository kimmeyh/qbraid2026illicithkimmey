# qbraid2026illicithkimmey

An entry for the 2026 Quantum Applications Hackathon (qBraid, NQAC, Polsky Center), Challenge 3 with Northern Trust: "Detecting illicit money movement in high-value payments".

## For judges: start here

**What this is.** A two-stage hybrid detector. Gradient-boosted trees on graph features score every payment in the IBM AML data (HI-Small). The 2,000 highest-scored payments per period are then re-scored by a support vector machine on an 8-qubit quantum kernel, run on a local simulator. Classical second stages re-score the same payments as controls. Each comparison's rule was committed before its run.

**What we found.** No quantum advantage at 8 qubits, and we say so. Tuned, the quantum kernel ties a tuned classical kernel and beats stage 1, but a classical additive model beats it. On data with a known quantum edge, our kernel did not find it; a kernel matched to the process did.

**Where to read:**

- The deck: `docs/slides/DECK.md` (text with a source for every number) and `docs/slides/deck_source/` (the designed slides).
- Judging question 1, the advantage argument: `docs/slides/ADVANTAGE_ARGUMENT.md`.
- Judging question 3, the roadmap: `docs/slides/ROADMAP.md`.
- The results: `experiments/results/*.json`. Each holds its provenance (generator, commit, seeds, library versions) and, where it scores the test set, its per-row score hash.
- The pre-registered cards: `docs/ALL_SPRINTS_MASTER_PLAN.md` (F15 to F18, F25, F27 to F33).
- Plain-language background: `docs/learning/`.

**How to run it** (Windows shown; Linux uses `.venv/bin/python`). Python 3.14.

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r experiments/requirements.txt
```

Put the Kaggle IBM AML HI-Small files in `data/raw/ibm_aml/` (`data/MANIFEST.md` lists the files and their hashes). Then, in order:

```
.venv\Scripts\python.exe experiments/src/profile_data.py
.venv\Scripts\python.exe experiments/src/baseline.py
.venv\Scripts\python.exe experiments/src/quantum_kernel.py --seed 0
.venv\Scripts\python.exe experiments/src/quantum_kernel.py --seed 1
.venv\Scripts\python.exe experiments/src/benchmark.py
.venv\Scripts\python.exe experiments/src/bandwidth.py
.venv\Scripts\python.exe experiments/src/classical_bar.py
.venv\Scripts\python.exe experiments/src/tier1_screen.py
```

The positive control also needs the SPECTRA Energy file in `data/raw/spectra/` (`data/MANIFEST.md`):

```
.venv\Scripts\python.exe experiments/src/positive_control.py
```

A script refuses to replace a committed result unless given `--replace REASON`. Tests: `.venv\Scripts\python.exe -m pytest experiments/src -q`.

**Hardware check on qBraid** (F25, and the shallower F34 with `--reps 1`): `experiments/src/hardware_kernel.py`. Its docstring gives the three steps. It submits nothing unless given `--run` and the task and shot counts. F25 was checked on simulators only (`experiments/results/hardware_kernel_f25_aer_falsifier.json`, `experiments/results/hardware_kernel_f25_fake_garnet.json`). F34 ran on Rigetti Cepheus through qBraid and passed its rule by a thin margin, near the noise floor (`experiments/results/hardware_kernel_f34_aws_rigetti_qpu_cepheus-1-108q.json`).

**The rest of this repository** is development tooling: the sprint process, hooks and their tests. It is not part of the entry.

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
- `experiments/src/` -- the pipeline, the experiments and their tests; `experiments/results/` -- the committed results.
- `scripts/` -- process tooling (status, CI checks, commit-message gate, scans).
- `.claude/` -- Claude Code hooks and settings; `.githooks/` -- git hooks.
