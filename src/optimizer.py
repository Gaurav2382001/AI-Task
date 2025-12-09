"""
Optimization module for the Budget Allocation Agent.

Contains two optimizers:
1. Linear optimizer (proportional to conversions-per-dollar)
2. Diminishing returns optimizer a * spend^b

Both use constrained optimization to ensure:
- Spend does not exceed total budget
- Per-channel min/max constraints are respected
"""

import numpy as np
from scipy.optimize import minimize
from typing import Dict, List


# -----------------------------------------------------------------------------
# LINEAR OPTIMIZER
# -----------------------------------------------------------------------------
def linear_optimizer(
    conv_per_dollar: Dict[str, float],
    budget_total: float,
    channel_min: Dict[str, float] = None,
    channel_max: Dict[str, float] = None
) -> Dict[str, float]:
    """
    Linear allocation maximizing total expected conversions:
        maximize sum(x_i * conv_per_dollar_i)
        subject to sum(x_i) <= budget_total
        channel_min_i <= x_i <= channel_max_i

    Ideal when no diminishing returns effect is assumed.
    """
    channels = list(conv_per_dollar.keys())
    n = len(channels)

    # Initial guess: equal split
    x0 = np.full(n, budget_total / n)

    # Default bounds
    channel_min = channel_min or {c: 0.0 for c in channels}
    channel_max = channel_max or {c: budget_total for c in channels}

    bounds = [(channel_min[c], channel_max[c]) for c in channels]

    # Negative objective because scipy minimizes
    coeffs = np.array([conv_per_dollar[c] for c in channels])
    def obj(x):
        return -np.dot(x, coeffs)

    # Constraint: total spend <= budget
    constraints = ({
        "type": "ineq",
        "fun": lambda x: budget_total - np.sum(x)
    })

    result = minimize(
        obj, x0, bounds=bounds, constraints=constraints, method="SLSQP"
    )

    # Ensure no negative values due to numerical drift
    return {
        channels[i]: float(max(0.0, result.x[i]))
        for i in range(n)
    }


# -----------------------------------------------------------------------------
# DIMINISHING RETURNS OPTIMIZER
# -----------------------------------------------------------------------------
def diminishing_returns_optimizer(
    channel_params: Dict[str, Dict[str, float]],
    budget_total: float,
    channel_min: Dict[str, float] = None,
    channel_max: Dict[str, float] = None
) -> Dict[str, float]:
    """
    Diminishing returns optimization using the function:

        conversions = a * (spend ^ b)

    Where 0 < b < 1 ensures diminishing returns behavior.

    Objective:
        maximize sum(a_i * (x_i ^ b_i))

    Subject to:
        sum(x_i) <= budget_total
        channel_min_i <= x_i <= channel_max_i
    """
    channels = list(channel_params.keys())
    n = len(channels)

    # Initial guess: balanced allocation
    x0 = np.full(n, budget_total / n)

    # Apply default constraints
    channel_min = channel_min or {c: 0.0 for c in channels}
    channel_max = channel_max or {c: budget_total for c in channels}

    bounds = [(channel_min[c], channel_max[c]) for c in channels]

    def obj(x):
        total = 0.0
        for i, ch in enumerate(channels):
            a = channel_params[ch].get("a", 1.0)
            b = channel_params[ch].get("b", 0.7)

            # Numerical stability: avoid negative or undefined powers
            xi = max(0.0, x[i])

            total += a * (xi ** b)

        return -total  # maximize conversions → minimize negative conversions

    # Constraint: total <= budget
    constraints = ({
        "type": "ineq",
        "fun": lambda x: budget_total - np.sum(x)
    })

    result = minimize(
        obj, x0, bounds=bounds, constraints=constraints, method="SLSQP"
    )

    # Clean numerical noise
    return {
        channels[i]: float(max(0.0, result.x[i]))
        for i in range(n)
    }
