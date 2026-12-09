# Sprint 2 Plan: Baseline, Quantum Prototype and the Evidence Guards

**Sprint**: 2
**Branch**: `feature/20261201_Sprint_2`
**Scope**: the team lead's selection (Sprint 2 D1 answer, 2026-12-01): F15, F16, F17, F18, F19, F3, F6, F7. Defined scope: nothing else is in this sprint (`docs/SPRINT_PLANNING.md` "Defined-scope rule").
**Status**: APPROVED by the team lead 2026-12-01 (Phase 3.7) with D2 option 1, D3 option 1 and D4 option 1 amended: the selected scope is kept, with no time-based warning or question ("no time limit, no warning, no question, just keep going").

## Objective

Score the classical baseline on the committed split, choose and build the quantum component on a simulator, compare the two on the same rows, and write the advantage argument from that evidence; then put the evidence guards and learning documents in place. The deadline is December 2, 11:59 PM CT (December 3, 12:59 AM Eastern).

## Card estimates and dependencies (recorded first)

| Task | Card | Owner | Est | Runtime | Depends on |
|---|---|---|---|---|---|
| A | F16 Quantum approach decision, ADR | Claude; approval by the team lead (D2) | 45m | none | none |
| B | F15 Classical baseline with graph features | Claude | 110m | about 3 to 5 min (measured components below) | none |
| C | F17 Quantum component prototype on a simulator | Claude | 120m (timebox) | `[unbounded]` until A names the lane; a pilot inside C sizes it before any full run | A (approved), B |
| D | F18 Hybrid against classical benchmark | Claude | 60m | about 1 to 3 min plus C's run | C |
| E | F19 Quantum advantage argument with cited evidence | Claude | 45m | none | A; D if its result exists |
| F | F3 Evidence-immutability guard in the root conftest.py | Claude | 45m | none | none |
| G | F6 Results store, provenance and outcome records, part 2 | Claude | 75m | none | D3 |
| H | F7 Learning documents and their guard | Claude | 60m | none | none (reads B, D and E results if they exist) |

**Total, derived from the cards: 560 minutes estimated** (45 + 110 + 120 + 60 + 45 + 45 + 75 + 60). **Sourcing allowance** (`SPRINT_PLANNING.md`, writing sprints): 30% of the three writing cards A, E and H (150 minutes) = 45 minutes, so **605 minutes with the allowance**. The critical path is A, then C, D and E (270 minutes); B runs while A waits for approval (D2). F, G and H depend on nothing in the path.

Calibration (`docs/VELOCITY_LOG.md`): Sprint 1 code cards ran 0.58 to 0.63 of estimate (B's 20-minute provenance part, F and G: 140 minutes, expected about 85); its only analysis card on this dataset ran 1.38 (B's 90-minute baseline, C and D are `[no-history]`: 270 minutes, expected 270 to 380); inherited docs cards ran 0.5 to 0.7 (A, E and H with the allowance: 195 minutes, expected 100 to 140). **Expected actual: about 455 to 605 active minutes.** At Sprint 1's wall-clock rate (about 1.95 times estimate, mostly gate runs) that is about 18 to 20 hours; see Risks.

Order of work: A, B (while A awaits approval), C, D, E, F, G, H. Each task pushes once, at its end (one gate run per task), within the standing push rule.

**Runtime measured at the capability pre-flight (2026-12-01, scratch venv, real HI-Small rows):** load 5,078,345 rows 5.9 s; train-fitted degree maps 9.8 s; a 24-hour rolling count per source account over all rows 14.3 s; XGBoost 200 trees (`hist`) on the 3,046,861 train rows 9.8 s; directed cycles of length 4 or less on the largest day (2022-09-01, 1,114,921 rows, 437,073 accounts) 10.5 s, 54 cycles. The dominant term in B is the per-day cycle search, 18 days of at most about 10.5 s each, about 3 minutes; every other step is under 15 s.

## Tasks and acceptance criteria

### A. F16 Quantum approach decision, ADR

Audience (`SPRINT_PLANNING.md` "Audience-first rule"): the team lead, who approves the lane, and later the judges through F19, who must believe the approach is plausible and honestly bounded.

