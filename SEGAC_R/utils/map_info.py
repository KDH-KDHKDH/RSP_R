"""Road-network helpers for SEGAC_R.

The environment uses 1-based node ids externally because the original
experiments and configs follow that convention. NetworkX uses 0-based internal
node ids here, so this module makes the boundary explicit.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

import networkx as nx
import numpy as np
import pandas as pd


REQUIRED_COLUMNS = ("From", "To", "Cost", "Var")
CANONICAL_COLUMN_MAPPING = {
    "from": "From",
    "to": "To",
    "cost_mean": "Cost",
    "cost_var": "Var",
}


def _read_network_csv(file_path: str) -> pd.DataFrame:
    """Read and validate the network CSV."""

    frame = pd.read_csv(file_path).copy()
    if not set(REQUIRED_COLUMNS).issubset(frame.columns):
        canonical_columns = set(CANONICAL_COLUMN_MAPPING.keys())
        if canonical_columns.issubset(frame.columns):
            frame = frame.rename(columns=CANONICAL_COLUMN_MAPPING)
    missing_columns = sorted(set(REQUIRED_COLUMNS).difference(frame.columns))
    if missing_columns:
        raise ValueError(f"Missing columns in {file_path}: {missing_columns}")

    for column in ("From", "To"):
        frame[column] = frame[column].astype(int)
    for column in ("Cost", "Var"):
        frame[column] = frame[column].astype(float)

    # Some public benchmark CSVs start from 0. The project expects 1-based
    # ids externally, so normalize once during load.
    if int(frame["From"].min()) == 0 or int(frame["To"].min()) == 0:
        frame["From"] += 1
        frame["To"] += 1
    return frame


def gen_M(file_path: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Build the incidence matrix and edge parameter arrays."""

    frame = _read_network_csv(file_path)
    n_node = int(max(frame["From"].max(), frame["To"].max()))
    n_edge = int(frame.shape[0])

    incidence = np.zeros((n_node, n_edge), dtype=np.float32)
    for edge_index, row in enumerate(frame.itertuples(index=False)):
        origin_index = int(row.From) - 1
        destination_index = int(row.To) - 1
        incidence[origin_index, edge_index] = 1.0
        incidence[destination_index, edge_index] = -1.0

    mean_cost = frame["Cost"].to_numpy(dtype=np.float32).reshape(-1, 1)
    variance = frame["Var"].to_numpy(dtype=np.float32).reshape(-1, 1)
    return incidence, mean_cost, variance


def gen_M_to_nxG(
    incidence: np.ndarray,
    mu: np.ndarray,
    sigma2: np.ndarray,
    is_multi: bool = True,
) -> nx.MultiDiGraph | nx.DiGraph:
    """Convert the incidence representation into a directed graph."""

    graph = nx.MultiDiGraph() if is_multi else nx.DiGraph()
    for edge_index in range(int(incidence.shape[1])):
        origin_index = int(np.where(incidence[:, edge_index] == 1)[0].item())
        destination_index = int(np.where(incidence[:, edge_index] == -1)[0].item())
        graph.add_edge(
            origin_index,
            destination_index,
            mu=float(mu[edge_index].item()),
            sigma2=float(sigma2[edge_index].item()),
            index=edge_index,
        )
    return graph


def _first_edge_attrs(edge_data: Any) -> dict[str, Any]:
    if edge_data is None:
        raise ValueError("Edge not found.")
    if isinstance(edge_data, dict) and "mu" in edge_data:
        return edge_data
    return next(iter(edge_data.values()))


@dataclass(init=False)
class MapInfo:
    """Graph wrapper with explicit 1-based public node indexing."""

    M: np.ndarray
    mu: np.ndarray
    sigma2: np.ndarray
    G: nx.MultiDiGraph | nx.DiGraph
    n_node: int
    n_edge: int

    def __init__(self, file_path: str = "../maps/sioux_network.csv", is_multi: bool = True):
        self.M, self.mu, self.sigma2 = gen_M(file_path)
        self.G = gen_M_to_nxG(self.M, self.mu, self.sigma2, is_multi=is_multi)
        self.n_node = int(self.M.shape[0])
        self.n_edge = int(self.M.shape[1])

    @staticmethod
    def _to_internal_node(node: int) -> int:
        return int(node) - 1

    @staticmethod
    def _to_external_node(node_index: int) -> int:
        return int(node_index) + 1

    def _edge_attrs(self, origin: int, destination: int) -> dict[str, Any]:
        return _first_edge_attrs(
            self.G.get_edge_data(self._to_internal_node(origin), self._to_internal_node(destination))
        )

    def _path_cost(self, path: Iterable[int], sample: bool) -> float:
        path = list(path)
        total_cost = 0.0
        for index in range(len(path) - 1):
            edge = [int(path[index]), int(path[index + 1])]
            total_cost += self.get_edge_cost(edge) if sample else self.get_edge_weight(edge)
        return total_cost

    def get_let_time(self, origin: int, destination: int) -> float:
        return float(
            nx.dijkstra_path_length(
                self.G,
                self._to_internal_node(origin),
                self._to_internal_node(destination),
                weight="mu",
            )
        )

    def get_let_path(self, origin: int, destination: int) -> list[int]:
        internal_path = nx.dijkstra_path(
            self.G,
            self._to_internal_node(origin),
            self._to_internal_node(destination),
            weight="mu",
        )
        return [self._to_external_node(node_index) for node_index in internal_path]

    def get_ave_time(self, path: list[int]) -> float:
        return self._path_cost(path, sample=False)

    def get_sample_time(self, path: list[int]) -> float:
        return self._path_cost(path, sample=True)

    def get_ave_time_mean(self, path: list[int]) -> float:
        if len(path) <= 1:
            return 0.0
        return self.get_ave_time(path) / (len(path) - 1)

    def get_sample_time_mean(self, path: list[int]) -> float:
        if len(path) <= 1:
            return 0.0
        return self.get_sample_time(path) / (len(path) - 1)

    def get_next_nodes(self, node: int, zero_mask: bool = False) -> list[int] | np.ndarray:
        internal_node = self._to_internal_node(node)
        next_nodes = [self._to_external_node(dst) for _, dst in self.G.edges(internal_node)]
        if not zero_mask:
            return next_nodes

        mask = np.zeros(self.n_node, dtype=np.float32)
        if next_nodes:
            mask[np.asarray(next_nodes, dtype=np.int64) - 1] = 1.0
        return mask

    def get_edges(self, node: int) -> list[list[int]]:
        internal_node = self._to_internal_node(node)
        return [[int(node), int(node)]] + [
            [self._to_external_node(origin), self._to_external_node(destination)]
            for origin, destination in self.G.edges(internal_node)
        ]

    def get_edge_weight(self, edge: list[int]) -> float:
        return float(self._edge_attrs(edge[0], edge[1])["mu"])

    def get_edge_cost(self, edge: list[int]) -> float:
        attrs = self._edge_attrs(edge[0], edge[1])
        sample = np.random.normal(float(attrs["mu"]), np.sqrt(float(attrs["sigma2"])))
        return max(float(sample), 1e-6)

    def get_edge_index(self, edge: list[int]) -> int:
        return int(self._edge_attrs(edge[0], edge[1])["index"])
