from __future__ import annotations

from collections.abc import Sequence
import math


def compute_mean_std(costs: Sequence[float]) -> tuple[float, float]:
    if not costs:
        raise ValueError("cost list must not be empty")

    sample_count = len(costs)
    squared_mean = sum(cost * cost for cost in costs) / sample_count
    mean_cost = sum(abs(cost) for cost in costs) / sample_count
    variance = max(squared_mean - mean_cost * mean_cost, 0.0)
    return mean_cost, math.sqrt(variance)


def compute_competitive_ratio(let_cost: float, mean_cost: float, std_cost: float, zeta: float) -> float:
    if let_cost <= 0:
        raise ValueError("LET must be positive")
    if zeta < 0:
        raise ValueError("zeta must be non-negative")
    return (mean_cost + zeta * std_cost) / let_cost
