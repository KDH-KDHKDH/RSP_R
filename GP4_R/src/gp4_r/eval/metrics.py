from __future__ import annotations

import math
from typing import Tuple


def normal_cdf(x: float, mean: float, std: float) -> float:
    if std <= 0:
        return 1.0 if x >= mean else 0.0
    z = (x - mean) / (std * math.sqrt(2.0))
    return 0.5 * (1.0 + math.erf(z))


def edge_arrival_probability(time_budget: float, mean: float, var: float) -> float:
    std = math.sqrt(max(var, 0.0))
    return normal_cdf(time_budget, mean, std)


def path_arrival_probability(time_budget: float, total_mean: float, total_var: float) -> float:
    std = math.sqrt(max(total_var, 0.0))
    return normal_cdf(time_budget, total_mean, std)


def expected_positive_part(time_budget: float, mean: float, std: float) -> float:
    """E[max(time_budget - X, 0)] for X~N(mean,std^2)."""
    if std <= 0:
        return max(time_budget - mean, 0.0)
    z = (time_budget - mean) / std
    phi = (1.0 / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * z * z)
    cdf = normal_cdf(time_budget, mean, std)
    return (time_budget - mean) * cdf + std * phi


def aggregate_path_moments(edge_means: Tuple[float, ...], edge_vars: Tuple[float, ...]) -> Tuple[float, float]:
    return float(sum(edge_means)), float(sum(edge_vars))
