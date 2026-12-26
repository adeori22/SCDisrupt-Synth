# Research Impact Lab v0.6
Two focused research extensions with executable studies, an openly licensed observed dataset, verification code, and clear boundaries. The term "impact" refers to the research questions and evaluation artifacts; no actual external impact, adoption, authorship attribution or novel theorem is asserted.

| Track | Experiment | Output |
|---|---|---|
| Operational analytics | One-day-ahead rental volume forecast; fixed and adaptive methods | 184 held-out dates, five fixed models, two follow-up adaptive models, paired block intervals |
| Operational planning | Calibration-derived volume targets under three shortage/excess weights | 15 policy/weight combinations; hypothetical proxy cost, shortfall and unused capacity |
| Digital trust | 3-of-4 independent witness quorum for signed checkpoints | 10 diagnostic scenarios and an offline signature-verification bundle |

Run from this directory:
```sh
python -m pip install -r requirements.txt
python run_impact.py --bike data/uci-bike-day.csv
python run_adaptive.py
python -m unittest discover -s tests -v
python verify_bundle.py --bundle examples/demo_bundle.json --trust examples/demo_trust.json
```
The witness demonstration uses only fictional records and ephemeral public test keys. The trust file in this repo is a teaching fixture, not an independently established trust channel. Use no sensitive data or real authority.

The observed dataset is attributed in data/README.md, comes from a pinned public mirror of the UCI Bike Sharing data under CC BY 4.0, and is not a newly authored dataset. The study uses actual aggregate rental counts, not latent demand or actual operational cost. Read the results and limitations before reuse.
