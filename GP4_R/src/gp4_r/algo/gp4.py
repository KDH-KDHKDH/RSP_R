from __future__ import annotations

import math
import random
from typing import Dict, List, Mapping

from gp4_r.algo.benchmarks import run_plm_surrogate_backbone
from gp4_r.eval.metrics import edge_arrival_probability, expected_positive_part, path_arrival_probability
from gp4_r.eval.network import Edge, RoutingGraph, dijkstra_expected_cost, path_moments



def _sample_remaining_time(time_budget: float, edge: Edge, sample_count: int, rng: random.Random) -> float:
    std = math.sqrt(max(edge.var, 0.0))
    if std <= 0.0:
        return max(time_budget - edge.mean, 0.0)
    acc = 0.0
    for _ in range(max(sample_count, 1)):
        draw = rng.gauss(edge.mean, std)
        acc += max(time_budget - draw, 0.0)
    return acc / float(max(sample_count, 1))



def run_gp4_single(config: Mapping[str, object], graph: RoutingGraph) -> Dict[str, object]:
    sample_count = int(config.get("sampling_count", 16))
    seed = int(config.get("seed", 0))
    zeta = float(config.get("zeta", 1.0))

    _, baseline_path = dijkstra_expected_cost(graph, graph.origin, graph.destination)
    baseline_mean, _ = path_moments(graph, baseline_path)
    time_budget = zeta * baseline_mean

    rng = random.Random(seed)
    best_value = -1.0
    best_edge: Edge | None = None
    candidate_scores: List[Dict[str, object]] = []

    for edge in graph.out_edges(graph.origin):
        if edge.dst == graph.destination:
            value = edge_arrival_probability(time_budget, edge.mean, edge.var)
            remaining_time_est = max(time_budget - edge.mean, 0.0)
            backbone = "direct_cdf"
        else:
            remaining_time_est = _sample_remaining_time(time_budget, edge, sample_count, rng)
            value = run_plm_surrogate_backbone(graph, edge.dst, remaining_time_est, config)
            backbone = "plm_surrogate_backbone"

        candidate_scores.append(
            {
                "edge_id": edge.edge_id,
                "src": edge.src,
                "dst": edge.dst,
                "estimated_value": float(value),
                "estimated_remaining_time": float(remaining_time_est),
                "backbone": backbone,
            }
        )

        if value >= best_value:
            best_value = value
            best_edge = edge

    if best_edge is None:
        raise ValueError("no outgoing feasible edge for GP4 decision")

    if best_edge.dst == graph.destination:
        selected_path = [best_edge.edge_id]
    else:
        _, suffix = dijkstra_expected_cost(graph, best_edge.dst, graph.destination)
        selected_path = [best_edge.edge_id] + suffix

    path_mean, path_var = path_moments(graph, selected_path)
    on_time_prob = path_arrival_probability(time_budget, path_mean, path_var)

    return {
        "selected_edge_id": best_edge.edge_id,
        "selected_path_edge_ids": selected_path,
        "candidate_scores": candidate_scores,
        "time_budget": float(time_budget),
        "baseline_shortest_path": baseline_path,
        "on_time_arrival_probability": float(on_time_prob),
        "decision_value": float(best_value),
        "evaluation_contract": "upstream_aligned_proactive_sampling_with_plm_surrogate_backbone",
        "distribution_mode": "gaussian_mean_var_link_model",
        "sample_count": sample_count,
        "expected_positive_part_reference": float(
            expected_positive_part(time_budget, best_edge.mean, math.sqrt(max(best_edge.var, 0.0)))
        ),
    }
