# Graduate methods case: When perfect accuracy is not evidence of generalization
**Unassigned instructional material. No university adoption, endorsement or student outcomes.**

Audience: graduate supply chain analytics / operations research / responsible AI. Estimated 120-minute lab plus a 4–6-hour individual report. Learning goals: reason about leakage and identifiability, distinguish predictive metrics from decision loss, define fair baselines, and critique uncertainty and practical applicability.

## Part I — forensic evaluation (60 minutes)
1. Run the data-structure audit on the versioned SCDisrupt-Synth v1 dataset. Draw an incidence graph linking two windows whenever their normalized source texts share a template. Explain transitive connectivity and why splitting by window ID alone is insufficient.
2. Prove or disprove: there is a train/test partition with both labels in both parts and no shared connected component. Relate to the 480-negative-window component. State what additional data would make feasible independent evaluation possible.
3. Compare prevalence, TF-IDF logistic, score-only and combined models on all 11 splits. Explain why high AP and perfect balanced accuracy may coexist with severe leakage or simplistic synthetic signal design. Disclose that positive-category holdout does not remove the shared negative group.
4. Design an ethically licensed event corpus with independent labels, negative control windows, source timestamps and temporal embargo. Specify a minimum worthwhile decision improvement and propose a power analysis; do not invent statistical power without pilot data.

## Part II — cost-sensitive governance (60 minutes)
1. Run governance_audit.py and examine all 60 cells. Explain the simulated source-label spoofing and check-resolution assumptions; identify which inputs are latent and which are observable.
2. For 100% spoofing, 30% budget and 90% resolution compare risk priority, random audit, evidence-aware and unanimity. Plot false approvals vs deferrals and mark Pareto candidates. Why can an apparently safer method still be worse under a chosen loss function?
3. Critique the successful-verification oracle, false-negative/false-positive distinction, and the assumption of human truth-conditioned reliability. Add one independently motivated missing scenario in an isolated extension, disclose changes, and preserve negative outcomes.
4. Write a one-page recommendation for a hypothetical governance owner. Separate empirical observation, simulation, and untested implementation claims.

## Deliverables and assessment rubric (100 points)
20 - dataset provenance and valid unit/split reasoning; 25 - accurate quantitative reproduction and all baseline comparisons; 20 - credible leakage/control critique and inference limitations; 20 - fair independent protocol and actionable cost/risk tradeoff; 15 - reproducible code, citations, transparent attribution and limitations. Do not grade stance, novelty praise, or positive results. Instructor must approve use; do not reuse students' names, work, feedback or outcomes without permission.

## Instructor notes
The negative class forms a single connected component. That makes full template-disjoint two-label evaluation infeasible; positive-category holdout retains negative templates. Perfect performance does not warrant deployment. A budget-constrained audit experiment is a simulation, not evidence of security. Expect that unanimity may outperform the audit policy on false approvals and illustrative cost; discuss how differing tolerance for denial and deferral changes the recommendation. No external evaluator has been contacted.
