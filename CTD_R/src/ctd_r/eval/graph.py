from __future__ import annotations

import heapq
import math
import random
import statistics
from dataclasses import dataclass

import torch


@dataclass(frozen=True)
class Edge:
    edge_id: int
    start_node: int
    end_node: int
    mean_cost: float
    std_cost: float
    distribution: str
    distribution_params: dict[str, float]


@dataclass(frozen=True)
class PathMetrics:
    edge_ids: tuple[int, ...]
    node_path: tuple[int, ...]
    mean_cost: float
    std_cost: float
    objective_value: float


class DirectedGraph:
    def __init__(self, edges: tuple[Edge, ...], origin: int, destination: int) -> None:
        self.edges = edges
        self.origin = origin
        self.destination = destination
        edges_by_state: dict[int, list[Edge]] = {}
        incoming_edges_by_state: dict[int, list[Edge]] = {}
        self._edges_by_id: dict[int, Edge] = {}
        node_ids = {int(origin), int(destination)}
        for edge in edges:
            edges_by_state.setdefault(edge.start_node, []).append(edge)
            incoming_edges_by_state.setdefault(edge.end_node, []).append(edge)
            self._edges_by_id[edge.edge_id] = edge
            node_ids.add(edge.start_node)
            node_ids.add(edge.end_node)
        self._edges_by_state = {
            state: tuple(state_edges)
            for state, state_edges in edges_by_state.items()
        }
        self._incoming_edges_by_state = {
            state: tuple(state_edges)
            for state, state_edges in incoming_edges_by_state.items()
        }
        self._node_ids = tuple(sorted(node_ids))

    @property
    def edge_count(self) -> int:
        return len(self.edges)

    def available_edges(self, state: int) -> tuple[Edge, ...]:
        return self._edges_by_state.get(state, ())

    def incoming_edges(self, state: int) -> tuple[Edge, ...]:
        return self._incoming_edges_by_state.get(state, ())

    def edge_by_id(self, edge_id: int) -> Edge:
        return self._edges_by_id[edge_id]

    @property
    def node_ids(self) -> tuple[int, ...]:
        return self._node_ids

    def sample_reward(self, edge: Edge, rng: random.Random) -> float:
        params = edge.distribution_params
        if edge.distribution == "normal":
            return rng.normalvariate(edge.mean_cost, edge.std_cost)
        if edge.distribution == "gamma":
            return rng.gammavariate(params["shape"], params["scale"])
        if edge.distribution == "lognormal":
            return rng.lognormvariate(params["log_mu"], params["log_sigma"])
        if edge.distribution == "deterministic":
            return edge.mean_cost
        raise ValueError(f"unsupported distribution: {edge.distribution}")


def build_graph(edge_specs: tuple[dict[str, object], ...], origin: int, destination: int) -> DirectedGraph:
    edges = []
    for index, edge_spec in enumerate(edge_specs, start=1):
        params = dict(edge_spec.get("distribution_params", {}))
        edges.append(
            Edge(
                edge_id=int(edge_spec.get("edge_id", index)),
                start_node=int(edge_spec["start"]),
                end_node=int(edge_spec["end"]),
                mean_cost=float(edge_spec["mean"]),
                std_cost=float(edge_spec["std"]),
                distribution=str(edge_spec.get("distribution", "normal")),
                distribution_params={str(key): float(value) for key, value in params.items()},
            )
        )
    return DirectedGraph(edges=tuple(edges), origin=origin, destination=destination)


def enumerate_path_metrics(graph: DirectedGraph, zeta: float, max_depth: int = 16) -> tuple[PathMetrics, ...]:
    path_metrics: list[PathMetrics] = []

    def dfs(
        current_node: int,
        visited_nodes: set[int],
        edge_ids: list[int],
        node_path: list[int],
        mean_cost: float,
        variance_cost: float,
    ) -> None:
        if len(edge_ids) > max_depth:
            raise ValueError("path enumeration exceeded max_depth")
        if current_node == graph.destination:
            path_metrics.append(
                PathMetrics(
                    edge_ids=tuple(edge_ids),
                    node_path=tuple(node_path),
                    mean_cost=mean_cost,
                    std_cost=math.sqrt(variance_cost),
                    objective_value=mean_cost + zeta * math.sqrt(variance_cost),
                )
            )
            return
        for edge in graph.available_edges(current_node):
            if edge.end_node in visited_nodes:
                continue
            edge_ids.append(edge.edge_id)
            node_path.append(edge.end_node)
            visited_nodes.add(edge.end_node)
            dfs(
                current_node=edge.end_node,
                visited_nodes=visited_nodes,
                edge_ids=edge_ids,
                node_path=node_path,
                mean_cost=mean_cost + edge.mean_cost,
                variance_cost=variance_cost + edge.std_cost * edge.std_cost,
            )
            visited_nodes.remove(edge.end_node)
            node_path.pop()
            edge_ids.pop()

    dfs(
        current_node=graph.origin,
        visited_nodes={graph.origin},
        edge_ids=[],
        node_path=[graph.origin],
        mean_cost=0.0,
        variance_cost=0.0,
    )
    if not path_metrics:
        raise ValueError("graph has no valid path from origin to destination")
    return tuple(path_metrics)


