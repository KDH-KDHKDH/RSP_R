from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
from typing import Any, Callable, Mapping

import numpy as np

from gp4_r.algo.benchmarks import BackboneCandidateBundle, build_gaussian_backbone_candidates, evaluate_gaussian_backbone
from gp4_r.eval.metrics import edge_arrival_probability, expected_positive_part
from gp4_r.eval.network import Edge, RoutingGraph, dijkstra_expected_cost, path_moments


BackboneCacheKey = tuple[int, int, tuple[int, ...], int]
BackboneCandidateCache = dict[BackboneCacheKey, BackboneCandidateBundle]


@dataclass(frozen=True)
class GaussianState:
    current_node: int
    destination_node: int
    remaining_budget: float
    active_edge_ids: tuple[int, ...]
    active_edge_set: frozenset[int]
    active_edge_index: dict[int, int]
    mean_vector: np.ndarray
    covariance_matrix: np.ndarray | None
    variance_vector: np.ndarray
    covariance_is_diagonal: bool
    traversed_edge_ids: tuple[int, ...]
    observed_costs: tuple[float, ...]


@dataclass(frozen=True)
class ObservationConditioner:
    selected_edge_id: int
    next_node: int
    remaining_edge_ids: tuple[int, ...]
    remaining_edge_set: frozenset[int]
    remaining_edge_index: dict[int, int]
    mean_remaining: np.ndarray
    mean_selected: float
    mean_shift_vector: np.ndarray | None
    conditioned_covariance_matrix: np.ndarray | None
    conditioned_variance_vector: np.ndarray
    covariance_is_diagonal: bool
    edge_mean: float
    edge_var: float
    mean_invariant: bool

    def build_state(self, *, state: GaussianState, observed_cost: float) -> GaussianState:
        observed_cost = float(observed_cost)
        if self.mean_shift_vector is None:
            conditioned_mean = self.mean_remaining
        else:
            conditioned_mean = self.mean_remaining + self.mean_shift_vector * (observed_cost - self.mean_selected)
        return GaussianState(
            current_node=int(self.next_node),
            destination_node=state.destination_node,
            remaining_budget=float(state.remaining_budget - observed_cost),
            active_edge_ids=self.remaining_edge_ids,
            active_edge_set=self.remaining_edge_set,
            active_edge_index=self.remaining_edge_index,
            mean_vector=conditioned_mean,
            covariance_matrix=self.conditioned_covariance_matrix,
            variance_vector=self.conditioned_variance_vector,
            covariance_is_diagonal=self.covariance_is_diagonal,
            traversed_edge_ids=state.traversed_edge_ids + (int(self.selected_edge_id),),
            observed_costs=state.observed_costs + (observed_cost,),
        )


def _build_active_edge_index(active_edge_ids: tuple[int, ...]) -> dict[int, int]:
    return {int(edge_id): idx for idx, edge_id in enumerate(active_edge_ids)}


def _edge_local_index(state: GaussianState, edge_id: int) -> int:
    try:
        return state.active_edge_index[int(edge_id)]
    except KeyError as exc:
        raise ValueError(f"edge {edge_id} is not active in current GP4 state") from exc


def _build_initial_state(graph: RoutingGraph, *, time_budget: float) -> GaussianState:
    active_edge_ids = tuple(graph.edge_ids)
    return GaussianState(
        current_node=graph.origin,
        destination_node=graph.destination,
        remaining_budget=float(time_budget),
        active_edge_ids=active_edge_ids,
        active_edge_set=frozenset(active_edge_ids),
        active_edge_index=_build_active_edge_index(active_edge_ids),
        mean_vector=graph.mean_vector.copy(),
        covariance_matrix=None if graph.covariance_is_diagonal else np.asarray(graph.covariance_matrix, dtype=float).copy(),
        variance_vector=graph.variance_vector.copy(),
        covariance_is_diagonal=bool(graph.covariance_is_diagonal),
        traversed_edge_ids=(),
        observed_costs=(),
    )


