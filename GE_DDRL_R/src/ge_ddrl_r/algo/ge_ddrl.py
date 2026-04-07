from __future__ import annotations

from dataclasses import dataclass
import heapq
import math
import random
from pathlib import Path

from ge_ddrl_r.eval.io import Edge, NetworkData, sample_total_travel_time
from ge_ddrl_r.algo.upstream_fqf import run_upstream_fqf_shell
from ge_ddrl_r.algo.upstream_ge import build_embedding_lookup
from ge_ddrl_r.algo.upstream_train import run_upstream_fqf_train_shell


@dataclass(frozen=True)
class PolicyRunResult:
    selected_origin: int
    destination: int
    origin_selection_mode: str
    candidate_origin_count: int
    selected_edge_ids: tuple[int, ...]
    selected_path_nodes: tuple[int, ...]
    planned_mean_time: float
    time_budget: float
    sampled_total_times: tuple[float, ...]
    success_rate: float
    sample_count: int
    policy_backend: str
    decision_step_count: int
    embedding_backend: str | None
    policy_trace_scores: tuple[float, ...]
    policy_trace_quantiles: tuple[dict[str, float], ...]
    training_meta: dict[str, float | int | None]


def _build_adjacency(network: NetworkData) -> dict[int, list[tuple[int, Edge]]]:
    adjacency: dict[int, list[tuple[int, Edge]]] = {}
    for edge in network.edges:
        adjacency.setdefault(edge.origin, []).append((edge.destination, edge))
    return adjacency


def _shortest_path_by_mean(
    *,
    network: NetworkData,
    origin: int,
    destination: int,
) -> tuple[list[int], list[Edge], float]:
    adjacency = _build_adjacency(network)
    dist: dict[int, float] = {origin: 0.0}
    parent_node: dict[int, int] = {}
    parent_edge: dict[int, Edge] = {}
    heap: list[tuple[float, int]] = [(0.0, origin)]

    while heap:
        cost, node = heapq.heappop(heap)
        if cost > dist.get(node, math.inf):
            continue
        if node == destination:
            break
        for next_node, edge in adjacency.get(node, []):
            candidate = cost + edge.mean_cost
            if candidate < dist.get(next_node, math.inf):
                dist[next_node] = candidate
                parent_node[next_node] = node
                parent_edge[next_node] = edge
                heapq.heappush(heap, (candidate, next_node))

    if destination not in dist:
        raise ValueError(f"destination unreachable from origin: {origin} -> {destination}")

    nodes: list[int] = [destination]
    edges: list[Edge] = []
    cursor = destination
    while cursor != origin:
        if cursor not in parent_node or cursor not in parent_edge:
            raise ValueError(f"path reconstruction failed for {origin} -> {destination}")
        edge = parent_edge[cursor]
        edges.append(edge)
        cursor = parent_node[cursor]
        nodes.append(cursor)
    nodes.reverse()
    edges.reverse()
    return nodes, edges, float(dist[destination])


def _distance_to_destination_by_mean(network: NetworkData, destination: int) -> dict[int, float]:
    reverse_adj: dict[int, list[tuple[int, Edge]]] = {}
    for edge in network.edges:
        reverse_adj.setdefault(edge.destination, []).append((edge.origin, edge))
    dist: dict[int, float] = {destination: 0.0}
    heap: list[tuple[float, int]] = [(0.0, destination)]
    while heap:
        curr_cost, node = heapq.heappop(heap)
        if curr_cost > dist.get(node, math.inf):
            continue
        for prev_node, edge in reverse_adj.get(node, []):
            candidate = curr_cost + edge.mean_cost
            if candidate < dist.get(prev_node, math.inf):
                dist[prev_node] = candidate
                heapq.heappush(heap, (candidate, prev_node))
    return dist


