# Copilot Review Instructions

Project: a quantum computing challenge entry (qBraid 2026, "illicit" track; problem statement and deliverables TBD) comparing quantum or quantum-inspired methods against tuned classical baselines. Solo team lead plus Claude Code. Windows 11, PowerShell, Python 3.12 in `.venv`; CI on ubuntu-latest. Review priorities and conventions are carried over from the team lead's hsbc-qfraud-phase2 repository.

Authoritative documents a change must not contradict:
- `docs/SPRINT_PROCESS.md` -- branch model (feature/YYYYMMDD_Sprint_N to develop; develop to main is team-lead-only) and the carry-forward rule.
- `experiments/PREREGISTRATION.md`, once it exists and its status line reads FROZEN: any change to gates, budgets, splits, arms or statistics in code or docs is a protocol amendment and must reference a dated amendment.
- `docs/STATISTICAL_REVIEW_CHECKLIST.md` -- the statistical checks a result passes before it becomes evidence.

## Review priorities, highest first

1. **Data leakage.** Every transform (scaling, encoding, imputation, feature selection, aggregation, embedding, calibration, threshold selection) must be fit on training data only, inside the fold, and applied to validation/test. Flag any fit/fit_transform on a full dataset before splitting, any resampling before splitting, any aggregate or graph neighborhood computed across the train/test or temporal boundary, any test-set touch during tuning or threshold selection, and any identifier column entering a model as a raw feature.
2. **Secrets and confidentiality.** No credentials, API keys, tokens, `.env` content, or provider config files in any commit. No references to the team lead's employer, its repositories, or account-specific balances. Flag any hardcoded absolute path that embeds information beyond this repository.
3. **Statistical correctness.** AUPRC must be computed as step-wise average precision (`average_precision_score`), never trapezoidal `auc(recall, precision)`. Paired comparisons must apply identical resample indices to both arms. Flag any cross-dataset averaging or comparison of imbalance-sensitive metrics.
4. **Fairness of comparison.** Equal tuning budgets across model families; early stopping on a validation fold, never test; matched feature sets where the protocol requires them; seeds and splits from one provider. Flag any arm-specific shortcut that gives one model family information or budget another lacks.
5. **Hardware cost safety.** Any code path that can submit a metered quantum hardware job or spend limited credits must be impossible to trigger by default, must never sit inside a tuning loop, must refuse inside a test process, and must log the expected call count and cost before submitting.
6. **Results integrity.** Reported numbers must originate from committed results records carrying an evidence tag ([HW], [SIM], [PROJ]); flag any hardcoded metric value in docs that lacks a results counterpart.

## Conventions

- Python: type hints on signatures, module docstrings stating which protocol section or sprint card the file implements, no print-driven debugging left behind.
- Documentation: plain professional prose; US English; no emoji; no em dashes; no contractions in formal docs.
- Automation scripts and hooks are Python, so they run on Windows and on the Linux CI runner.

## Review scope

Generated evidence artifacts (results files, generated reports) are OUT of review scope once they exist; `CLAUDE.md` "Review scope" lists them. Review the CODE that produces them and the DOCUMENTS that interpret them.