- [ ] `docs/adr/0014-quantum-approach.md` from `docs/adr/template.md` compares the challenge's three lanes (a quantum classifier for rare events; a quantum generative model that adds scarce positives; quantum optimization that finds suspicious subgraph patterns) and chooses one, with the alternatives and why they lost.
- [ ] Each evidence claim cites `EDB: <id>` (checked with `scripts/edb_query.py show`) or a committed result; at least the three records the F16 card names are weighed.
- [ ] It names the SDK and the local simulator with versions that install from Python 3.14 wheels (pre-flight: qiskit 2.6.2 with qiskit-aer 0.18.4, pennylane 0.45.1 with lightning 0.45.0, qbraid 0.13.1), the problem size the simulator runs in minutes, and how the component meets the F15 pipeline.
- [ ] It states that no qBraid device or other metered resource is used in this sprint (Criterion H).
- [ ] Approval per D2.

### B. F15 Classical baseline with graph features

- [ ] `provenance.write_result` refuses a scored result that lacks confusion counts at both operating points (0.5 and the validation-chosen threshold) on both test sets (full test, and test without the tail), as `docs/PROTOCOL_SPLIT.md` section 4 requires. One test per missing point and per missing set (four), in each of which only that one is missing, each proven red with `assert_can_fail` in the same commit.
- [ ] `experiments/src/baseline.py` builds features and trains one gradient-boosted classifier (XGBoost) on the split in `docs/PROTOCOL_SPLIT.md`:
  - every feature of a row uses only transactions at or before that row's timestamp, or statistics fitted on train only; a test shows that adding a later transaction leaves an earlier row's features unchanged, proven red;
  - features: amount, payment format and currencies; per-account fan-in and fan-out and 24-hour windowed counts; directed cycles of length 4 or less within a time window (timeboxed: if the cycle features exceed 20 minutes of work, the baseline ships without them and the result says so);
  - excluded: account IDs, the raw and parsed timestamp, market-wide volume features (`feature_columns` and protocol section 3); bank IDs are allowed and the baseline is also scored without them;
  - hyperparameters are fixed in the code before the first test score; the threshold is chosen on validation (maximum minority F1); test is never used to choose anything.
- [ ] `experiments/results/baseline_f15.json` through `write_result`: minority-class F1, PR-AUC and confusion counts at both operating points on both test sets, with and without bank IDs; seeds; and the per-row test scores' SHA-256 (hand-built until G ports `outcome_record`, stated in the commit, as `CLAUDE.md` requires).
- [ ] `xgboost` and `scikit-learn` added to `experiments/requirements.txt` at the pre-flight versions (3.4.1, 1.9.1); a clean install succeeds.
- [ ] Placed against the dataset paper's best HI-Small minority F1, 63.23 (EDB: altman-baseline-f1-far-below-perfect-no-ceiling), as context, not a target.

### C. F17 Quantum component prototype on a simulator

