# src/main.py
import argparse
from src.agent import BudgetAllocatorAgent

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--data', default='data/cleaned_marketing_history.csv')
    p.add_argument('--budget', type=float, default=5000.0)
    p.add_argument('--mode', choices=['linear','diminishing'], default='diminishing')
    args = p.parse_args()
    agent = BudgetAllocatorAgent()
    res = agent.run_demo(args.data, budget=args.budget, mode=args.mode)

if __name__ == '__main__':
    main()
