# Decision-loss and authorization-safety validation
**Exploratory follow-on study, 28 December 2026; AI-assisted implementation.** Not a reproduction of an earlier manuscript, independent peer review, verified novel method, field deployment, or proof of commercial savings. No employer or private data. This extension builds on the previously captured public U.S. Census/FRED series and an expressly hypothetical authorization state model.

## 1. Retail decision-loss backtest
Question: does a forecast's point accuracy translate to performance under asymmetric shortage/excess penalties? The historical series is aggregate U.S. monthly seasonally adjusted advance retail and food services revenue (RSAFS), current revised snapshot, not inventory demand, physical units, actual orders or business costs. Input citation: U.S. Census Bureau, via FRED, https://fred.stlouisfed.org/data/RSAFS ; captured 16 Dec 2026; 419 observations (Jan 1992–Nov 2026), SHA-256 636dcecd76d082e05faf8668677f0419df206de160c1134dbc69bbf8b2d6c103. The existing sibling repository file supplies the data; no new private dataset.

At each monthly origin, calculate one-month target decisions from only observed prefix values. Define illustrative loss L(q,y)=max(q-y,0)+r max(y-q,0), shortage/excess penalty ratios r=1,3,9. Last observation is an uncalibrated point comparator; 36- and 60-month empirical growth quantiles are calibrated simple baselines; a rolling ridge log-growth point forecast is calibrated with its prior 36 matured relative residuals. The historical_growth36 row is intentionally an algebraic-equivalence control, not a fifth unique method. Targets 2017–Nov 2026 (119 distinct), with three subperiods including 2020–21. All methods and ratios reported; 1,785 policy-target-ratio rows include the duplicate control and do not represent independent observations. Existing dataset has been explored previously; no preregistration, untouched holdout, real-time vintage or statistical inference. Cost ratios selected illustratively; results not actual savings.

| Penalty ratio | Last observation loss / actual (%) | 36-month quantile | 60-month quantile | Ridge + 36-month calibration |
|---:|---:|---:|---:|---:|
| 1 | 1.156 | 1.138 | 1.125 | 1.505 |
| 3 | 2.718 | 2.029 | 1.990 | 2.968 |
| 9 | 7.404 | 4.144 | 3.977 | 6.290 |

The 60-month simple quantile reduces hypothetical loss by 26.77% at r=3 relative to the uncalibrated last-value comparator, not a commercial cost or AI superiority claim. At r=3 the ridge calibrated model increases loss 9.20%. At r=9 it improves versus the last-value comparator but underperforms both simple quantiles. Over- and under-prediction and coverage are retained. This is a downstream decision audit of the prior aggregate retail study, not validation of SupplyBERT or an earlier agentic retail paper. Existing prior work: Gneiting (2011), Making and evaluating point forecasts, https://doi.org/10.1198/jasa.2011.r10138 ; M5 forecasting uncertainty, https://doi.org/10.1016/j.ijforecast.2021.10.009. Classical quantile loss and residual calibration are not claimed as inventions.

## 2. Bounded authorization state exploration
Question: what counterexamples result when an AI-mediated digital-asset action policy drops required safeguards? This explicit state machine has a request, independent approval, challenge, independent resolution, revocation, one epoch rotation, and terminal commit. A separate trace oracle flags commits without a current independent approval, after revocation, or while a challenge remains unresolved. Explore all legal event prefixes up to depth seven, no state deduplication; count traces, not independent attacks or actual blockchain transactions. Six single-control mutant policies are evaluated against the same oracle. A strict policy has 149 commit traces, zero violating; mutants exhibit 40–179 violating commits. These are bounded model checks of defined rules, not cryptographic security, real user compliance, liveness, scalability, consensus or a deployed system. Actor independence, revocation truth, identity verification and event serialization are assumed. Coverage does not extend to unbounded traces, multiple assets, multiple epochs, distributed consistency, concurrency or external attackers. A proper next study must connect the actual manuscript mechanism to authenticated actors, signed events, a multi-resource model and independent review.

Prior art: NIST SP 800-162 ABAC, https://doi.org/10.6028/NIST.SP.800-162 ; RFC 9162 Certificate Transparency v2, https://www.rfc-editor.org/rfc/rfc9162 ; NIST AI RMF, https://doi.org/10.6028/NIST.AI.100-1 . Authorization, separation of duties and policy verification predate this prototype. No new cryptographic primitive or priority claim is made.

## Reproduce
Python 3.12, NumPy 2.3.5; standard library otherwise.
```bash
python -m pip install numpy==2.3.5
python -m unittest -v
python decision.py --data ../external_retail_benchmark/rsafs_2026-12-16.csv --out reproduced
python governance.py --out reproduced
```
The full prediction ledger regenerates locally. Eight unit tests passed, including prefix invariance, negative control equivalence, quantile monotonicity, strict safety and mutant counterexamples. See results metadata and all cells. No independent expert review has taken place.
