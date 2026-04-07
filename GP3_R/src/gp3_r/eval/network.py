from __future__ import annotations

from dataclasses import dataclass
import heapq
import math
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np


@dataclass(frozen=True)
class Edge:
    edge_id: int
    start_node: int
    end_node: int


@dataclass(frozen=True)
class PathMetrics:
    edge_ids: Tuple[int, ...]
    node_ids: Tuple[int, ...]
    edge_vector: Tuple[int, ...]
    mean_cost: float
    std_cost: float
    objective_value: float


@dataclass(frozen=True)
class NetworkData:
    name: str
    incidence_matrix: np.ndarray
    mu: np.ndarray
    cov: np.ndarray
    origin_node: int
    destination_node: int
    node_count: int
    link_count: int
    edges: Tuple[Edge, ...]
    adjacency: Dict[int, Tuple[Edge, ...]]
    exact_fallback_allowed: bool


def build_network(
    name: str,
    incidence_matrix: np.ndarray,
    mu: np.ndarray,
    cov: np.ndarray,
    origin_node: int,
    destination_node: int,
    exact_fallback_allowed: bool = True,
) -> NetworkData:
    incidence = np.asarray(incidence_matrix, dtype=float)
    mean_vector = np.asarray(mu, dtype=float).reshape(-1)
    covariance = np.asarray(cov, dtype=float)
    if incidence.ndim != 2:
        raise ValueError("incidence_matrix must be 2-dimensional")
    if covariance.shape != (mean_vector.size, mean_vector.size):
        raise ValueError("covariance shape does not match mean vector")
    if incidence.shape[1] != mean_vector.size:
        raise ValueError("incidence_matrix column count must match edge count")
    if origin_node <= 0 or destination_node <= 0:
        raise ValueError("origin_node and destination_node must be positive")
    if origin_node > incidence.shape[0] or destination_node > incidence.shape[0]:
        raise ValueError("origin_node and destination_node must be within the graph")

    edges = _edges_from_incidence(incidence)
    adjacency: Dict[int, List[Edge]] = {}
    for edge in edges:
        adjacency.setdefault(edge.start_node, []).append(edge)
    return NetworkData(
        name=name,
        incidence_matrix=incidence,
        mu=mean_vector,
        cov=covariance,
        origin_node=origin_node - 1,
        destination_node=destination_node - 1,
        node_count=incidence.shape[0],
        link_count=mean_vector.size,
        edges=tuple(edges),
        adjacency={node: tuple(outgoing) for node, outgoing in adjacency.items()},
        exact_fallback_allowed=bool(exact_fallback_allowed),
    )


def shortest_path(network: NetworkData, edge_costs: Optional[np.ndarray] = None, zeta: float = 0.0) -> PathMetrics:
    path_metrics = shortest_path_between(
        network=network,
        start_node=network.origin_node,
        end_node=network.destination_node,
        edge_costs=edge_costs,
        zeta=zeta,
    )
    if path_metrics is None:
        raise ValueError("destination is unreachable for the current network")
    return path_metrics


def shortest_path_between(
    network: NetworkData,
    start_node: int,
    end_node: int,
    edge_costs: Optional[np.ndarray] = None,
    zeta: float = 0.0,
) -> Optional[PathMetrics]:
    if start_node == end_node:
        return path_metrics_from_edge_ids(network, (), zeta=zeta, start_node=start_node)

    weights = np.asarray(edge_costs, dtype=float).reshape(-1) if edge_costs is not None else network.mu
    if weights.shape != (network.link_count,):
        raise ValueError("edge_costs shape does not match link count")

    distance = [math.inf] * network.node_count
    distance[start_node] = 0.0
    previous_node: Dict[int, int] = {}
    previous_edge: Dict[int, int] = {}
    heap: List[Tuple[float, int]] = [(0.0, start_node)]

    while heap:
        current_distance, current_node = heapq.heappop(heap)
        if current_distance > distance[current_node]:
            continue
        if current_node == end_node:
            break
        for edge in network.adjacency.get(current_node, ()):
            candidate_distance = current_distance + float(weights[edge.edge_id])
            if candidate_distance < distance[edge.end_node]:
                distance[edge.end_node] = candidate_distance
                previous_node[edge.end_node] = current_node
                previous_edge[edge.end_node] = edge.edge_id
                heapq.heappush(heap, (candidate_distance, edge.end_node))

    if end_node not in previous_node:
        return None

    edge_ids: List[int] = []
    node = end_node
    while node != start_node:
        edge_ids.append(previous_edge[node])
        node = previous_node[node]
    edge_ids.reverse()
    return path_metrics_from_edge_ids(network, tuple(edge_ids), zeta=zeta, start_node=start_node)


