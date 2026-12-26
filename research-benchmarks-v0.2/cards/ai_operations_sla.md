# AI Operations SLA Triage

**Artifact status:** AI-assisted synthetic benchmark.

**Task:** 4-hour SLA breach.

**Rows:** 2,400; **case_id groups:** 2,400; **target:** sla_breach_next_4h.

**Split row counts:** {'test': 360, 'train': 1680, 'validation': 360}.

**Protocol and limitations:** Chronological days; site IDs recur. Logistic stochastic labels generated from queue, staffing and other observed features. Not agent behavior logs.


## Field dictionary
| Field | Observed dtype | Meaning | Missing rows |
|---|---|---|---:|
| `case_id` | object | Fictional unique case key | 0 |
| `observation_date` | object | Synthetic date of available features | 0 |
| `site_id` | object | Fictional site group; not identity of a real organization | 0 |
| `case_type` | object | Synthetic operational exception category | 0 |
| `severity` | object | Synthetic severity; outcome annotation for original SCDisrupt, observation-time feature for SLA | 0 |
| `queue_depth` | int64 | Pending case count | 0 |
| `staff_on_shift` | int64 | Staff count | 0 |
| `arrivals_last_hour` | int64 | Case arrivals over preceding hour | 0 |
| `prior_retries` | int64 | Previous retries count | 0 |
| `external_dependency` | int64 | External dependency flag (0/1) | 0 |
| `age_minutes` | int64 | Elapsed minutes at observation | 0 |
| `routing_confidence` | float64 | Synthetic routing confidence in [0,1] | 0 |
| `sla_breach_next_4h` | int64 | Stochastic artificial outcome (0/1) | 0 |
| `split` | object | Fixed train/validation/test assignment | 0 |

## Target distribution (rows, not grouped units)
split,size,sum,mean
test,360,164,0.4556
train,1680,768,0.4571
validation,360,167,0.4639


## Permitted interpretation
This asset contains artificial data only. It cannot establish real operational performance, causal effectiveness, clinical or legal outcomes, fraud, publication-pipeline results, independent adoption, or authorship of previously published research. Use the included scripts to regenerate and evaluate the data; challenge assumptions before adapting it.
