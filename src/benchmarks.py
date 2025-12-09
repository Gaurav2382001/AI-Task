"""
Benchmark Loader Module

Responsible for retrieving benchmark values for marketing channels.

These benchmarks help stabilize ROI and conversion estimates when:
- Historical data is limited
- Channels have noisy metrics
- You want a stable industry reference point

Supports:
1. Local JSON benchmark lookup
2. Graceful fallback to default values
"""

import os
import json
from typing import List, Dict, Any


class BenchmarkClient:
    """
    Benchmark retrieval client.

    Parameters:
        provider: "local" or "remote" (future expansion)
        path: path to the local benchmarks JSON file

    Expected JSON format:
    {
        "Google Ads": {"median_roi": 3.1, "median_conv_per_dollar": 0.025},
        "Facebook": {"median_roi": 2.5, "median_conv_per_dollar": 0.018},
        ...
    }
    """

    def __init__(self, provider: str = "local", path: str = "data/benchmarks.json"):
        self.provider = provider
        self.path = path

    # -------------------------------------------------------------------------
    # MAIN API
    # -------------------------------------------------------------------------
    def get_channel_benchmarks(self, channels: List[str]) -> Dict[str, Dict[str, Any]]:
        """
        Retrieve benchmark entries for the given channels.

        Returns:
            Dictionary of channel: benchmark_data

        If no benchmark file is found, a safe default is used:
            median_conv_per_dollar: 0.02
            median_roi: 1.5
        """
        # Try local JSON lookup
        if self.provider == "local" and os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)

                return {
                    ch: data.get(ch, {})  # Gracefully returns empty dict if missing
                    for ch in channels
                }
            except Exception as e:
                print(f"Warning: Failed to load benchmark file '{self.path}': {e}")

        # Safe fallback defaults (industry generic)
        default_bench = {
            "median_conv_per_dollar": 0.02,
            "median_roi": 1.5
        }

        return {ch: default_bench for ch in channels}