def _sample_edge_cost(*, mean: float, var: float, rng: np.random.Generator) -> float:
    std = float(np.sqrt(max(var, 0.0)))
    if std <= 0.0:
        return max(float(mean), 1e-6)
    return max(float(rng.normal(loc=mean, scale=std)), 1e-6)


def _prepare_observation_conditioner(
    *,
    state: GaussianState,
    selected_edge_id: int,
    next_node: int,
) -> ObservationConditioner:
    selected_index = _edge_local_index(state, selected_edge_id)
    remaining_edge_ids = state.active_edge_ids[:selected_index] + state.active_edge_ids[selected_index + 1 :]
    remaining_edge_set = frozenset(remaining_edge_ids)
    remaining_edge_index = _build_active_edge_index(remaining_edge_ids)
    mean_remaining = np.concatenate((state.mean_vector[:selected_index], state.mean_vector[selected_index + 1 :]))
    edge_mean = float(state.mean_vector[selected_index])
    edge_var = float(state.variance_vector[selected_index])

    if len(state.active_edge_ids) == 1:
        conditioned_covariance_matrix = None if state.covariance_is_diagonal else np.zeros((0, 0), dtype=float)
        conditioned_variance_vector = np.zeros((0,), dtype=float)
        mean_shift_vector = None
        mean_invariant = True
    elif state.covariance_is_diagonal:
        conditioned_covariance_matrix = None
        conditioned_variance_vector = np.concatenate(
            (state.variance_vector[:selected_index], state.variance_vector[selected_index + 1 :])
        )
        mean_shift_vector = None
        mean_invariant = True
    else:
        if state.covariance_matrix is None:
            raise ValueError("non-diagonal GP4 state requires covariance_matrix")
        covariance_matrix = np.asarray(state.covariance_matrix, dtype=float)
        keep_mask = np.ones((len(state.active_edge_ids),), dtype=bool)
        keep_mask[selected_index] = False
        covariance_11 = covariance_matrix[keep_mask][:, keep_mask]
        covariance_12 = covariance_matrix[keep_mask, selected_index]
        if edge_var <= 1e-12:
            conditioned_covariance_matrix = covariance_11.copy()
            mean_shift_vector = None
            mean_invariant = True
        else:
            mean_shift_vector = covariance_12 / edge_var
            conditioned_covariance_matrix = covariance_11 - np.outer(covariance_12, covariance_12) / edge_var
            mean_invariant = not bool(np.any(np.abs(mean_shift_vector) > 1e-12))
        conditioned_covariance_matrix = np.asarray(conditioned_covariance_matrix, dtype=float)
        conditioned_covariance_matrix = (conditioned_covariance_matrix + conditioned_covariance_matrix.T) / 2.0
        diagonal = np.clip(np.diag(conditioned_covariance_matrix), a_min=1e-9, a_max=None)
        np.fill_diagonal(conditioned_covariance_matrix, diagonal)
        conditioned_variance_vector = diagonal.astype(float, copy=True)

    return ObservationConditioner(
        selected_edge_id=int(selected_edge_id),
        next_node=int(next_node),
        remaining_edge_ids=remaining_edge_ids,
        remaining_edge_set=remaining_edge_set,
        remaining_edge_index=remaining_edge_index,
        mean_remaining=mean_remaining,
        mean_selected=edge_mean,
        mean_shift_vector=mean_shift_vector,
        conditioned_covariance_matrix=conditioned_covariance_matrix,
        conditioned_variance_vector=conditioned_variance_vector,
        covariance_is_diagonal=state.covariance_is_diagonal,
        edge_mean=edge_mean,
        edge_var=edge_var,
        mean_invariant=mean_invariant,
    )


def _backbone_cache_key(
    *,
    state: GaussianState,
    conditioner: ObservationConditioner,
    search_budget: int,
) -> BackboneCacheKey | None:
    if not conditioner.mean_invariant or not conditioner.covariance_is_diagonal:
        return None
    return (
        int(conditioner.next_node),
        int(state.destination_node),
        conditioner.remaining_edge_ids,
        int(search_budget),
    )


