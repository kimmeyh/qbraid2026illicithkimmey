# Statistical-Validity Self-Review Checklist

**Purpose**: Fixed pre-recording review run before ANY result is recorded as gate evidence. The failure modes this guards against (leakage, broken pairedness, metric drift) do not crash; they produce plausible wrong numbers.
**Audience**: Claude Code sessions executing experiments; the team lead auditing evidence.
**Last Updated**: 2026-11-24 (adapted from hsbc-qfraud-phase2's version, which was derived from that repository's frozen preregistration sections 5-9. Values marked TBD are set when this challenge's protocol is written; once frozen, this checklist changes only via a protocol amendment or a new dated version here.)

Walk EVERY line with evidence (invariant 4 of the workflow: DONE with evidence / N-A with reason) before a results record becomes gate evidence.

## Leakage

- [ ] Every transform (scaler, encoder, imputer, selector, aggregate, embedding, calibration, threshold) fit on TRAIN only, inside the fold, via a fitted pipeline object
- [ ] Feature selection ran inside the CV loop, never on pre-split data
- [ ] Temporal cells: aggregates use only rows strictly before the split boundary; no identifier column entered any model raw
- [ ] Graph data: no neighbor aggregate, edge or message-passing step reads a test node's label or a future time step
- [ ] Resampling: train-only, labeled, and only where the protocol allows it
- [ ] Shuffled-label positive control on file for this pipeline version, collapsing to base rate

## Splits and pairedness

- [ ] Correct seed list for the cell class (TBD in the protocol); splits varied with seed
- [ ] Paired comparisons: both arms scored on IDENTICAL test rows from the same split call
- [ ] Paired bootstrap used identical resample indices on both arms' prediction vectors

## Metrics

- [ ] Primary metric computed by the single implementation (for AUPRC: step-wise `average_precision_score`, never trapezoidal); tie fraction checked
- [ ] Prevalence recorded beside every imbalance-sensitive metric; no cross-dataset comparison or averaging anywhere
- [ ] CIs: method and resample count per the protocol (hsbc-qfraud-phase2 used stratified BCa, 2,000 resamples; Wilson for precision/recall)
- [ ] Thresholds and calibration fitted on validation only; operating points reported as the protocol defines
- [ ] Margins compared against the current minimum detectable effect; sub-MDE margins reported as indistinguishable

## Provenance

- [ ] Evidence tag ([HW]/[SIM]/[PROJ]) matches what actually executed
- [ ] Data manifest verified since the last staging change (once a manifest exists)
- [ ] Search-space containment: any tuning search space CONTAINS the incumbent/frozen config, verified before the study runs (hsbc-qfraud-phase2 Sprint 4: a search space bounded tree depth at 1-3 while the starting config used unlimited depth, so the search could not rediscover its own baseline)
- [ ] Config provenance checked: any config ported from another dataset has its source-data characteristics recorded (class balance, scale, n) and passes an imbalance sanity check against the target BEFORE running (hsbc-qfraud-phase2 Sprint 3: a regularization value tuned on a balanced dataset produced degenerate scores on a 0.17%-positive one)
- [ ] The results record carries all required keys (schema TBD), including a config hash, metered cost and retry count
- [ ] Any post-freeze change to frozen analysis files has its amendment line
