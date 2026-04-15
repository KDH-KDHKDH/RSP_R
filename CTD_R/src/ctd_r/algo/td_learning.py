from __future__ import annotations

import json
import math
import random
import statistics
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import torch

from ..app.runlog import EarlyStopConfig, EarlyStopController, default_early_stop_config
from ..eval.graph import DirectedGraph, PathMetrics, greedy_policy_path, shortest_path_by_edge_cost


SUPPORTED_ALGORITHMS = ("cmc", "ctd", "ctd_lambda")


@dataclass(frozen=True)
class EpisodeStep:
    edge_id: int
    reward: float
    next_edge_id: int | None


@dataclass(frozen=True)
class EpisodeOutcome:
    reached_destination: bool
    total_reward: float
    traversed_edge_ids: tuple[int, ...]
    node_path: tuple[int, ...]


def _safe_sqrt(value: float) -> float:
    return math.sqrt(max(value, 0.0))


def _q_table(q_mean: dict[int, float], q_variance: dict[int, float], zeta: float) -> dict[int, float]:
    return {edge_id: q_mean[edge_id] + zeta * _safe_sqrt(q_variance[edge_id]) for edge_id in q_mean}


def _edge_value_map_from_tensor(values: torch.Tensor, edge_ids: list[int]) -> dict[int, float]:
    return {edge_id: float(values[edge_id].item()) for edge_id in edge_ids}


def _tensor_from_edge_value_map(raw_mapping: dict[int, float], edge_ids: list[int], device: torch.device) -> torch.Tensor:
    values = torch.zeros(max(edge_ids) + 1, dtype=torch.float64, device=device)
    for edge_id in edge_ids:
        values[edge_id] = float(raw_mapping[edge_id])
    return values


def _q_table_from_tensors(q_mean: torch.Tensor, q_variance: torch.Tensor, edge_ids: list[int], zeta: float) -> dict[int, float]:
    return {
        edge_id: float((q_mean[edge_id] + zeta * torch.sqrt(torch.clamp(q_variance[edge_id], min=0.0))).item())
        for edge_id in edge_ids
    }


def _failure_value_components(graph: DirectedGraph) -> tuple[float, float]:
    failure_mean = 1.0 + sum(edge.mean_cost for edge in graph.edges)
    failure_std = 1.0 + sum(edge.std_cost for edge in graph.edges)
    return failure_mean, failure_std * failure_std


def _failure_objective(graph: DirectedGraph, zeta: float) -> float:
    failure_mean, failure_variance = _failure_value_components(graph)
    return failure_mean + zeta * _safe_sqrt(failure_variance)


def _select_action(
    graph: DirectedGraph,
    state: int,
    q_mean: torch.Tensor,
    q_variance: torch.Tensor,
    epsilon: float,
    zeta: float,
    rng: random.Random,
    visited_nodes: set[int] | None = None,
) -> int | None:
    edges = graph.available_edges(state)
    if visited_nodes is not None:
        edges = tuple(edge for edge in edges if edge.end_node not in visited_nodes)
    if not edges:
        return None
    edge_ids = [edge.edge_id for edge in edges]
    if rng.random() < epsilon:
        return edge_ids[rng.randrange(len(edge_ids))]
    edge_index = torch.as_tensor(edge_ids, dtype=torch.long, device=q_mean.device)
    q_values = q_mean.index_select(0, edge_index) + zeta * torch.sqrt(torch.clamp(q_variance.index_select(0, edge_index), min=0.0))
    return edge_ids[int(torch.argmin(q_values).item())]


def path_to_dict(path_metrics: PathMetrics | None) -> dict[str, object] | None:
    if path_metrics is None:
        return None
    return {
        "edge_ids": list(path_metrics.edge_ids),
        "node_path": list(path_metrics.node_path),
        "mean_cost": path_metrics.mean_cost,
        "std_cost": path_metrics.std_cost,
        "objective_value": path_metrics.objective_value,
    }


