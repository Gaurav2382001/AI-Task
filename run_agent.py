from src.agent import BudgetAllocatorAgent

# Initialize agent
agent = BudgetAllocatorAgent()

# Load data
agent.fit_from_csv("data/cleaned_marketing_history.csv")

# Add benchmark information
agent.enrich_with_benchmarks()

# Run optimization (NO keyword argument)
result = agent.recommend(10000, mode="diminishing")

print("=== Allocation ===")
for ch, amt in result["allocation"].items():
    print(f"{ch}: ${amt:,.2f}")

print("\n=== Expected Conversions ===")
for ch, conv in result["expected_conversions"].items():
    print(f"{ch}: {conv:.2f}")

print("\nTotal Expected:", result["total_expected_conversions"])
print("Expected Revenue:", result["expected_revenue"])
