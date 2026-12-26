# Executed results and limitations
## Observed, aggregate retail forecast (400 months, 64 held-out monthly origins)
| Method | MAPE | Empirical interval coverage (nominal target 90%) |
|---|---:|---:|
| Last month | 1.658% | 78.125% |
| Last year | 6.454% | 53.125% |
| 12-month drift | 1.737% | 70.313% |
| Ridge growth | 1.809% | 65.625% |

Simple persistence is strongest in this comparison. The calibrated intervals under-cover during the test era; no claim that the AI model improves forecasting. The period contains structural shocks; all inputs are revised historical observations, not commercial transactions or SKU demand. The test is an exploratory historical backtest, not independent validation. Full period and subperiod aggregate tables are committed, not raw sales.

## Fictional inventory decisions
At nominal cost the empirical scenario policy costs 152.475 fictional units versus validation buffer 155.329, point forecast 165.452, and minimax normalized-regret policy 152.948. At double shortage penalty, expected-cost policy 243.719 and robust policy 245.313. Robust policy is slightly better at half shortage penalty (106.766 vs 106.853); paired group interval includes zero. Robust minus expected performance is worse at nominal and doubled penalty; paired reduction (expected minus robust) is -0.473 and -1.594, respectively. This stress test does not support blanket robustness superiority. These are the already examined synthetic supplier holdouts, not novel independent cases.

## Signed checkpoint
All 11 diagnostic scenarios behave as expected. A rewritten chain passes simple hash consistency but fails the old trusted signature checkpoint. Wrong keys or identities, tampering and truncation fail. Prefix verification accepts an unanchored append only as a verified prefix. If the trusted signer itself is compromised, a freshly signed rewritten checkpoint is accepted, demonstrating the trust boundary. This is a test illustration of standard signatures, not a security audit.