- [ ] The component named in the approved ADR, in `experiments/src/`, wired into B's pipeline as the hybrid, at a size the named simulator runs in minutes.
- [ ] It accepts only the local simulators the ADR names: any other backend is refused, with a test proven red (Criterion H stays structural, not remembered).
- [ ] A pilot on a subsample (1,000 rows or the ADR's smallest size) is timed before any full run; a run expected to exceed 30 minutes writes heartbeat progress to a file before it starts (`SPRINT_PLANNING.md` runtime rules).
- [ ] Runnable from a clean clone with one command, stated in the module docstring.
- [ ] Timebox 120 minutes: at the timebox, the smallest working version ships and the result says what was cut.

### D. F18 Hybrid against classical benchmark

- [ ] `experiments/src/benchmark.py` scores B and C on the same rows (if C runs on a subsample, B is rescored on exactly that subsample), the same split, seeds and operating points.
- [ ] `experiments/results/benchmark_f18.json` through `write_result`: both arms' confusion counts at both operating points on both test sets, minority F1 and PR-AUC, and a paired bootstrap 95% interval for each difference.
- [ ] Premise falsifier, shown to fire: the same bootstrap applied to two XGBoost seeds of B (a within-family comparison where any difference is noise) must give an interval that contains 0; if it does not, the interval method cannot separate an effect from noise and is redesigned before the hybrid comparison is read. Recorded in the result.
- [ ] A null result is reported as one: if the interval contains 0, the result says "no difference shown", not "comparable".

**Redesign after the premise falsifier fired (2026-12-02, written and committed before the rerun).** The first run (`34952de`) fired the falsifier: on the full test set the seed-to-seed reference interval excluded 0 for PR-AUC and for F1 at the validation threshold. The row bootstrap measures test-row sampling only; two seeds are two trained models, so it has no term for retraining variance. Disclosure: that run also printed the hybrid point differences, so they were seen before this rule was written. The rule below is fixed before the rerun and is not tuned to them.

- Every arm gets two seeds: stage 1 seed s, and both second stages fitted on stage 1 seed s with SVM seed s (s = 0, 1).
- Noise band B (per metric, per test set): the size of the stage-1 seed difference, |stage1_seed1 - stage1_seed0|.
- A cross-family comparison (quantum minus RBF, quantum minus stage 1, RBF minus stage 1) is called "higher" only if, at both seeds, its row-bootstrap 95% interval lies above 0 and its point difference exceeds B; "lower" by the mirror rule; otherwise "no difference shown".
- Falsifier (can fire): the within-family seed differences of the two second stages (RBF seed1 - seed0, quantum seed1 - seed0) are noise by construction. If the rule above would call either of them (interval excludes 0 and size exceeds B), the band understates the noise for that metric and set, and every verdict on it is marked unreadable.

### E. F19 Quantum advantage argument with cited evidence

Audience: the judges, who must find the advantage argument plausible, and must see what is not yet shown.

- [ ] `docs/slides/ADVANTAGE_ARGUMENT.md`: the slide text for judging question 1: where an advantage could come from at scale, the conditions it needs, and what this entry has not shown; each claim cites `EDB: <id>` or a committed result file.
- [ ] D's result is reported as it is, including a null.
- [ ] Passes `scripts/outward_readability.py`.

### F. F3 Evidence-immutability guard in the root conftest.py

- [ ] The root `conftest.py` hashes every tracked file under `experiments/results/` and `data/MANIFEST.md` at session start and finish, and fails the session if one changed; ported from hsbc-qfraud-phase2's root `conftest.py` (read-only, through the scratchpad), keeping the existing `SERIAL_FILES` logic.
- [ ] A test that rewrites a result file inside a session is caught, proven red; a run that writes a new result through `write_result` outside pytest is not affected.
- [ ] CI's clean-tree step stays.

### G. F6 Results store, provenance and outcome records, part 2

- [ ] The results-store shape per D3, and ADR-0008's status updated to match.
- [ ] Ported from hsbc-qfraud-phase2 (`experiments/phase2/src/`, read-only, through the scratchpad), adapted to this repository: `outcome_record.py` (per-row score hashes and the outcome block), `provenance.start` (resumable runs), `device_store.py` (never resend a metered call), each with its required-block tests, each refusal proven red.
- [ ] B's and D's results pass the outcome-record check; if they were written with the hand-built block, they are checked, not rewritten (a scored result is evidence).

### H. F7 Learning documents and their guard

- [ ] `docs/learning/` holds the three reader-level documents (laymen, ML expert, QC expert) in the hsbc-qfraud-phase2 format, with this challenge's content: the problem, the data and split, and each result this sprint produced as a tagged claim ending with its tracked source path; outside claims name an `EDB: <id>`.
- [ ] `test_learning_docs.py` ported and adapted; its checks proven red.

### Added at Phase 5 (team lead, 2026-12-02): Tasks K to N

The team lead's words: "Card experiements 6, 3, 1, 4, 5 and then run 6, 3, 1 and 4 now (in that order), then present results". The cards are F27 to F31 in `docs/ALL_SPRINTS_MASTER_PLAN.md`, "Experiments after F18". Each card's rule and falsifier are committed before its run. F31 is carded and not run.

- **K. F27, positive control on quantum-process labels (90m).**
  - [ ] `write_result` accepts a protocol's own list of test sets, so a non-AML result is not forced to name the AML tail set. The default is unchanged, and the change is tested and proven red.
  - [ ] The bar module is tested.
  - [ ] `positive_control_f27.json` is written through `write_result`, and the input file's SHA-256 is recorded in `data/MANIFEST.md`.
- **L. F28, calibrated tier-1 screen (60m).**
  - [ ] The three calibration verdicts and the two AML verdicts are in `tier1_screen_f28.json`.
- **M. F29, bandwidth (45m).**
  - [ ] Defaults reproduce F17's angles and gamma (tested).
  - [ ] `bandwidth_f29.json` has its per-row scores, at both seeds.
- **N. F30, complete classical bar (45m).**
  - [ ] `classical_bar_f30.json` has both comparisons, at both seeds.

### Added at Phase 5, evening (team lead, 2026-12-02): Tasks O to W

The team lead's words: "convert these to sprint cards (like in sprint planning), determine the order and execute them - I approve. Provide a summary and status for submission", and "also include this so I can run it on the qbraid system: F25". Cards: F25, F32 and F33 in `docs/ALL_SPRINTS_MASTER_PLAN.md`, "Experiments after F30"; F19 to F24 as carded.

**Order and why.** The submission closes at 12:59 AM Eastern (December 3), and F20 to F24 are unstarted. The write-up path therefore runs first: the deck cites the argument, so the argument is corrected first. The F25 script comes second, so the team lead can run it on qBraid while the deck is built. The two new experiments run last, because neither can change the write-up's conclusion. F20 to F23 are included, because without them the entry is not submittable.

- **O. F19, fold F27 to F30 into the argument and the learning documents (30m).**
  - [x] The argument's lines that say the angle range and the feature map were not tuned are replaced by the F29 result (22dbcef).
  - [x] (22dbcef) F27 to F30 are added, each with its caveat (F28 is "screen not calibrated"; GAM was chosen on validation, not best on test).
- **P. F25, the hardware kernel check script (40m).**
  - [x] Without `--run` and the typed-back counts, the script builds and prints only; the refusal is tested and proven red (`test_hardware_kernel.py`).
  - [x] The local Aer falsifier run gives "signal survives", MAD 0.005 (`hardware_kernel_f25_aer_falsifier.json`).
  - [x] The team lead's run steps are on screen, each line 80 characters or fewer (the Task W report; `docs/SUBMISSION.md`).
- **Q. F21, research roadmap (30m).**
- **R. F20, slide deck, 5 to 8 slides (90m).**
  - [x] Every number traces to a committed result file (each slide's Sources line in `docs/slides/DECK.md`).
- **S. F22, judge-facing README (30m).**
- **T. F23, pre-share review (20m).**
  - [x] The confidentiality scan and the outward-readability check ran on the tracked files; findings and D9 in `docs/SUBMISSION.md`.
- **U. F24, the submission checklist of team-lead actions (10m).** Claude does not submit or share.
- **V. F32, narrower bandwidth grid (30m).**
- **W. F33, learned-coupling kernel (60m).**

### Added at Phase 5 (team lead, 2026-12-04): Task Y

The team lead's words: "d11. 2" (`docs/sprints/SPRINT_2_DECISIONS.md` D11). Task X (#34) was the CI fix to Task P.

- **Y. Retire the confidentiality scanner's employer-name rule (20m, #35).**
  - [x] The rule is removed from `scripts/confidentiality_scan.py`, with a dated note that names no company.
  - [x] The single-line, multi-line and UTF-16 cases carry the runtime-assembled token and stay HIGH.
  - [x] A case asserts the entrant's company name scans clean, proven red by re-adding a matching rule (`test_the_entrant_name_case_can_fail`).
  - [x] The outward-document test also scans `docs/slides/DECK.md` and the title slide.

### Added at Phase 7 (team lead's qBraid run, 2026-12-04): Task Z

The team lead's free run on `qbraid:qbraid:sim:qir-sv` stopped after the first job: the stored response's file name held the job id's colons (Windows OSError 22).

- **Z. F25 device store: safe names, job id at send, resume by fetch (40m, #36).**
  - [x] A job id with colons is stored under a safe name (`test_a_job_id_with_colons_is_stored_under_a_safe_name`, proven red).
  - [x] The intent records the job id after the send; a rerun fetches that job and never sends it again (`test_a_sent_job_is_fetched_by_its_id_not_sent_again`, proven red).
  - [x] `--sent UNIT=JOB_ID` refuses an unknown unit or an empty id (`test_sent_names_a_known_unit_and_a_job_id`, proven red).

### Added at Phase 7 (team lead, 2026-12-04): Task AA

The team lead's words: "can you create a re-runnable script that captures all the qbraid simulator devices with the cost for those devices, then all the real revices with all the costs for those devices", and "you have permission to run all jobs on qbraid devices that have 0 cost like qbraid:qbraid:sim:qir-sv".

- **AA. qBraid device prices; free-only runs (30m, #37).**
  - [x] `scripts/qbraid_device_prices.py` prints simulators, then real devices, each with status, qubits, per-task, per-shot and per-minute credits and the cost of a run (default F25), and writes a dated CSV (`test_qbraid_device_prices.py`).
  - [x] `--require-free` refuses any device whose live price is not 0 on all three (`test_require_free_refuses_any_device_with_a_price`, proven red).
  - [x] A qBraid simulator's score never takes the device result's file (`test_a_simulator_never_takes_the_device_result_file`).

### Added at Phase 7 (device price list, 2026-12-04): Task AB

- **AB. `--require-free` also needs a simulator (15m, #38).** The price list shows every `openquantum:` QPU at 0 credits.
  - [x] A QPU listed at 0 is refused (`test_require_free_refuses_a_qpu_listed_at_zero`, proven red).

### Added at Phase 7 (D12 and D13 answers, 2026-12-04): Tasks AC and AD

- **AC. F25 rehearsal on a local Garnet noise model (30m, #40).**
  - [x] `fake_garnet.py` holds IQM's Garnet error profile and builds the noise model as IQM's fake backend does (`test_fake_garnet.py`; the noise test proven red).
  - [x] `run --backend fake-garnet` writes its own counts and its score never takes the device result's file.
- **AD. Measure the real cost of each device listed at 0 credits (30m, #41).** A few-shot job per device; the cost qBraid reports is committed; a device measured at 0 counts as free (D12 answer).
  - [x] `scripts/qbraid_free_probe.py`: a quote above 0 stops the send (`test_a_quote_above_zero_stops_the_send`, proven red).
  - [x] `check_free` passes a QPU only with a finished 0-cost probe job (`test_require_free_refuses_a_qpu_listed_at_zero`, proven red).
  - [x] The probe run (key in `.env`, 2026-12-04): 5 simulators measured at 0 credits; every `openquantum:` QPU job failed, "Open Quantum account not connected"; qBraid balance change 0 (`experiments/f25/qbraid_free_probe.json`).

### Added at Phase 7 (D14 answer, 2026-12-04): Task AE

- **AE. F34, the shallower hardware kernel check (45m, #42).** Card F34 committed first (ac50ad6).
  - [x] `run --reps 1` and F34 scoring on the off-diagonal entries (`test_f34_is_judged_on_the_off_diagonal_entries_only`, proven red).
  - [x] The exact kernel at 2 repetitions equals F17's (`test_the_exact_kernel_at_two_repetitions_is_the_f17_kernel`).
  - [x] Falsifier on Aer, then the Garnet-noise rehearsal; the Garnet run is asked for only if the rehearsal passes. Both passed (`hardware_kernel_f34_aer.json`, `hardware_kernel_f34_fake_garnet.json`); D15 approved Garnet, whose queue did not move for 20 hours, so all 10 jobs were canceled (D16, `experiments/f25/garnet_f34_canceled.json`); D17's probe and D18's run moved F34 to `aws:rigetti:qpu:cepheus-1-108q` (`experiments/f25/cepheus_queue_probe.json`, `experiments/results/hardware_kernel_f34_aws_rigetti_qpu_cepheus-1-108q.json`).
  - [x] `run_qbraid` sends every job before reading the first result (D16, `test_every_job_is_sent_before_the_first_result_is_read`, proven red).

## Plan-to-branch-state verification (3.2.2.1)

Checked 2026-12-01 against branch head `a793576`:

- No `baseline.py`, `benchmark.py`, `outcome_record.py`, `device_store.py`, `docs/learning/`, `docs/slides/ADVANTAGE_ARGUMENT.md` or ADR 0014 exists: nothing is already shipped. `docs/slides/OUTLINE_DRAFT.md` exists (Sprint 1) and E builds on it.
- ADR-0008 (results store) exists with status "Proposed here"; D3 decides its shape. ADR numbers run to 0013, so F16's ADR is 0014.
- The root `conftest.py` exists with `SERIAL_FILES`; F extends it.
- The hsbc-qfraud-phase2 port sources exist (listed, not read): `conftest.py` (347 lines), `experiments/phase2/src/provenance.py` (296), `outcome_record.py` (212), `device_store.py` (225), `experiments/src/test_learning_docs.py` (653), and the three learning documents (1,418, 796 and 683 lines). The selected cards F3, F6 and F7 are ports, so these are read in their tasks.
- The four EvidenceBasedDB records the cards cite exist (`edb_query.py show`, 2026-12-01).
- Capability pre-flight (scratch venv, Python 3.14.10): xgboost 3.4.1, lightgbm 4.7.0, scikit-learn 1.9.1, qiskit 2.6.2, qiskit-aer 0.18.4, pennylane 0.45.1 (lightning 0.45.0) and qbraid 0.13.1 install from wheels; a 4-qubit GHZ circuit on qiskit-aer gave only `0000` and `1111` (527 and 473 of 1,000 shots); a pennylane `lightning.qubit` circuit gave the expected -1.0; qbraid transpiled the circuit to OpenQASM 3. XGBoost's sklearn interface needs scikit-learn (found by the pre-flight).
- Premise falsifiers and thresholds: D's bootstrap falsifier needs B's two seeds, which do not exist yet; the first run that shows whether it can fire is D's reference comparison, and the plan records that here as required. B's 20-minute cycle timebox and C's 30-minute heartbeat rule are runtime guards, not premises.
- Re-estimate after verification: none needed; the pre-flight found nothing that changes a card's size.

## Risks

- **Deadline (the largest risk).** Expected 455 to 605 active minutes, about 18 to 20 hours of wall clock at Sprint 1's rate, with about 26 hours to the deadline (written 2026-12-01, 11:00 PM Eastern), and F20 to F24 (the deck, roadmap, README, pre-share review and submission; 255 estimated minutes, about 8 hours) still to follow in a later sprint. Together that is more than the time left. D4 (answered): the team lead keeps the selected scope and asks for no time-based warning or question. Mitigation: the deliverable path (A to E) runs first and F, G and H last; one push per task.
- **Leakage.** Graph features can carry future information. Mitigation: B's causal-features test, proven red; train-only fitted maps; test never used to choose anything.
- **Quantum runtime (C).** `[unbounded]` until A names the lane. Mitigation: the subsample pilot before any full run, the heartbeat rule, the 120-minute timebox.
- **Metered resources (Criterion H).** The entry opted in to qBraid credits. Mitigation: C refuses any backend that is not a named local simulator; no metered run is planned. Any metered call stops for approval with call count and cost.
- **A null benchmark (D).** The evidence so far says a quantum component often adds nothing (EDB: qubit-lab-baf-fraud-no-complementary-signal). Mitigation: E reports it honestly; the judges score the plausibility of the argument, and a null result is reported as one.
- **Session continuity.** A long sprint may cross a context reset. Mitigation: commit and push at each task end; the status file and this plan carry the state.

## Model assignments

All Claude tasks: this session's model (Opus), top tier, as ADR authoring (A) requires. Phase 5: a fresh-eyes review agent of B's and D's result files and of E's argument (it found the test tail in Sprint 1). No other subagents planned.
