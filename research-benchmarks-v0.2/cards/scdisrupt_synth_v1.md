# SCDisrupt-Synth v1.0 (existing publication)

**Artifact status:** Published original, byte-identical to repository; DOI 10.5281/zenodo.22073886.

**Task:** 14-day artificial disruption.

**Rows:** 2,400; **window_id groups:** 600; **target:** disruption_imminent.

**Split row counts:** {'test': 336, 'train': 1820, 'validation': 244}.

**Protocol and limitations:** Group by window; original split preserved. Text templates and score reflect synthetic label design. Never use event date, category, severity or lead time as predictors.


## Field dictionary
| Field | Observed dtype | Meaning | Missing rows |
|---|---|---|---:|
| `record_id` | object | Unique source-record key | 0 |
| `window_id` | object | Prediction-window group key | 0 |
| `observation_date` | object | Synthetic date of available features | 0 |
| `event_date` | object | Synthetic event date; may be post-observation or chain event date; exclude as predictor for SCDisrupt | 1920 |
| `source_type` | object | Observation channel (four per window) | 0 |
| `industry` | object | Synthetic industry group | 0 |
| `region` | object | Synthetic geographic category | 0 |
| `signal_text` | object | Generated text observation; not human communication | 0 |
| `source_signal_score` | float64 | Artificial source score, potentially label-conditioned; diagnostic only | 0 |
| `disruption_imminent` | int64 | Artificial 14-day target, 1=yes | 0 |
| `disruption_category` | object | Outcome category; not a permitted predictor | 0 |
| `severity` | object | Synthetic severity; outcome annotation for original SCDisrupt, observation-time feature for SLA | 0 |
| `lead_time_days` | float64 | Outcome-dependent interval; exclude from prediction | 1920 |
| `split` | object | Fixed train/validation/test assignment | 0 |
| `synthetic` | int64 | Synthetic-record flag | 0 |
| `annotation_basis` | object | Synthetic label provenance metadata; not predictor | 0 |

## Target distribution (rows, not grouped units)
split,size,sum,mean
test,336,56,0.1667
train,1820,364,0.2
validation,244,60,0.2459


## Permitted interpretation
This asset contains artificial data only. It cannot establish real operational performance, causal effectiveness, clinical or legal outcomes, fraud, publication-pipeline results, independent adoption, or authorship of previously published research. Use the included scripts to regenerate and evaluate the data; challenge assumptions before adapting it.
