# Research Decision Lab v0.5

A companion to the existing v0.2–v0.4 research packages, providing three distinct, testable research experiments and a loopback-only decision-support demonstrator. AI-assisted experimental work; no claim of novel algorithms, ownership attribution, verified field impact, institutional use, security certification or production deployment. Review rights and contributor roles before reuse.

| Module | Inputs | Outputs |
|---|---|---|
| Observed retail forecasting | U.S. Census retail trade historical snapshot, pinned mirror | Rolling-origin comparisons, accuracy and coverage summaries |
| Inventory decision | Fictional v0.2 benchmark | Empirical expected-cost vs minimax normalized regret, three cost regimes, paired group uncertainty |
| Audit trail | Fictional events, fresh ephemeral Ed25519 key | 11 signed-checkpoint scenarios and trust boundaries |
| Local demonstrator | Fictional user-entered scenario | Feasible illustrative orders; no execution or authorization |

The retail study is aggregate nominal dollar sales, not SKU demand. Inventory experiments use independent fictional datasets and are not linked to the observed retail records. The audit experiment uses standard cryptographic components and is not a COAIGF implementation or a new cryptographic primitive.

## Run locally
```sh
python -m pip install -r requirements.txt
# Optional pinned observed-data mirror; review source terms first.
python fetch_snapshot.py /tmp/retail_snapshot.csv
python run_lab.py --retail /tmp/retail_snapshot.csv
python -m unittest discover -s tests -v
python -m decisionlab.service --data ../research-benchmarks-v0.2/data/inventory_decision_challenge.csv
```
Open http://127.0.0.1:8765/ in a local browser, or use the JSON interfaces described in docs/API.md. Do not expose the server to networks or use it for actual procurement. No raw observed data, real identities, persistent credentials or business records are shipped.

## Results
All three experiments were executed; result tables are in results/. Read docs/RESULTS.md for favorable and unfavorable findings. External reproduction, fresh holdouts, and independent evaluations are outstanding.