def _plan_path_env_loop_shell(
    *,
    network: NetworkData,
    origin: int,
    destination: int,
) -> tuple[list[int], list[Edge], float]:
    adjacency = _build_adjacency(network)
    distance_to_destination = _distance_to_destination_by_mean(network, destination)
    if origin not in distance_to_destination:
        raise ValueError(f"destination unreachable from origin: {origin} -> {destination}")

    nodes: list[int] = [origin]
    edges: list[Edge] = []
    visited: set[int] = {origin}
    current = origin
    max_steps = max(network.edge_count, 1)
    step = 0

    while current != destination:
        step += 1
        if step > max_steps:
            raise ValueError(f"env_loop_shell exceeded max_steps={max_steps} for {origin}->{destination}")

        candidates: list[tuple[float, int, Edge]] = []
        for next_node, edge in adjacency.get(current, []):
            remain = distance_to_destination.get(next_node, math.inf)
            if not math.isfinite(remain):
                continue
            score = edge.mean_cost + remain
            candidates.append((score, edge.edge_id, edge))
        if not candidates:
            raise ValueError(f"env_loop_shell dead-end from node={current} to destination={destination}")

        # Deterministic greedy action with edge_id tie-break.
        candidates.sort(key=lambda item: (item[0], item[1]))
        chosen = candidates[0][2]
        current = chosen.destination
        if current in visited and current != destination:
            raise ValueError(f"env_loop_shell detected cycle before destination: node={current}")
        visited.add(current)
        edges.append(chosen)
        nodes.append(current)

    planned_mean_time = float(sum(edge.mean_cost for edge in edges))
    return nodes, edges, planned_mean_time


def _collect_reachable_origins(network: NetworkData, destination: int) -> list[int]:
    reachable: list[int] = []
    for node in range(1, network.node_count + 1):
        if node == destination:
            continue
        try:
            _shortest_path_by_mean(network=network, origin=node, destination=destination)
            reachable.append(node)
        except ValueError:
            continue
    return reachable


