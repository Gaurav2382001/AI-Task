# src/data_loader.py
import pandas as pd

def load_historical_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=['date'])
    required = ['date','channel','spend','impressions','clicks','conversions','revenue']
    for c in required:
        if c not in df.columns:
            raise ValueError(f"Missing column {c} in {path}")
    df['spend'] = pd.to_numeric(df['spend'], errors='coerce').fillna(0.0)
    df['impressions'] = pd.to_numeric(df['impressions'], errors='coerce').fillna(0).astype(int)
    df['clicks'] = pd.to_numeric(df['clicks'], errors='coerce').fillna(0).astype(int)
    df['conversions'] = pd.to_numeric(df['conversions'], errors='coerce').fillna(0).astype(int)
    df['revenue'] = pd.to_numeric(df['revenue'], errors='coerce').fillna(0.0)
    return df

def aggregate_by_channel(df: pd.DataFrame) -> pd.DataFrame:
    metrics = df.groupby('channel').agg(
        total_spend=('spend','sum'),
        total_conversions=('conversions','sum'),
        total_revenue=('revenue','sum'),
        total_impressions=('impressions','sum'),
        total_clicks=('clicks','sum')
    ).reset_index()
    metrics['roi'] = metrics.apply(lambda r: (r['total_revenue'] - r['total_spend']) / max(1.0, r['total_spend']), axis=1)
    metrics['conv_per_dollar'] = metrics.apply(lambda r: r['total_conversions'] / max(1.0, r['total_spend']), axis=1)
    return metrics
