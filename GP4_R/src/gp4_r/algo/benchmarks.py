from __future__ import annotations

import random
from typing import Mapping

from gp4_r.eval.metrics import path_arrival_probability
from gp4_r.eval.network import RoutingGraph, dijkstra_expected_cost, path_moments



def run_plm_surrogate_backbone(
    graph: RoutingGraph,
    next_node: int,
    remaining_time: float,
    config: Mapping[str, object],
) -> float:
    """
    PLM-style backbone approximation for phase1/phase1.5.
    Upstream PLM is simulation + dual update; here we keep a deterministic surrogate
    to align interface and later swap implementation without breaking callers.
    """
    if next_node == graph.destination:
        return 1.0

    _, path = dijkstra_expected_cost(graph, next_node, graph.destination)
    if not path:
        return 0.0

    mean_sum, var_sum = path_moments(graph, path)

    # Optional tiny jitter to mimic stochastic backbone behavior deterministically by seed.
    seed = int(config.get("seed", 0))
    rng = random.Random(seed + next_node)
    jitter = float(config.get("plm_jitter", 0.0))
    adjusted_remaining = max(remaining_time + (rng.random() - 0.5) * jitter, 0.0)
    return path_arrival_probability(adjusted_remaining, mean_sum, var_sum)
