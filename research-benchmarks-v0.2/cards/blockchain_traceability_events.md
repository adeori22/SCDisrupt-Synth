# Hash-Linked Traceability Integrity

**Artifact status:** AI-assisted synthetic technical audit.

**Task:** Detect injected payload, link or sequence faults.

**Rows:** 1,570; **shipment_id groups:** 400; **target:** shipment_integrity_issue.

**Split row counts:** {'test': 237, 'train': 1098, 'validation': 235}.

**Protocol and limitations:** Group shipment; deterministic injected label; exclude anomaly/issue annotations from detector. SHA-256 alone cannot detect a full-chain rewrite or authenticate external truth.


## Field dictionary
| Field | Observed dtype | Meaning | Missing rows |
|---|---|---|---:|
| `shipment_id` | object | Fictional shipment group | 0 |
| `sequence` | int64 | Expected event index 0–3 | 0 |
| `event_type` | object | Manufacture, dispatch, handover, receipt; governance uses scenario event class | 0 |
| `actor_id` | object | Fictional actor | 0 |
| `event_date` | object | Synthetic event date; may be post-observation or chain event date; exclude as predictor for SCDisrupt | 0 |
| `lot_id` | object | Fictional lot identifier | 0 |
| `previous_hash` | object | Prior SHA-256 digest or GENESIS | 0 |
| `event_hash` | object | Digest of specific ordered event fields; see generate.py | 0 |
| `shipment_integrity_issue` | int64 | Injected shipment label (0/1); evaluation only | 0 |
| `injected_issue_type` | object | Injected anomaly class; evaluation only | 0 |
| `split` | object | Fixed train/validation/test assignment | 0 |

## Target distribution (rows, not grouped units)
split,size,sum,mean
test,237,65,0.2743
train,1098,250,0.2277
validation,235,47,0.2


## Permitted interpretation
This asset contains artificial data only. It cannot establish real operational performance, causal effectiveness, clinical or legal outcomes, fraud, publication-pipeline results, independent adoption, or authorship of previously published research. Use the included scripts to regenerate and evaluate the data; challenge assumptions before adapting it.