def extract_policy_path(
    graph: DirectedGraph,
    q_table: dict[int, float],
    zeta: float,
    max_steps: int,
) -> tuple[PathMetrics | None, str]:
    greedy_path = greedy_policy_path(
        graph=graph,
        q_table=q_table,
        zeta=zeta,
        max_steps=max_steps,
    )
    if greedy_path is not None:
        return greedy_path, "greedy_policy"
    return None, "dead_end"


def export_policy_path_from_q(
    graph: DirectedGraph,
    q_table: dict[int, float],
    zeta: float,
    max_steps: int,
) -> tuple[PathMetrics | None, str]:
    greedy_path, _ = extract_policy_path(
        graph=graph,
        q_table=q_table,
        zeta=zeta,
        max_steps=max_steps,
    )
    if greedy_path is not None:
        return greedy_path, "greedy_policy_on_mean_q"
    try:
        shortest_path = shortest_path_by_edge_cost(graph=graph, edge_costs=q_table, zeta=zeta)
    except ValueError:
        shortest_path = None
    if shortest_path is not None:
        return shortest_path, "shortest_path_on_mean_q_fallback_after_dead_end"
    return None, "dead_end"


def diagnostic_fallback_path(
    graph: DirectedGraph,
    q_table: dict[int, float],
    zeta: float,
) -> PathMetrics | None:
    try:
        return shortest_path_by_edge_cost(graph=graph, edge_costs=q_table, zeta=zeta)
    except ValueError:
        return None