def path_metrics_from_edge_ids(network: NetworkData, edge_ids: Sequence[int], zeta: float = 0.0, start_node: Optional[int] = None) -> PathMetrics:
    current_node = network.origin_node if start_node is None else start_node
    node_ids = [current_node]
    edge_vector = np.zeros(network.link_count, dtype=int)
    for edge_id in edge_ids:
        edge = network.edges[edge_id]
        if edge.start_node != current_node:
            raise ValueError("edge sequence is not contiguous")
        current_node = edge.end_node
        node_ids.append(current_node)
        edge_vector[edge_id] += 1
    mean_cost = float(np.dot(network.mu, edge_vector))
    variance = float(edge_vector.astype(float).dot(network.cov).dot(edge_vector.astype(float)))
    variance = max(variance, 0.0)
    std_cost = math.sqrt(variance)
    objective_value = mean_cost + float(zeta) * std_cost
    return PathMetrics(
        edge_ids=tuple(int(edge_id) for edge_id in edge_ids),
        node_ids=tuple(node_ids),
        edge_vector=tuple(int(value) for value in edge_vector.tolist()),
        mean_cost=mean_cost,
        std_cost=std_cost,
        objective_value=objective_value,
    )


def enumerate_simple_paths(network: NetworkData, zeta: float, max_depth: Optional[int] = None, limit: Optional[int] = None) -> Tuple[PathMetrics, ...]:
    depth_limit = network.node_count - 1 if max_depth is None else max_depth
    paths: List[PathMetrics] = []

    def dfs(current_node: int, visited_nodes: Tuple[int, ...], edge_ids: Tuple[int, ...]) -> None:
        if limit is not None and len(paths) >= limit:
            return
        if current_node == network.destination_node:
            paths.append(path_metrics_from_edge_ids(network, edge_ids, zeta=zeta))
            return
        if len(edge_ids) >= depth_limit:
            return
        for edge in network.adjacency.get(current_node, ()):
            if edge.end_node in visited_nodes:
                continue
            dfs(edge.end_node, visited_nodes + (edge.end_node,), edge_ids + (edge.edge_id,))

    dfs(network.origin_node, (network.origin_node,), ())
    return tuple(paths)


def edge_vector_array(path_metrics: PathMetrics) -> np.ndarray:
    return np.asarray(path_metrics.edge_vector, dtype=float).reshape(-1)


def format_edge_ids_1based(path_metrics: PathMetrics) -> List[int]:
    return [edge_id + 1 for edge_id in path_metrics.edge_ids]


def format_node_ids_1based(path_metrics: PathMetrics) -> List[int]:
    return [node_id + 1 for node_id in path_metrics.node_ids]


def _edges_from_incidence(incidence_matrix: np.ndarray) -> List[Edge]:
    edges: List[Edge] = []
    for edge_id in range(incidence_matrix.shape[1]):
        starts = np.where(incidence_matrix[:, edge_id] == 1)[0]
        ends = np.where(incidence_matrix[:, edge_id] == -1)[0]
        if starts.size != 1 or ends.size != 1:
            raise ValueError("each edge must have exactly one start and one end node")
        edges.append(Edge(edge_id=edge_id, start_node=int(starts[0]), end_node=int(ends[0])))
    return edges
