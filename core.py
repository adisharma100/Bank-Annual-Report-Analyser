"""PDF indexing, retrieval, LLM calls and accuracy scoring."""
import json, os, re
import anthropic, fitz, pandas as pd
from rank_bm25 import BM25Okapi

BANKS = ["ICICI", "HDFC", "Axis"]
MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-6")
METRICS = {  # key: (definition given to the LLM, search query)
    "NIM": ("Net interest margin (%)", "net interest margin NIM key ratios"),
    "Gross NPA": ("Gross NPAs to gross advances (%)", "gross NPA ratio gross advances asset quality"),
    "Net NPA": ("Net NPAs to net advances (%)", "net NPA ratio net advances asset quality"),
    "CASA": ("CASA deposits to total deposits, period-end, not average (%)", "CASA ratio current account savings account deposits"),
    "CAR": ("Total capital adequacy ratio, Basel III (%)", "capital adequacy ratio Basel III total CRAR Tier 1"),
    "RoA": ("Return on average assets (%)", "return on assets RoA key ratios"),
}

def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())

class Report:
    def __init__(self, data: bytes):
        with fitz.open(stream=data, filetype="pdf") as doc:
            # list position + 1 = page number shown by the PDF viewer
            self.pages = [p.get_text(sort=True) for p in doc]
        if not any(t.strip() for t in self.pages):
            raise ValueError("No text found. This looks like a scanned PDF (needs OCR).")
        self.bm25 = BM25Okapi([tokens(t) or ["_"] for t in self.pages])

    def search(self, query, k=6):
        scores = self.bm25.get_scores(tokens(query))
        best = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]
        return [i + 1 for i in best if scores[i] > 0]

    def context(self, nums):
        return "\n".join(f'<page n="{n}">\n{self.pages[n-1][:7000]}\n</page>' for n in nums)

def llm(prompt):
    r = anthropic.Anthropic().messages.create(
        model=MODEL, max_tokens=4000, messages=[{"role": "user", "content": prompt}])
    return "".join(b.text for b in r.content if b.type == "text")

def ask(reports, question):
    context = "\n".join(f'<report bank="{b}">\n{r.context(r.search(question))}\n</report>'
                        for b, r in reports.items())
    return llm("Answer using only these annual report pages. Cite every fact as [Bank, p. N], "
               "where N is the page tag number. Say whether figures are standalone or consolidated. "
               f"If the pages don't contain the answer, say so.\n\n{context}\n\nQuestion: {question}")

def appears(value, text):
    """Is this number printed on the page? Catches invented values, not wrong-row picks."""
    return any(abs(float(n) - value) < 1e-9 for n in re.findall(r"\d+(?:\.\d+)?", text))

def extract(bank, report, year):
    rows = []
    for name, (definition, query) in METRICS.items():
        pages = report.search(query, 8)
        raw = llm(f"From these pages of {bank} Bank's annual report, find: {definition} for {year}. "
                  "Use STANDALONE bank figures, not consolidated or a prior year. "
                  'Reply with only JSON: {"value": number or null, "page": int or null, "basis": "short note on definition used"}. '
                  "Use null if not clearly stated. Do not calculate it.\n\n" + report.context(pages))
        try:
            d = json.loads(re.search(r"\{.*\}", raw, re.S).group())
            value = None if d["value"] is None else float(d["value"])
            page = d["page"] if d["page"] in pages else None
            basis = d.get("basis", "")
        except (AttributeError, ValueError, KeyError, TypeError):
            value, page, basis = None, None, "Unreadable model reply"
        found = value is not None and page is not None and appears(value, report.pages[page-1])
        rows.append(dict(bank=bank, metric=name, value=value, page=page,
                         on_page=found, basis=basis))
    return pd.DataFrame(rows)

def score(extracted, manual):
    """Compare with hand-checked values. Blank manual rows are not scored."""
    manual = manual.dropna(subset=["manual_value"])
    m = manual.merge(extracted, on=["bank", "metric"], how="left")
    m["correct"] = (m["value"] - m["manual_value"].astype(float)).abs() <= 0.005
    return m
