# Executed observed-data study
Fixed forecasts on 184 test days:
| Model | MAE (daily rentals) | WAPE |
|---|---:|---:|
| Yesterday | 840.076 | 13.902% |
| 28-day mean | 920.006 | 15.225% |
| Last week | 1129.788 | 18.696% |
| Ridge | 2344.125 | 38.791% |
| Gradient boosting | 2679.451 | 44.340% |

Yesterday is best on this historical study. Compared to last week, its paired 14-day block-bootstrap MAE reduction is 289.712, interval [68.794, 537.533]. The fixed learning methods struggle with the historic growth shift. In a separate post-hoc follow-up, rolling ridge 180d MAE 857.128 and expanding boosting 28d MAE 980.877 substantially reduce fixed-model errors but still do not beat yesterday. The rolling ridge reduction against yesterday is -17.052, interval [-143.429, 107.122]. This is not evidence of AI superiority.

In a hypothetical shortage/excess proxy, yesterday has lowest mean cost at equal weights (838.435). At shortage multiplier 4 the 28-day mean has lower cost (1492.467) than yesterday (1601.060), illustrating that point prediction accuracy alone need not rank decisions. These are proxy units, not actual costs, rentals supplied or revenue. No comparison establishes a real-world deployment impact.
