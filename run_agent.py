# run_agent.py

"""
Simple standalone script to run the Campaign Budget Allocation Agent.

Usage:
    python run_agent.py
"""

from src.agent import BudgetAllocatorAgent
import os


def main():

    csv_path = "data/cleaned_marketing_history.csv"

    if not os.path.exists(csv_path):
        raise FileNotFoundError(
            f"Dataset not found at: {csv_path}\n"
            "Run prepare_data.py first to generate the cleaned dataset."
        )

    # Initialize agent
    agent = BudgetAllocatorAgent()

    print("📥 Loading dataset...")
    agent.fit_from_csv(csv_path)

    print("📊 Enriching with benchmark info...")
    agent.enrich_with_benchmarks()

    print("🚀 Running optimization...\n")
    result = agent.recommend(10000, mode="diminishing")

    print("=== Allocation ===")
    for ch, amt in result["allocation"].items():
        print(f"{ch}: ${amt:,.2f}")

    print("\n=== Expected Conversions ===")
    for ch, conv in result["expected_conversions"].items():
        print(f"{ch}: {conv:.2f}")

    print("\nTotal Expected Conversions:", result["total_expected_conversions"])
    print("Expected Revenue: ${:,.2f}".format(result["expected_revenue"]))


if __name__ == "__main__":
    main()
