# Independent exploratory research labs — 0.1.0

**Status:** new AI-assisted evaluation artifacts prepared December 27, 2026, for human review. Not historical work, not reproductions of the author's published papers, not proof of originality, independent adoption, affiliation, or field significance. No employer data. The two Python packages are locally installable; neither is published to PyPI. No new license or authorship assertion is made; confirm permitted reuse before redistributing.

## Research questions
- **Supply chain:** How do standard order policies respond to seasonal structure, shifts, intermittent demand, and asymmetric shortage penalties? This is a classical inventory decision benchmark, not a new forecasting invention.
- **Governance:** How do voting, diversity of evidence sources, recorded provenance and human approval interact when observations and human review can be wrong? No actual blockchain, cryptographic verification or decision authorization is implemented.

## Reproduce
Requires Python 3.10+ and setuptools >=65 for installation. No runtime dependencies.
```sh
python -m pip install ./supplychain ./governance
python -m unittest discover -s tests -v
python run_benchmarks.py --out reproduced
```
To reproduce historical proxy results, download the respective CSVs from the source links below (save as AirPassengers.csv and UKgas.csv in a local directory, no raw data redistributed here), then run `python run_benchmarks.py --data-dir /path/to/downloads --out reproduced`. SHA-1 Git blob checks ensure matching source bytes. Seed-level outputs are recalculated instead of duplicated in GitHub.

| Dataset | Primary documentation | CSV source / Git blob |
|---|---|---|
| Monthly international passengers, 1949–1960 | [R AirPassengers](https://stat.ethz.ch/R-manual/R-devel/library/datasets/help/AirPassengers.html) | [Rdatasets](https://github.com/vincentarelbundock/Rdatasets/blob/master/csv/datasets/AirPassengers.csv), ebb4c40463f510a3fda99b1e2648d70ad95079b4 |
| UK quarterly gas consumption, 1960–1986 | [R UKgas](https://stat.ethz.ch/R-manual/R-devel/library/datasets/help/UKgas.html) | [Rdatasets](https://github.com/vincentarelbundock/Rdatasets/blob/master/csv/datasets/UKgas.csv), 968d4e1f4d16f2ed659f5ce666d74533f050102d |

These historical series are demand proxies, not inventory records. The loss weights 1 for surplus and 4 for shortage are illustrative cost units; no actual monetary savings. Rolling forecasts use observations strictly before the prediction time; initial windows fixed at 108/80, respectively, leaving 36/28 test-period decisions. Short autocorrelated series; no population significance inference. The six policies are last-value, moving mean, seasonal naive, seasonal drift, empirical quantile, seasonal residual quantile. The latter uses the prior seasonal observation plus historical signed seasonal residuals at the empirical cost quantile. Classical single-period inventory theory is established (see [Stockpyl](https://github.com/LarrySnyder/stockpyl), Snyder & Shen, *Fundamentals of Supply Chain Theory*, 2019); this package does not call Stockpyl or claim superiority over its algorithms.

## Results (all generated on the same date)
- Six synthetic supply-chain regimes, 30 independent seeded series each, 144 values each; 36 rolling holdout decisions per series per policy. Paired bootstrap differences across seeds, exploratory, no multiple comparison adjustment.
- Historical proxies: 252 source observations, 64 rolling evaluation periods, six policies per series. Seasonal residual quantile loss 29.25 vs seasonal naive 143.67 on passengers; 69.53 vs 145.96 on gas. These series have predictable seasonal patterns and the loss asymmetry favors higher decisions. On synthetic scenarios the seasonal residual quantile policy was lowest-loss only in the seasonal regime. No universally dominant method.
- Six governance regimes, 30 seeds × 500 simulated cases = 90,000 distinct generated cases, each evaluated by five policies. Correlated-vote regime: mean false-approval rate 8.10% for majority voting and 1.43% for evidence-aware policy; false-denial rate 7.51% vs 9.83%; deferral rate 3.49% vs 14.95%; evidence-aware human review 14.90% of cases. Rate denominators are negative-truth cases, positive-truth cases, or all cases, respectively. These metrics are averages of per-seed rates. Unanimity had lower false approval than evidence-aware policy in the correlated regime (0.88%) but has different coverage. No rules establish provenance truth; all labels are generated.
- 15 unit tests including exhaustive 5,832 finite governance input combinations. Wheel build and clean virtual environment imports tested.

## Interpretation
Classical decision rules and the NIST AI RMF 1.0 [MEASURE and GOVERN](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf) already support risk evaluation and accountability. This project illustrates how controls behave in explicit hypothetical assumptions, not NIST certification or a novel blockchain mechanism. Inspect the negative results; avoid claiming commercial impact or historical authorship of AI-generated artifacts. External replication, attribution review, real labeled data and consent/permissions are pending.

## Educational use
The two notebooks demonstrate method evaluation with synthetic examples and reproducible parameters. See review protocol for neutral evaluation questions, without attribution to any university or industry reviewer. 

## Robustness extension (0.2)
See [new cost and governance sensitivity experiments](robustness/README.md): 22 tests and deterministic checksum verification. Generated seed-level files are reproduced locally; result summaries and checksum manifest are committed. This is AI-assisted contemporary exploratory work, not historical paper replication.
