# src/utils.py
def pretty_print_alloc(allocation: dict) -> str:
    return "\n".join([f"{ch}: ${amt:,.2f}" for ch,amt in allocation.items()])
