from __future__ import annotations

import heapq
import sys
import types
from typing import Iterable


class NetworkXNoPath(Exception):
    """Raised when no path exists between the requested nodes."""


class _NodeView:
    def __init__(self, graph) -> None:
        self._graph = graph

    def __iter__(self):
        return iter(self._graph._adj.keys())

    def __call__(self):
        return list(self._graph._adj.keys())


class DiGraph:
    def __init__(self) -> None:
        self._adj: dict[object, dict[object, dict[str, object]]] = {}
        self.nodes = _NodeView(self)

    def add_node(self, node) -> None:
        self._adj.setdefault(node, {})

    def add_edge(self, u, v, **attrs) -> None:
        self.add_node(u)
        self.add_node(v)
        self._adj[u][v] = dict(attrs)

    def has_node(self, node) -> bool:
        return node in self._adj

    def has_edge(self, u, v) -> bool:
        return u in self._adj and v in self._adj[u]

    def successors(self, node):
        return iter(self._adj.get(node, {}).keys())

    def out_edges(self, node, data: bool = False):
        for next_node, attrs in self._adj.get(node, {}).items():
            if data:
                yield (node, next_node, dict(attrs))
            else:
                yield (node, next_node)

    def size(self) -> int:
        return sum(len(neighbors) for neighbors in self._adj.values())

    def __getitem__(self, node):
        return self._adj[node]


class MultiDiGraph:
    def __init__(self) -> None:
        self._adj: dict[object, dict[object, dict[int, dict[str, object]]]] = {}
        self.nodes = _NodeView(self)

    def add_node(self, node) -> None:
        self._adj.setdefault(node, {})

    def add_edge(self, u, v, **attrs) -> None:
        self.add_node(u)
        self.add_node(v)
        edge_bucket = self._adj[u].setdefault(v, {})
        next_key = len(edge_bucket)
        edge_bucket[next_key] = dict(attrs)

    def has_node(self, node) -> bool:
        return node in self._adj

    def has_edge(self, u, v) -> bool:
        return u in self._adj and v in self._adj[u]

    def successors(self, node):
        return iter(self._adj.get(node, {}).keys())

    def out_edges(self, node, data: bool = False):
        for next_node, keyed_attrs in self._adj.get(node, {}).items():
            for _, attrs in keyed_attrs.items():
                if data:
                    yield (node, next_node, dict(attrs))
                else:
                    yield (node, next_node)

    def size(self) -> int:
        return sum(sum(len(keyed_attrs) for keyed_attrs in neighbors.values()) for neighbors in self._adj.values())

    def __getitem__(self, node):
        return self._adj[node]


def shortest_path(graph, source=None, target=None, weight: str = "weight"):
    if target is None:
        raise ValueError("target is required")
    if source is not None:
        return _shortest_path_single_source(graph, source=source, target=target, weight=weight)
    return {
        node: _shortest_path_single_source(graph, source=node, target=target, weight=weight)
        for node in graph.nodes
        if node == target or _has_path(graph, source=node, target=target, weight=weight)
    }


def shortest_path_length(graph, source, target, weight: str = "weight"):
    _, distance = _shortest_path_single_source_with_distance(graph, source=source, target=target, weight=weight)
    return distance


def shortest_simple_paths(graph, source, target, weight: str = "weight") -> Iterable[list[object]]:
    frontier: list[tuple[float, list[object]]] = [(0.0, [source])]
    while frontier:
        current_cost, path = heapq.heappop(frontier)
        node = path[-1]
        if node == target:
            yield path
            continue
        for next_node in graph.successors(node):
            if next_node in path:
                continue
            edge_weight = _edge_weight(graph, node, next_node, weight)
            heapq.heappush(frontier, (current_cost + edge_weight, path + [next_node]))


def is_multigraphical(graph) -> bool:
    return isinstance(graph, MultiDiGraph)


def install_networkx_compat():
    existing = sys.modules.get("networkx")
    if existing is not None:
        return existing

    networkx_module = types.ModuleType("networkx")
    algorithms_module = types.ModuleType("networkx.algorithms")
    graphical_module = types.ModuleType("networkx.algorithms.graphical")

    networkx_module.DiGraph = DiGraph
    networkx_module.MultiDiGraph = MultiDiGraph
    networkx_module.NetworkXNoPath = NetworkXNoPath
    networkx_module.shortest_path = shortest_path
    networkx_module.shortest_path_length = shortest_path_length
    networkx_module.shortest_simple_paths = shortest_simple_paths
    networkx_module.algorithms = algorithms_module

    algorithms_module.graphical = graphical_module
    graphical_module.is_multigraphical = is_multigraphical

    sys.modules["networkx"] = networkx_module
    sys.modules["networkx.algorithms"] = algorithms_module
    sys.modules["networkx.algorithms.graphical"] = graphical_module
    return networkx_module


def _shortest_path_single_source(graph, *, source, target, weight: str):
    path, _ = _shortest_path_single_source_with_distance(graph, source=source, target=target, weight=weight)
    return path


def _shortest_path_single_source_with_distance(graph, *, source, target, weight: str):
    if source == target:
        return [source], 0.0
    frontier: list[tuple[float, object, list[object]]] = [(0.0, source, [source])]
    best_costs = {source: 0.0}
    while frontier:
        current_cost, node, path = heapq.heappop(frontier)
        if node == target:
            return path, current_cost
        if current_cost > best_costs.get(node, float("inf")):
            continue
        for next_node in graph.successors(node):
            if next_node in path:
                continue
            edge_weight = _edge_weight(graph, node, next_node, weight)
            next_cost = current_cost + edge_weight
            if next_cost >= best_costs.get(next_node, float("inf")):
                continue
            best_costs[next_node] = next_cost
            heapq.heappush(frontier, (next_cost, next_node, path + [next_node]))
    raise NetworkXNoPath(f"No path between {source} and {target}")


def _has_path(graph, *, source, target, weight: str) -> bool:
    try:
        _shortest_path_single_source_with_distance(graph, source=source, target=target, weight=weight)
    except NetworkXNoPath:
        return False
    return True


def _edge_weight(graph, u, v, weight: str) -> float:
    edge = graph[u][v]
    if isinstance(graph, MultiDiGraph):
        attrs = min(edge.values(), key=lambda candidate: float(candidate.get(weight, 1.0)))
        return float(attrs.get(weight, 1.0))
    return float(edge.get(weight, 1.0))
