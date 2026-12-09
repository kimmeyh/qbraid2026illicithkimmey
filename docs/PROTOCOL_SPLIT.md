# Split and Leakage Protocol (IBM AML HI-Small)

**Purpose**: Fix the train, validation and test split, the excluded features and the reported metrics BEFORE any model is scored. A change after the first score is an amendment: dated, with its reason, below the original text.
**Audience**: Every later experiment on this data (the classical baseline, the hybrid quantum pipeline and their comparison); the judges.
**Status**: FIXED 2026-11-30, committed before any model score existed.
**Code**: `experiments/src/profile_data.py` (`boundaries`, `assign`, `feature_columns`), tested by `experiments/src/test_profile_data.py`.
**Measured profile**: `experiments/results/data_profile.json` (written through `provenance.write_result`). Every count below is cited from that file.

## 1. Data

IBM Transactions for AML, HI-Small, as `data/MANIFEST.md` records it (source, license, SHA-256).

## 2. Split

The split follows the dataset authors' baseline, so a baseline here can be placed against their published scores (Altman et al., arXiv:2306.16424 v3, Section 4, "Data Split": "a 60-20-20 temporal train-validation-test split", "we split the transaction indices after ordering them by their timestamps", "defined by two timestamps, t1 and t2").

- Order every transaction by timestamp (stable, so equal timestamps keep file order).
- t1 is the timestamp at the 60% position of the sorted rows; t2 the timestamp at the 80% position.
- Train: timestamp before t1. Validation: from t1 to before t2. Test: from t2 on.
- Ties: a row whose timestamp equals a boundary goes to the later split. The paper does not state its tie rule; this one keeps a timestamp in one split.
- Graph features for a row may use only transactions at or before that row's timestamp, as the authors' GFP features do (their Appendix D), so no training feature is computed from validation or test transactions.

## 3. Excluded features

- The source and destination account IDs (`Account`, and the second account column, which pandas names `Account.1`) are never features. The authors' reason (Section 4): it "prevents our models from recognizing laundering transactions simply by learning account IDs". (EDB: altman-account-ids-excluded-leakage-guard.)
- The label `Is Laundering` is never a feature.
- The raw `Timestamp` value is never a feature: laundering continues after the generator's legitimate activity stops (section 5), so a model given the date could learn "late means illicit". Time-of-day and per-account time-windowed counts computed from it are allowed.
- Features that count ALL transactions in a time window (market-wide volume) are not allowed: in the test tail (section 5) background volume is near zero, so such a feature would flag those rows from the sparsity alone.
- Account IDs may still be used to BUILD the transaction graph (who pays whom); they may not enter a model as values.
- Bank IDs (`From Bank`, `To Bank`) are allowed as features, because the dataset authors excluded only account IDs. They are high-cardinality (`distinct_from_banks`, `distinct_to_banks`), so the same memorizing risk applies in a weaker form; every baseline is also scored without them, and a result that holds only with them says so.
- `feature_columns` in `experiments/src/profile_data.py` enforces the value exclusions; `excluded_features` in the profile lists all four columns.

## 4. Metrics (fixed before any score)

- Primary: minority-class (laundering) F1 on the test split at prediction threshold 0.5, the authors' reported metric and operating point (Table 2; Appendix F: "the prediction threshold of 0.5"). Their best HI-Small result is 63.23 (GFP+XGBoost; EDB: altman-baseline-f1-far-below-perfect-no-ceiling).
- Secondary: PR-AUC on the test split, and minority-class F1 at the threshold that maximizes F1 on the VALIDATION split, chosen on validation only and applied once to test.
- Also reported for every model: the primary and secondary metrics on **test without the tail** (timestamps before 2022-09-11 00:00; `test_without_tail`). A claimed difference between two models must hold on test without the tail as well as on the full test split, or the claim says it does not.
- Every scored result carries its confusion counts (tp, fp, tn, fn) at both operating points, on both test sets. `provenance.write_result` enforces this: a document with a `test_metrics` key is refused unless its `confusion` block holds both test sets (`test`, `test_without_tail`), each with both operating points (`t=0.5`, `t=validation`), each with integer tp, fp, tn and fn (master plan F15, Sprint 2, added before the first scored result was written; one test per set and point, each proven red). It does not check that scores are kept under `test_metrics`; the result's generator states where they are.
- The test split is scored once per model configuration chosen on validation. No choice is made from test scores.

