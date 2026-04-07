from __future__ import annotations

from dataclasses import dataclass
import heapq

import numpy as np

from ddp_r.eval.io import RawNetworkTable


@dataclass
class Network:
    node_count: int
    mean_matrix: np.ndarray
    std_matrix: np.ndarray
    traversal_matrix: np.ndarray
    outgoing_nodes: tuple[tuple[int, ...], ...]


def build_network(raw_table: RawNetworkTable) -> Network:
    node_count = max(max(row.start_node, row.end_node) for row in raw_table.rows)
    mean_matrix = np.zeros((node_count, node_count), dtype=float)
    std_matrix = np.zeros((node_count, node_count), dtype=float)
    traversal_matrix = np.zeros((node_count, node_count), dtype=float)

    for row in raw_table.rows:
        from_index = row.start_node - 1
        to_index = row.end_node - 1
        if mean_matrix[from_index, to_index] != 0:
            raise ValueError(f"duplicate directed edge detected: {row.start_node}->{row.end_node}")
        mean_matrix[from_index, to_index] = row.mean_cost
        std_matrix[from_index, to_index] = row.std_cost
        traversal_matrix[from_index, to_index] = row.traversal_probability

    outgoing_nodes = tuple(tuple(np.flatnonzero(mean_matrix[node_index] > 0).tolist()) for node_index in range(node_count))
    return Network(
        node_count=node_count,
        mean_matrix=mean_matrix,
        std_matrix=std_matrix,
        traversal_matrix=traversal_matrix,
        outgoing_nodes=outgoing_nodes,
    )


def compute_let(network: Network, origin: int, destination: int) -> float:
    if not (0 <= origin < network.node_count):
        raise IndexError(f"origin out of range: {origin}")
    if not (0 <= destination < network.node_count):
        raise IndexError(f"destination out of range: {destination}")

    distances = [float("inf")] * network.node_count
    distances[origin] = 0.0
    frontier: list[tuple[float, int]] = [(0.0, origin)]

    while frontier:
        current_distance, current_node = heapq.heappop(frontier)
        if current_distance > distances[current_node]:
            continue
        if current_node == destination:
            return current_distance

        for next_node in network.outgoing_nodes[current_node]:
            edge_cost = network.mean_matrix[current_node, next_node]
            candidate_distance = current_distance + edge_cost
            if candidate_distance < distances[next_node]:
                distances[next_node] = candidate_distance
                heapq.heappush(frontier, (candidate_distance, next_node))

    raise ValueError(f"destination is unreachable from origin: {origin} -> {destination}")
