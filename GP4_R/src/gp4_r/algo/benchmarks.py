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


@dataclass(frozen=True)
class BackbonePathCandidate:
    path_edge_ids: tuple[int, ...]
    path_mean: float
    path_var: float
    hits: int


@dataclass(frozen=True)
class BackboneCandidateBundle:
    candidates: tuple[BackbonePathCandidate, ...]

    def evaluate(self, remaining_budget: float) -> BackboneEvaluation:
        if not self.candidates:
            return BackboneEvaluation(
                value=0.0,
                path_edge_ids=(),
                path_mean=0.0,
                path_var=0.0,
            )

        best_candidate = self.candidates[0]
        best_value = path_arrival_probability(remaining_budget, best_candidate.path_mean, best_candidate.path_var)
        for candidate in self.candidates[1:]:
            value = path_arrival_probability(remaining_budget, candidate.path_mean, candidate.path_var)
            if value > best_value:
                best_candidate = candidate
                best_value = value
                continue
            if value == best_value and candidate.hits > best_candidate.hits:
                best_candidate = candidate
                best_value = value
                continue
            if value == best_value and candidate.hits == best_candidate.hits and candidate.path_mean < best_candidate.path_mean:
                best_candidate = candidate
                best_value = value

        return BackboneEvaluation(
            value=float(best_value),
            path_edge_ids=tuple(best_candidate.path_edge_ids),
            path_mean=float(best_candidate.path_mean),
            path_var=float(best_candidate.path_var),
        )


def _build_backbone_candidate(
    *,
    path_edge_ids: Sequence[int],
    active_lookup: dict[int, int],
    mean_vector: np.ndarray,
    covariance_matrix: np.ndarray | None,
    variance_vector: np.ndarray | None,
    hits: int,
) -> BackbonePathCandidate:
    active_positions = [active_lookup[int(edge_id)] for edge_id in path_edge_ids]
    path_mean = float(mean_vector[active_positions].sum())
    if variance_vector is not None:
        path_var = float(variance_vector[active_positions].sum())
    elif covariance_matrix is None:
        path_var = 0.0
    else:
        path_var = float(covariance_matrix[np.ix_(active_positions, active_positions)].sum())
    return BackbonePathCandidate(
        path_edge_ids=tuple(int(edge_id) for edge_id in path_edge_ids),
        path_mean=float(path_mean),
        path_var=float(path_var),
        hits=int(hits),
    )


def build_gaussian_backbone_candidates(
    *,
    graph: RoutingGraph,
    current_node: int,
    destination_node: int,
    active_edge_ids: Sequence[int],
    mean_vector: np.ndarray,
    covariance_matrix: np.ndarray | None = None,
    variance_vector: np.ndarray | None = None,
    search_budget: int = 1,
) -> BackboneCandidateBundle:
    if current_node == destination_node:
        return BackboneCandidateBundle(
            candidates=(
                BackbonePathCandidate(
                    path_edge_ids=(),
                    path_mean=0.0,
                    path_var=0.0,
                    hits=1,
                ),
            ),
        )

    ordered_active_ids = tuple(int(edge_id) for edge_id in active_edge_ids)
    shortest_cost, shortest_path_edge_ids = dijkstra_expected_cost(
        graph,
        current_node,
        destination_node,
        active_edge_ids=ordered_active_ids,
        mean_vector=mean_vector,
    )
    if not shortest_path_edge_ids or not np.isfinite(shortest_cost):
        return BackboneCandidateBundle(candidates=())

    active_lookup = {edge_id: idx for idx, edge_id in enumerate(ordered_active_ids)}
    candidate_paths: dict[tuple[int, ...], int] = {tuple(int(edge_id) for edge_id in shortest_path_edge_ids): 1}
    search_edges = tuple(int(edge_id) for edge_id in shortest_path_edge_ids[: max(search_budget, 0)])
    for blocked_edge_id in search_edges:
        blocked_index = active_lookup[blocked_edge_id]
        reduced_active_ids = ordered_active_ids[:blocked_index] + ordered_active_ids[blocked_index + 1 :]
        reduced_mean = np.concatenate((mean_vector[:blocked_index], mean_vector[blocked_index + 1 :]))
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

    candidates = tuple(
        _build_backbone_candidate(
            path_edge_ids=path_edge_ids,
            active_lookup=active_lookup,
            mean_vector=mean_vector,
            covariance_matrix=covariance_matrix,
            variance_vector=variance_vector,
            hits=hits,
        )
        for path_edge_ids, hits in candidate_paths.items()
    )
    return BackboneCandidateBundle(candidates=candidates)


def evaluate_gaussian_backbone(
    *,
    graph: RoutingGraph,
    current_node: int,
    destination_node: int,
    remaining_budget: float,
    active_edge_ids: Sequence[int],
    mean_vector: np.ndarray,
    covariance_matrix: np.ndarray | None,
    variance_vector: np.ndarray | None = None,
    sample_count: int = 1,
) -> BackboneEvaluation:
    candidate_bundle = build_gaussian_backbone_candidates(
        graph=graph,
        current_node=current_node,
        destination_node=destination_node,
        active_edge_ids=active_edge_ids,
        mean_vector=mean_vector,
        covariance_matrix=covariance_matrix,
        variance_vector=variance_vector,
        search_budget=sample_count,
    )
    return candidate_bundle.evaluate(remaining_budget)