def greedy_policy_path(
    graph: DirectedGraph,
    q_table: dict[int, float],
    zeta: float,
    max_steps: int,
) -> PathMetrics | None:
    state = graph.origin
    visited_nodes = {state}
    edge_ids: list[int] = []
    mean_cost = 0.0
    variance_cost = 0.0
    node_path = [state]

    for _ in range(max_steps):
        if state == graph.destination:
            return PathMetrics(
                edge_ids=tuple(edge_ids),
                node_path=tuple(node_path),
                mean_cost=mean_cost,
                std_cost=math.sqrt(variance_cost),
                objective_value=mean_cost + zeta * math.sqrt(variance_cost),
            )
        edges = graph.available_edges(state)
        if not edges:
            return None
        candidate_edges = [edge for edge in edges if edge.end_node not in visited_nodes]
        if not candidate_edges:
            return None
        edge = min(candidate_edges, key=lambda item: q_table[item.edge_id])
        edge_ids.append(edge.edge_id)
        state = edge.end_node
        node_path.append(state)
        visited_nodes.add(state)
        mean_cost += edge.mean_cost
        variance_cost += edge.std_cost * edge.std_cost
    return None


def greedy_policy_path_from_tensors(
    graph: DirectedGraph,
    q_mean: torch.Tensor,
    q_variance: torch.Tensor,
    zeta: float,
    max_steps: int,
) -> PathMetrics | None:
    state = graph.origin
    visited_nodes = {state}
    edge_ids: list[int] = []
    mean_cost = 0.0
    variance_cost = 0.0
    node_path = [state]

    for _ in range(max_steps):
        if state == graph.destination:
            return PathMetrics(
                edge_ids=tuple(edge_ids),
                node_path=tuple(node_path),
                mean_cost=mean_cost,
                std_cost=math.sqrt(variance_cost),
                objective_value=mean_cost + zeta * math.sqrt(variance_cost),
            )
        candidate_edges = [edge for edge in graph.available_edges(state) if edge.end_node not in visited_nodes]
        if not candidate_edges:
            return None
        candidate_edge_ids = [edge.edge_id for edge in candidate_edges]
        candidate_index = torch.as_tensor(candidate_edge_ids, dtype=torch.long, device=q_mean.device)
        q_values = q_mean.index_select(0, candidate_index) + zeta * torch.sqrt(
            torch.clamp(q_variance.index_select(0, candidate_index), min=0.0)
        )
        edge = candidate_edges[int(torch.argmin(q_values).item())]
        edge_ids.append(edge.edge_id)
        state = edge.end_node
        node_path.append(state)
        visited_nodes.add(state)
        mean_cost += edge.mean_cost
        variance_cost += edge.std_cost * edge.std_cost
    return None


def shortest_path_by_edge_cost(
    graph: DirectedGraph,
    edge_costs: dict[int, float],
    zeta: float,
) -> PathMetrics:
    queue: list[tuple[float, int]] = [(0.0, graph.origin)]
    predecessor: dict[int, int] = {}
    distance = {graph.origin: 0.0}

    while queue:
        current_distance, node = heapq.heappop(queue)
        if current_distance > distance.get(node, float("inf")):
            continue
        if node == graph.destination:
            break
        for edge in graph.available_edges(node):
            candidate = current_distance + edge_costs[edge.edge_id]
            if candidate < distance.get(edge.end_node, float("inf")):
                distance[edge.end_node] = candidate
                predecessor[edge.end_node] = edge.edge_id
                heapq.heappush(queue, (candidate, edge.end_node))

    if graph.destination not in predecessor and graph.origin != graph.destination:
        raise ValueError("no path found under the provided edge costs")

    edge_ids: list[int] = []
    node = graph.destination
    while node != graph.origin:
        edge_id = predecessor[node]
        edge_ids.append(edge_id)
        node = graph.edge_by_id(edge_id).start_node
    edge_ids.reverse()

    node_path = [graph.origin]
    mean_cost = 0.0
    variance_cost = 0.0
    current = graph.origin
    for edge_id in edge_ids:
        edge = graph.edge_by_id(edge_id)
        if edge.start_node != current:
            raise ValueError("shortest path reconstruction failed")
        mean_cost += edge.mean_cost
        variance_cost += edge.std_cost * edge.std_cost
        current = edge.end_node
        node_path.append(current)
    return PathMetrics(
        edge_ids=tuple(edge_ids),
        node_path=tuple(node_path),
        mean_cost=mean_cost,
        std_cost=math.sqrt(variance_cost),
        objective_value=mean_cost + zeta * math.sqrt(variance_cost),
    )


def sample_path_total_cost(
    *,
    graph: DirectedGraph,
    edge_ids: tuple[int, ...],
    rng: random.Random,
) -> float:
    total_cost = 0.0
    current_node = graph.origin
    for edge_id in edge_ids:
        edge = graph.edge_by_id(edge_id)
        if edge.start_node != current_node:
            raise ValueError("edge_ids do not form a valid path from the graph origin")
        total_cost += graph.sample_reward(edge=edge, rng=rng)
        current_node = edge.end_node
    if current_node != graph.destination:
        raise ValueError("edge_ids do not terminate at the graph destination")
    return total_cost


def estimate_path_success_rate(
    *,
    graph: DirectedGraph,
    edge_ids: tuple[int, ...],
    time_budget: float,
    episodes: int,
    seed: int,
) -> dict[str, float | int]:
    if episodes <= 0:
        raise ValueError("episodes must be positive")
    rng = random.Random(seed)
    sampled_costs = [sample_path_total_cost(graph=graph, edge_ids=edge_ids, rng=rng) for _ in range(episodes)]
    success_count = sum(1 for total_cost in sampled_costs if total_cost <= time_budget)
    return {
        "episodes": episodes,
        "success_count": success_count,
        "success_rate": success_count / episodes,
        "sample_mean_cost": statistics.fmean(sampled_costs),
        "sample_std_cost": statistics.pstdev(sampled_costs),
        "time_budget": time_budget,
    }
