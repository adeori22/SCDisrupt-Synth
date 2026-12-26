# Independent replication protocol
## Before execution
Confirm rights for code/data reuse; record exact Git revision, source URL, manifest digest, date, OS, Python and dependency versions. State relationship to original contributors and any conflicts. Do not receive suggested findings from the project maintainer.

## Execution
1. Verify v0.2 source files without regeneration.
2. In a clean environment, install v0.3 dependencies and run tests, baseline experiments and notebook code.
3. Run v0.4 stress checks. Archive logs and independent output; use the comparator with preregistered tolerance 1e-5 (absolute and relative).
4. Report failures, different versions, missing dependencies and numeric deviations. Do not fix mismatches silently.
5. Check group separation, source leakage, access to outcome labels, validation-only threshold selection, training-only variable selection and missing-data assumptions.

## Independent extension
Choose a research question before observing new holdout results. Record source license and date, target, population, comparator, sample units, metric, uncertainty approach, expected exclusions and failure criterion. Use a new holdout. Report every predeclared condition and distinguish exploratory deviations.

## Deliverables
Environment log, commit and data hash, generated results, comparator report, critique and a dated account of any reuse. A reproduced number is not evidence of field-wide adoption. Permission is required before quoting or publishing a third party's report.
