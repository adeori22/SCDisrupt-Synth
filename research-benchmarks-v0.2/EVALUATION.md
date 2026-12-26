# Evaluation protocol
## Objective and split discipline
The extension is exploratory, not preregistered. Each model is trained with only training features. Validation selects the inventory buffer factor; the other baselines use preselected hyperparameters. Test observations were inspected in development, so results are diagnostic, not confirmatory. Preserve grouped prediction units: text windows, shipments, SKU/date, or decision scenarios. Do not split rows from one text window or shipment. Time-based splits do not guarantee disjoint SKU/site/supplier groups, except the inventory challenge which expressly holds out supplier groups and shifts congestion.
## Baseline families and metrics
- Prior classifier: constant empirical training prevalence; balanced accuracy is mean sensitivity and specificity; average precision summarizes the precision-recall tradeoff; ROC AUC measures ranking.
- Text-only: concatenate four sources in each window; TF-IDF word 1–2 grams, min document frequency 2, logistic regression. Synthetic score proxy is diagnostic only, not a leakage-safe reference.
- Tabular classification: standardize numeric features, one-hot encode categoricals, logistic regression. Exclude outcome-derived annotations. Labels are stochastic functions of artificial features, so learnability is expected.
- Intermittent demand: compare seven-day historical mean with a random forest using historical lags and planned promotion; MAE in units. Intermittent demand requires a proper external dataset and more baselines before substantive claims.
- Hash-linked chain: require sequence [0,1,2,3]; recompute exact ordered SHA-256 payload and previous digest. Cannot detect a complete rewrite with recomputed digests; no verified external anchor or signatures.
## Decision benchmark
For inventory scenario i, available stock s, capacity K, order q in [0,K], demand D and purchase/holding/shortage rates c,h,p:
C(q,D)=c*q + h*max(s+q-D,0) + p*max(D-s-q,0).
Compare no-order, point-forecast replenishment, validation-tuned uncertainty buffer, conditional quantile policy (quantile grid fitted on train), and perfect hindsight lower bound (non-deployable). Report mean cost, mean shortage, excess, stockout rate and order quantity together. Cost rates are arbitrary units, replenishment is immediately available and demand is exogenous. No multi-period dynamics, lead-time constraint, service contracts, network effects or true causal impact.
## Validation checklist
1. Reproduce row counts and SHA-256 hashes with build_catalog.py.
2. Check target leakage, feature availability, group overlap, dates and fractional label distributions; confirm class prevalence by split.
3. Reproduce results; inspect errors, confidence calibration, subgroup performance and sensitivity to random seeds.
4. For independent validation, define unseen seeds, real licensed observations where appropriate, frozen assumptions, and a predeclared evaluation protocol. Publish negative results and distinguish synthetic from observed performance.
## Independent evaluation of governance
The unadjudicated stimuli are not the normative rulebook. Evaluators should independently apply an authorized specification, record rule IDs and reasons, and report agreement and disagreements before consensus. Do not copy reviewer answers into training or claim field validation from scenario generation.
