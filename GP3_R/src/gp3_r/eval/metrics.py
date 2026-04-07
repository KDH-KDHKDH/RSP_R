from __future__ import annotations

from typing import Mapping, Sequence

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
    competitive_ratios = [float(record["competitive_ratio"]) for record in records]
    iteration_counts = [int(record["iteration_count"]) for record in records]
    final_gaps = [float(record["final_gap"]) for record in records]
    return {
        "record_count": len(records),
        "mean_objective_value": sum(objective_values) / len(objective_values),
        "mean_competitive_ratio": sum(competitive_ratios) / len(competitive_ratios),
        "mean_iteration_count": sum(iteration_counts) / len(iteration_counts),
        "max_final_gap": max(final_gaps),
    }