def _run_episode(
    graph: DirectedGraph,
    algorithm: str,
    q_mean: torch.Tensor,
    q_variance: torch.Tensor,
    epsilon: float,
    zeta: float,
    alpha: float,
    beta: float,
    lambda_mean: float,
    lambda_variance: float,
    max_steps: int,
    rng: random.Random,
    device: torch.device,
) -> EpisodeOutcome:
    traces_mean = torch.zeros_like(q_mean, device=device)
    traces_variance = torch.zeros_like(q_variance, device=device)
    episode_steps: list[EpisodeStep] = []
    traversed_edge_ids: list[int] = []
    node_path = [graph.origin]
    total_reward = 0.0
    failure_mean, failure_variance = _failure_value_components(graph)
    failure_mean_t = torch.tensor(float(failure_mean), dtype=torch.float64, device=device)
    failure_variance_t = torch.tensor(float(failure_variance), dtype=torch.float64, device=device)
    terminal_penalty = 0.0
    reached_destination = False
    state = graph.origin
    visited_nodes = {state}
    current_edge_id = _select_action(graph, state, q_mean, q_variance, epsilon, zeta, rng, visited_nodes)

    for _ in range(max_steps):
        if state == graph.destination:
            reached_destination = True
            break
        if current_edge_id is None:
            terminal_penalty = failure_mean
            total_reward += failure_mean
            break
        edge = graph.edge_by_id(current_edge_id)
        reward = graph.sample_reward(edge=edge, rng=rng)
        total_reward += reward
        next_state = edge.end_node
        traversed_edge_ids.append(current_edge_id)
        node_path.append(next_state)
        visited_nodes.add(next_state)
        next_edge_id = None
        hit_dead_end = False
        if next_state != graph.destination:
            next_edge_id = _select_action(graph, next_state, q_mean, q_variance, epsilon, zeta, rng, visited_nodes)
            hit_dead_end = next_edge_id is None
        episode_steps.append(EpisodeStep(edge_id=current_edge_id, reward=reward, next_edge_id=next_edge_id))

        if algorithm == "ctd":
            if hit_dead_end:
                next_mean = failure_mean_t
                next_variance = failure_variance_t
            else:
                next_mean = q_mean[next_edge_id] if next_edge_id is not None else torch.zeros((), dtype=torch.float64, device=device)
                next_variance = q_variance[next_edge_id] if next_edge_id is not None else torch.zeros((), dtype=torch.float64, device=device)
            reward_t = torch.tensor(float(reward), dtype=torch.float64, device=device)
            delta = reward_t + next_mean - q_mean[current_edge_id]
            q_mean[current_edge_id] = q_mean[current_edge_id] + alpha * delta
            delta_variance = delta * delta + next_variance - q_variance[current_edge_id]
            q_variance[current_edge_id] = torch.clamp(q_variance[current_edge_id] + beta * delta_variance, min=0.0)
        elif algorithm == "ctd_lambda":
            if hit_dead_end:
                next_mean = failure_mean_t
                next_variance = failure_variance_t
            else:
                next_mean = q_mean[next_edge_id] if next_edge_id is not None else torch.zeros((), dtype=torch.float64, device=device)
                next_variance = q_variance[next_edge_id] if next_edge_id is not None else torch.zeros((), dtype=torch.float64, device=device)
            reward_t = torch.tensor(float(reward), dtype=torch.float64, device=device)
            delta = reward_t + next_mean - q_mean[current_edge_id]
            delta_variance = delta * delta + next_variance - q_variance[current_edge_id]
            traces_mean.mul_(lambda_mean)
            traces_variance.mul_(lambda_variance)
            traces_mean[current_edge_id] += 1.0
            traces_variance[current_edge_id] += 1.0
            q_mean.add_(alpha * delta * traces_mean)
            q_variance.add_(beta * delta_variance * traces_variance)
            q_variance.clamp_(min=0.0)

        if hit_dead_end:
            terminal_penalty = failure_mean
            total_reward += failure_mean
            break
        state = next_state
        current_edge_id = next_edge_id

    if algorithm == "cmc":
        returns: list[float] = []
        running_return = terminal_penalty
        for step in reversed(episode_steps):
            running_return += step.reward
            returns.append(running_return)
        returns.reverse()
        for step, episode_return in zip(episode_steps, returns):
            episode_return_t = torch.tensor(float(episode_return), dtype=torch.float64, device=device)
            old_mean = q_mean[step.edge_id]
            q_mean[step.edge_id] = q_mean[step.edge_id] + alpha * (episode_return_t - old_mean)
            centered_return = episode_return_t - q_mean[step.edge_id]
            q_variance[step.edge_id] = torch.clamp(
                q_variance[step.edge_id] + beta * (centered_return * centered_return - q_variance[step.edge_id]),
                min=0.0,
            )
    return EpisodeOutcome(
        reached_destination=reached_destination,
        total_reward=total_reward,
        traversed_edge_ids=tuple(traversed_edge_ids),
        node_path=tuple(node_path),
    )


def _aggregate_series(series_runs: list[list[float]]) -> dict[str, list[float]]:
    mean_values: list[float] = []
    std_values: list[float] = []
    for index in range(len(series_runs[0])):
        values = [run[index] for run in series_runs]
        if any(not math.isfinite(value) for value in values):
            mean_values.append(float("inf"))
            std_values.append(float("inf"))
            continue
        mean_values.append(statistics.fmean(values))
        std_values.append(statistics.pstdev(values))
    return {"mean": mean_values, "std": std_values}


def _first_threshold_episode(history: list[float], *, threshold: float, interval: int) -> int | None:
    for index, value in enumerate(history, start=1):
        if value <= threshold:
            return index * interval
    return None


def _first_sustained_threshold_episode(history: list[float], *, threshold: float, interval: int) -> int | None:
    for index, value in enumerate(history):
        if value <= threshold and all(next_value <= threshold for next_value in history[index:]):
            return (index + 1) * interval
    return None


