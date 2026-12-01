# Slide Deck Outline (draft)

**Purpose**: The starting draft for the 5 to 8 slide deck (master plan F19, F20 and F21). It sets what the entry tries to show and the planned bullets for each slide.
**Audience**: The team lead; Claude Code sessions working F16 to F21.
**Status**: DRAFT, written 2026-11-30 at the Sprint 1 refinement. The quantum approach is a recommendation until the F16 ADR decides it. Every number on a final slide comes from a committed result file or an `EDB: <id>` record; numbers marked "from Sprint N" do not exist yet.

## What the entry tries to show

Not that quantum beats classical detection today: no one has shown that (EDB: herman-end-to-end-quantum-advantage-for-finance-unproven), and judges would discount the claim. The entry shows a credible, testable path to an advantage, one part for each judging question:

1. Quantum advantage: the quantum part sits at the one step where classical cost grows fastest, the search of account networks for laundering shapes, and not at the classifier, where the evidence on fraud data is weak.
2. Real-world impact: a hybrid that adds to an existing transaction-monitoring pipeline and returns, with each alert, the suspicious account subgraph an investigator can act on.
3. Realistic roadmap: staged tests with go/no-go criteria, including the result that would stop the quantum path.

## Why this framing (input to the F16 ADR)

- A quantum kernel blended with classical models gave no complementary signal on a public fraud benchmark (EDB: qubit-lab-baf-fraud-no-complementary-signal).
- Quantum feature selection for fraud gave a small accuracy gain and the same AUC as classical feature selection (EDB: fraud-qsvm-feature-selection-vs-classical-features).
- The challenge page says the signal is in the relationships between accounts (fan-out, fan-in, cycles, layering). Finding the most suspicious subgraph is a combinatorial search, and some QAOA variants are not known to be efficiently simulable classically (EDB: c4-quantum-advantage-open).
- The other option to weigh at F16: a quantum generative model that adds rare positive examples. It targets the class imbalance directly, but its "why quantum" story is weaker.

## Slides

**1. The problem: rare, high-value and hidden in the network**
- Wire fraud and layered laundering are rare against legitimate payments, but each case is high in value.
- The signal is in patterns across accounts (fan-in, fan-out, cycles, rapid layering), not in single transactions.
- Labels are incomplete in real data, because many illicit flows are never detected.

**2. Why classical detection falls short**
- The dataset authors' best minority-class F1 was 63.23 on HI-Small and 27.30 on LI-Small (EDB: altman-baseline-f1-far-below-perfect-no-ceiling).
- Exact search for suspicious subgraphs grows exponentially with neighborhood size, so in practice it uses heuristics.
- Our classical baseline on the same data (from Sprint 2, F15).

**3. Our approach: a hybrid pipeline**
- Classical stage: graph features and gradient boosting score each transaction and flag candidate neighborhoods.
- Quantum stage: in each flagged neighborhood, search for the most suspicious connected subgraph, written as an optimization problem (a QUBO) and solved with a quantum optimizer.
- Output: a ranked alert, plus the subgraph as the evidence an investigator reviews.

**4. Where quantum advantage could come from**
- Quantum is used only at the combinatorial step, where classical cost grows fastest.
- The quantum optimizers we would use are not known to be efficiently simulable classically (EDB: c4-quantum-advantage-open).
- Honest limits: no end-to-end quantum advantage in finance is proven, and quantum classifiers on fraud data showed no extra signal. That is why quantum is not at the classifier.

**5. Prototype and results**
- What runs in the repository: one command from a clean clone runs the pipeline end to end on a simulator (F17, F22).
- Hybrid against classical on the same time-based split and operating points (from Sprint 3, F18). A tie or a loss is shown as one.
- What the quantum stage finds on known laundering patterns. In this synthetic data every laundering transaction is labeled, so each find can be checked against the truth (EDB: altman-amlworld-labels-complete-by-construction).

**6. Real-world impact for high-value payments**
- It adds to existing transaction monitoring and does not replace it.
- Fewer, better-explained alerts: each comes with the money-flow subgraph that triggered it.
- It targets the cases that matter most: high value per event, and layering across accounts and banks. The dataset authors found that sharing the transaction graph across banks raised F1 (EDB: altman-shared-graph-and-model-raise-f1).

**7. Research roadmap and go/no-go gates**
- Stage 1 (done at submission): simulator, synthetic data, small neighborhoods.
- Stage 2: qBraid QPU runs at the largest size the hardware allows, against classical solvers on solution quality and time.
- Stage 3: partner data with incomplete labels, and analyst review of the subgraphs found.
- Stage 4: scale and latency tests against payment-flow volumes.
- Stop criterion: if classical solvers match the quantum solution quality in equal time at every tested size, stop the quantum path.

## Caveats the deck carries

- Results on synthetic data may not carry over to real data (EDB: altman-synthetic-results-may-not-transfer). Slides 5 and 7 say so.
- If the F18 benchmark shows no gain, the deck still stands on the plausibility of the approach and the roadmap, which is what the judges score; benchmarks are optional for this challenge.
