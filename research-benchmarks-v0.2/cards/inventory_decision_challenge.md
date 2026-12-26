# Cost-Sensitive Inventory Decision Challenge

**Artifact status:** AI-assisted synthetic decision benchmark; actual code and results included.

**Task:** Single-period order quantity under uncertain demand.

**Rows:** 2,400; **scenario_id groups:** 2,400; **target:** realized_period_demand.

**Split row counts:** {'test': 480, 'train': 1440, 'validation': 480}.

**Protocol and limitations:** Train/validation/test supplier groups and dates disjoint. Test congestion shifted. Use only observable features and costs; never use realized demand except evaluation. One-period immediate receipt simplifying assumption.


## Field dictionary
| Field | Observed dtype | Meaning | Missing rows |
|---|---|---|---:|
| `scenario_id` | object | Unique fictional scenario key | 0 |
| `observation_date` | object | Synthetic date of available features | 0 |
| `supplier_id` | object | Fictional supplier group | 0 |
| `forecast_units` | int64 | Baseline demand forecast in units | 0 |
| `forecast_uncertainty` | float64 | Synthetic relative demand dispersion [0.08,0.55] | 0 |
| `congestion_index` | float64 | Artificial congestion index [0,1] | 0 |
| `planned_promotion` | int64 | Promotion known before target (0/1) | 0 |
| `available_inventory` | int64 | Units available before ordering | 0 |
| `order_capacity` | int64 | Maximum replenishment units | 0 |
| `shortage_penalty_per_unit` | int64 | Fictional per-unit underage cost | 0 |
| `holding_penalty_per_unit` | int64 | Fictional per-unit overage cost | 0 |
| `purchase_cost_per_unit` | int64 | Fictional per-unit order cost | 0 |
| `realized_period_demand` | int64 | Stochastic realized demand (units); target only | 0 |
| `split` | object | Fixed train/validation/test assignment | 0 |

## Permitted interpretation
This asset contains artificial data only. It cannot establish real operational performance, causal effectiveness, clinical or legal outcomes, fraud, publication-pipeline results, independent adoption, or authorship of previously published research. Use the included scripts to regenerate and evaluate the data; challenge assumptions before adapting it.
