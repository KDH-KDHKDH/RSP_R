from __future__ import annotations

from typing import Mapping, Sequence

import numpy as np

from gp3_r.eval.network import NetworkData, PathMetrics, shortest_path


def calculate_metrics(network: NetworkData, path_metrics: PathMetrics, zeta: float) -> Mapping[str, object]:
    let_path = shortest_path(network, zeta=0.0)
    return {
        "mean_cost": path_metrics.mean_cost,
        "std_cost": path_metrics.std_cost,
        "objective_value": path_metrics.objective_value,
        "let_cost": let_path.mean_cost,
        "competitive_ratio": calculate_competitive_ratio(path_metrics.objective_value, let_path.mean_cost),
        "let_path": let_path,
    }


def calculate_competitive_ratio(objective_value: float, let_cost: float) -> float:
    if let_cost <= 0:
        raise ValueError("let_cost must be positive")
    return float(objective_value) / float(let_cost)


def summarize_records(records: Sequence[Mapping[str, object]]) -> Mapping[str, object]:
    if not records:
        raise ValueError("records must be non-empty")
    objective_values = [float(record["objective_value"]) for record in records]
    empirical_mean_values = [float(record["empirical_mean"]) for record in records]
    empirical_std_values = [float(record["empirical_std"]) for record in records]
    empirical_objective_values = [float(record["empirical_mean_std_objective"]) for record in records]
    empirical_sota_values = [float(record["empirical_sota_at_T"]) for record in records]
    competitive_ratios = [float(record["competitive_ratio"]) for record in records]
    iteration_counts = [int(record["iteration_count"]) for record in records]
    relative_gaps = [float(record["relative_gap"]) for record in records]
    return {
        "record_count": len(records),
        "mean_objective_value": sum(objective_values) / len(objective_values),
        "mean_empirical_mean": sum(empirical_mean_values) / len(empirical_mean_values),
        "mean_empirical_std": sum(empirical_std_values) / len(empirical_std_values),
        "mean_empirical_mean_std_objective": sum(empirical_objective_values) / len(empirical_objective_values),
        "std_empirical_mean_std_objective": _population_std(empirical_objective_values),
        "mean_empirical_sota_at_T": sum(empirical_sota_values) / len(empirical_sota_values),
        "mean_competitive_ratio": sum(competitive_ratios) / len(competitive_ratios),
        "mean_iteration_count": sum(iteration_counts) / len(iteration_counts),
        "mean_relative_gap": sum(relative_gaps) / len(relative_gaps),
        "max_relative_gap": max(relative_gaps),
    }


def evaluate_path_rollout(
    *,
    path_metrics: PathMetrics,
    let_cost: float,
    zeta: float,
    budget_alpha: float,
    sample_count: int,
    seed: int,
) -> Mapping[str, float]:
    if sample_count <= 0:
        raise ValueError("sample_count must be positive")
    if budget_alpha <= 0:
        raise ValueError("budget_alpha must be positive")
    rng = np.random.default_rng(seed)
    if path_metrics.std_cost <= 0.0:
        samples = np.full(sample_count, float(path_metrics.mean_cost), dtype=float)
    else:
        samples = rng.normal(loc=float(path_metrics.mean_cost), scale=float(path_metrics.std_cost), size=sample_count)
        samples = np.maximum(samples, 0.1)
    empirical_mean = float(np.mean(samples))
    empirical_std = float(np.std(samples))
    empirical_mean_std_objective = float(empirical_mean + float(zeta) * empirical_std)
    time_budget = float(let_cost) * float(budget_alpha)
    empirical_sota_at_T = float(np.mean(samples <= time_budget))
    return {
        "sample_count": float(sample_count),
        "time_budget": time_budget,
        "empirical_mean": empirical_mean,
        "empirical_std": empirical_std,
        "empirical_mean_std_objective": empirical_mean_std_objective,
        "empirical_sota_at_T": empirical_sota_at_T,
    }


def _population_std(values: Sequence[float]) -> float:
    if not values:
        raise ValueError("values must be non-empty")
    mean_value = sum(values) / len(values)
    variance = sum((float(value) - mean_value) ** 2 for value in values) / len(values)
    return variance ** 0.5
