# Research validation and reuse kit v0.4
Companion to the synthetic benchmark collection v0.2 and research toolkit v0.3. This package is designed to help independent researchers reproduce, critique and, where appropriate, evaluate reuse of the artifacts.

## What is here
- `run_stress.py`: fixed-model missing-source disruption diagnostics and supplier-group inventory heterogeneity on the previously examined synthetic holdouts.
- `compare_results.py`: numerical CSV comparison, hashes and mismatch reporting.
- `results/`: executed exploratory output and tests.
- `protocols/`: independent replication, novelty audit, university evaluation, industry feasibility and research claim boundaries.
- `templates/`: unfilled records for author-contribution history, expert assessment, independent replication, adoption and source/citation tracking.

No reviewer, university or industry adoption is asserted. A completed form is not proof without verifiable, substantive underlying records. Do not publish private responses, personal data, confidential material or a reviewer name without permission. The AI-assisted artifacts require owner review and authorized reuse terms before distribution or implementation.

## Reproduce
From this folder, after installing dependencies from the v0.3 toolkit:
```sh
python run_stress.py
python -m unittest discover -s tests -v
python compare_results.py results/source_stress.csv /path/to/independent/source_stress.csv
```
For a nonstandard directory layout, set RESEARCH_TOOLKIT_DIR and RESEARCH_DATA_DIR. Record the exact revision and environment before running. The CSV comparator checks values and headers in file order with a fixed tolerance; it cannot certify scientific validity, authorship or independence.

The new diagnostics are exploratory on previously used synthetic holdouts. They do not represent preregistered independent experiments or real operational outcomes. See the results discussion for both favorable and unfavorable observations.