## 5. Measured properties of the split

From `experiments/results/data_profile.json`; its `provenance` block names the run id and the clean generator commit. Earlier runs were discarded before anything was recorded: one counted 5 of the 8 pattern types, one listed the raw timestamp as a feature column, and one lacked the tail and payment-format counts a fresh-eyes review asked for. Key paths are given so each figure can be checked. A fresh-context reviewer recomputed the row, illicit and split counts from the raw file independently and got the same figures.

- Rows 5,078,345, of which 5,177 illicit, 1.019 per 1,000 (`rows`, `illicit`, `illicit_per_1000`). This agrees with the paper's stated HI-Small laundering rate of 1 per 981 transactions (Appendix A, Table 4). The same table's rounded "3.6K" laundering transactions does not agree with its own rate; the measured count here is the record.
- Time span 2022-09-01 00:00 to 2022-09-18 16:18 (`first`, `last`).
- t1 = 2022-09-06 13:36, t2 = 2022-09-08 16:12 (`t1`, `t2`).
- Train: 3,046,861 rows, 2,297 illicit, 0.754 per 1,000 (`splits.train`).
- Validation: 1,015,602 rows, 1,082 illicit, 1.065 per 1,000 (`splits.validation`).
- Test: 1,015,882 rows, 1,798 illicit, 1.77 per 1,000 (`splits.test`).
- Laundering attempts in the pattern file: 370 across 8 types, holding 3,209 transactions (`patterns`). The labels mark 5,177 transactions: the dataset labels illicit funds transitively through later transactions (EDB: altman-amlworld-labels-complete-by-construction), so the pattern file is not the full label set and is not used as one.

- Self-transfers (same bank and account on both sides): 591,212 rows, 11 illicit (`self_transfers`). Exact duplicate rows: 9 (`duplicate_rows`); they are kept, as the authors' split counts every row.

**The illicit rate rises across the splits: train 0.754, validation 1.065, test 1.77 per 1,000.** The planned check (each split at least 1 illicit row per 1,000, or this section says why) is not met by train. Two different causes, measured:

- **Train is low because of its start.** On 2022-09-01 and 2022-09-02 the rate is 0.289 and 0.541 per 1,000 (`rows_per_day`, `illicit_per_day`). And all 481,056 `Reinvestment` rows fall in train, none illicit (`splits.train.by_payment_format.Reinvestment`; the format does not occur in validation or test). Without them train is 2,297 illicit in 2,565,805 rows, 0.895 per 1,000.
- **Test is high because of the tail.** The generator's legitimate activity stops at the end of 2022-09-10; from 2022-09-11 00:00 to the last row only laundering-pattern continuations and a few other ACH rows remain: 1,108 rows, 655 illicit, all ACH (`test_tail`). The tail is all in test and holds 36% of test's positives. Test without the tail: 1,014,774 rows, 1,143 illicit, 1.126 per 1,000 (`test_without_tail`), close to validation.
- **ACH carries most positives, at a rising rate:** 1,905 of 2,297 illicit in train, 924 of 1,082 in validation, 1,654 of 1,798 in test; 5.625, 7.519 and 11.878 illicit per 1,000 ACH rows (`splits.*.by_payment_format.ACH`). Wire has no illicit row in any split.

These are properties of the dataset, kept because the split matches the authors' and keeps the baseline comparable. Consequences, fixed above before any score: the raw timestamp and market-wide volume features are excluded (section 3), every model is also scored on test without the tail (section 4), and a model's rule built on `Payment Format` alone is reported as such, because the format's illicit rate shifts between splits.
