# src/prepare_data.py
import argparse, re
import pandas as pd, numpy as np

def parse_currency(x):
    if pd.isna(x): return np.nan
    if isinstance(x,(int,float)): return float(x)
    s = str(x)
    s = re.sub(r'[^0-9.\-]', '', s)
    return float(s) if s!='' else np.nan

def parse_percent(x):
    if pd.isna(x): return np.nan
    if isinstance(x,(int,float)): return float(x)
    s = str(x).strip()
    if s.endswith('%'): s=s[:-1]
    try:
        return float(s)/100.0
    except:
        return float(s) if s!='' else np.nan

def find_col(df, candidates):
    for c in candidates:
        if c in df.columns: return c
        low = [col.lower() for col in df.columns]
        if c.lower() in low:
            return df.columns[low.index(c.lower())]
    return None

def prepare(df):
    ch = find_col(df, ['Channel_Used','channel','Channel','channelName'])
    date_col = find_col(df, ['Date','date'])
    clicks_col = find_col(df, ['Clicks','clicks'])
    impr_col = find_col(df, ['Impressions','impressions'])
    acq_col = find_col(df, ['Acquisition_Cost','Acquisition cost','Cost','acquisition_cost','cost'])
    conv_rate_col = find_col(df, ['Conversion_Rate','conversion_rate','conv_rate'])
    roi_col = find_col(df, ['ROI','roi'])

    out = pd.DataFrame()
    out['channel'] = df[ch].astype(str).str.strip() if ch else 'unknown'
    out['date'] = pd.to_datetime(df[date_col], errors='coerce') if date_col else pd.NaT
    out['clicks'] = pd.to_numeric(df[clicks_col], errors='coerce').fillna(0).astype(int) if clicks_col else 0
    out['impressions'] = pd.to_numeric(df[impr_col], errors='coerce').fillna(0).astype(int) if impr_col else 0

    # conversions
    if conv_rate_col:
        conv_rate = df[conv_rate_col].apply(parse_percent).fillna(0.0)
        out['conversions'] = (conv_rate * out['clicks']).round().astype(int)
    else:
        # fallback: any conversions column
        conv_cols = [c for c in df.columns if c.lower() in ('conversions','conversion','leads','purchases')]
        if conv_cols:
            out['conversions'] = pd.to_numeric(df[conv_cols[0]], errors='coerce').fillna(0).astype(int)
        else:
            out['conversions'] = 0

    acq_series = df[acq_col].apply(parse_currency) if acq_col else None
    roi_series = df[roi_col].apply(parse_currency) if roi_col else None

    return out, acq_series, roi_series

def run(args):
    df = pd.read_csv(args.input, dtype=str)
    out, acq, roi = prepare(df)

    if acq is None:
        spend = pd.Series(0.0, index=out.index)
    else:
        s = acq.fillna(0.0).astype(float)
        spend = (s * out['clicks']) if args.acq_cost_type=='per_click' else s

    # revenue
    if args.revenue_calc == 'roi':
        if roi is None:
            revenue = spend.copy()
        else:
            r = roi.fillna(0.0).astype(float)
            sample = r.abs().median() if len(r)>0 else 0.0
            if sample <= 1.0:
                revenue = spend * (1.0 + r)
            else:
                revenue = spend * r
    else:
        revenue = out['conversions'] * float(args.per_conversion_value)

    out['spend'] = spend.round(2)
    out['revenue'] = revenue.round(2)
    final = out[['date','channel','spend','impressions','clicks','conversions','revenue']].copy()
    final = final.dropna(subset=['date','channel'])
    final.to_csv(args.output, index=False)
    print("Saved:", args.output, "rows:", len(final))

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--input', required=True)
    p.add_argument('--output', default='../data/cleaned_marketing_history.csv')
    p.add_argument('--acq_cost_type', choices=['total','per_click'], default='total')
    p.add_argument('--revenue_calc', choices=['roi','per_conversion'], default='roi')
    p.add_argument('--per_conversion_value', type=float, default=50.0)
    run(p.parse_args())
