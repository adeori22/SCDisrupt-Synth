# Robustness and boundary-condition experiments (0.2 extension)

Contemporary AI-assisted exploratory tests prepared December 27, 2026. Not a reproduction of published articles, a claim of new algorithmic priority, independent adoption or commercial impact. No employer data. Retain all outcomes.

## Run
From the research_labs_2026_12_27 folder:
```sh
python -m unittest discover -s tests -v
python robustness/run.py --out robustness/reproduced
python robustness/verify.py robustness/reproduced
```
No network, nonstandard libraries or external datasets required. Python 3.10+.

## Design and findings
**Supply chain:** 120 generated series (six regimes, 20 fresh seeds 1000–1019), four shortage cost ratios (1/2/4/8, overage 1), seven policies and 36 holdout periods, 120,960 policy-period evaluations. The seventh policy selects a baseline using only the preceding 12 observed outcomes, then predicts the next observation. No future observations available to it. All 24 regime/ratio cells reported, not a single favorable case. Mean loss across the 20 seeds is used for comparisons; no formal significance claim. Empirical quantile ranked lowest in 16 cells; seasonal residual quantile in 3; last value in 2; moving mean, seasonal naive and rolling selector each in 1. At shortage ratio 4 the selector lost to the best fixed baseline in all six regimes. It is not a generally superior policy. Fixed baseline winners are hindsight descriptive rankings, not deployable oracle policies.

**Governance:** 27 cells (3 levels each of shared-source correlation, disguised shared source labels, and human error); 20 seeds * 400 = 216,000 generated scenario-case records, five policies, 1,080,000 policy evaluations. Inputs are simulated boolean provenance and votes; source labels may be incorrect. Human review can be wrong. Under 90% shared-source correlation and 25% human error, the evidence-aware policy false approval rate rose from 1.67% with no label spoofing to 8.24% with full spoofing, compared with 16.52% majority and 2.61% unanimity. Deferrals fell from 21.84% to 8.70%, revealing the loss of a conservative guard. False denial increased from 23.39% to 25.74%; simulated review error is not evidence of real human performance. The two loss profiles use illustrative penalties for false approval 5 or 20, false denial 2, deferral 1, review .25. These are not measured costs. High-penalty cost in this cell favored unanimity over evidence-aware, both before and after spoofing. No actual cryptographic identity, on-chain mechanism, attack or authorization evaluated.

## Established methods and comparison
- Classical inventory methods: https://github.com/LarrySnyder/stockpyl
- Bertsimas & Kallus, *From Predictive to Prescriptive Analytics* (2020): https://dspace.mit.edu/entities/publication/a7a1f90f-cb44-498d-ba81-bda4d028f608
- Pasdar, Lee & Dong, *Connect API with Blockchain: A Survey on Blockchain Oracle Implementation* (2023), https://doi.org/10.1145/3567582
- NIST AI RMF 1.0 (2023): https://doi.org/10.6028/NIST.AI.100-1

These references establish existing decision and accountability approaches. This is a limited comparison, not a comprehensive novelty review. External reviewers should choose new seeds, alternate data generators, independently define adversarial assumptions, inspect reproducibility and report limitations.