def run_phase1_policy(
    *,
    network: NetworkData,
    origin: int | None,
    destination: int,
    rsp_type: str,
    policy_backend: str,
    embedding_backend: str,
    embedding_dim: int,
    fqf_scorer_backend: str,
    fqf_scorer_checkpoint_mode: str,
    fqf_scorer_checkpoint_path: str | None,
    fqf_num_quantiles: int,
    train_episodes: int,
    rsp_parameter: float,
    seed: int,
    episodes: int,
) -> PolicyRunResult:
    if rsp_type != "LET":
        raise ValueError(f"unsupported rsp_type for phase1: {rsp_type}")
    allowed_backends = {
        "shortest_path_surrogate",
        "env_loop_shell",
        "upstream_fqf_shell",
        "upstream_fqf_train_shell",
    }
    if policy_backend not in allowed_backends:
        raise ValueError(f"unsupported policy_backend: {policy_backend}")
    if rsp_parameter <= 0:
        raise ValueError(f"rsp_parameter must be > 0, got {rsp_parameter}")
    if fqf_num_quantiles <= 1:
        raise ValueError(f"fqf_num_quantiles must be > 1, got {fqf_num_quantiles}")
    if episodes <= 0:
        raise ValueError(f"episodes must be > 0, got {episodes}")
    if destination <= 0 or destination > network.node_count:
        raise ValueError(f"destination out of range: {destination}")

    reachable_origins = _collect_reachable_origins(network=network, destination=destination)
    if not reachable_origins:
        raise ValueError(f"no reachable origin exists for destination: {destination}")

    origin_selection_mode = "explicit"
    selected_origin: int
    if origin is None:
        origin_selection_mode = "auto_sampled"
        selected_origin = random.Random(seed).choice(reachable_origins)
    else:
        if origin <= 0 or origin > network.node_count:
            raise ValueError(f"origin out of range: {origin}")
        if origin == destination:
            raise ValueError(f"origin must differ from destination: {origin}")
        if origin not in reachable_origins:
            raise ValueError(f"origin cannot reach destination under current network: {origin} -> {destination}")
        selected_origin = int(origin)

    trace_scores: tuple[float, ...] = ()
    trace_quantiles: tuple[dict[str, float], ...] = ()
    effective_embedding_backend: str | None = None
    training_meta: dict[str, float | int | None] = {}
    if policy_backend == "shortest_path_surrogate":
        path_nodes, path_edges, planned_mean_time = _shortest_path_by_mean(
            network=network,
            origin=selected_origin,
            destination=destination,
        )
    elif policy_backend == "env_loop_shell":
        path_nodes, path_edges, planned_mean_time = _plan_path_env_loop_shell(
            network=network,
            origin=selected_origin,
            destination=destination,
        )
    elif policy_backend == "upstream_fqf_shell":
        repo_root = Path(__file__).resolve().parents[4]
        lookup = build_embedding_lookup(
            embedding_backend=embedding_backend,
            repo_root=repo_root,
            destination=destination,
            seed=seed,
            dim=embedding_dim,
        )
        path_nodes, path_edges, trace, planned_mean_time = run_upstream_fqf_shell(
            network=network,
            origin=selected_origin,
            destination=destination,
            embedding_lookup=lookup,
            rsp_parameter=rsp_parameter,
            seed=seed,
            num_quantiles=fqf_num_quantiles,
            scorer_backend=fqf_scorer_backend,
            scorer_checkpoint_mode=fqf_scorer_checkpoint_mode,
            scorer_checkpoint_path=fqf_scorer_checkpoint_path,
        )
        trace_scores = tuple(step.score for step in trace)
        trace_quantiles = tuple(
            {
                "p10": float(step.quantile_p10),
                "p50": float(step.quantile_p50),
                "p90": float(step.quantile_p90),
                "expected": float(step.expected_value),
            }
            for step in trace
        )
        effective_embedding_backend = embedding_backend
    else:
        repo_root = Path(__file__).resolve().parents[4]
        train_result = run_upstream_fqf_train_shell(
            repo_root=repo_root,
            network=network,
            origin=selected_origin,
            destination=destination,
            rsp_parameter=rsp_parameter,
            embedding_dim=embedding_dim,
            train_episodes=train_episodes,
            seed=seed,
        )
        path_nodes = list(train_result.selected_path_nodes)
        edge_id_to_edge = {int(edge.edge_id): edge for edge in network.edges}
        path_edges: list[Edge] = []
        for edge_id in train_result.selected_edge_ids:
            if int(edge_id) not in edge_id_to_edge:
                raise ValueError(f"upstream train shell produced unknown edge_id: {edge_id}")
            path_edges.append(edge_id_to_edge[int(edge_id)])
        planned_mean_time = float(train_result.planned_mean_time)
        effective_embedding_backend = "upstream_path2vec"
        training_meta = {
            "train_episodes": int(train_result.training_episodes),
            "training_history_length": int(train_result.training_history_length),
            "training_last_loss": (
                None if train_result.training_last_loss is None else float(train_result.training_last_loss)
            ),
            "training_total_reward": float(train_result.training_total_reward),
        }
    sampled = sample_total_travel_time(
        path_edges=path_edges,
        seed=seed,
        sample_count=episodes,
    )
    if not sampled:
        raise ValueError("phase1 policy sampling returned no samples")

    # Reliability contract: on-time probability under budget = rsp_parameter * planned LET.
    time_budget = planned_mean_time * rsp_parameter
    success_count = sum(1 for value in sampled if value <= time_budget)
    success_rate = float(success_count / len(sampled))
    return PolicyRunResult(
        selected_origin=selected_origin,
        destination=destination,
        origin_selection_mode=origin_selection_mode,
        candidate_origin_count=len(reachable_origins),
        selected_edge_ids=tuple(edge.edge_id for edge in path_edges),
        selected_path_nodes=tuple(path_nodes),
        planned_mean_time=planned_mean_time,
        time_budget=time_budget,
        sampled_total_times=tuple(float(value) for value in sampled),
        success_rate=success_rate,
        sample_count=len(sampled),
        policy_backend=policy_backend,
        decision_step_count=len(path_edges),
        embedding_backend=effective_embedding_backend,
        policy_trace_scores=trace_scores,
        policy_trace_quantiles=trace_quantiles,
        training_meta=training_meta,
    )
