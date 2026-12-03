# Submission Status and Team-Lead Actions

**Purpose**: What is ready to submit, what the pre-share review found, and the steps only the team lead takes (master plan F23 and F24).
**Audience**: The team lead.
**Status**: Written 2026-12-02, 8:25 PM Eastern, Sprint 2 Tasks T and U. The submission closes December 3, 11:59 PM CT (December 4, 12:59 AM Eastern), after a one-day extension (team lead, 2026-12-03; originally December 2). Claude does not submit, share or post anything outward.

## Ready

- **Deck, 8 slides** (a cover and 7 content slides; the challenge asks for 5 to 8). Text with a source for every number: `docs/slides/DECK.md`. Designed slides: the private Slides artifact named "Quantum-Augmented Detection of Illicit High-Value Payments", which exports to .pptx and PDF; its source is in `docs/slides/deck_source/`.
- **Prototype**: this repository, on `main` (`https://github.com/kimmeyh/qbraid2026illicithkimmey/tree/main`, D8 answer), once the team lead has merged PR #18 into `develop` and `develop` into `main`. `README.md` "For judges: start here" says what it is, where to read and how to run it.
- **Benchmark results** (optional for the challenge): `experiments/results/`.
- **Argument and roadmap**: `docs/slides/ADVANTAGE_ARGUMENT.md`, `docs/slides/ROADMAP.md`.

## Pre-share review (F23), run 2026-12-02

- **No team-lead `0*` file is tracked** at the repository root.
- **Confidentiality scan, outward documents** (README, deck text and slides, argument, roadmap, learning documents): 0 HIGH, 0 REVIEW.
- **Confidentiality scan, all tracked text files**:
  - 7 HIGH. Each is a scanner pattern or a test fixture of the scanner, not a leak: a token path in `block_frozen_history_rewrite.py`, a fake API key in `test_confidentiality_decode.py`, and the employer pattern in `scripts/confidentiality_scan.py` with its four test fixtures in `test_confidentiality_scan.py`.
  - **One needs your judgment:** the employer pattern names your employer in plain text, in a tracked file, since the first commit (`6c1c293`, carried over from hsbc-qfraud-phase2). A judge who opens `scripts/confidentiality_scan.py` can read it. Deleting it now does not remove it from git history.
  - 3 REVIEW: absolute local paths (`D:\Data\Harold\...`) in `CLAUDE.md`, `docs/ALL_SPRINTS_MASTER_PLAN.md` and `docs/EDB_PROPOSALS.md`. They show a local folder name, nothing more.
- **Outward readability**: 20 hits, all backlog card IDs (F15 to F33), "Sprint 1", or "F1" (the F1 score, a false hit). The card IDs resolve inside the shared repository (`docs/ALL_SPRINTS_MASTER_PLAN.md`). No change made.

## Team-lead actions, in order

1. Read the submission instructions in the qBraid Discord (item A3). They say the deck format and how to share the repository.
2. D8 is answered (the judges read `main`). D9 was answered on a condition that is not met; answer D10 (removing the employer name) in `docs/sprints/SPRINT_2_DECISIONS.md`. Then merge PR #18 into `develop`, and `develop` into `main`, after Claude's D10 changes are pushed.
3. Open the deck artifact, check slides 3 and 5 for text that overflows, then export it as the format the instructions ask for (.pptx or PDF).
4. Optional, before or after submitting: run the F25 hardware check on qBraid (steps below). Its result is not needed for the submission.
5. Submit the deck and give the judges read access to this repository, as the instructions say.
6. Tell Claude the submitted file and commit, so the hashes are recorded and the commit is tagged (F24).

## F25 hardware check: steps on qBraid

Claude never calls a device. Run these in a qBraid Lab terminal, from a clone of this repository. Each line is 80 characters or fewer.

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

- It writes `experiments/f25/counts_<device>.json`, and one record per job in `experiments/results/device_store/`. Before each send it refuses a job that was already sent, so a rerun after a stop never pays twice. Bring the counts file and that folder back to this clone, and Claude scores it with `hardware_kernel.py score`.
- Each circuit is 224 CNOTs deep in 8 qubits before transpiling, so device noise may dominate; that is what the check measures.
- The qBraid submit code follows the qbraid runtime API as documented (`QbraidProvider`, `get_device`, `run`, `result`); it was not executed here, so a first run may need a small fix.
