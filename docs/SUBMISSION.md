# Submission Status and Team-Lead Actions

**Purpose**: What is ready to submit, what the pre-share review found, and the steps only the team lead takes (master plan F23 and F24).
**Audience**: The team lead.
**Status**: Written 2026-12-02, 8:25 PM Eastern, Sprint 2 Tasks T and U. The submission closes December 3, 11:59 PM CT (December 4, 12:59 AM Eastern), after a one-day extension (team lead, 2026-12-03; originally December 2). Claude does not submit, share or post anything outward.
**Update, 2026-12-08 (Sprint 2 D19):** the entry is not being submitted (team lead, 2026-12-08; master plan F24). The team-lead actions below are kept as written. The hardware steps are now the run guide, and the F34 check has run on Rigetti Cepheus (`experiments/results/hardware_kernel_f34_aws_rigetti_qpu_cepheus-1-108q.json`).

## Ready

- **Deck, 8 slides** (a cover and 7 content slides; the challenge asks for 5 to 8). Text with a source for every number: `docs/slides/DECK.md`. Designed slides: the private Slides artifact named "Quantum-Augmented Detection of Illicit High-Value Payments", which exports to .pptx and PDF; its source is in `docs/slides/deck_source/`.
- **Prototype**: this repository, on `main` (`https://github.com/kimmeyh/qbraid2026illicithkimmey/tree/main`, D8 answer), once the team lead has merged PR #18 into `develop` and `develop` into `main`. `README.md` "For judges: start here" says what it is, where to read and how to run it.
- **Benchmark results** (optional for the challenge): `experiments/results/`.
- **Argument and roadmap**: `docs/slides/ADVANTAGE_ARGUMENT.md`, `docs/slides/ROADMAP.md`.

## Pre-share review (F23), run 2026-12-02

- **No team-lead `0*` file is tracked** at the repository root.
- **Confidentiality scan, outward documents** (README, deck text and slides, argument, roadmap, learning documents): 0 HIGH, 0 REVIEW.
- **Confidentiality scan, all tracked text files**:
  - Rescanned 2026-12-04 after D11 (the employer-name rule retired, Task Y, #35): 203 tracked text files, 2 HIGH, 15 REVIEW. Each HIGH is a fixture, not a leak: a token path in `block_frozen_history_rewrite.py` and a fake API key in `test_confidentiality_decode.py`. The old employer name is in no tracked file; git history keeps it (D10).
  - The 15 REVIEW are absolute local paths (`D:\Data\Harold\...`) in process documents and sprint records, and a test fixture's sample email and machine name. They show a local folder name, nothing more.
- **Outward readability**: 20 hits, all backlog card IDs (F15 to F33), "Sprint 1", or "F1" (the F1 score, a false hit). The card IDs resolve inside the shared repository (`docs/ALL_SPRINTS_MASTER_PLAN.md`). No change made.

## Team-lead actions, in order

1. Read the submission instructions in the qBraid Discord (item A3). They say the deck format and how to share the repository.
2. D8 is answered (the judges read `main`). D9 was answered on a condition that is not met; answer D10 (removing the employer name) in `docs/sprints/SPRINT_2_DECISIONS.md`. Then merge PR #18 into `develop`, and `develop` into `main`, after Claude's D10 changes are pushed.
3. Open the deck artifact, check slides 3 and 5 for text that overflows, then export it as the format the instructions ask for (.pptx or PDF).
4. Optional, before or after submitting: run the F25 hardware check on qBraid (steps below). Its result is not needed for the submission.
5. Submit the deck and give the judges read access to this repository, as the instructions say.
6. Tell Claude the submitted file and commit, so the hashes are recorded and the commit is tagged (F24).

## F25 and F34 hardware checks: steps on qBraid

Written for the team lead on 2026-12-02. Since 2026-12-04, Claude also runs 0-credit qBraid devices itself, and priced devices with the team lead's per-run approval (`CLAUDE.md`, standing rules). Run these in a qBraid Lab terminal, from a clone of this repository. Each line is 80 characters or fewer.

- **F34** (the shallower check, 1 repetition of the feature map) is the same commands with `--reps 1` added. It is the check that ran on hardware: Rigetti Cepheus (`aws:rigetti:qpu:cepheus-1-108q`), 10 tasks, 10,000 shots, 2026-12-08. It passed its rule by 0.009 (off-diagonal error 0.523 against 0.532 for fully depolarized noise), near the noise floor (`experiments/results/hardware_kernel_f34_aws_rigetti_qpu_cepheus-1-108q.json`).
- **Send all jobs first** (Sprint 2 D16): the run sends every job before it reads the first result, so a long queue on one job does not hold back the others.

```
git clone -b main https://github.com/kimmeyh/qbraid2026illicithkimmey.git
cd qbraid2026illicithkimmey
pip install qiskit qiskit-aer qbraid numpy scipy
python experiments/src/hardware_kernel.py run --backend aer
python experiments/src/hardware_kernel.py run --device DEVICE_ID
```

- The last line is a dry run. It prints "10 tasks, 10000 shots" and submits nothing.
- Read the device's price per task and per shot on qBraid. The cost was not read by Claude: it is unverified.
- To submit, run it again with the counts typed back:

```
python experiments/src/hardware_kernel.py run --device DEVICE_ID \
    --run --confirm-tasks 10 --confirm-shots 10000
```

- Each job's id is recorded as soon as it is sent. If a run stops, running the same command again fetches the jobs already sent by their ids and sends only the rest (Task Z, #36).
- It writes `experiments/f25/counts_<device>.json`, and one record per job in `experiments/results/device_store/`. Before each send it refuses a job that was already sent, so a rerun after a stop never pays twice. Bring the counts file and that folder back to this clone, and Claude scores it with `hardware_kernel.py score`.
- Each circuit is 224 CNOTs deep in 8 qubits before transpiling, so device noise may dominate; that is what the check measures.
- The qBraid submit code follows the qbraid runtime API (`QbraidProvider`, `get_device`, `run`, `result`). It was written before any device run; it has since run on qBraid's free simulator and on Rigetti Cepheus (`experiments/results/hardware_kernel_f25_qbraid_qbraid_sim_qir-sv.json`, `experiments/results/hardware_kernel_f34_aws_rigetti_qpu_cepheus-1-108q.json`).
