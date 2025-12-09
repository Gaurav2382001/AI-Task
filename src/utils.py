"""
Utility functions for formatting and display.
"""

from typing import Dict


def pretty_print_alloc(allocation: Dict[str, float], sort: bool = True) -> str:
    """
    Convert an allocation dictionary into a clean, human-readable string.

    Example:
        {
            "Google Ads": 1200.50,
            "Facebook": 800.00
        }

    Output:
        Google Ads: $1,200.50
        Facebook: $800.00

    Parameters:
        allocation : dict of channel -> allocated spend
        sort       : whether to sort channels by allocated spend (desc)

    Returns:
        Multi-line formatted string
    """
    if not isinstance(allocation, dict):
        raise TypeError("allocation must be a dictionary")

    # Optional: sort by spend descending for readability
    items = (
        sorted(allocation.items(), key=lambda x: x[1], reverse=True)
        if sort else allocation.items()
    )

    lines = []
    for channel, amount in items:
        try:
            formatted = f"{channel}: ${float(amount):,.2f}"
        except ValueError:
            formatted = f"{channel}: {amount}"
        lines.append(formatted)

    return "\n".join(lines)
