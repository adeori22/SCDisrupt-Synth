# Intermittent Retail Demand

**Artifact status:** AI-assisted synthetic benchmark.

**Task:** One-day unit forecast.

**Rows:** 6,780; **sku_id groups:** 60; **target:** units_sold_target.

**Split row counts:** {'test': 1080, 'train': 4620, 'validation': 1080}.

**Protocol and limitations:** Chronological dates with repeated SKU; lags use past observations. Zero-inflated artificial sales, random promotion; no stock censoring or real prices.


## Field dictionary
| Field | Observed dtype | Meaning | Missing rows |
|---|---|---|---:|
| `sku_id` | object | Fictional SKU key; repeated by date | 0 |
| `forecast_date` | object | Date for which demand is predicted | 0 |
| `unit_price` | float64 | Synthetic price, arbitrary currency units | 0 |
| `target_weekday` | int64 | Synthetic day index, 0–6 | 0 |
| `planned_promotion` | int64 | Promotion known before target (0/1) | 0 |
| `lag_1` | int64 | Sales units on previous day | 0 |
| `lag_7` | int64 | Sales units seven days prior | 0 |
| `mean_last_7` | float64 | Mean units over preceding seven days | 0 |
| `zero_days_last_7` | int64 | Count of zero-demand days in preceding seven days | 0 |
| `units_sold_target` | int64 | Synthetic units sold on target date | 0 |
| `split` | object | Fixed train/validation/test assignment | 0 |

## Permitted interpretation
This asset contains artificial data only. It cannot establish real operational performance, causal effectiveness, clinical or legal outcomes, fraud, publication-pipeline results, independent adoption, or authorship of previously published research. Use the included scripts to regenerate and evaluate the data; challenge assumptions before adapting it.