def _candidate_value(
    *,
    graph: RoutingGraph,
    state: GaussianState,
    edge: Edge,
    sample_count: int,
    backbone_sample_count: int,
    candidate_rng: np.random.Generator,
    backbone_cache: BackboneCandidateCache | None = None,
) -> tuple[float, dict[str, Any], ObservationConditioner]:
    conditioner = _prepare_observation_conditioner(
        state=state,
        selected_edge_id=edge.edge_id,
        next_node=edge.dst,
    )
    edge_mean = conditioner.edge_mean
    edge_var = conditioner.edge_var

    if edge.dst == state.destination_node:
        value = edge_arrival_probability(state.remaining_budget, edge_mean, edge_var)
        return value, {
            "edge_id": int(edge.edge_id),
            "src": int(edge.src),
            "dst": int(edge.dst),
            "estimated_value": float(value),
            "backbone": "direct_gaussian_cdf",
            "sample_count": 0,
            "mean": edge_mean,
            "var": edge_var,
        }, conditioner

    cached_backbone_candidates: BackboneCandidateBundle | None = None
    cache_key = _backbone_cache_key(
        state=state,
        conditioner=conditioner,
        search_budget=backbone_sample_count,
    )
    if cache_key is not None and backbone_cache is not None:
        cached_backbone_candidates = backbone_cache.get(cache_key)
    if cached_backbone_candidates is None and conditioner.mean_invariant:
        cached_backbone_candidates = build_gaussian_backbone_candidates(
            graph=graph,
            current_node=conditioner.next_node,
            destination_node=state.destination_node,
            active_edge_ids=conditioner.remaining_edge_ids,
            mean_vector=conditioner.mean_remaining,
            covariance_matrix=conditioner.conditioned_covariance_matrix,
            variance_vector=conditioner.conditioned_variance_vector,
            search_budget=backbone_sample_count,
        )
        if cache_key is not None and backbone_cache is not None:
            backbone_cache[cache_key] = cached_backbone_candidates

    sample_values: list[float] = []
    for _ in range(sample_count):
        sampled_cost = _sample_edge_cost(mean=edge_mean, var=edge_var, rng=candidate_rng)
        remaining_budget = float(state.remaining_budget - sampled_cost)
        if remaining_budget <= 0.0:
            sample_values.append(0.0)
            continue
        if cached_backbone_candidates is not None:
            sample_values.append(float(cached_backbone_candidates.evaluate(remaining_budget).value))
            continue
        conditioned_state = conditioner.build_state(state=state, observed_cost=sampled_cost)
        backbone = evaluate_gaussian_backbone(
            graph=graph,
            current_node=conditioned_state.current_node,
            destination_node=conditioned_state.destination_node,
            remaining_budget=conditioned_state.remaining_budget,
            active_edge_ids=conditioned_state.active_edge_ids,
            mean_vector=conditioned_state.mean_vector,
            covariance_matrix=conditioned_state.covariance_matrix,
            variance_vector=conditioned_state.variance_vector,
            sample_count=backbone_sample_count,
        )
        sample_values.append(float(backbone.value))

    mean_value = float(sum(sample_values) / float(max(sample_count, 1)))
    return mean_value, {
        "edge_id": int(edge.edge_id),
        "src": int(edge.src),
        "dst": int(edge.dst),
        "estimated_value": mean_value,
        "backbone": "gaussian_shortest_path_backbone",
        "sample_count": int(sample_count),
        "backbone_sample_count": int(backbone_sample_count),
        "sample_mean_value": mean_value,
        "mean": edge_mean,
        "var": edge_var,
    }, conditioner