def _build_convergence_summary(
    *,
    performance_runs: list[list[float]],
    mean_history: list[float],
    reference_objective: float,
    interval: int,
) -> dict[str, object]:
    within_1pct_threshold = reference_objective * 1.01
    return {
        "episodes_to_reference_objective": _first_threshold_episode(
            mean_history,
            threshold=reference_objective,
            interval=interval,
        ),
        "episodes_to_reference_objective_sustained": _first_sustained_threshold_episode(
            mean_history,
            threshold=reference_objective,
            interval=interval,
        ),
        "episodes_to_within_1pct": _first_threshold_episode(
            mean_history,
            threshold=within_1pct_threshold,
            interval=interval,
        ),
        "episodes_to_within_1pct_sustained": _first_sustained_threshold_episode(
            mean_history,
            threshold=within_1pct_threshold,
            interval=interval,
        ),
        "per_run_episodes_to_reference_objective": [
            _first_threshold_episode(run_history, threshold=reference_objective, interval=interval)
            for run_history in performance_runs
        ],
        "per_run_episodes_to_reference_objective_sustained": [
            _first_sustained_threshold_episode(run_history, threshold=reference_objective, interval=interval)
            for run_history in performance_runs
        ],
        "per_run_episodes_to_within_1pct": [
            _first_threshold_episode(run_history, threshold=within_1pct_threshold, interval=interval)
            for run_history in performance_runs
        ],
        "per_run_episodes_to_within_1pct_sustained": [
            _first_sustained_threshold_episode(run_history, threshold=within_1pct_threshold, interval=interval)
            for run_history in performance_runs
        ],
        "final_mean_objective": mean_history[-1],
    }


def _aggregate_final_q(final_q_runs: list[dict[int, float]]) -> dict[str, list[float] | list[int]]:
    edge_ids = sorted(final_q_runs[0])
    return {
        "edge_ids": edge_ids,
        "mean": [statistics.fmean([run[edge_id] for run in final_q_runs]) for edge_id in edge_ids],
        "std": [statistics.pstdev([run[edge_id] for run in final_q_runs]) for edge_id in edge_ids],
    }


def _restore_random_state(raw_state: object) -> object:
    if isinstance(raw_state, list):
        return tuple(_restore_random_state(item) for item in raw_state)
    return raw_state


def _restore_edge_value_map(raw_mapping: object, edge_ids: list[int]) -> dict[int, float]:
    if not isinstance(raw_mapping, dict):
        raise TypeError("resume checkpoint edge-value mapping must be a dictionary")
    restored = {int(edge_id): float(value) for edge_id, value in raw_mapping.items()}
    missing_edge_ids = sorted(set(edge_ids).difference(restored))
    if missing_edge_ids:
        raise ValueError(f"resume checkpoint is missing edge ids: {missing_edge_ids}")
    return {edge_id: restored[edge_id] for edge_id in edge_ids}


def _restore_float_history(raw_history: object, field_name: str) -> list[float]:
    if not isinstance(raw_history, list):
        raise TypeError(f"resume checkpoint field {field_name} must be a list")
    return [float(value) for value in raw_history]


