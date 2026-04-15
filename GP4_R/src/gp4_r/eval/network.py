from __future__ import annotations

import heapq
import math
from dataclasses import dataclass
from typing import AbstractSet, Dict, Iterable, List, Sequence, Tuple

import numpy as np


@dataclass(frozen=True)
class Edge:
    edge_id: int
    src: int
    dst: int
    mean: float
    var: float


class RoutingGraph:
    def __init__(
        self,
        origin: int,
        destination: int,
        edges: Sequence[Edge],
        graph_name: str,
        covariance_matrix: np.ndarray,
        variance_source: str | None = None,
        covariance_is_diagonal: bool | None = None,
    ) -> None:
        ordered_edges = list(edges)
        covariance = np.asarray(covariance_matrix, dtype=float)
        if covariance.shape != (len(ordered_edges), len(ordered_edges)):
            raise ValueError(
                "covariance matrix shape does not match edge count: "
                f"edges={len(ordered_edges)}, covariance={covariance.shape}"
            )
        self.origin = int(origin)
        self.destination = int(destination)
        self.edges = ordered_edges
        self.graph_name = graph_name
        self.variance_source = variance_source or "unknown"
        self.covariance_matrix = covariance
        self._mean_vector = np.array([edge.mean for edge in ordered_edges], dtype=float)
        self._variance_vector = np.clip(np.diag(covariance).astype(float), a_min=0.0, a_max=None)
        if covariance_is_diagonal is None:
            self.covariance_is_diagonal = bool(np.allclose(covariance, np.diag(self._variance_vector)))
        else:
            self.covariance_is_diagonal = bool(covariance_is_diagonal)
        self._edge_ids = tuple(edge.edge_id for edge in ordered_edges)
        self._adj: Dict[int, List[Edge]] = {}
        self._edge_by_id: Dict[int, Edge] = {}
        self._edge_position: Dict[int, int] = {}
        for position, edge in enumerate(self.edges):
            self._adj.setdefault(edge.src, []).append(edge)
            self._edge_by_id[edge.edge_id] = edge
            self._edge_position[edge.edge_id] = position

    @property
    def mean_vector(self) -> np.ndarray:
        return self._mean_vector.copy()

    @property
    def variance_vector(self) -> np.ndarray:
        return self._variance_vector.copy()

    @property
    def edge_ids(self) -> tuple[int, ...]:
        return self._edge_ids

    def out_edges(
        self,
        node: int,
        *,
        active_edge_ids: Iterable[int] | AbstractSet[int] | None = None,
    ) -> List[Edge]:
        edges = list(self._adj.get(int(node), []))
        if active_edge_ids is None:
            return edges
        if isinstance(active_edge_ids, (set, frozenset)):
            active = active_edge_ids
        else:
            active = set(int(edge_id) for edge_id in active_edge_ids)
        return [edge for edge in edges if edge.edge_id in active]

    def edge_by_id(self, edge_id: int) -> Edge:
        try:
            return self._edge_by_id[int(edge_id)]
        except KeyError as exc:
            raise ValueError(f"unknown edge id: {edge_id}") from exc

    def edge_position(self, edge_id: int) -> int:
        try:
            return self._edge_position[int(edge_id)]
        except KeyError as exc:
            raise ValueError(f"unknown edge id: {edge_id}") from exc


