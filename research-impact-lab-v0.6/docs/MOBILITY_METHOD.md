# Observed operations research experiment
## Estimand and scope
Predict next-day total system rental volume, not unmet latent demand, station inventory, bike fleet requirement or actual staffing. This is a historically observed operations benchmark external to the earlier synthetic datasets. It is not an independent review of the repository.

## Fixed experimental protocol
Daily observations 2011–2012 (731). Training 2011 after 28-day lag warm-up (337); calibration Jan–Jun 2012 (182); test Jul–Dec 2012 (184). Target cnt equals registered + casual; components are checked for integrity but prohibited as predictors. Inputs available before the predicted day: lagged rentals, trailing averages, prior-day weather, target-day calendar and elapsed time. Current-day observed weather is excluded. Assume prior-day counts/weather and calendar available at forecast time; reporting lag not evaluated. Fixed ridge and histogram boosting trained only on 2011; yesterday, previous week and trailing 28-day mean baselines. Predict log1p counts then inverse transform. Calibration-only absolute residual order statistic forms nominal 90% intervals; serial dependence and drift mean no exact coverage guarantee.

## Decision metric
For each forecast, add a calibration residual quantile for shortage weights 1, 2, 4 against a fixed unit excess weight. Round to a nonnegative integer. Compare hypothetical shortage/excess in rental-volume proxy units. This is not an actual action, capacity commitment, cost reduction, vehicle count or financial benefit.

## Uncertainty
Circular moving-block bootstrap of paired absolute-error differences versus last-week baseline (14-day blocks; 3,000 resamples). Intervals describe that historical test period subject to dependence assumptions and are not multiplicity-adjusted; no causal or prospective guarantee. Frozen algorithms were defined in code before this execution, not preregistered externally.

## Post-hoc follow-up
After observing poor fixed-model generalization, evaluate rolling ridge trained on latest 180 observations, and expanding boosting refreshed every 28 days. All updates only access earlier observations. This is a post-hoc exploratory analysis on the same held-out dates, not fresh independent confirmation. Paired comparison versus yesterday and coverage from earlier calibration. Future study should freeze methods and evaluate a fresh system/time period, compare more baselines and reporting delay, and include verified operational constraints.
