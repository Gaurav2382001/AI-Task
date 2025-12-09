# test/test_agent.py

import os
import sys
import pytest

# Ensure project root is on Python path
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.agent import BudgetAllocatorAgent


def test_run_agent_recommendation():
    """
    Test end-to-end functionality of the BudgetAllocatorAgent.
    Ensures:
      - Agent loads data correctly
      - Benchmarks load successfully
      - Allocation does not exceed total budget
      - Expected conversions and revenue return valid numbers
    """

    csv_path = os.path.join(ROOT, "data", "cleaned_marketing_history.csv")
    assert os.path.exists(csv_path), f"Missing test dataset: {csv_path}"

    agent = BudgetAllocatorAgent()
    metrics = agent.fit_from_csv(csv_path)
    assert len(metrics) > 0, "Metrics should not be empty after fit."

    agent.enrich_with_benchmarks()
    result = agent.recommend(budget_total=5000.0)

    allocation = result["allocation"]
    expected_conv = result["expected_conversions"]
    total_spend = sum(allocation.values())

    # Core test conditions
    assert total_spend <= 5000.0 + 1e-6, "Allocated budget exceeds limit."
    assert all(v >= 0 for v in allocation.values()), "Negative spend detected."
    assert all(v >= 0 for v in expected_conv.values()), "Negative conversions detected."
    assert result["total_expected_conversions"] >= 0, "Expected conversions must be non-negative."
    assert result["expected_revenue"] >= 0, "Expected revenue must be non-negative."

    # Sanity: Ensure all channels have allocations
    assert len(allocation) == len(metrics), "Mismatch in number of channels."

    print("Test passed: Agent recommendation pipeline works correctly.")
