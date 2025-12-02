# src/agent.py
import logging
from typing import Dict, Any, Optional
import pandas as pd
from src import data_loader, benchmarks, optimizer, utils

logging.basicConfig(level=logging.INFO)
LOG = logging.getLogger(__name__)

class BudgetAllocatorAgent:
    def __init__(self, loader_module=data_loader, benchmark_client=None, optimizer_module=optimizer):
        self.loader = loader_module
        self.bench_client = benchmark_client or benchmarks.BenchmarkClient()
        self.optimizer = optimizer_module
        self.fitted = False

    def fit_from_csv(self, csv_path: str):
        df = self.loader.load_historical_csv(csv_path)
        self.raw = df.copy()
        self.metrics = self.loader.aggregate_by_channel(df)
        self.conv_per_dollar = dict(zip(self.metrics['channel'], self.metrics['conv_per_dollar']))
        self.channels = list(self.metrics['channel'])
        self.fitted = True
        return self.metrics

    def enrich_with_benchmarks(self):
        if not self.fitted: raise RuntimeError("fit first")
        self.benchmarks = self.bench_client.get_channel_benchmarks(self.channels)
        return self.benchmarks

    def estimate_diminishing_params(self):
        if not self.fitted: raise RuntimeError("fit first")
        params = {}
        for _, r in self.metrics.iterrows():
            ch = r['channel']
            ts = max(1.0, float(r['total_spend']))
            tc = max(0.0, float(r['total_conversions']))
            b = 0.7
            a = max(1e-6, tc / (ts ** b)) if tc>0 else 1e-6
            params[ch] = {'a': float(a), 'b': float(b)}
        self.diminishing_params = params
        return params

    def recommend(self, budget_total: float, mode: str='diminishing', channel_min: Optional[dict]=None, channel_max: Optional[dict]=None):
        if not self.fitted: raise RuntimeError("fit first")
        if mode=='linear':
            alloc = self.optimizer.linear_optimizer(self.conv_per_dollar, budget_total, channel_min, channel_max)
            expected_conv = {ch: alloc[ch]*self.conv_per_dollar.get(ch,0.0) for ch in alloc}
        else:
            params = self.estimate_diminishing_params()
            alloc = self.optimizer.diminishing_returns_optimizer(params, budget_total, channel_min, channel_max)
            expected_conv = {ch: params[ch]['a']*(alloc[ch]**params[ch]['b']) for ch in alloc}
        # estimate revenue per conversion from history
        rev_per_conv = {}
        for _, r in self.metrics.iterrows():
            ch = r['channel']; tc=max(1.0,r['total_conversions'])
            rev_per_conv[ch] = float(r['total_revenue'])/tc if tc>0 else 0.0
        expected_revenue = sum(expected_conv[ch]*rev_per_conv.get(ch,0.0) for ch in expected_conv)
        return {'allocation': alloc, 'expected_conversions': expected_conv, 'total_expected_conversions': sum(expected_conv.values()), 'expected_revenue': expected_revenue}

    def run_demo(self, csv_path: str, budget: float=5000.0, mode: str='diminishing'):
        self.fit_from_csv(csv_path)
        self.enrich_with_benchmarks()
        res = self.recommend(budget, mode)
        print("Allocation:\n", utils.pretty_print_alloc(res['allocation']))
        print(f"\nTotal expected conversions: {res['total_expected_conversions']:.2f}")
        print(f"Expected revenue (approx): {res['expected_revenue']:.2f}")
        return res
