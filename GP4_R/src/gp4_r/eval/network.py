from __future__ import annotations

import math
import heapq
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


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
        edges: List[Edge],
        graph_name: str,
        variance_source: str | None = None,
    ) -> None:
        self.origin = origin
        self.destination = destination
        self.edges = edges
        self.graph_name = graph_name
        self.variance_source = variance_source or "unknown"
        self._adj: Dict[int, List[Edge]] = {}
        for edge in edges:
            self._adj.setdefault(edge.src, []).append(edge)

    def out_edges(self, node: int) -> List[Edge]:
        return list(self._adj.get(node, []))



def make_simple_graph(origin: int, destination: int) -> RoutingGraph:
    edges = [
        Edge(edge_id=0, src=1, dst=2, mean=10.0, var=2.0),
        Edge(edge_id=1, src=2, dst=3, mean=10.1, var=2.0),
        Edge(edge_id=2, src=2, dst=3, mean=10.2, var=1.0),
        Edge(edge_id=3, src=1, dst=3, mean=20.0, var=1.0),
    ]
    return RoutingGraph(
        origin=origin,
        destination=destination,
        edges=edges,
        graph_name="simple",
        variance_source="simple_fixed",
    )



def dijkstra_expected_cost(graph: RoutingGraph, start: int, end: int) -> Tuple[float, List[int]]:
    pq: List[Tuple[float, int]] = [(0.0, start)]
    dist: Dict[int, float] = {start: 0.0}
    prev: Dict[int, Tuple[int, int]] = {}

    while pq:
        curr_cost, curr = heapq.heappop(pq)
        if curr == end:
            break
        if curr_cost > dist.get(curr, math.inf):
            continue
        for edge in graph.out_edges(curr):
            nxt = edge.dst
            alt = curr_cost + edge.mean
            if alt < dist.get(nxt, math.inf):
                dist[nxt] = alt
                prev[nxt] = (curr, edge.edge_id)
                heapq.heappush(pq, (alt, nxt))

    if end not in dist:
        return math.inf, []

    path_edges: List[int] = []
    cur = end
    while cur != start:
        p_node, p_edge = prev[cur]
        path_edges.append(p_edge)
        cur = p_node
    path_edges.reverse()
    return float(dist[end]), path_edges



def ensure_reachable(graph: RoutingGraph) -> None:
    _, path = dijkstra_expected_cost(graph, graph.origin, graph.destination)
    if not path:
        raise ValueError(f"origin/destination is unreachable on graph: {graph.graph_name}")



def edge_by_id(graph: RoutingGraph, edge_id: int) -> Edge:
    for edge in graph.edges:
        if edge.edge_id == edge_id:
            return edge
    raise ValueError(f"unknown edge id: {edge_id}")



def path_moments(graph: RoutingGraph, path_edges: List[int]) -> Tuple[float, float]:
    total_mean = 0.0
    total_var = 0.0
    for edge_id in path_edges:
        edge = edge_by_id(graph, edge_id)
        total_mean += edge.mean
        total_var += edge.var
    return total_mean, total_var



def maybe_deduplicate_od_pairs(graph: RoutingGraph) -> Optional[List[int]]:
    # placeholder helper for future network-specific path handling.
    return None
