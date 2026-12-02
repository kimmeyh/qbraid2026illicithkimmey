# Data Manifest

**Purpose**: Trace every raw data file to its source. The files themselves are gitignored (`data/raw/*`); this manifest is tracked. `experiments/src/test_data_manifest.py` checks each SHA-256 below against the file on disk when the file is present, and skips when it is absent (CI has no data).
**Audience**: Anyone reproducing a result; the judges.
**Last Updated**: 2026-11-30 (first download)

## IBM Transactions for Anti-Money Laundering (AML)

- Source: Kaggle dataset `ealtman2019/ibm-transactions-for-anti-money-laundering-aml`, "IBM Transactions for Anti Money Laundering (AML)", https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml
- License, as the dataset's Kaggle metadata states it: Community Data License Agreement - Sharing - Version 1.0 (CDLA-Sharing-1.0).
- Paper: Altman et al., "Realistic Synthetic Financial Transactions for Anti-Money Laundering Models", NeurIPS 2023 Datasets and Benchmarks Track, arXiv:2306.16424 (EDB: altman-2024-realistic-synthetic-financial-transactions-anti). The dataset owner asks that published work cite it.
- Downloaded 2026-11-30 with the Kaggle CLI (`kaggle datasets download ... -f <file>`), each file separately. Kaggle lists each file as created 2025-07-08.
- Set used: HI-Small (higher illicit ratio, small). The other five sets (HI-Medium, HI-Large, LI-Small, LI-Medium, LI-Large) are not downloaded.
- Local path: `data/raw/ibm_aml/`.

| File | Bytes | SHA-256 |
|---|---|---|
| HI-Small_Trans.csv | 475664283 | b19d39f515523373f991b689c07e11e7b0b95c17a2c27a87d91584ae16c5b040 |
| HI-Small_accounts.csv | 34053187 | 786808526e33cfc441212dd6fccda7edfc24172149bed59c6ef59b186836b014 |
| HI-Small_Patterns.txt | 323844 | 2c546b5ce6009e73851f0139af053cf845f08bf92f3bc82fe1eb937dec2ef39b |

The byte counts match the sizes Kaggle's file listing reported before the download.

## Contents (from the files' first lines)

- `HI-Small_Trans.csv`: one transaction per row. Columns: Timestamp, From Bank, Account, To Bank, Account, Amount Received, Receiving Currency, Amount Paid, Payment Currency, Payment Format, Is Laundering. The two account columns share the name `Account`.
- `HI-Small_accounts.csv`: Bank Name, Bank ID, Account Number, Entity ID, Entity Name.
- `HI-Small_Patterns.txt`: laundering attempts as blocks, each opened by a line such as `BEGIN LAUNDERING ATTEMPT - FAN-OUT:  Max 16-degree Fan-Out` and followed by its transactions in the CSV row format.

The row counts, illicit rate and time span are measured by `experiments/src/profile_data.py` into `experiments/results/data_profile.json`; they are not restated here.

## SPECTRA Energy (master plan F27 and F28, added 2026-12-02)

- What it is: the SPECTRA Energy release by Javier Mancilla (Falcondale), a CC BY 4.0 derivative of the UCI "Steel Industry Energy Consumption" dataset, id 851, DOI 10.24432/C52G8C (Sathishkumar, Shin and Cho 2021). Cite both the release and the UCI original (EDB: spectra-license-cc-by-4, spectra-energy-dataset-size).
- Where this copy came from: the team lead's local copy of the full release file, copied 2026-12-02. It was not downloaded by this session: the Kaggle CLI was not available to it.
  - The Kaggle slug is unverified, and so is this copy's identity with the Kaggle file.
  - The pre-split `train_` and `test_` copies beside it were not used: their split method is not known.
- Columns used: the real meter fields only (`NSM`, `Usage_kWh`, the two reactive powers, the two power factors, `day_of_year`, `Day_of_week`) and the real operating-regime label `target_real`.
  - The released `target` and `in_pocket` columns are not used: their construction is withheld (EDB: spectra-construction-withheld).
  - F27's labels are rebuilt from the Fourier Wall paper's published construction.
- Local path: `data/raw/spectra/spectra_energy_steel.csv`, 4229424 bytes, SHA-256 `b07007b5db6b619b31073e46ea802dc575f6eb617d71a048a2775ad481020142`. `experiments/src/spectral_bar.py` refuses a file whose hash differs.
