from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from gp4_r.eval.metrics import path_arrival_probability
from gp4_r.eval.network import RoutingGraph, dijkstra_expected_cost


@dataclass(frozen=True)
class BackboneEvaluation:
    value: float
    path_edge_ids: tuple[int, ...]
    path_mean: float
    path_var: float


def _path_probability_from_active_state(
    *,
    path_edge_ids: Sequence[int],
    active_edge_ids: Sequence[int],
    mean_vector: np.ndarray,
    covariance_matrix: np.ndarray,
    remaining_budget: float,
) -> BackboneEvaluation:
    active_lookup = {int(edge_id): idx for idx, edge_id in enumerate(active_edge_ids)}
    active_positions = [active_lookup[int(edge_id)] for edge_id in path_edge_ids]
    path_mean = float(mean_vector[active_positions].sum())
    indicator = np.zeros((len(active_edge_ids),), dtype=float)
    indicator[active_positions] = 1.0
    path_var = float(indicator @ covariance_matrix @ indicator)
    return BackboneEvaluation(
        value=path_arrival_probability(remaining_budget, path_mean, path_var),
        path_edge_ids=tuple(int(edge_id) for edge_id in path_edge_ids),
        path_mean=float(path_mean),
        path_var=float(path_var),
    )


def _enumerate_backbone_candidate_paths(
    *,
    graph: RoutingGraph,
    current_node: int,
    destination_node: int,
    active_edge_ids: Sequence[int],
    mean_vector: np.ndarray,
    search_budget: int,
) -> dict[tuple[int, ...], int]:
    _, base_path = dijkstra_expected_cost(
        graph,
        current_node,
        destination_node,
        active_edge_ids=active_edge_ids,
        mean_vector=mean_vector,
    )
    if not base_path:
        return {}

    candidate_paths: dict[tuple[int, ...], int] = {tuple(int(edge_id) for edge_id in base_path): 1}
    search_edges = list(base_path[: max(search_budget, 0)])
    for blocked_edge_id in search_edges:
        reduced_active_ids = [int(edge_id) for edge_id in active_edge_ids if int(edge_id) != int(blocked_edge_id)]
        reduced_mean = np.asarray(
            [
                float(mean_vector[idx])
                for idx, edge_id in enumerate(active_edge_ids)
                if int(edge_id) != int(blocked_edge_id)
            ],
            dtype=float,
        )
        _, alt_path_edge_ids = dijkstra_expected_cost(
            graph,
            current_node,
            destination_node,
            active_edge_ids=reduced_active_ids,
            mean_vector=reduced_mean,
        )
        if not alt_path_edge_ids:
            continue
        path_key = tuple(int(edge_id) for edge_id in alt_path_edge_ids)
        candidate_paths[path_key] = candidate_paths.get(path_key, 0) + 1
    return candidate_paths


def evaluate_gaussian_backbone(
    *,
    graph: RoutingGraph,
    current_node: int,
    destination_node: int,
    remaining_budget: float,
    active_edge_ids: Sequence[int],
    mean_vector: np.ndarray,
    covariance_matrix: np.ndarray,
    sample_count: int = 1,
) -> BackboneEvaluation:
    if current_node == destination_node:
        return BackboneEvaluation(
            value=1.0,
            path_edge_ids=(),
            path_mean=0.0,
            path_var=0.0,
        )

    shortest_cost, shortest_path_edge_ids = dijkstra_expected_cost(
        graph,
        current_node,
        destination_node,
        active_edge_ids=active_edge_ids,
        mean_vector=mean_vector,
    )
    if not shortest_path_edge_ids or not np.isfinite(shortest_cost):
        return BackboneEvaluation(
            value=0.0,
            path_edge_ids=(),
            path_mean=0.0,
            path_var=0.0,
        )

    best_evaluation = _path_probability_from_active_state(
        path_edge_ids=shortest_path_edge_ids,
        active_edge_ids=active_edge_ids,
        mean_vector=mean_vector,
        covariance_matrix=covariance_matrix,
        remaining_budget=remaining_budget,
    )
    best_hits = 0

    candidate_paths = _enumerate_backbone_candidate_paths(
        graph=graph,
        current_node=current_node,
        destination_node=destination_node,
        active_edge_ids=active_edge_ids,
        mean_vector=mean_vector,
        search_budget=sample_count,
    )
    candidate_paths.setdefault(tuple(int(edge_id) for edge_id in shortest_path_edge_ids), 0)

    for path_edge_ids, hits in candidate_paths.items():
        evaluation = _path_probability_from_active_state(
            path_edge_ids=path_edge_ids,
            active_edge_ids=active_edge_ids,
            mean_vector=mean_vector,
            covariance_matrix=covariance_matrix,
            remaining_budget=remaining_budget,
        )
        if evaluation.value > best_evaluation.value:
            best_evaluation = evaluation
            best_hits = hits
            continue
        if evaluation.value == best_evaluation.value and hits > best_hits:
            best_evaluation = evaluation
            best_hits = hits
            continue
        if evaluation.value == best_evaluation.value and hits == best_hits and evaluation.path_mean < best_evaluation.path_mean:
            best_evaluation = evaluation
            best_hits = hits

    return BackboneEvaluation(
        value=float(best_evaluation.value),
        path_edge_ids=tuple(best_evaluation.path_edge_ids),
        path_mean=float(best_evaluation.path_mean),
        path_var=float(best_evaluation.path_var),
    )
