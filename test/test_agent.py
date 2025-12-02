from src.agent import BudgetAllocatorAgent
def test_run():
    a = BudgetAllocatorAgent()
    a.fit_from_csv("data/cleaned_marketing_history.csv")
    a.enrich_with_benchmarks()
    res = a.recommend(5000.0)
    assert sum(res['allocation'].values()) <= 5000.0 + 1e-6