def make_simple_graph(origin: int, destination: int) -> RoutingGraph:
    edges = [
        Edge(edge_id=0, src=1, dst=2, mean=10.0, var=2.0),
        Edge(edge_id=1, src=2, dst=3, mean=10.1, var=2.0),
        Edge(edge_id=2, src=2, dst=3, mean=10.2, var=1.0),
        Edge(edge_id=3, src=1, dst=3, mean=20.0, var=1.0),
    ]
    covariance_matrix = np.array(
        [
            [2.0, -1.0, 1.0, 0.0],
            [-1.0, 2.0, 0.0, 0.0],
            [1.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ],
        dtype=float,
    )
    return RoutingGraph(
        origin=origin,
        destination=destination,
        edges=edges,
        graph_name="simple",
        covariance_matrix=covariance_matrix,
        variance_source="simple_covariance",
    )


def dijkstra_expected_cost(
    graph: RoutingGraph,
    start: int,
    end: int,
    *,
    active_edge_ids: Sequence[int] | AbstractSet[int] | None = None,
    mean_vector: np.ndarray | Sequence[float] | None = None,
) -> Tuple[float, List[int]]:
    if active_edge_ids is None:
        active = None
        ordered_active_ids = None
    elif isinstance(active_edge_ids, (set, frozenset)):
        active = active_edge_ids
        ordered_active_ids = None
    else:
        ordered_active_ids = tuple(int(edge_id) for edge_id in active_edge_ids)
        active = set(ordered_active_ids)
    if mean_vector is None:
        mean_lookup = {edge.edge_id: edge.mean for edge in graph.edges}
    else:
        mean_array = np.asarray(mean_vector, dtype=float)
        if mean_array.shape == (len(graph.edges),):
            mean_lookup = {
                edge.edge_id: float(mean_array[graph.edge_position(edge.edge_id)])
                for edge in graph.edges
            }
        elif ordered_active_ids is not None and mean_array.shape == (len(ordered_active_ids),):
            mean_lookup = {
                int(edge_id): float(mean_array[idx])
                for idx, edge_id in enumerate(ordered_active_ids)
            }
        else:
            raise ValueError(
                "mean vector shape does not match edge count or active edge count: "
                f"edges={len(graph.edges)}, active_edges={0 if active_edge_ids is None else len(active_edge_ids)}, "
                f"mean_vector={mean_array.shape}"
            )

    pq: List[Tuple[float, int]] = [(0.0, int(start))]
    dist: Dict[int, float] = {int(start): 0.0}
    prev: Dict[int, Tuple[int, int]] = {}

    while pq:
        curr_cost, curr = heapq.heappop(pq)
        if curr == int(end):
            break
        if curr_cost > dist.get(curr, math.inf):
            continue
        for edge in graph.out_edges(curr):
            if active is not None and edge.edge_id not in active:
                continue
            nxt = edge.dst
            alt = curr_cost + float(mean_lookup[edge.edge_id])
            if alt < dist.get(nxt, math.inf):
                dist[nxt] = alt
                prev[nxt] = (curr, edge.edge_id)
                heapq.heappush(pq, (alt, nxt))

    if int(end) not in dist:
        return math.inf, []

    path_edges: List[int] = []
    cur = int(end)
    while cur != int(start):
        prev_node, prev_edge = prev[cur]
        path_edges.append(prev_edge)
        cur = prev_node
    path_edges.reverse()
    return float(dist[int(end)]), path_edges


def ensure_reachable(graph: RoutingGraph) -> None:
    _, path = dijkstra_expected_cost(graph, graph.origin, graph.destination)
    if not path:
        raise ValueError(f"origin/destination is unreachable on graph: {graph.graph_name}")


def edge_by_id(graph: RoutingGraph, edge_id: int) -> Edge:
    return graph.edge_by_id(edge_id)


def path_moments(
    graph: RoutingGraph,
    path_edges: Sequence[int],
    *,
    mean_vector: np.ndarray | Sequence[float] | None = None,
    covariance_matrix: np.ndarray | None = None,
    variance_vector: np.ndarray | Sequence[float] | None = None,
) -> Tuple[float, float]:
    if not path_edges:
        return 0.0, 0.0
    mean_array = graph.mean_vector if mean_vector is None else np.asarray(mean_vector, dtype=float)
    positions = [graph.edge_position(int(edge_id)) for edge_id in path_edges]
    total_mean = float(mean_array[positions].sum())
    if variance_vector is not None:
        variance_array = np.asarray(variance_vector, dtype=float)
        total_var = float(variance_array[positions].sum())
    elif covariance_matrix is None and graph.covariance_is_diagonal:
        total_var = float(graph.variance_vector[positions].sum())
    else:
        covariance = graph.covariance_matrix if covariance_matrix is None else np.asarray(covariance_matrix, dtype=float)
        total_var = float(covariance[np.ix_(positions, positions)].sum())
    return total_mean, max(total_var, 0.0)
