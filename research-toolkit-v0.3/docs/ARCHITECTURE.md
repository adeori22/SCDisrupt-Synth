# Architecture and module boundaries
## Supply-chain stream
```mermaid
flowchart LR
    D[Versioned datasets] --> V[Schema and split checks]
    V --> F[Observation-time features]
    F --> M[Train baselines]
    M --> H[Validation thresholds]
    H --> T[Fixed diagnostic test]
    T --> R[Metrics and limitations]
    F --> Q[Inventory demand model]
    Q --> C[Constrained quantity policy]
    C --> S[Cost and service tradeoffs]
```
This diagram depicts separate prototypes, not an integrated live operational system.
- common.py: dataset loading, validation, scoring, calibration error and paired bootstrap.
- disruption.py: four source windows, validation-tuned threshold, numeric/text fusion and source ablations.
- inventory.py: finite capacity, quantile model and cost sensitivity; no order execution.
- tabular.py: SLA, delivery risk and review integrity. Synthetic suspicion is not verified fraud.
- retail.py: chronological sales prediction and authorized external-file ingestion.
## Blockchain and governance stream
```mermaid
flowchart LR
   T[Toy event logs] --> A[Sequence and digest audit]
   A --> B[Consistency result]
   S[Unadjudicated scenarios] --> R[Independent evaluator]
   P[Authorized frozen rulebook] --> R
   R --> F[Versioned rationale and rule IDs]
   F --> C[Agreement and disagreement report]
```
No code infers COAIGF tiers from invented rules. The evaluator must have an independently authorized copy. Ledger checks don't authenticate shipment events or settle disputes. Governance results remain separate from hash-chain audit results.
