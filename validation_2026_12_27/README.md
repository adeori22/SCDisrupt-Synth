# Exploratory validation supplement — 27 December 2026

This is a new AI-assisted research diagnostic for author review. It is not a reproduction of SupplyBERT/CoopMARL, a historical research achievement, an independently validated result, or evidence of external deployment. No employer or personal data are used.

## Reproduce
From the repository root:
```bash
python -m pip install -r validation_2026_12_27/requirements.txt
python validation_2026_12_27/run_validation.py --data scdisrupt_synth_v1.csv --out validation_results
```
The source CSV is the existing synthetic dataset, Git blob 901dc59e8bd46aaa87716190696172e057458065. The code tests data structure, split chronology, source cardinality and label consistency. Thresholds are selected only on validation windows. The score-only model is a diagnostic because generated scores may encode the outcome. A permutation negative control shuffles training labels only; the existing test partition was previously explored and is not a fresh independent holdout.

## Observed diagnostic findings
- 2,400 rows, 600 windows, 455 train / 61 validation / 84 test; 14 positive test windows.
- 98.21% of normalized test texts reuse training templates. Text-only TF-IDF logistic regression: balanced accuracy 1.000, AP 1.000. Synthetic score-only: balanced accuracy 0.9857, AP 1.000. These results are consistent with synthetic label/template leakage, not evidence of field performance.
- The governance toy model generates 2,000 synthetic decisions for each of 20 seeds; truth is drawn first; three noisy votes are generated, two can share a corrupted input; simulated human adjudication has a fixed 8% error. At 30% correlated corruption, automatic majority false approvals average 32.12%; unanimity plus simulated review 6.39% (30.45% review load); high-risk approval review 5.53% (46.05% review load). False denials are 1.97%, 1.86% and 3.82%, respectively. These are consequences of chosen assumptions, not empirical blockchain security or human performance.
- Next evaluation requires external independently labelled data, pre-registered test cases, real reviewer judgments and a frozen model. No novelty or significance conclusion is made by this supplement.

## Outputs
The script regenerates dataset_audit.json, disruption_diagnostics.csv, governance_seed_results.csv, governance_summary.csv and environment.json. All model comparisons include negative and neutral outcomes.
