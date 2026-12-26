# External observed-data reproduction protocol
## Candidate source: UCI Online Retail
https://archive.ics.uci.edu/dataset/352/online+retail ; DOI: https://doi.org/10.24432/C5BW33 . UCI lists Daqing Chen (2015), CC BY 4.0. Verify the current attribution and reuse terms before downloading and redistributing. The source describes transactions from a UK non-store retailer, 2010–2011. It is not supplied here. The original observed XLSX was not available to the execution environment and has **not** been run through this pipeline.
1. Obtain the licensed XLSX or an equivalent authorized CSV from the original source.
2. Store locally outside version control. Do not include CustomerID or other unnecessary identifiers.
3. Run from toolkit root:
```python
from researchkit.retail import ingest, score_external
panel=ingest("/path/to/authorized/Online Retail.xlsx",top_k=20)
print(score_external(panel))
```
4. Record source version/hash, terms, date range, product counts and results; publish only aggregated permissible outputs after authorization.
The importer uses invoice number, product code, quantity and date, excludes cancellations and nonpositive quantities, selects top products using **training-period sales only**, creates a daily SKU panel, and uses prior observed sales as lagged features. On a day without a transaction, zero observed sales does not necessarily mean zero unconstrained demand. Future daily lags may use earlier observed days (rolling one-step forecast); no multi-step forecast claim. Validation dates separate train/test; methods fixed in advance. Test fixture is purely synthetic and does not establish observed-data results.
