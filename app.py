import pandas as pd
import streamlit as st
from core import BANKS, METRICS, Report, ask, extract, score

st.set_page_config(page_title="Bank Report Analyser", layout="wide")
st.title("Bank Annual Report Analyser")

@st.cache_resource(show_spinner="Indexing report…")
def load(data):
    return Report(data)

year = st.sidebar.text_input("Financial year", "FY2025-26 (year ended 31 March 2026)")
reports = {}
for bank in BANKS:
    f = st.sidebar.file_uploader(f"{bank} annual report (PDF)", type="pdf", key=bank)
    if f:
        try:
            reports[bank] = load(f.getvalue())
        except Exception as e:
            st.sidebar.error(f"{bank}: {e}")
if not reports:
    st.info("Upload at least one annual report to start.")
    st.stop()

# Drop saved figures if the files or year change
signature = (year, tuple((b, id(r)) for b, r in reports.items()))
if st.session_state.get("signature") != signature:
    st.session_state.signature = signature
    st.session_state.pop("data", None)

qa, dash, acc = st.tabs(["Ask", "Dashboard", "Accuracy"])
with qa:
    chosen = st.multiselect("Banks", list(reports), list(reports))
    question = st.text_input("Question", placeholder="What drove the change in gross NPAs?")
    if st.button("Ask") and question and chosen:
        with st.spinner("Reading pages…"):
            try:
                st.markdown(ask({b: reports[b] for b in chosen}, question).replace("$", "\\$"))
            except Exception as e:
                st.error(e)
    st.caption("Page numbers are PDF viewer pages, which may differ from printed page numbers.")

with dash:
    if st.button("Extract figures"):
        with st.spinner("Extracting…"):
            try:
                st.session_state.data = pd.concat(
                    [extract(b, r, year) for b, r in reports.items()], ignore_index=True)
            except Exception as e:
                st.error(e)
    data = st.session_state.get("data")
    if data is not None:
        st.dataframe(data, hide_index=True, use_container_width=True)
        st.download_button("Download CSV", data.to_csv(index=False), "extracted.csv")
        cols = st.columns(3)
        for i, metric in enumerate(METRICS):
            with cols[i % 3]:
                st.subheader(f"{metric} (%)")
                st.bar_chart(data[data.metric == metric].set_index("bank")["value"])

with acc:
    st.write("Fill the template from the PDFs yourself, **before** looking at the extracted values.")
    template = pd.DataFrame([(b, m, None, None) for b in BANKS for m in METRICS],
                            columns=["bank", "metric", "manual_value", "manual_page"])
    st.download_button("Download template", template.to_csv(index=False), "manual_check.csv")
    f = st.file_uploader("Upload completed template", type="csv")
    if f and st.session_state.get("data") is None:
        st.warning("Extract figures on the Dashboard tab first.")
    elif f:
        result = score(st.session_state.data, pd.read_csv(f))
        if result.empty:
            st.warning("No manual values filled in.")
        else:
            n, ok = len(result), int(result.correct.sum())
            st.metric("Extraction accuracy", f"{ok/n:.1%}", f"{ok} of {n} figures", delta_color="off")
            st.dataframe(result, hide_index=True, use_container_width=True)