def run_algorithm_suite(
    *,
    graph: DirectedGraph,
    algorithms: tuple[str, ...],
    episodes: int,
    average_runs: int,
    interval: int,
    epsilon: float,
    zeta: float,
    alpha: float,
    beta: float,
    lambda_mean: float,
    lambda_variance: float,
    seed: int,
    max_steps: int,
    reference_path: PathMetrics,
    phase_name: str,
    run_name: str,
    extra_config: dict[str, object] | None = None,
    reference_label: str = "true_best_path",
    early_stop: EarlyStopConfig | None = None,
    progress_callback: Callable[[dict[str, object]], None] | None = None,
    resume_snapshots: dict[tuple[str, int], dict[str, Any]] | None = None,
    device: str = "cpu",
) -> dict[str, object]:
    training_device = torch.device(device)
    early_stop_config = early_stop or default_early_stop_config()
    summary: dict[str, object] = {
        "run_name": run_name,
        "phase": phase_name,
        "config": {
            "episodes": episodes,
            "average_runs": average_runs,
            "interval": interval,
            "epsilon": epsilon,
            "zeta": zeta,
            "alpha": alpha,
            "beta": beta,
            "lambda_mean": lambda_mean,
            "lambda_variance": lambda_variance,
            "seed": seed,
            "max_steps": max_steps,
            "algorithms": list(algorithms),
            "early_stop": {
                "enabled": early_stop_config.enabled,
                "metric": early_stop_config.metric,
                "patience_intervals": early_stop_config.patience_intervals,
                "min_delta": early_stop_config.min_delta,
                "warmup_episodes": early_stop_config.warmup_episodes,
            },
        },
        "graph": {
            "origin": graph.origin,
            "destination": graph.destination,
            "edge_count": graph.edge_count,
            "edges": [
                {
                    "edge_id": edge.edge_id,
                    "start_node": edge.start_node,
                    "end_node": edge.end_node,
                    "mean_cost": edge.mean_cost,
                    "std_cost": edge.std_cost,
                    "distribution": edge.distribution,
                }
                for edge in graph.edges
            ],
        },
        reference_label: path_to_dict(reference_path),
        "algorithms": {},
    }
    if extra_config:
        summary["config"].update(extra_config)

    for algorithm in algorithms:
        performance_runs: list[list[float]] = []
        policy_gap_runs: list[list[float]] = []
        final_q_mean_runs: list[dict[int, float]] = []
        final_q_variance_runs: list[dict[int, float]] = []
        final_paths: list[PathMetrics | None] = []
        final_path_modes: list[str] = []
        run_stop_episodes: list[int] = []
        run_stopped_early_flags: list[bool] = []
        run_best_metric_values: list[float | None] = []
        run_resume_loaded_flags: list[bool] = []
        run_resume_episodes: list[int] = []
        path_match_count = 0
        edge_ids = [edge.edge_id for edge in graph.edges]

        for run_index in range(average_runs):
            early_stop_controller = EarlyStopController(config=early_stop_config)
            q_mean = torch.zeros(max(edge_ids) + 1, dtype=torch.float64, device=training_device)
            q_variance = torch.zeros(max(edge_ids) + 1, dtype=torch.float64, device=training_device)
            rng = random.Random(seed + 1000 * SUPPORTED_ALGORITHMS.index(algorithm) + run_index)
            performance_history: list[float] = []
            policy_gap_history: list[float] = []
            cumulative_policy_gap = 0.0
            stopped_early = False
            stop_episode = episodes
            resume_loaded = False
            resume_episode = 0
            resume_snapshot = None if resume_snapshots is None else resume_snapshots.get((algorithm, run_index))
            if resume_snapshot is not None:
                resume_episode = int(resume_snapshot["episode"])
                if resume_episode > episodes:
                    raise ValueError(
                        f"resume checkpoint episode {resume_episode} exceeds target episodes {episodes} "
                        f"for algorithm={algorithm} run={run_index + 1}"
                    )
                q_mean = _tensor_from_edge_value_map(
                    _restore_edge_value_map(resume_snapshot["q_mean"], edge_ids),
                    edge_ids,
                    training_device,
                )
                q_variance = _tensor_from_edge_value_map(
                    _restore_edge_value_map(resume_snapshot["q_variance"], edge_ids),
                    edge_ids,
                    training_device,
                )
                performance_history = _restore_float_history(
                    resume_snapshot.get("performance_history", []),
                    "performance_history",
                )
                policy_gap_history = _restore_float_history(
                    resume_snapshot.get("policy_gap_history", []),
                    "policy_gap_history",
                )
                cumulative_policy_gap = float(resume_snapshot.get("cumulative_policy_gap", 0.0))
                rng_state = resume_snapshot.get("rng_state")
                if rng_state is None:
                    raise ValueError("resume checkpoint is missing rng_state")
                rng.setstate(_restore_random_state(rng_state))
                early_stop_state = resume_snapshot.get("early_stop_state", {})
                if not isinstance(early_stop_state, dict):
                    raise TypeError("resume checkpoint early_stop_state must be a dictionary")
                best_metric = early_stop_state.get("best_metric")
                early_stop_controller.best_metric = None if best_metric is None else float(best_metric)
                best_episode = early_stop_state.get("best_episode")
                early_stop_controller.best_episode = None if best_episode is None else int(best_episode)
                early_stop_controller.stale_intervals = int(early_stop_state.get("stale_intervals", 0))
                resume_loaded = True

            for episode_index in range(resume_episode, episodes):
                episode_outcome = _run_episode(
                    graph=graph,
                    algorithm=algorithm,
                    q_mean=q_mean,
                    q_variance=q_variance,
                    epsilon=epsilon,
                    zeta=zeta,
                    alpha=alpha,
                    beta=beta,
                    lambda_mean=lambda_mean,
                    lambda_variance=lambda_variance,
                    max_steps=max_steps,
                    rng=rng,
                    device=training_device,
                )
                current_path, current_path_mode = extract_policy_path(
                    graph=graph,
                    q_table=_q_table_from_tensors(q_mean=q_mean, q_variance=q_variance, edge_ids=edge_ids, zeta=zeta),
                    zeta=zeta,
                    max_steps=max_steps,
                )
                current_objective = (
                    current_path.objective_value
                    if current_path is not None
                    else _failure_objective(graph=graph, zeta=zeta)
                )
                policy_gap_value = current_objective - reference_path.objective_value
                cumulative_policy_gap += policy_gap_value
                if (episode_index + 1) % interval == 0:
                    current_episode = episode_index + 1
                    performance_history.append(current_objective)
                    mean_policy_gap = cumulative_policy_gap / current_episode
                    policy_gap_history.append(mean_policy_gap)
                    is_best, should_stop = early_stop_controller.update(
                        episode=current_episode,
                        metric_value=mean_policy_gap,
                    )
                    snapshot = {
                        "run_name": run_name,
                        "phase": phase_name,
                        "zeta": zeta,
                        "lambda_mean": lambda_mean,
                        "lambda_variance": lambda_variance,
                        "algorithm": algorithm,
                        "run_index": run_index,
                        "episode": current_episode,
                        "episodes_target": episodes,
                        "current_objective": current_objective,
                        "policy_gap": policy_gap_value,
                        "mean_policy_gap": mean_policy_gap,
                        "reference_objective": reference_path.objective_value,
                        "current_path": path_to_dict(current_path),
                        "current_path_mode": current_path_mode,
                        "episode_outcome": {
                            "reached_destination": episode_outcome.reached_destination,
                            "total_reward": episode_outcome.total_reward,
                            "traversed_edge_ids": list(episode_outcome.traversed_edge_ids),
                            "node_path": list(episode_outcome.node_path),
                        },
                        "q_mean": _edge_value_map_from_tensor(q_mean, edge_ids),
                        "q_variance": _edge_value_map_from_tensor(q_variance, edge_ids),
                        "performance_history": list(performance_history),
                        "policy_gap_history": list(policy_gap_history),
                        "cumulative_policy_gap": cumulative_policy_gap,
                        "rng_state": rng.getstate(),
                        "early_stop_state": {
                            "best_metric": early_stop_controller.best_metric,
                            "best_episode": early_stop_controller.best_episode,
                            "stale_intervals": early_stop_controller.stale_intervals,
                        },
                        "is_best": is_best,
                        "should_stop": should_stop,
                    }
                    if progress_callback is not None:
                        progress_callback(snapshot)
                    if should_stop:
                        stopped_early = True
                        stop_episode = current_episode
                        break

            final_path, final_path_mode = extract_policy_path(
                graph=graph,
                q_table=_q_table_from_tensors(q_mean=q_mean, q_variance=q_variance, edge_ids=edge_ids, zeta=zeta),
                zeta=zeta,
                max_steps=max_steps,
            )
            final_paths.append(final_path)
            final_path_modes.append(final_path_mode)
            if final_path is not None and final_path.edge_ids == reference_path.edge_ids:
                path_match_count += 1
            performance_runs.append(performance_history)
            policy_gap_runs.append(policy_gap_history)
            final_q_mean_runs.append(_edge_value_map_from_tensor(q_mean, edge_ids))
            final_q_variance_runs.append(_edge_value_map_from_tensor(q_variance, edge_ids))
            run_stop_episodes.append(stop_episode)
            run_stopped_early_flags.append(stopped_early)
            run_best_metric_values.append(early_stop_controller.best_metric)
            run_resume_loaded_flags.append(resume_loaded)
            run_resume_episodes.append(resume_episode)

        mean_final_q = _aggregate_final_q(final_q_mean_runs)
        variance_final_q = _aggregate_final_q(final_q_variance_runs)
        mean_q_table = {
            edge_id: mean_final_q["mean"][index] + zeta * _safe_sqrt(variance_final_q["mean"][index])
            for index, edge_id in enumerate(mean_final_q["edge_ids"])
        }
        diagnostic_mean_greedy_path, _ = extract_policy_path(
            graph=graph,
            q_table=mean_q_table,
            zeta=zeta,
            max_steps=max_steps,
        )
        diagnostic_mean_fallback_path = diagnostic_fallback_path(
            graph=graph,
            q_table=mean_q_table,
            zeta=zeta,
        )
        mean_policy_path, mean_policy_path_mode = export_policy_path_from_q(
            graph=graph,
            q_table=mean_q_table,
            zeta=zeta,
            max_steps=max_steps,
        )
        final_policy_objective = (
            mean_policy_path.objective_value
            if mean_policy_path is not None
            else _failure_objective(graph=graph, zeta=zeta)
        )

        performance_history_summary = _aggregate_series(performance_runs)
        summary["algorithms"][algorithm] = {
            "performance_history": performance_history_summary,
            "running_policy_gap_history": _aggregate_series(policy_gap_runs),
            "path_match_count": path_match_count,
            "path_match_rate": path_match_count / average_runs,
            "final_path_extraction_mode": mean_policy_path_mode,
            "final_path_from_mean_q": path_to_dict(mean_policy_path),
            "diagnostic_shortest_path_on_mean_q": path_to_dict(diagnostic_mean_fallback_path),
            "diagnostic_greedy_policy_on_mean_q": path_to_dict(diagnostic_mean_greedy_path),
            "final_policy_objective": final_policy_objective,
            "final_policy_is_valid": mean_policy_path is not None,
            "final_q_mean": mean_final_q,
            "final_q_variance": variance_final_q,
            "final_q_table_from_mean_q": {
                "edge_ids": mean_final_q["edge_ids"],
                "mean": [mean_q_table[edge_id] for edge_id in mean_final_q["edge_ids"]],
            },
            "sample_final_paths": [path_to_dict(path) for path in final_paths[: min(3, len(final_paths))]],
            "sample_final_path_modes": final_path_modes[: min(3, len(final_path_modes))],
            "convergence": _build_convergence_summary(
                performance_runs=performance_runs,
                mean_history=performance_history_summary["mean"],
                reference_objective=reference_path.objective_value,
                interval=interval,
            ),
            "early_stop": {
                "enabled": early_stop_config.enabled,
                "stopped_early_count": sum(1 for flag in run_stopped_early_flags if flag),
                "sample_stop_episodes": run_stop_episodes[: min(3, len(run_stop_episodes))],
                "sample_best_metric_values": run_best_metric_values[: min(3, len(run_best_metric_values))],
            },
            "resume": {
                "loaded_count": sum(1 for flag in run_resume_loaded_flags if flag),
                "sample_loaded_episodes": run_resume_episodes[: min(3, len(run_resume_episodes))],
            },
        }

    return summary


def write_json_summary(summary: dict[str, object], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
