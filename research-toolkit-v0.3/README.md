# Independent research toolkit v0.3
**Status:** AI-assisted exploratory implementation, 26 December 2026. Extends the separate v0.2 benchmark collection without altering the original SCDisrupt-Synth release or its DOI. No proprietary data, private reviewer records, or confidential employer information. This is research software for evaluation, not an implementation proven in production.
## Two research directions
- **Supply-chain intelligence and operations:** compare multi-source warning, demand and decision policies using explicitly versioned synthetic datasets. Separate classification performance from operational loss.
- **Blockchain governance and digital trust:** test toy integrity checks and facilitate versioned, independent review of governance scenarios. This toolkit does not publish or replace the frozen COAIGF rulebook, assign binding action tiers, determine legal authority, or claim blockchain security.
## Quick start
Clone the repository and switch to the research branch; from repo root:
```bash
cd research-toolkit-v0.3
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python run_experiments.py
python build_notebooks.py --execute
```
Use Python 3.12. The default data location is the sibling `research-benchmarks-v0.2/data`. To use a copy elsewhere, set `RESEARCH_DATA_DIR` to its data folder. Run `verify_release.py` in the v0.2 folder before changes; original CSV hashes are checked in tests. Rebuilding generated results is exploratory reproduction, not independent validation. Notebooks have stored stdout from local ordinary Python execution; use Jupyter if available to run their cells interactively.
## Optional local package and CLI
The package is not published to PyPI. From the toolkit directory you may install it with `pip install .` after confirming reuse terms, or run it directly without installing: `python -m researchkit --help`. Set `RESEARCH_DATA_DIR` to the authorized data folder if outside the cloned toolkit tree. Example: `python -m researchkit inventory` or `python -m researchkit external-retail path/to/authorized.xlsx`.
## Notebooks
| Notebook | Question |
|---|---|
| [01 Data integrity](notebooks/01_data_integrity.ipynb) | Are records, groups, hashes and split assignments consistent? |
| [02 Disruption fusion](notebooks/02_disruption_source_fusion.ipynb) | Does combined information improve over numeric, text and single-source baselines? |
| [03 Inventory decisions](notebooks/03_inventory_decision.ipynb) | Do policies improve cost under different assumptions? |
| [04 Traceability](notebooks/04_traceability_limitations.ipynb) | Which injected integrity errors are detectable, and which are not? |
| [05 Governance review](notebooks/05_governance_review_protocol.ipynb) | How do we document independent rule-based judgments without inventing answers? |
| [06 Retail forecasting](notebooks/06_retail_forecasting.ipynb) | How do simple forecasts compare and how could real observations be imported? |
| [07 Operations and review](notebooks/07_operations_and_review.ipynb) | How do logistic and tree-based models compare on synthetic tasks? |
## Results at a glance
| Diagnostic | Observed result | Interpretation |
|---|---|---|
| Fusion, 90 synthetic windows | AP 0.4318 vs numeric 0.3248; paired delta 0.1070, bootstrap interval [-0.0620, 0.2487] | Exploratory; interval crosses zero, no conclusive improvement. |
| Inventory, 480 fictional scenarios | Conditional quantile cost 152.06 vs tuned buffer 155.33; paired group-bootstrap reduction 3.27, interval [-0.45, 7.69] | Assumed costs; interval crosses zero; no real savings. |
| Intermittent demand | 7-day mean MAE 1.269, boosting MAE 1.291 | Simple method wins. |
| Traceability | 60/60 toy flags correct; fully rewritten chain also passes | Hash consistency is not authenticity. |
| Governance | 192 unadjudicated scenarios; blank evaluation template | No expert agreement or validation yet. |
See [detailed findings](docs/RESULTS_AND_LIMITATIONS.md) and [results files](results/).
## Interactive demonstration
Open [demo/index.html](demo/index.html) locally in a browser (GitHub source preview does not execute the page). It shows a fictional one-period inventory cost curve and a governance review-response template. No analytics, network calls or automated tier decisions.
## Documentation
- [Architecture](docs/ARCHITECTURE.md)
- [Experiment protocol and field-specific guardrails](docs/EXPERIMENT_PROTOCOL.md)
- [Governance review protocol](docs/GOVERNANCE_REVIEW.md)
- [External real-data adapter](docs/EXTERNAL_RETAIL.md)
- [Teaching exercises](docs/TEACHING.md)
- [Independent reproduction checklist](docs/REPRODUCTION.md)
- [Contribution guidelines](CONTRIBUTING.md)
- [Release notes](CHANGELOG.md)
- [Citation and provenance](PROVENANCE.md)
## Reuse and attribution
The original v1.0 dataset's citation is unaffected. The new code and documentation are a separate AI-assisted extension; reuse licensing for them is pending owner confirmation. Report actual versions and authorship accurately. No peer review, independent adoption, real-world effects, or expert endorsements are claimed.
