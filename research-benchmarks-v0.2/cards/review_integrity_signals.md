# Review Integrity Signals

**Artifact status:** AI-assisted synthetic benchmark.

**Task:** Suspicion triage, not true fraud.

**Rows:** 1,200; **review_id groups:** 1,200; **target:** synthetic_suspicious_review.

**Split row counts:** {'test': 180, 'train': 840, 'validation': 180}.

**Protocol and limitations:** Chronological snapshots. Random generic text independent of suspicion; structured signals determine stochastic artificial labels. No human reviews.


## Field dictionary
| Field | Observed dtype | Meaning | Missing rows |
|---|---|---|---:|
| `review_id` | object | Fictional review key | 0 |
| `arrival_date` | object | Synthetic review arrival date | 0 |
| `review_text` | object | Generic generated text, independent of label | 0 |
| `verified_booking` | int64 | Artificial booking verification flag (0/1) | 0 |
| `account_age_days` | int64 | Synthetic account age in days | 0 |
| `prior_review_count` | int64 | Previous review count | 0 |
| `reviews_last_hour` | int64 | Synthetic burst count | 0 |
| `text_similarity_index` | float64 | Artificial similarity in [0,1] | 0 |
| `synthetic_suspicious_review` | int64 | Stochastic suspicion flag; not verified fraud | 0 |
| `split` | object | Fixed train/validation/test assignment | 0 |

## Target distribution (rows, not grouped units)
split,size,sum,mean
test,180,41,0.2278
train,840,242,0.2881
validation,180,58,0.3222


## Permitted interpretation
This asset contains artificial data only. It cannot establish real operational performance, causal effectiveness, clinical or legal outcomes, fraud, publication-pipeline results, independent adoption, or authorship of previously published research. Use the included scripts to regenerate and evaluate the data; challenge assumptions before adapting it.
