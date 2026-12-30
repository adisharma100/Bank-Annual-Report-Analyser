# Bank Annual Report Analyser
Question answering with page references over ICICI, HDFC and Axis Bank annual reports,
metric extraction, a comparison dashboard and a hand-checked accuracy score.

## Run
1. Download each bank's annual report for the same year from its investor relations page.
2. `pip install -r requirements.txt`
3. Set your Claude API key: `export ANTHROPIC_API_KEY=...`
   (Windows PowerShell: `$env:ANTHROPIC_API_KEY="..."`). API use is billed.
4. `streamlit run app.py`

## How it works
PyMuPDF reads each page, BM25 retrieves relevant pages (keyword retrieval, no embeddings),
and Claude answers or extracts from those pages only. Retrieved page text is sent to the API.

## Published results, FY2025-26 (standalone, %)
From web search of bank filings and annual report text on 31 December 2026. **These are not the app's output**
and have not been checked against page images. Verify each one before quoting it.

| Metric | ICICI | HDFC | Axis |
|---|---|---|---|
| Net interest margin | 4.32 | 3.34 | 3.69* |
| Gross NPA | 1.44 | 1.15 | 1.23 |
| Net NPA | 0.35 | 0.38 | 0.37 |
| CASA ratio (period-end) | not found | 34.1 | 40 |
| Capital adequacy | 17.18 | 19.71 | 16.42 |
| Return on assets | 2.33 | 1.94 | 1.45 |

\* From a broker report (IDBI Capital); confirm in Axis Bank's own report.

Do not compare these without the caveats:
- NIM: HDFC's is on average total assets, ICICI's on average interest-earning assets. Axis's basis was not checked.
- NPA: ICICI is shown on advances (1.40 / 0.33 on customer assets). Axis is on customer assets.
- ICICI's 38.6% CASA is a Q4 average, so it is left out.

Sources:
- [HDFC annual report](https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/pdf/annual-reports/2025-26/reports/HDFC_Bank_IR26.pdf) and [results filing](https://www.sec.gov/Archives/edgar/data/1144967/000119312526162748/d133399dex99.htm)
- [ICICI financial statements](https://www.icici.bank.in/content/dam/icicibank/managed-assets/docs/investor/annual-reports/2026/icici-bank-2026-financial-statements.pdf)
- [Axis results](https://www.axis.bank.in/docs/default-source/shareholders/financial-results-and-other-information/quarterly-result/2025-2026/audited-financial-results-for-the-quarter-ended-31st-march-2026.pdf?sfvrsn=82fa5a4d_4), [press release](https://www.axis.bank.in/docs/default-source/shareholders/financial-results-and-other-information/quarterly-result/2025-2026/axis-bank-announces-financial-results-for-the-quarter-ended-31st-march-2026.pdf?sfvrsn=278d14ee_5), [IDBI note](https://idbicapital.com/InstitutionReports/Uploads/AXSB-RR-27042026.pdf)

## Extraction accuracy
Download the template on the Accuracy tab and fill all 18 values from the PDFs.
Use standalone, current-year figures; period-end CASA; Basel III total capital ratio.
A figure is correct if it matches to two decimals. A missed figure counts as wrong.
`on_page` only confirms the number is printed on the cited page, not that it is the right one.
NIM definitions can differ between banks, so read the `basis` column before comparing.

**Result:** not yet measured. Record here: __ of __ correct (__%), report year __.

## Limits
Scanned pages need OCR. Complex tables and charts may be read wrongly.
