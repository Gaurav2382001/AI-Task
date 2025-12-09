"""
Streamlit Dashboard for Campaign Budget Allocation Agent
--------------------------------------------------------

Features:
- Upload & view cleaned historical marketing data
- Run ROI-based optimization with diminishing returns or linear allocation
- Visualize spend, conversions, and optimization outputs
- Export allocation results as CSV
"""

import sys
import os
import pandas as pd
import streamlit as st
import plotly.express as px

from src.agent import BudgetAllocatorAgent
from src import data_loader, utils


# -----------------------------------------------------------------------------
# PATH SETUP
# -----------------------------------------------------------------------------
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

st.set_page_config(page_title="Campaign Budget Allocator", layout="wide")
st.title("📊 Campaign Budget Allocator — ROI & Optimization")


# -----------------------------------------------------------------------------
# SIDEBAR INPUTS
# -----------------------------------------------------------------------------
st.sidebar.header("Configuration")

uploaded = st.sidebar.file_uploader(
    "Upload cleaned CSV (date, channel, spend, impressions, clicks, conversions, revenue)",
    type=["csv"]
)

use_local_agent = st.sidebar.checkbox("Use Local Agent (no API)", value=True)
budget = st.sidebar.number_input("Total Budget (USD)", value=10000.0, min_value=0.0, step=100.0)
mode = st.sidebar.selectbox("Optimization Mode", ["diminishing", "linear"])
run_button = st.sidebar.button("Run Optimization")

api_url = st.sidebar.text_input("FastAPI URL (if not using local agent)", value="http://127.0.0.1:8000/recommend")


# -----------------------------------------------------------------------------
# LOAD DATA
# -----------------------------------------------------------------------------
if uploaded is None:
    st.info("No file uploaded — attempting to load default: data/cleaned_marketing_history.csv")

    default_path = os.path.join("data", "cleaned_marketing_history.csv")
    if os.path.exists(default_path):
        df = data_loader.load_historical_csv(default_path)
    else:
        st.warning("Default CSV not found. Please upload a file to proceed.")
        df = None

else:
    try:
        df = pd.read_csv(uploaded, parse_dates=["date"])
    except Exception as e:
        st.error(f"Error reading uploaded CSV: {e}")
        df = None


# -----------------------------------------------------------------------------
# DISPLAY DATA & METRICS
# -----------------------------------------------------------------------------
if df is not None:

    st.subheader("📄 Dataset Preview")
    st.dataframe(df.head(200))

    st.subheader("📈 Channel Performance Summary")
    metrics = data_loader.aggregate_by_channel(df)
    st.dataframe(metrics)

    # Visualizations
    col1, col2 = st.columns(2)
    with col1:
        fig = px.scatter(
            metrics,
            x="total_spend",
            y="total_conversions",
            text="channel",
            title="Total Spend vs Total Conversions"
        )
        st.plotly_chart(fig, width="stretch")

    with col2:
        fig2 = px.bar(
            metrics,
            x="channel",
            y="conv_per_dollar",
            title="Conversions per Dollar (historical)"
        )
        st.plotly_chart(fig2, width="stretch")


    # -------------------------------------------------------------------------
    # RUN OPTIMIZATION
    # -------------------------------------------------------------------------
    if run_button:

        st.sidebar.info("Running optimization…")

        # ---------------- LOCAL AGENT ----------------
        if use_local_agent:
            agent = BudgetAllocatorAgent()

            csv_path = default_path if uploaded is None else uploaded
            agent.fit_from_csv(csv_path)
            agent.enrich_with_benchmarks()

            result = agent.recommend(
                budget_total=budget,
                mode=mode
            )

        # ---------------- FASTAPI MODE ----------------
        else:
            import requests

            payload = {"budget": float(budget), "mode": mode}
            try:
                resp = requests.post(api_url, json=payload, timeout=15)
                resp.raise_for_status()
                result = resp.json()
            except Exception as e:
                st.error(f"❌ API request failed: {e}")
                result = None


        # ---------------------------------------------------------------------
        # DISPLAY RESULTS
        # ---------------------------------------------------------------------
        if result:

            allocation = result["allocation"]
            expected_conversions = result.get("expected_conversions", {})
            total_expected = result.get(
                "total_expected_conversions",
                sum(expected_conversions.values())
            )
            expected_revenue = result.get("expected_revenue")

            st.subheader("📊 Recommended Budget Allocation")
            st.text(utils.pretty_print_alloc(allocation))

            st.metric("Total Expected Conversions", f"{total_expected:.2f}")
            if expected_revenue is not None:
                st.metric("Expected Revenue (approx)", f"${expected_revenue:,.2f}")

            # Allocation Bar Chart
            alloc_df = pd.DataFrame({
                "channel": list(allocation.keys()),
                "spend": list(allocation.values())
            })
            st.plotly_chart(
                px.bar(alloc_df, x="channel", y="spend", title="Recommended Spend Allocation"),
                width="stretch"
            )

            # Expected Conversions Chart
            conv_df = pd.DataFrame({
                "channel": list(expected_conversions.keys()),
                "expected_conversions": list(expected_conversions.values())
            })
            st.plotly_chart(
                px.bar(conv_df, x="channel", y="expected_conversions", title="Expected Conversions by Channel"),
                width="stretch"
            )

            # Export CSV
            out_df = pd.DataFrame({
                "channel": list(allocation.keys()),
                "recommended_spend": list(allocation.values()),
                "expected_conversions": [expected_conversions.get(c, 0) for c in allocation.keys()]
            })

            csv_bytes = out_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "📥 Download Allocation CSV",
                csv_bytes,
                file_name="allocation.csv",
                mime="text/csv"
            )
