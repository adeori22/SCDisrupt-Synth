# Reproducible freight proxy and authorization-policy experiments

Two exploratory, independently runnable studies created with AI assistance on 2026-12-28. Neither is an implementation or reproduction of an earlier paper. No company information, production deployment or external endorsement is included.

## Freight proxy
Obtain the monthly TSIFRGHT table from https://fred.stlouisfed.org/data/TSIFRGHT (U.S. Bureau of Transportation Statistics via FRED). Save two columns, date (YYYY-MM-DD) and index, with headers date,index. The experiment expects the 321 observations January 2000–September 2026, source update December 1, 2026. Later revised vintages may yield different results. The source snapshot remains in the private execution archive rather than this repository.
Run:
```sh
python freight_proxy.py --source freight_snapshot.csv --out results
```
Outcome: next month's index decline at least 2%; sensitivity at 1% and 3%. Outcome-date split: before 2017 vs 2017 onward. Fixed logistic regression, training prevalence and rolling past-only event rate. No tuning on test dates; all metrics reported. This is a retrospective aggregate proxy using revised data, not real-time prediction, a labeled disruption corpus, SupplyBERT validation or NLP. No causality or generalization claim. Low number of positive observations is a material constraint.

## Concurrent governance
```sh
python concurrent_governance.py --depth 9 --out results
python -m unittest -v test_study.py
```
Two objects, one request per object, one epoch rotation, per-object approval and revocation, at-most-once consumption, single or atomic two-object commit. All accepted event prefixes through depth 9 are enumerated (including nonterminal prefixes; not deduplicated). The trace oracle independently replays accepted events and checks each commit's object/epoch binding, revocation, replay and batch atomicity. Five deliberately weakened policies act as negative controls. Counts represent accepted transitions across prefixes, not unique executions or blockchain transactions. The model does not test concurrency in a deployed distributed system, cryptography, adversarial consensus/networking, identity compromise, multiple epochs or liveness. It cannot establish actual security or research novelty. 
