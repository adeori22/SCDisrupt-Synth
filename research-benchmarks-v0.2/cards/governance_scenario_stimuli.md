# Governance Scenario Stimuli

**Artifact status:** AI-assisted synthetic stimuli; distinct from frozen governance benchmark.

**Task:** Independent human assessment.

**Rows:** 192; **scenario_id groups:** 192; **target:** none (unadjudicated).

**Split row counts:** not assigned.

**Protocol and limitations:** Unadjudicated factorial-like sample; not benchmark ground truth or frozen COAIGF rule test. Some combinations may be implausible.


## Field dictionary
| Field | Observed dtype | Meaning | Missing rows |
|---|---|---|---:|
| `scenario_id` | object | Unique fictional scenario key | 0 |
| `asset_context` | object | Marketplace/custodian/DAO/protocol setting | 0 |
| `event_type` | object | Manufacture, dispatch, handover, receipt; governance uses scenario event class | 0 |
| `event_consequence` | object | Illustrative low/moderate/high consequence | 0 |
| `evidence_quality` | object | Illustrative evidence sufficiency category | 0 |
| `model_uncertainty` | object | Illustrative uncertainty category | 0 |
| `reversibility` | object | Illustrative practical reversibility category | 0 |
| `scope` | object | Illustrative potential reach | 0 |
| `jurisdiction_status` | object | Illustrative jurisdiction information status | 0 |
| `adversarial_suspicion` | object | Illustrative adversarial risk category | 0 |
| `policy_authority_confirmed` | object | Whether fictional authority is established | 0 |
| `reviewer_response_tier` | float64 | Blank, reserved for independent evaluator | 192 |
| `reviewer_rationale` | float64 | Blank, reserved for independent evaluator | 192 |
| `adjudication_status` | object | Unadjudicated; no target truth | 0 |

## Permitted interpretation
This asset contains artificial data only. It cannot establish real operational performance, causal effectiveness, clinical or legal outcomes, fraud, publication-pipeline results, independent adoption, or authorship of previously published research. Use the included scripts to regenerate and evaluate the data; challenge assumptions before adapting it.
