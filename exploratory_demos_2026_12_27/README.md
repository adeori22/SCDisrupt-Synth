# Exploratory research demonstrations (2026-12-27)

New AI-assisted prototypes prepared for independent evaluation; not reproductions of the published papers, not historical work, and not evidence of external adoption or demonstrated originality. No employer datasets, confidential information, or operational metrics are used.

## Run locally

Node.js 18+ for tests: `node test.mjs`. Serve `dist/` over HTTP (for example `python3 -m http.server 8000 --directory dist`) and visit localhost:8000. The site works entirely in the browser; scenario exports are local JSON.

## Inventory decision lab

Uses 201 fixed triangular-distribution quantile samples to compare ordering to expected demand with exhaustive expected-cost minimization across integer orders bounded by capacity. The default synthetic scenario has mean 100, half-width 60, stock 30, max order 150 and costs 2/1/8. Baseline: order 70, expected cost 230.04; optimized: order 81, expected cost 222.07; expected unit fill 89.995% versus 94.547%. These are scenario results, not real performance and not evidence of novelty. Single period, no forecasting, no lead time, no empirical validation.

## Evidence-aware governance lab

Illustrates how majority-vote approval can be held by provenance, support from distinct evidence groups and a human review requirement. Inputs are simulated and not verified. No smart contracts, network connection, actual authorization or security assurance.

## Independent validation

Inspect the model, reproduce the test results, test other input ranges, compare with established inventory models and governance mechanisms, and document limitations and any real use. Do not infer original authorship, academic novelty, user adoption or field significance from this code. Researcher review and contribution attribution are pending.

## External contribution opportunities

- Open Supply Hub: use its documented quality feedback and public data workflow; report verified real errors only, never upload fictional facility data. https://info.opensupplyhub.org/technology
- OpenZeppelin: discuss substantive governance documentation or tests with maintainers before proposing a pull request, following the project's contribution guidance. https://github.com/OpenZeppelin/openzeppelin-contracts/blob/master/CONTRIBUTING.md
- These are candidates, not affiliations or accepted contributions.
