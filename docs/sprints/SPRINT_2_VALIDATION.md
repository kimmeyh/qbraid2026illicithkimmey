# Sprint 2 Manual Validation

**Sprint**: 2, "Baseline, Quantum Prototype and the Evidence Guards" (plan: `docs/sprints/SPRINT_2_PLAN.md`; PR #18, draft)
**Written**: 2026-12-02, at the Phase 5 handover. This file is the durable copy; the same items were listed on screen.

## Your actions

1. **Judge the advantage argument.** Open `D:\Data\Harold\github\qbraid2026illicithkimmey\docs\slides\ADVANTAGE_ARGUMENT.md`. It is the slide text for judging question 1 and goes to the judges through the deck. Confirm it, or name a change. The points most worth your judgment:
   - It reports the quantum part as a negative result: lower than both the classical kernel and stage 1 on PR-AUC.
   - It names the likely cause (a near-identity kernel from a wide angle range) as consistent with the evidence, not tested.
   - It lists what the entry has not shown, including that the scarce-label argument is not exercised by this prototype.
   Answer `V1. ok` or `V1.` and the change.
2. **Accept the Task I rerun.** After the result files were committed, a fresh-eyes review found that the second stage's scores were mixed with stage-1 scores on a different scale. The fix (`8a4bbaf`) ranks every re-scored candidate above every non-candidate. F17 and F18 were rerun with a recorded replace reason (`5ac29f7`); the earlier runs stay in git history. The PR-AUC verdicts did not change. On the full test set the F1 verdicts moved from "lower" to "unreadable", because the noise check fired. The fix was made after the results had been seen, so it is disclosed in `CHANGELOG.md` and in the argument. Answer `V2. accept` to keep the rerun as the reported result, or `V2. revert` to report the first run with the defect stated.
3. **Spot-check one learning document.** Open `D:\Data\Harold\github\qbraid2026illicithkimmey\docs\learning\ML QML and QC Understandings about Quantum Advantage - Laymen terms.md`. Confirm the level and the format suit you before the next sprint adds to all three. Answer `V3. ok` or `V3.` and the change.

## Answers

- V1 (team lead, 2026-12-02): two changes. "need to get from this to the actual paper and then reference the paper as appropriate (all these papers should be on disk and pointed to by the EDB DB)", and the fault-tolerance condition is "false ... it just needs correction for the errors, which is possible with more shots and statistical analysis of the results". Claude read each cited paper on disk and raised D6 and D7. Answer "updated: d6. 1 d7. 2". Done as Task J (#20): the argument, the three learning documents and ADR-0014 cite each outside claim by paper; the argument has a References section. Reading the papers also corrected the misused sample-complexity claim (Cerezo et al. 2023, p. 9) and moved the concentration claim to its primary paper (Thanasilp et al. 2024). V1 is open until the team lead confirms the revised text.
- V2 (team lead, 2026-12-02, verbatim: "V2. accept to report the rerun"): the Task I rerun is the reported result.
- V3: not yet answered.

## For information (no action needed)

### Acceptance criteria, walked line by line

- A (F16, #10): ADR-0014 compares the three lanes and chooses the quantum-kernel second stage; 13 EvidenceBasedDB ids cited; SDK and simulator versions named; Criterion H stated; accepted as D5 option 1. DONE.
- B (F15, #11): `baseline_f15.json` through `write_result`, with confusion counts at both operating points on both test sets, with and without bank IDs, seeds and the per-row score SHA-256; causal-features test proven red; placed against the authors' 63.23 as context. DONE. The requirements file sets the pre-flight versions as floors (`>=`), not exact pins.
- C (F17, #12): `quantum_kernel.py` refuses any backend but the two named local simulators (proven red); pilot timed; one command from a clean clone. DONE.
- D (F18, #13): both arms on the same rows, paired bootstrap intervals, falsifier recorded. The first run fired the falsifier; the rule was redesigned and committed before the rerun (disclosed: the hybrid point differences had been printed). DONE.
- E (F19, #14): every claim cites an EDB id or a committed file; the null result is reported as one; `outward_readability.py` passes. DONE.
- F (F3, #15): the root `conftest.py` fails a session that changes committed evidence; proven red. DONE.
- G (F6, #16): ADR-0015 supersedes ADR-0008; `outcome_record`, `provenance.start` and `device_store` ported with their refusals proven red; B's and D's results pass the outcome-record check. DONE.
- H (F7, #17): three learning documents with tagged, sourced claims; `test_learning_docs.py` ported, its 16 checks proven red. DONE.
- I (#19, added at Phase 5): see item 2 above. DONE.

### Results

- Quantum minus classical kernel, PR-AUC, full test set: -0.122 (seed 0) and -0.123 (seed 1); "lower" on both test sets. Classical kernel minus stage 1: "no difference shown" on the full test set, "higher" on the test set without the final days (`experiments/results/benchmark_f18.json`).
- The quantum kernel's mean off-diagonal value was 0.006 at both seeds (`experiments/results/hybrid_f17.json`).

### Defects found and fixed this phase

- The fresh-eyes review found the score-scale defect (Task I). It also found two latent defects that change no current number, kept for the retrospective: score files are written before the overwrite refusal runs, and the row-order check compares only split labels.
- CI's diff-coverage step was red on `8194f15`: two refusals had no test. Fixed in `75e94c6`, each proven red. Sprint 1 had the same miss twice, so this is a recurring class for the retrospective.
- Four new proofs first failed as vacuous or stale (a new text that kept its target, a target line rewritten), each fixed before commit.

### Checks

- CI green on `75e94c6`, full job included.
- Local Phase 5 suite: 765 passed, 2 skipped (parallel); 133 passed (serial).
- Actual active minutes per task: A 3, B 12, C 38, D 90, E 2, F 21, G 22, H 13, I 25. E's drafting ran under D's timer.
