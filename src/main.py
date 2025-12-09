"""
Command-line interface for the Campaign Budget Allocation Agent.

Usage:
    python -m src.main --data data/cleaned_marketing_history.csv --budget 8000 --mode diminishing
"""

import argparse
import os
from src.agent import BudgetAllocatorAgent


def main():
    parser = argparse.ArgumentParser(description="Run the Campaign Budget Allocator Agent from CLI")

    parser.add_argument(
        "--data",
        type=str,
        default="data/cleaned_marketing_history.csv",
        help="Path to cleaned historical marketing CSV",
    )
    parser.add_argument(
        "--budget",
        type=float,
        default=5000.0,
        help="Total optimization budget",
    )
    parser.add_argument(
        "--mode",
        choices=["linear", "diminishing"],
        default="diminishing",
        help="Optimization mode",
    )

    args = parser.parse_args()

    # -------------------------------------------------------------------------
    # VALIDATE INPUT FILE
    # -------------------------------------------------------------------------
    if not os.path.exists(args.data):
        print(f"❌ Error: Data file not found at: {args.data}")
        print("Make sure you cleaned the dataset and placed it in data/")
        return

    print("\n==========================================")
    print("🚀 Campaign Budget Allocation — CLI Mode")
    print("==========================================")
    print(f"Dataset: {args.data}")
    print(f"Budget: ${args.budget:,.2f}")
    print(f"Mode: {args.mode}")
    print("------------------------------------------\n")

    # -------------------------------------------------------------------------
    # RUN AGENT
    # -------------------------------------------------------------------------
    try:
        agent = BudgetAllocatorAgent()
        result = agent.run_demo(args.data, budget=args.budget, mode=args.mode)

        print("\n==========================================")
        print("🎉 Optimization Complete")
        print("==========================================")

    except Exception as e:
        print("\n❌ Agent failed to run:")
        print(str(e))


if __name__ == "__main__":
    main()
