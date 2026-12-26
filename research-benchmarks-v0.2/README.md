# Independent AI, operations and digital-trust benchmark collection — v0.2
Research extension, 26 December 2026. This folder is an AI-assisted research prototype made at the repository owner's request. It does not change SCDisrupt-Synth v1.0, its citation or its deposited archive. It contains no employee, customer, supplier, or employer data.
## Research questions
1. Can disruption signals generalize to unfamiliar wording rather than memorized templates?
2. Does a prediction improve a constrained operational decision when shortage, excess and purchase costs are asymmetric?
3. Which integrity anomalies are detectable in a toy hash-linked log, and what decisions still require independent authorities?
## Dataset catalog
| Dataset | Rows | Evaluation unit | Status |
|---|---:|---|---|
| [SCDisrupt-Synth v1.0](cards/scdisrupt_synth_v1.md) | 2,400 | 600 windows | Existing release, unchanged |
| [Disruption wording holdout](cards/disruption_template_holdout.md) | 2,400 | 600 windows | Prototype |
| [AI operations SLA](cards/ai_operations_sla.md) | 2,400 | Cases | Prototype |
| [Delivery risk](cards/supply_chain_delivery_risk.md) | 2,400 | Orders | Prototype |
| [Hash-linked traceability](cards/blockchain_traceability_events.md) | 1,570 | 400 shipments | Prototype |
| [Intermittent retail demand](cards/intermittent_retail_demand.md) | 6,780 | SKU/date | Prototype |
| [Review integrity](cards/review_integrity_signals.md) | 1,200 | Review records | Prototype |
| [Governance scenarios](cards/governance_scenario_stimuli.md) | 192 | Scenarios | Unadjudicated |
| [Inventory decision challenge](cards/inventory_decision_challenge.md) | 2,400 | Scenarios | Prototype |
Total 21,742 source-level records/events/scenarios; they are not interchangeable independent samples. Eight new synthetic datasets (19,342 rows); one previously released set. Schema and hashes: [catalog.json](catalog.json), [data dictionary](data_dictionary.csv).
## Quick start
Python 3.12 recommended (the pinned packages were tested in this version).
```bash
# Verify the frozen downloaded data first:
python verify_release.py
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python generate.py
python generate_extensions.py
python inventory_decision.py
python run_baselines.py
python check_extensions.py
python build_catalog.py
python verify_release.py
```
The original CSV must remain unchanged. For regeneration, compare the catalog's SHA-256 hashes with a fresh run. The original file is byte-identical to the root dataset. Generator seeds are recorded in source; the artificial dates are not real-world observation dates. Test sets have been inspected during prototype development: a future confirmatory study requires a fresh locked holdout.
## Results and caveats
See [evaluation protocol](EVALUATION.md), [classification metrics](BASELINE_RESULTS.csv), [diagnostics](DIAGNOSTICS.json), [extension results](EXTENSION_VALIDATION.txt), and [inventory costs](INVENTORY_RESULTS.csv).
- Original SCDisrupt: 98.2% normalized test text templates also in training; perfect scores do not constitute external validation.
- Wording holdout: no exact train/test text overlap; text-only balanced accuracy 0.502, AP 0.361. Signal vocabulary can still overlap.
- Inventory challenge: quantile-driven policy produces mean artificial cost 152.06 vs 155.33 for a validation-selected buffer and 165.45 for a point forecast. This is one generator seed under assumed costs, not a real-world savings estimate.
- Ledger audit detects constructed anomalies only; no consensus, identity authentication, on-chain enforcement or real blockchain security is implemented.
- Governance scenario fields have intentionally blank reviewer labels; no claim of governance framework performance.
## Citation and licensing
The existing SCDisrupt-Synth v1.0 citation and rights notice remain unchanged: https://doi.org/10.5281/zenodo.22073886. Do not use that DOI for this extension or assert that these datasets were used in earlier publications. The new prototype has no DOI, peer-review status or independent endorsements. The existing license notice concerns the original release; a separate reuse license for the new artifacts is not asserted here pending owner confirmation.
