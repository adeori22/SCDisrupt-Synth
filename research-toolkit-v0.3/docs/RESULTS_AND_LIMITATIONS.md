# Findings and limitations — v0.3
## Disruption
90 test windows, 21 positive. Fusion AP 0.431754 versus numeric-only AP 0.324774, text-only AP 0.357878. Validation-selected fusion balanced accuracy 0.649068. Single-source social media balanced accuracy 0.680124, exceeding fusion on that metric. Paired AP bootstrap difference versus numeric-only 0.106979, 95% empirical percentile interval -0.062048 to 0.248655 (1,000 resamples). **Inconclusive**, and not clinical, operational or real-world accuracy.
The old v0.2 fixed-threshold baseline and new validation-tuned threshold differ intentionally; compare only like-for-like preprocessing and thresholds. The old original v1.0 template memorization diagnostic still matters (98.2% of normalized test templates appeared in training). The new wording challenge avoids exact matching, but common signal vocabulary can remain.
## Inventory
480 synthetic test scenarios, 20 held-out supplier groups. Under nominal fictional costs: tuned buffer 155.329167, conditional quantile 152.058333; mean paired reduction 3.270833, group-bootstrap interval -0.451988 to 7.689562 (1,000 resamples). Inventory excess rises while stockouts fall, so results are not uniformly favorable. Sensitivity CSV compares already fitted policies under altered costs; no real-world savings or optimizer superiority established.
## Retail forecasting and tabular tasks
Synthetic demand: seven-day mean MAE 1.268933, boosting MAE 1.290797. Logistic outperforms gradient boosting on AP in synthetic SLA and delivery tasks. Review suspicion classifiers use artificial features, not verified consumer fraud.
## Governance and traceability
60 test shipments, 17 injected faults, all flags match generator labels. The deliberately fully rewritten chain also passes the toy audit. This demonstrates the absence of authentication/consensus rather than a secure ledger. All 192 governance stimuli are unadjudicated. No decision tier, expert response, legal authority or agreement outcome is claimed.
## What would change our interpretation?
Fresh locked evaluation with independently selected scenarios, appropriately licensed real observations, strongest feasible baseline and predeclared test thresholds; actual third-party reproduction or documented use; expert review with limitations. Current results are AI-assisted diagnostic outputs, not independent evidence.
