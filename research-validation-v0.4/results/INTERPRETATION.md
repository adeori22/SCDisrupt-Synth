# Additional exploratory tests
The models and holdouts were already used in v0.3. These diagnostics are post-hoc stress checks, not new independent confirmation.

## Disruption information availability
The combined logistic model and threshold are fitted using unchanged training and validation windows. On the same 90 synthetic test windows, AP was 0.431754 with all text, 0.387342 absent supplier text, 0.401892 absent financial report text, 0.450422 absent news, and 0.350801 with no text. Randomly masking 25%, 50%, 75% of source rows using one seeded realization gave AP 0.434928, 0.371327, 0.359116 respectively. A 75% row mask reduced balanced accuracy from 0.649068 to 0.546584. Realized random missing proportions may differ from the stated probabilities. The masks are not repeated uncertainty evaluations, and missingness may not resemble observed systems. News omission apparently improves AP on this test, so no claim that every source helps. No new tuning or test labels were used to refit.

## Inventory group heterogeneity
On 480 synthetic cases across 20 supplier groups (same v0.3 holdout), the conditional quantile policy reduced mean fictional cost for 11 groups and increased it for 9. Group counts are not a significance test. The earlier pooled mean difference 3.270833 fictional units has a paired group-bootstrap interval including zero. This supports investigating segments and adverse scenarios, not asserting universal gains. Group labels are fictional; no real suppliers, customers or commercial savings are represented.

## Next independent experiment
Predefine a genuinely new dataset and evaluation population; freeze algorithms and thresholds; repeat multiple justified missingness mechanisms and seeds; use group-aware uncertainty, include abstention and failure rates, and report all outcomes. Compare inventory policies across heterogeneous constraints with a fair baseline and avoid selecting favorable groups after seeing test outcomes.
