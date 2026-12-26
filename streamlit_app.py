import os
import requests
import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="Decision Intelligence Assistant", page_icon="📊", layout="wide")
st.title("📊 Agentic Decision Intelligence Assistant")
st.caption("Ask questions about business data in plain English.")

with st.sidebar:
    st.subheader("Backend")
    st.code(API_URL)
    if st.button("Check backend"):
        try:
            st.success(requests.get(f"{API_URL}/health", timeout=8).json())
        except requests.RequestException as exc:
            st.error(str(exc))
    st.markdown("**Example questions**")
    examples = ["What is the total revenue?", "Show monthly revenue for 2025",
                "Which five products generated the highest revenue?",
                "Which region has the most orders?", "Show order count by status"]
    for example in examples:
        if st.button(example, use_container_width=True):
            st.session_state["question"] = example

question = st.text_area("Business question", key="question", height=90,
                        placeholder="e.g. Which five products generated the highest revenue?")
if st.button("Analyze", type="primary", disabled=not question.strip()):
    with st.spinner("Agent is inspecting schema, generating SQL and analyzing results..."):
        try:
            response = requests.post(f"{API_URL}/ask", json={"question": question}, timeout=120)
            if response.ok:
                st.session_state["result"] = response.json()
            else:
                st.error(response.json().get("detail", response.text))
        except requests.RequestException as exc:
            st.error(f"Backend request failed: {exc}")

data = st.session_state.get("result")
if data:
    st.subheader("Business insight")
    st.info(data["insight"])
    a, b = st.columns(2)
    a.metric("Rows returned", data["row_count"])
    b.metric("Columns", len(data["columns"]))
    with st.expander("Agent execution steps", expanded=True):
        for step in data["steps"]:
            st.write("✓", step)
    with st.expander("Generated SQL"):
        st.code(data["sql"], language="sql")
    df = pd.DataFrame(data["rows"], columns=data["columns"])
    st.subheader("Query results")
    if not df.empty:
        st.dataframe(df, use_container_width=True)
        chart = data.get("chart")
        if chart and chart["x"] in df.columns and chart["y"] in df.columns:
            st.subheader("Visualization")
            if chart["type"] == "line":
                fig = px.line(df, x=chart["x"], y=chart["y"], markers=True, title=chart["title"])
            else:
                fig = px.bar(df, x=chart["x"], y=chart["y"], title=chart["title"])
            st.plotly_chart(fig, use_container_width=True)
        st.download_button("Download CSV", df.to_csv(index=False).encode("utf-8"),
                           "query_results.csv", "text/csv")
    else:
        st.warning("The query returned no rows.")
