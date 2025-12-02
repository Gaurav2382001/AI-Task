import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
import pandas as pd
import io
import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import json
from src.agent import BudgetAllocatorAgent
from src import data_loader, utils
import plotly.express as px

st.set_page_config(page_title="Campaign Budget Allocator", layout="wide")

st.title("Campaign Budget Allocator — ROI & Optimization")

# Sidebar controls
st.sidebar.header("Inputs")
uploaded = st.sidebar.file_uploader("Upload cleaned CSV (date,channel,spend,impressions,clicks,conversions,revenue)", type=["csv"])
use_local_agent = st.sidebar.checkbox("Use local Agent (no API)", value=True)
budget = st.sidebar.number_input("Total Budget (USD)", value=10000.0, min_value=0.0, step=100.0)
mode = st.sidebar.selectbox("Optimization mode", ["diminishing", "linear"])
run_button = st.sidebar.button("Run Optimization")

# Option to call remote API instead
api_url = st.sidebar.text_input("FastAPI URL (if not using local agent)", value="http://127.0.0.1:8000/recommend")

# Load example if no upload
if uploaded is None:
    st.info("No file uploaded. Loading cleaned_marketing_history.csv from data/ if present.")
    default_path = os.path.join("data","cleaned_marketing_history.csv")
    if os.path.exists(default_path):
        df = data_loader.load_historical_csv(default_path)
    else:
        st.warning("No default CSV found. Upload one to use the app.")
        df = None
else:
    try:
        df = pd.read_csv(uploaded, parse_dates=["date"])
    except Exception as e:
        st.error(f"Error reading uploaded CSV: {e}")
        df = None

if df is not None:
    st.subheader("Dataset sample")
    st.dataframe(df.head(200))

    # Summary metrics
    metrics = data_loader.aggregate_by_channel(df)
    st.subheader("Channel performance (aggregated)")
    st.dataframe(metrics)

    # Visuals
    col1, col2 = st.columns(2)
    with col1:
        fig = px.scatter(metrics, x="total_spend", y="total_conversions", text="channel",
                         title="Total Spend vs Total Conversions")
        st.plotly_chart(fig, width="stretch")
    with col2:
        fig2 = px.bar(metrics, x="channel", y="conv_per_dollar", title="Conversions per Dollar (historical)")
        st.plotly_chart(fig2, use_container_width="stretch"
)

    if run_button:
        st.sidebar.info("Running optimizer...")

        if use_local_agent:
            # Use local agent
            agent = BudgetAllocatorAgent()
            agent.fit_from_csv(default_path if uploaded is None else uploaded)
            agent.enrich_with_benchmarks()
            result = agent.recommend(budget, mode=mode)
        else:
            # Call FastAPI
            import requests
            payload = {"budget": float(budget), "mode": mode}
            try:
                resp = requests.post(api_url, json=payload, timeout=15)
                resp.raise_for_status()
                result = resp.json()
            except Exception as e:
                st.error(f"API request failed: {e}")
                result = None

        if result:
            allocation = result["allocation"]
            expected_conversions = result.get("expected_conversions", {})
            total_expected = result.get("total_expected_conversions", sum(expected_conversions.values()))
            expected_revenue = result.get("expected_revenue", None)

            st.subheader("Recommended Allocation")
            st.write(utils.pretty_print_alloc(allocation))

            st.metric("Total expected conversions", f"{total_expected:.2f}")
            if expected_revenue is not None:
                st.metric("Expected revenue (approx)", f"${expected_revenue:,.2f}")

            # Allocation chart
            alloc_df = pd.DataFrame({"channel": list(allocation.keys()), "spend": list(allocation.values())})
            st.plotly_chart(px.bar(alloc_df, x="channel", y="spend", title="Recommended Spend Allocation"), use_container_width="stretch"
)

            # Expected conversions chart
            if expected_conversions:
                conv_df = pd.DataFrame({"channel": list(expected_conversions.keys()), "expected_conversions": list(expected_conversions.values())})
                st.plotly_chart(px.bar(conv_df, x="channel", y="expected_conversions", title="Expected Conversions by Channel"), use_container_width="stretch"
)

            # Download CSV
            out_df = pd.DataFrame({
                "channel": list(allocation.keys()),
                "recommended_spend": list(allocation.values()),
                "expected_conversions": [expected_conversions.get(c, 0) for c in allocation.keys()]
            })
            csv_bytes = out_df.to_csv(index=False).encode("utf-8")
            st.download_button("Download allocation CSV", csv_bytes, file_name="allocation.csv", mime="text/csv")
