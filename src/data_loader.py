"""
Data Loading & Preprocessing Module

Responsible for:
1. Reading historical marketing CSV data
2. Validating required columns
3. Cleaning numeric fields
4. Aggregating performance metrics by channel
5. Computing ROI and conversions-per-dollar

Used by BudgetAllocatorAgent as the first step in the pipeline.
"""

import pandas as pd


# -----------------------------------------------------------------------------
# LOAD CSV
# -----------------------------------------------------------------------------
def load_historical_csv(path: str) -> pd.DataFrame:
    """
    Load and clean the historical marketing dataset.

    Expected columns:
        date, channel, spend, impressions, clicks, conversions, revenue

    Returns:
        Cleaned pandas DataFrame
    """
    try:
        df = pd.read_csv(path, parse_dates=["date"])
    except Exception as e:
        raise FileNotFoundError(f"Failed to read CSV at '{path}': {e}")

    # Validate required columns
    required_cols = [
        "date", "channel", "spend", "impressions",
        "clicks", "conversions", "revenue"
    ]

    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in {path}: {missing}")

    # Clean numeric fields
    numeric_fields = ["spend", "impressions", "clicks", "conversions", "revenue"]
    for col in numeric_fields:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    # Convert appropriate types
    df["impressions"] = df["impressions"].astype(int)
    df["clicks"] = df["clicks"].astype(int)
    df["conversions"] = df["conversions"].astype(int)

    return df


# -----------------------------------------------------------------------------
# AGGREGATION
# -----------------------------------------------------------------------------
def aggregate_by_channel(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute historical performance metrics grouped by channel.

    For each channel, compute:
        total_spend
        total_conversions
        total_revenue
        total_impressions
        total_clicks
        roi = (revenue - spend) / spend
        conv_per_dollar = conversions / spend

    Returns:
        DataFrame with aggregated metrics
    """
    metrics = (
        df.groupby("channel")
        .agg(
            total_spend=("spend", "sum"),
            total_conversions=("conversions", "sum"),
            total_revenue=("revenue", "sum"),
            total_impressions=("impressions", "sum"),
            total_clicks=("clicks", "sum"),
        )
        .reset_index()
    )

    # ROI: safe division by replacing spend==0 with 1
    metrics["roi"] = metrics.apply(
        lambda r: (r["total_revenue"] - r["total_spend"]) /
        max(1.0, r["total_spend"]),
        axis=1,
    )

    # Conversions per dollar spent
    metrics["conv_per_dollar"] = metrics.apply(
        lambda r: r["total_conversions"] / max(1.0, r["total_spend"]),
        axis=1,
    )

    return metrics
