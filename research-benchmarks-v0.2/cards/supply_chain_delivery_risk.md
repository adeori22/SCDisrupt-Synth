# Purchase Order Delivery Risk

**Artifact status:** AI-assisted synthetic benchmark.

**Task:** Late delivery classification.

**Rows:** 2,400; **order_id groups:** 2,400; **target:** late_delivery.

**Split row counts:** {'test': 360, 'train': 1680, 'validation': 360}.

**Protocol and limitations:** Chronological days with recurring suppliers. Logistic stochastic labels from observable features. No actual ETA or real shipment events.


## Field dictionary
| Field | Observed dtype | Meaning | Missing rows |
|---|---|---|---:|
| `order_id` | object | Fictional order key | 0 |
| `observation_date` | object | Synthetic date of available features | 0 |
| `supplier_id` | object | Fictional supplier group | 0 |
| `region` | object | Synthetic geographic category | 0 |
| `product_category` | object | Synthetic product group | 0 |
| `planned_transit_days` | int64 | Planned transit duration in days | 0 |
| `inventory_cover_days` | int64 | Synthetic stock coverage in days | 0 |
| `historical_on_time_rate` | float64 | Artificial past on-time fraction [0,1] | 0 |
| `forecast_error_rate` | float64 | Artificial forecast-error fraction [0,1] | 0 |
| `port_congestion_index` | float64 | Artificial congestion index [0,1] | 0 |
| `alternate_supplier_available` | int64 | Alternative supply flag (0/1) | 0 |
| `open_order_backlog` | int64 | Open-order count | 0 |
| `regional_disruption_flag` | int64 | Synthetic observed disruption flag (0/1) | 0 |
| `late_delivery` | int64 | Stochastic simulated late outcome (0/1) | 0 |
| `split` | object | Fixed train/validation/test assignment | 0 |

## Target distribution (rows, not grouped units)
split,size,sum,mean
test,360,131,0.3639
train,1680,653,0.3887
validation,360,124,0.3444


## Permitted interpretation
This asset contains artificial data only. It cannot establish real operational performance, causal effectiveness, clinical or legal outcomes, fraud, publication-pipeline results, independent adoption, or authorship of previously published research. Use the included scripts to regenerate and evaluate the data; challenge assumptions before adapting it.
