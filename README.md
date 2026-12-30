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

## Accuracy check
Download the template on the Accuracy tab and fill all 18 values from the PDFs.
Use standalone, current-year figures; period-end CASA; Basel III total capital ratio.
A figure is correct if it matches to two decimals. A missed figure counts as wrong.
`on_page` only confirms the number is printed on the cited page, not that it is the right one.
NIM definitions can differ between banks, so read the `basis` column before comparing.

**Result:** not yet measured. Record here: __ of __ correct (__%), report year __.

## Limits
Scanned pages need OCR. Complex tables and charts may be read wrongly.
