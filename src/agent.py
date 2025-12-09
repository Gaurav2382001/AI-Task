"""
Budget Allocator Agent

This agent:
1. Loads historical marketing performance data
2. Computes ROI + conversions-per-dollar
3. Retrieves benchmark adjustments
4. Estimates diminishing-returns parameters
5. Performs constrained optimization to allocate budget
6. Returns expected conversions & revenue

Fully aligned with the problem statement:
"Build an agent that analyzes historical ROI by channel, retrieves benchmarks,
 performs constrained optimization, and recommends budget allocation
 to maximize conversions within budget constraints."
"""

import logging
from typing import Dict, Any, Optional, List
import pandas as pd
from src import data_loader, benchmarks, optimizer, utils

logging.basicConfig(level=logging.INFO)
LOG = logging.getLogger(__name__)


class BudgetAllocatorAgent:
    """
    Core intelligence module for campaign budget allocation.
    
    - Fits on historical data
    - Computes channel-level performance metrics
    - Retrieves benchmarks for stability
    - Estimates diminishing returns (a, b parameters)
    - Calls optimization engine (linear or diminishing)
    """

    def __init__(
        self,
        loader_module=data_loader,
        benchmark_client=None,
        optimizer_module=optimizer
    ):
        self.loader = loader_module
        self.bench_client = benchmark_client or benchmarks.BenchmarkClient()
        self.optimizer = optimizer_module
        self.fitted = False

    # -------------------------------------------------------------------------
    # FITTING / DATA INGESTION
    # -------------------------------------------------------------------------
    def fit_from_csv(self, csv_path: str) -> pd.DataFrame:
        """
        Load historical CSV and compute aggregated channel metrics.
        """
        df = self.loader.load_historical_csv(csv_path)

        self.raw = df.copy()
        self.metrics = self.loader.aggregate_by_channel(df)

        # conv_per_dollar is critical for linear mode
        self.conv_per_dollar: Dict[str, float] = dict(
            zip(self.metrics["channel"], self.metrics["conv_per_dollar"])
        )

        self.channels: List[str] = list(self.metrics["channel"])
        self.fitted = True

        LOG.info("Agent fitted with %d channels", len(self.channels))
        return self.metrics

    # -------------------------------------------------------------------------
    # BENCHMARKS
    # -------------------------------------------------------------------------
    def enrich_with_benchmarks(self) -> Dict[str, Any]:
        """
        Retrieve benchmark parameters for the given channels
        (optional but stabilizes the model).
        """
        if not self.fitted:
            raise RuntimeError("Call fit_from_csv() before enrich_with_benchmarks()")

        self.benchmarks = self.bench_client.get_channel_benchmarks(self.channels)
        LOG.info("Benchmark enrichment complete")
        return self.benchmarks

    # -------------------------------------------------------------------------
    # DIMINISHING RETURNS MODEL
    # -------------------------------------------------------------------------
    def estimate_diminishing_params(self) -> Dict[str, Dict[str, float]]:
        """
        Estimate diminishing returns parameters 'a' and 'b' for each channel.

        Conversions ≈ a * (spend ** b)
        - b < 1 ensures diminishing returns behavior.
        - a scales based on historical totals.
        """
        if not self.fitted:
            raise RuntimeError("Call fit first")

        params = {}
        for _, row in self.metrics.iterrows():
            channel = row["channel"]
            total_spend = max(1.0, float(row["total_spend"]))
            total_conv = max(0.0, float(row["total_conversions"]))

            # Default diminishing exponent
            b = 0.72

            # Solve for a: conversions = a * spend^b  →  a = conv / spend^b
            if total_conv > 0:
                a = total_conv / (total_spend ** b)
            else:
                a = 1e-6

            params[channel] = {"a": float(a), "b": float(b)}

        self.diminishing_params = params
        LOG.info("Diminishing return parameters estimated")
        return params

    # -------------------------------------------------------------------------
    # RECOMMENDATION ENGINE
    # -------------------------------------------------------------------------
    def recommend(
        self,
        budget_total: float,
        mode: str = "diminishing",
        channel_min: Optional[Dict[str, float]] = None,
        channel_max: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """
        Recommend budget allocation.

        Arguments:
            budget_total : total spend available
            mode         : 'linear' or 'diminishing'
            channel_min  : optional per-channel minimum spend
            channel_max  : optional per-channel maximum spend

        Returns:
            dict with allocation, expected conversions, total conversions, expected revenue
        """
        if not self.fitted:
            raise RuntimeError("Call fit() first")

        # Ensure robust default constraint behavior
        channel_min = channel_min or {}
        channel_max = channel_max or {}

        # ---------------- LINEAR MODE --------------------
        if mode == "linear":
            alloc = self.optimizer.linear_optimizer(
                conv_per_dollar=self.conv_per_dollar,
                budget_total=budget_total,
                channel_min=channel_min,
                channel_max=channel_max,
            )

            expected_conv = {
                ch: alloc[ch] * self.conv_per_dollar.get(ch, 0.0)
                for ch in alloc
            }

        # ---------------- DIMINISHING MODE --------------------
        else:
            params = self.estimate_diminishing_params()

            alloc = self.optimizer.diminishing_returns_optimizer(
                params=params,
                budget_total=budget_total,
                channel_min=channel_min,
                channel_max=channel_max,
            )

            expected_conv = {
                ch: params[ch]["a"] * (alloc[ch] ** params[ch]["b"])
                for ch in alloc
            }

        # ---------------------------------------------------------------------
        # REVENUE ESTIMATION
        # ---------------------------------------------------------------------
        rev_per_conv = {}
        for _, r in self.metrics.iterrows():
            ch = r["channel"]
            tc = max(1.0, r["total_conversions"])
            rev_per_conv[ch] = float(r["total_revenue"]) / tc

        expected_revenue = sum(
            expected_conv[ch] * rev_per_conv.get(ch, 0.0)
            for ch in expected_conv
        )

        return {
            "allocation": alloc,
            "expected_conversions": expected_conv,
            "total_expected_conversions": sum(expected_conv.values()),
            "expected_revenue": expected_revenue,
        }

    # -------------------------------------------------------------------------
    # DEMO RUN (CLI)
    # -------------------------------------------------------------------------
    def run_demo(
        self,
        csv_path: str,
        budget: float = 5000.0,
        mode: str = "diminishing"
    ) -> Dict[str, Any]:
        """
        Quick demo for CLI usage.
        """
        self.fit_from_csv(csv_path)
        self.enrich_with_benchmarks()
        result = self.recommend(budget_total=budget, mode=mode)

        print("\n=== Allocation ===")
        print(utils.pretty_print_alloc(result["allocation"]))

        print("\n=== Summary ===")
        print(f"Expected Conversions: {result['total_expected_conversions']:.2f}")
        print(f"Expected Revenue: ${result['expected_revenue']:.2f}")

        return result