def _run_single_episode(
    *,
    graph: RoutingGraph,
    time_budget: float,
    sample_count: int,
    backbone_sample_count: int,
    max_rollout_steps: int,
    episode_seed: int,
    backbone_cache: BackboneCandidateCache,
) -> dict[str, Any]:
    candidate_rng = np.random.default_rng(episode_seed)
    rollout_rng = np.random.default_rng(episode_seed + 1)
    state = _build_initial_state(graph, time_budget=time_budget)
    step_traces: list[dict[str, Any]] = []
    status = "completed"

    for step_index in range(max_rollout_steps):
        if state.current_node == state.destination_node:
            break
        candidate_edges = graph.out_edges(state.current_node, active_edge_ids=state.active_edge_set)
        if not candidate_edges:
            status = "failed_no_outgoing_edge"
            break

        candidate_scores: list[dict[str, Any]] = []
        best_edge: Edge | None = None
        best_conditioner: ObservationConditioner | None = None
        best_value = -1.0
        for edge in candidate_edges:
            value, candidate_payload, conditioner = _candidate_value(
                graph=graph,
                state=state,
                edge=edge,
                sample_count=sample_count,
                backbone_sample_count=backbone_sample_count,
                candidate_rng=candidate_rng,
                backbone_cache=backbone_cache,
            )
            candidate_scores.append(candidate_payload)
            if best_edge is None or value > best_value or (
                value == best_value and int(edge.edge_id) < int(best_edge.edge_id)
            ):
                best_value = float(value)
                best_edge = edge
                best_conditioner = conditioner

        if best_edge is None or best_conditioner is None:
            status = "failed_no_candidate"
            break

        observed_cost = _sample_edge_cost(
            mean=best_conditioner.edge_mean,
            var=best_conditioner.edge_var,
            rng=rollout_rng,
        )
        next_state = best_conditioner.build_state(state=state, observed_cost=observed_cost)
        step_traces.append(
            {
                "step_index": int(step_index),
                "current_node": int(state.current_node),
                "remaining_budget_before": float(state.remaining_budget),
                "selected_edge_id": int(best_edge.edge_id),
                "selected_src": int(best_edge.src),
                "selected_dst": int(best_edge.dst),
                "selected_value": float(best_value),
                "observed_cost": float(observed_cost),
                "remaining_budget_after": float(next_state.remaining_budget),
                "candidate_scores": candidate_scores,
            }
        )
        state = next_state
        if state.remaining_budget < 0.0:
            status = "failed_budget"
            break

    if state.current_node != state.destination_node and status == "completed":
        status = "failed_step_limit"

    reached_destination = state.current_node == state.destination_node
    on_time = reached_destination and state.remaining_budget >= 0.0
    return {
        "status": status,
        "reached_destination": bool(reached_destination),
        "on_time": bool(on_time),
        "remaining_budget": float(state.remaining_budget),
        "observed_total_cost": float(sum(state.observed_costs)),
        "selected_path_edge_ids": list(state.traversed_edge_ids),
        "observed_costs": list(state.observed_costs),
        "step_traces": step_traces,
    }


