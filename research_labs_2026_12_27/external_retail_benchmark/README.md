# External-data forecast baseline study — aggregate U.S. retail sales
**Status:** AI-assisted exploratory benchmark, 27 December 2026. Not an accepted paper, independent testimonial, novel technique, or reproduction of an existing manuscript. No employer data.

## Data and scope
U.S. Census Bureau, Advance Retail Sales: Retail Trade and Food Services (RSAFS), via FRED: https://fred.stlouisfed.org/data/RSAFS . 419 consecutive monthly observations, January 1992–November 2026, nominal millions USD, seasonally adjusted. Source update 16 December 2026. Snapshot transcribed programmatically from the source table; SHA256 636dcecd76d082e05faf8668677f0419df206de160c1134dbc69bbf8b2d6c103. No data sourced from Amazon. Cite the Census Bureau and FRED when using the data. No underlying respondent microdata. Historical figures include revisions known at retrieval: not real-time vintage data or operational SKU demand. November 2026 is an advance estimate.

## Design
Retrospective rolling-origin forecast at 1 and 3 months. 2012–2016 validation summary; 2017–November 2026 evaluation (119 target months each horizon). Earlier history populates expanding/trailing training windows. No future values passed to forecast methods; direct ridge trained on up to 120 matured targets; fixed ridge penalty 10 after scaling. Adaptive selector picks any of five baselines on average absolute error of up to 24 previously matured forecasts at the same horizon (at least 12 required); it never sees the forecast target. Time-period selection and method specifications were chosen retrospectively, not preregistered. Seasonal-naive comparator is deliberately reported although input is already seasonally adjusted. 6 policies × 2 horizons × 119 = 1,428 test predictions; not 1,428 independent events. Three-month outcomes overlap; no inferential claims. WAPE = 100 × sum absolute error / sum actual.

| Policy | 1-month WAPE | 3-month WAPE |
|---|---:|---:|
| Last observed | 1.156% | 2.050% |
| Annual seasonal naive | 5.197% | 5.197% |
| Trailing annual drift | 1.165% | 2.027% |
| Three-month mean | 1.471% | 2.328% |
| Direct log-change ridge | 1.414% | 2.491% |
| Adaptive selector | 1.237% | 2.312% |

Last observation wins overall at 1 month; drift at 3 months. During 2020–2021, last-observation WAPE 3.088%/5.545% versus adaptive 3.408%/7.231%. Thus complexity and historical selection did not reliably improve performance. These are absolute descriptive comparisons on one revised aggregate series, not evidence of method superiority, field significance, actual commercial savings, causal effects, or validation of Agentic AI in Retail. A manuscript-specific reproducible evaluation needs original algorithm, independent data, comparison and actual decision outcomes under permitted access.

## Reproduce
Python 3.12, numpy 2.3.5.
```sh
python -m pip install numpy==2.3.5
python -m unittest -v
python benchmark.py --out results_reproduced
```
Seven tests passed locally, including input validation, matured-target selection and prefix invariance under future modification. Two local executions produced byte-identical results. Summary and metadata are committed; full forecasts regenerate locally. The retrieved source snapshot is included for transparency. No independent review or remote CI new benchmark result is claimed.
