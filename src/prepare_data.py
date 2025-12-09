# src/prepare_data.py
"""
Data cleaning + normalization utility for the Budget Allocation project.

Takes ANY marketing dataset (even messy Kaggle CSVs), detects columns automatically,
and produces a clean, standardized dataset with columns:

    date, channel, spend, impressions, clicks, conversions, revenue

This file is designed to survive ANY messy input structure.
"""

import argparse
import re
import pandas as pd
import numpy as np


# -----------------------------------------------------------------------------
# HELPERS
# -----------------------------------------------------------------------------
def parse_currency(x):
    """Convert strings like '$1,200.50' or '1.2k' to floats."""
    if pd.isna(x):
        return np.nan
    if isinstance(x, (int, float)):
        return float(x)

    s = str(x)
    s = re.sub(r'[^0-9.\-]', '', s)
    return float(s) if s else np.nan


def parse_percent(x):
    """Convert '25%' → 0.25"""
    if pd.isna(x):
        return np.nan
    if isinstance(x, (int, float)):
        return float(x)

    s = str(x).strip()
    if s.endswith("%"):
        s = s[:-1]

    try:
        return float(s) / 100.0
    except:
        return np.nan


def find_col(df, candidates):
    """Find a column using multiple possible names."""
    cols_lower = [c.lower() for c in df.columns]
    for name in candidates:
        if name in df.columns:
            return name
        if name.lower() in cols_lower:
            return df.columns[cols_lower.index(name.lower())]
    return None


# -----------------------------------------------------------------------------
# MAIN PREPARATION LOGIC
# -----------------------------------------------------------------------------
def prepare(df: pd.DataFrame):
    """Detects and normalizes all required columns from messy input."""

    # Column detection
    ch_col = find_col(df, ['Channel_Used', 'channel', 'Channel', 'channelName'])
    date_col = find_col(df, ['Date', 'date'])
    clicks_col = find_col(df, ['Clicks', 'clicks'])
    impr_col = find_col(df, ['Impressions', 'impressions'])
    acq_col = find_col(df, ['Acquisition_Cost', 'Acquisition cost', 'Cost', 'acquisition_cost', 'cost'])
    conv_rate_col = find_col(df, ['Conversion_Rate', 'conversion_rate', 'conv_rate'])
    roi_col = find_col(df, ['ROI', 'roi'])

    # Output frame initialization
    out = pd.DataFrame()

    # Channel
    out["channel"] = df[ch_col].astype(str).str.strip() if ch_col else "unknown"

    # Date
    out["date"] = pd.to_datetime(df[date_col], errors="coerce") if date_col else pd.NaT

    # Clicks + Impressions
    out["clicks"] = pd.to_numeric(df[clicks_col], errors="coerce").fillna(0).astype(int) if clicks_col else 0
    out["impressions"] = pd.to_numeric(df[impr_col], errors="coerce").fillna(0).astype(int) if impr_col else 0

    # Conversions (2 strategies)
    if conv_rate_col:
        conv_rate = df[conv_rate_col].apply(parse_percent).fillna(0.0)
        out["conversions"] = (conv_rate * out["clicks"]).round().astype(int)
    else:
        # Search for an actual conversion column
        possible_conv = [c for c in df.columns if c.lower() in ("conversions", "conversion", "leads", "purchases")]
        if possible_conv:
            out["conversions"] = pd.to_numeric(df[possible_conv[0]], errors="coerce").fillna(0).astype(int)
        else:
            print("⚠ Warning: No conversions or conversion_rate column found. Defaulting to 0.")
            out["conversions"] = 0

    # Acquisition cost & ROI
    acq_series = df[acq_col].apply(parse_currency) if acq_col else None
    roi_series = df[roi_col].apply(parse_currency) if roi_col else None

    return out, acq_series, roi_series


# -----------------------------------------------------------------------------
# MAIN EXECUTION
# -----------------------------------------------------------------------------
def run(args):
    print(f"📥 Loading: {args.input}")
    df = pd.read_csv(args.input, dtype=str)

    out, acq, roi = prepare(df)

    # Spend calculation
    if acq is None:
        print("⚠ No acquisition cost column found — setting spend = 0.")
        spend = pd.Series(0.0, index=out.index)
    else:
        acq = acq.fillna(0.0).astype(float)
        if args.acq_cost_type == "per_click":
            spend = acq * out["clicks"]
        else:
            spend = acq

    # Revenue calculation
    if args.revenue_calc == "roi":
        if roi is None:
            print("⚠ No ROI column found — setting revenue = spend (neutral ROI).")
            revenue = spend.copy()
        else:
            roi_clean = roi.fillna(0.0).astype(float)

            # Detect if ROI is % or multiplier
            sample = abs(roi_clean.median()) if len(roi_clean) else 0.0
            if sample <= 1.0:
                revenue = spend * (1.0 + roi_clean)  # ROI as % e.g. 0.25
            else:
                revenue = spend * roi_clean          # ROI as multiplier e.g. 1.5
    else:
        revenue = out["conversions"] * float(args.per_conversion_value)

    out["spend"] = spend.round(2)
    out["revenue"] = revenue.round(2)

    # Prepare final dataset
    final = out[["date", "channel", "spend", "impressions", "clicks", "conversions", "revenue"]].dropna()

    final.to_csv(args.output, index=False)
    print(f"✅ Saved cleaned dataset to: {args.output}")
    print(f"📊 Rows: {len(final)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Marketing dataset cleaner for ROI optimization project")
    parser.add_argument("--input", required=True, help="Raw input CSV path")
    parser.add_argument("--output", default="data/cleaned_marketing_history.csv")
    parser.add_argument("--acq_cost_type", choices=["total", "per_click"], default="total")
    parser.add_argument("--revenue_calc", choices=["roi", "per_conversion"], default="roi")
    parser.add_argument("--per_conversion_value", type=float, default=50.0)
    run(parser.parse_args())