def _should_emit_eval_progress(*, completed_episodes: int, total_episodes: int) -> bool:
    if completed_episodes <= 0:
        return False
    if completed_episodes == 1 or completed_episodes >= total_episodes:
        return True
    interval = max(1, total_episodes // 8)
    return completed_episodes % interval == 0


def run_gp4_single(
    config: Mapping[str, object],
    graph: RoutingGraph,
    *,
    progress_callback: Callable[[Mapping[str, object]], None] | None = None,
) -> dict[str, Any]:
    sample_count = int(config.get("sampling_count", 16))
    backbone_sample_count = int(config.get("backbone_sample_count", 2))
    evaluation_samples = int(config.get("evaluation_samples", 32))
    max_rollout_steps = int(config.get("max_rollout_steps", 64))
    seed = int(config.get("seed", 0))
    zeta = float(config.get("zeta", 1.0))
    if evaluation_samples < 1:
        raise ValueError(f"evaluation_samples must be >= 1, got {evaluation_samples}")
    if max_rollout_steps < 1:
        raise ValueError(f"max_rollout_steps must be >= 1, got {max_rollout_steps}")

    baseline_cost, baseline_path = dijkstra_expected_cost(graph, graph.origin, graph.destination)
    if not baseline_path or not np.isfinite(baseline_cost):
        raise ValueError("GP4 requires a reachable baseline shortest path")
    baseline_mean, baseline_var = path_moments(
        graph,
        baseline_path,
        variance_vector=graph.variance_vector if graph.covariance_is_diagonal else None,
    )
    time_budget = float(zeta * baseline_mean)

    episode_records: list[dict[str, Any]] = []
    reached_count = 0
    on_time_count = 0
    backbone_cache: BackboneCandidateCache = {}
    evaluation_started = perf_counter()
    for episode_index in range(evaluation_samples):
        episode_record = _run_single_episode(
            graph=graph,
            time_budget=time_budget,
            sample_count=sample_count,
            backbone_sample_count=backbone_sample_count,
            max_rollout_steps=max_rollout_steps,
            episode_seed=seed + episode_index * 17,
            backbone_cache=backbone_cache,
        )
        episode_records.append(episode_record)
        if episode_record["reached_destination"]:
            reached_count += 1
        if episode_record["on_time"]:
            on_time_count += 1
        completed_episodes = episode_index + 1
        if progress_callback is not None and _should_emit_eval_progress(
            completed_episodes=completed_episodes,
            total_episodes=evaluation_samples,
        ):
            elapsed_s = perf_counter() - evaluation_started
            avg_episode_time_s = float(elapsed_s / completed_episodes)
            eta_s = float(avg_episode_time_s * (evaluation_samples - completed_episodes))
            progress_callback(
                {
                    "completed_episodes": completed_episodes,
                    "total_episodes": evaluation_samples,
                    "progress_pct": 100.0 * completed_episodes / evaluation_samples,
                    "latest_status": str(episode_record["status"]),
                    "latest_on_time": bool(episode_record["on_time"]),
                    "latest_reached_destination": bool(episode_record["reached_destination"]),
                    "latest_observed_total_cost": float(episode_record["observed_total_cost"]),
                    "on_time_rate_so_far": float(on_time_count / completed_episodes),
                    "reached_rate_so_far": float(reached_count / completed_episodes),
                    "elapsed_s": float(elapsed_s),
                    "avg_episode_time_s": avg_episode_time_s,
                    "eta_s": eta_s,
                }
            )
    success_flags = [1.0 if record["on_time"] else 0.0 for record in episode_records]
    observed_total_costs = [float(record["observed_total_cost"]) for record in episode_records]
    representative = episode_records[0]
    candidate_reference = representative["step_traces"][0]["candidate_scores"] if representative["step_traces"] else []
    representative_selected_value = (
        float(representative["step_traces"][0]["selected_value"])
        if representative["step_traces"]
        else 0.0
    )
    representative_selected_edge_id = None
    if representative["selected_path_edge_ids"]:
        representative_selected_edge_id = int(representative["selected_path_edge_ids"][0])

    return {
        "metric_name": "empirical_sota_at_T",
        "metric_value": float(sum(success_flags) / len(success_flags)),
        "on_time_rate": float(sum(success_flags) / len(success_flags)),
        "empirical_mean": float(sum(observed_total_costs) / len(observed_total_costs)),
        "empirical_std": float(np.std(observed_total_costs)),
        "empirical_t_alpha": float(np.quantile(np.asarray(observed_total_costs, dtype=float), 0.95)),
        "reached_count": int(reached_count),
        "evaluation_samples": int(evaluation_samples),
        "sample_count": int(sample_count),
        "backbone_sample_count": int(backbone_sample_count),
        "time_budget": time_budget,
        "baseline_shortest_path": list(baseline_path),
        "baseline_path_mean": float(baseline_mean),
        "baseline_path_var": float(baseline_var),
        "selected_edge_id": representative_selected_edge_id,
        "selected_path_edge_ids": list(representative["selected_path_edge_ids"]),
        "candidate_scores": list(candidate_reference),
        "decision_value": representative_selected_value,
        "status": "completed",
        "evaluation_contract": "gaussian_gp4_online_rollout_with_gaussian_backbone",
        "distribution_mode": "gaussian_mean_covariance_link_model",
        "time_contract": "setup_plus_online_rollout",
        "native_metrics": {
            "episode_records": episode_records,
            "representative_episode": representative,
            "mean_observed_total_cost": float(
                sum(float(record["observed_total_cost"]) for record in episode_records) / len(episode_records)
            ),
            "expected_positive_part_reference": float(
                expected_positive_part(time_budget, baseline_mean, float(np.sqrt(max(baseline_var, 0.0))))
            ),
        },
    }
