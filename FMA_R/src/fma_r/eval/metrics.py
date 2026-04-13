import math
from typing import Dict, Optional, Tuple

import numpy as np

from fma_r.eval.network import evaluate_path_moments, evaluate_policy_moments


Moments4 = Tuple[float, float, float, float]


def _normal_cdf(x: float, mean: float, std: float) -> float:
    if std <= 0:
        return 1.0 if x >= mean else 0.0
    z_value = (x - mean) / (std * math.sqrt(2.0))
    return 0.5 * (1.0 + math.erf(z_value))


def calculate_gaussian_on_time_probability(path_moments: Moments4, budget: float, epsilon: float = 1e-12) -> float:
    mean, second, _, _ = path_moments
    variance = max(float(second) - float(mean) ** 2, 0.0)
    std = math.sqrt(variance + epsilon)
    return float(_normal_cdf(float(budget), float(mean), std))


def calculate_sota_probability(path_moments: Moments4, budget: float, epsilon: float = 1e-6) -> float:
    moment_1, moment_2, moment_3, moment_4 = path_moments
    shifted_1 = moment_1 - budget
    shifted_2 = moment_2 - 2 * budget * moment_1 + budget**2
    shifted_3 = moment_3 - 3 * budget * moment_2 + 3 * (budget**2) * moment_1 - budget**3
    shifted_4 = moment_4 - 4 * budget * moment_3 + 6 * (budget**2) * moment_2 - 4 * (budget**3) * moment_1 + budget**4

    variance = shifted_2 - shifted_1**2
    if variance < epsilon:
        return 1.0 if moment_1 > budget else 0.0

    numerator_a = max(shifted_4 - shifted_2**2, 0.0)
    a_param = np.sqrt(numerator_a / variance)
    sqrt3 = np.sqrt(3.0)

    inner_sqrt = (sqrt3 - 1) * shifted_2 + ((7 - 4 * sqrt3) / 4) * (shifted_1**2)
    inner_sqrt = max(inner_sqrt, 0.0)
    v_min = np.sqrt(inner_sqrt) + ((2 - sqrt3) / 2) * shifted_1

    ratio_42 = shifted_4 / (shifted_2**2 + epsilon)
    ratio_21 = shifted_2 / (shifted_1**2 + epsilon)
    is_shifted_1_zero = abs(shifted_1) < epsilon
    threshold_1 = (3 * sqrt3 - 3) / 2

    if is_shifted_1_zero and ratio_42 >= threshold_1:
        delay_prob = 1.0 - (2 * sqrt3 - 3) * (shifted_2**2) / (shifted_4 + epsilon)
    elif is_shifted_1_zero and ratio_42 < threshold_1:
        inside_sqrt = max(0.25 - 1.0 / (3 + ratio_42), 0.0)
        delay_prob = 0.5 + np.sqrt(inside_sqrt)
    elif not is_shifted_1_zero and ratio_42 >= ratio_21:
        if shifted_1 < 0:
            delay_prob = 1.0 - (shifted_1**2) / (shifted_2 + epsilon)
        else:
            delay_prob = 1.0
    elif not is_shifted_1_zero and ratio_42 < ratio_21 and a_param >= ((sqrt3 - 1) / 2) * v_min:
        coefficients = [-shifted_1, 3 * shifted_2, 0, -2 * shifted_4]
        roots = np.roots(coefficients)
        roots = roots[np.isreal(roots)].real
        roots = roots[roots > epsilon]
        if roots.size == 0:
            numerator = a_param + 2 * shifted_1
            denominator_sq = max(4 * shifted_2 + a_param**2 + 4 * shifted_1 * a_param, epsilon)
            delay_prob = 0.5 + 0.5 * numerator / np.sqrt(denominator_sq)
        else:
            values = -2.0 * shifted_1 / roots + 3.0 * shifted_2 / (roots**2) - shifted_4 / (roots**4)
            sup_value = float(np.max(values))
            delay_prob = 1.0 - (4.0 / 9.0) * (2.0 * sqrt3 - 3.0) * sup_value
    else:
        numerator = a_param + 2 * shifted_1
        denominator_sq = max(4 * shifted_2 + a_param**2 + 4 * shifted_1 * a_param, epsilon)
        delay_prob = 0.5 + 0.5 * numerator / np.sqrt(denominator_sq)

    return float(np.clip(delay_prob, 0.0, 1.0))


def calculate_policy_metrics(
    graph,
    policy: Dict[int, Optional[int]],
    origin: int,
    destination: int,
    budget: float,
) -> Dict[str, Optional[object]]:
    node_moments = evaluate_policy_moments(graph, policy, destination)
    origin_moments = node_moments.get(origin)
    if origin_moments is None:
        return {
            "delay_bound": 1.0,
            "on_time_lower": 0.0,
            "on_time_true": 0.0,
            "origin_moments": None,
        }
    delay_bound = calculate_sota_probability(origin_moments, budget)
    return {
        "delay_bound": float(delay_bound),
        "on_time_lower": float(1.0 - delay_bound),
        "on_time_true": float(calculate_gaussian_on_time_probability(origin_moments, budget)),
        "origin_moments": origin_moments,
    }


def calculate_metrics(
    graph,
    policy: Dict[int, Optional[int]],
    origin: int,
    destination: int,
    budget: float,
) -> Dict[str, Optional[object]]:
    return calculate_policy_metrics(graph, policy, origin, destination, budget)


def calculate_path_metrics(
    graph,
    path,
    budget: float,
) -> Dict[str, Optional[object]]:
    if len(path) < 2:
        return {
            "delay_bound": 1.0,
            "on_time_lower": 0.0,
            "on_time_true": 0.0,
            "origin_moments": None,
        }
    origin_moments = evaluate_path_moments(graph, path)
    delay_bound = calculate_sota_probability(origin_moments, budget)
    return {
        "delay_bound": float(delay_bound),
        "on_time_lower": float(1.0 - delay_bound),
        "on_time_true": float(calculate_gaussian_on_time_probability(origin_moments, budget)),
        "origin_moments": origin_moments,
    }
