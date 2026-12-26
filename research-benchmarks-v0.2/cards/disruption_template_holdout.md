# Disruption Wording Holdout

**Artifact status:** AI-assisted synthetic challenge, not replacement of published dataset.

**Task:** 7-day probabilistic disruption.

**Rows:** 2,400; **window_id groups:** 600; **target:** disruption_next_7d.

**Split row counts:** {'test': 360, 'train': 1680, 'validation': 360}.

**Protocol and limitations:** Group windows; distinct wording templates by split but signal vocabulary reused. Latent risk generates noisy source cues and label.


## Field dictionary
| Field | Observed dtype | Meaning | Missing rows |
|---|---|---|---:|
| `record_id` | object | Unique source-record key | 0 |
| `window_id` | object | Prediction-window group key | 0 |
| `source_type` | object | Observation channel (four per window) | 0 |
| `observation_date` | object | Synthetic date of available features | 0 |
| `sector` | object | Synthetic sector category | 0 |
| `signal_text` | object | Generated text observation; not human communication | 0 |
| `congestion_index` | float64 | Artificial congestion index [0,1] | 0 |
| `inventory_buffer_days` | int64 | Synthetic days of stock protection | 0 |
| `disruption_next_7d` | int64 | Stochastic 7-day target (0/1) | 0 |
| `split` | object | Fixed train/validation/test assignment | 0 |

## Target distribution (rows, not grouped units)
split,size,sum,mean
test,360,84,0.2333
train,1680,508,0.3024
validation,360,100,0.2778


## Permitted interpretation
This asset contains artificial data only. It cannot establish real operational performance, causal effectiveness, clinical or legal outcomes, fraud, publication-pipeline results, independent adoption, or authorship of previously published research. Use the included scripts to regenerate and evaluate the data; challenge assumptions before adapting it.
