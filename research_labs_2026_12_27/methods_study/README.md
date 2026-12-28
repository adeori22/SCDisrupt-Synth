# Decision-intelligence methods study: leakage and verification under constraints

**Status:** AI-assisted exploratory research extension prepared December 27, 2026. This is not an authored dissertation, accepted paper, a replication of SupplyBERT or a deployed blockchain system. It is an audit of an existing synthetic dataset and a controlled hypothetical policy experiment. No employer data. No contacts or external endorsements.

## Questions
1. Can SCDisrupt-Synth v1 support template-disjoint binary validation, and do simple score/text baselines expose generator shortcuts?
2. At equal finite source-verification capacity, does observable risk-priority audit allocation improve false approvals versus random allocation, and what does it cost in deferral?
3. Which independent data and validation design would be needed to test an actual manuscript mechanism?

## Reproduce
From `research_labs_2026_12_27/`, with the repo root one level above:
```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r methods_study/requirements.txt
python -m unittest discover -s methods_study -p 'test_*.py' -v
python methods_study/disruption_audit.py --data ../scdisrupt_synth_v1.csv --out methods_study/reproduced
python methods_study/governance_audit.py --out methods_study/reproduced
```
The input CSV must match SHA-256 7a5023d28a77086058003b6d3c4e964d5e436d4158fadd4623a9c0ce05e484c3, Git blob 901dc59e8bd46aaa87716190696172e057458065. It is already in the repository; no new data copied. Source version and package environment recorded. The private archive includes all seed-level output tables; repository summaries are committed, full seed-level outputs regenerate with the above commands. For full comparison when the reference result files are available: `python methods_study/verify.py methods_study/results methods_study/reproduced`. CSV comparisons use numeric tolerances for platform floating-point differences.

## Study 1 — dataset structure
600 prediction windows, each containing four sources. 121 normalized text templates; transitive connected components are defined by sharing a template. Exactly 10 components: one 480-window negative-only component and nine category-specific positive components. Because all negatives occupy one component, it is mathematically impossible to produce both training and test partitions with both labels present and no shared component. This finding is conditional on the documented normalization rule. The provided split has 99.11% test source rows with previously seen normalized text; chronological split 98.96%. Nine positive-category holdouts remove those positive templates but retain the same negative family; not a strict template-disjoint test. Logistic text, score-only and combined baselines achieve 1.0 balanced accuracy and average precision in all 11 evaluated splits. Near-perfect scores on this synthetic dataset therefore do not establish external generalization. Historical 0.50 balanced-accuracy diagnostic used a different template-group procedure and is not a contradictory result or reproduced here. A new independent negative corpus is required.

## Study 2 — capacity-constrained governance
20 seeds, 600 generated cases per seed, three spoof levels; 36,000 scenario-case records with common random variates across conditions. Two audit capacity levels, two verification resolution levels and five policies: 720,000 policy-case evaluations. Compare majority, unanimity, evidence-aware, random audit, risk-priority audit. Risk priority uses observable votes, group labels, reported provenance and risk flag, never latent truth or true groups. Successful checks hypothetically reveal true source group; unresolved checks defer. Checks are idealized and not cryptographic proof. Decisions and metrics are paired across policies with same generated cases.

At full spoofing, audit capacity 30%, resolution 90%, false approval rates: majority 16.34%, unanimity 2.60%, evidence-aware 8.60%, random audit 6.54%, risk-priority audit 5.45%. Risk priority defers 19.36% versus 8.25% evidence-aware. The paired exploratory bootstrap difference vs evidence-aware is -3.15 percentage points (approx. -3.52 to -2.78 points); uncertainty resamples 20 synthetic seeds, no real-world inference or multiplicity adjustment. Unanimity still gives lower false approvals and lower illustrative high-error cost. All 60 cells retained; not a new security system.

## Interpretive guardrails
- The current paper-related mechanism and historical contribution must be established from dated manuscripts or source records; this extension cannot establish the author's July 2026 contribution.
- No causal commercial benefits, scientific superiority, real-world regulatory compliance, external adoption, journal peer review, or independent expert evaluation is asserted.
- Source scores may be synthetic label-derived proxies, not measured predictions. No event dates, severity, label, lead time or split metadata passed to classifier features.
- The later prospective protocol is not preregistered or run. Independent human evaluation has not occurred.
- See PROSPECTIVE_VALIDATION.md for a genuinely independent experiment and TEACHING_CASE.md for an unassigned university-ready evaluation exercise.

## Literature anchors
Kapoor & Narayanan (2023), https://doi.org/10.1016/j.patter.2023.100804; Roberts et al. (2017), https://doi.org/10.1111/ecog.02881; Saito & Rehmsmeier (2015), https://doi.org/10.1371/journal.pone.0118432; Janjua et al. (2023), https://doi.org/10.1080/17517575.2021.1959652; Pasdar et al. (2023), https://doi.org/10.1145/3567582; Geifman & El-Yaniv (2017), https://papers.neurips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html; NIST AI RMF 1.0 (2023), https://doi.org/10.6028/NIST.AI.100-1. Focused review, not systematic or exhaustive.
