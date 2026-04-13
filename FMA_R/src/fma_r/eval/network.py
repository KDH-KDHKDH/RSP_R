from pathlib import Path
from typing import Dict, Optional, Tuple, Union

import numpy as np
import pandas as pd

from fma_r.eval.io import load_network_table, load_variance_vector


Moments4 = Tuple[float, float, float, float]


def _require_networkx():
    try:
        import networkx as nx
    except ModuleNotFoundError as exc:
        from fma_r.vendor.networkx_compat import install_networkx_compat

        nx = install_networkx_compat()
    return nx


def calculate_link_moments(
    csv_path: Union[str, Path],
    kappa: float = 0.3,
    variance_path: Optional[Union[str, Path]] = None,
    variance: Optional[np.ndarray] = None,
    randomize_variance: bool = True,
    rng=None,
) -> pd.DataFrame:
    df = load_network_table(csv_path)
    df["edge_index"] = np.arange(df.shape[0], dtype=int)
    df["M1"] = df["Cost"].astype(float)

    variance_vector = None
    if variance is not None:
        variance_vector = np.asarray(variance, dtype=float).reshape(-1)
    elif variance_path is not None:
        variance_vector = load_variance_vector(variance_path)

    if variance_vector is None:
        generator = rng if rng is not None else np.random
        if randomize_variance:
            random_values = generator.rand(df.shape[0])
            sigma = df["M1"].to_numpy(dtype=float) * float(kappa) * random_values
        else:
            sigma = df["M1"].to_numpy(dtype=float) * float(kappa)
        variance_vector = sigma**2
    else:
        if variance_vector.shape[0] != df.shape[0]:
            raise ValueError(
                "variance length mismatch: got {}, expected {}".format(
                    variance_vector.shape[0], df.shape[0]
                )
            )
        sigma = np.sqrt(np.maximum(variance_vector, 0.0))

    df["variance"] = variance_vector
    df["sigma"] = sigma
    df["M2"] = df["M1"] ** 2 + df["variance"]
    df["M3"] = df["M1"] ** 3 + 3 * df["M1"] * df["variance"]
    df["M4"] = (
        df["M1"] ** 4
        + 6 * (df["M1"] ** 2) * df["variance"]
        + 3 * (df["variance"] ** 2)
    )
    return df


def dataframe_to_graph(df: pd.DataFrame):
    nx = _require_networkx()
    graph = nx.DiGraph()
    for _, row in df.iterrows():
        graph.add_edge(
            row["From"],
            row["To"],
            index=int(row.get("edge_index", -1)),
            m1=float(row["M1"]),
            m2=float(row["M2"]),
            m3=float(row["M3"]),
            m4=float(row["M4"]),
            variance=float(row.get("variance", 0.0)),
        )
    return graph


def aggregate_moments(link_moments: Moments4, next_node_moments: Moments4) -> Moments4:
    m1, m2, m3, m4 = link_moments
    next_m1, next_m2, next_m3, next_m4 = next_node_moments
    return (
        m1 + next_m1,
        m2 + next_m2 + 2 * m1 * next_m1,
        m3 + next_m3 + 3 * m1 * next_m2 + 3 * m2 * next_m1,
        m4 + next_m4 + 4 * m3 * next_m1 + 6 * m2 * next_m2 + 4 * m1 * next_m3,
    )


def evaluate_path_moments(graph, path) -> Moments4:
    total_moments: Moments4 = (0.0, 0.0, 0.0, 0.0)
    if len(path) < 2:
        return total_moments

    for index in range(len(path) - 2, -1, -1):
        node = path[index]
        next_node = path[index + 1]
        if not graph.has_edge(node, next_node):
            raise ValueError(f"path edge missing from graph: {node}->{next_node}")
        edge = graph[node][next_node]
        total_moments = aggregate_moments(
            (
                float(edge["m1"]),
                float(edge["m2"]),
                float(edge["m3"]),
                float(edge["m4"]),
            ),
            total_moments,
        )
    return total_moments


def _policy_nodes_reaching_destination(graph, policy: Dict[int, Optional[int]], destination: int):
    state: Dict[int, int] = {}
    reaches: Dict[int, bool] = {}

    def dfs(node: int) -> bool:
        if node == destination:
            reaches[node] = True
            return True
        if node in state:
            return reaches.get(node, False)

        state[node] = 1
        next_node = policy.get(node)
        if next_node is None or not graph.has_edge(node, next_node):
            reaches[node] = False
        elif state.get(next_node) == 1:
            reaches[node] = False
        else:
            reaches[node] = dfs(next_node)
        state[node] = 2
        return reaches[node]

    for node in graph.nodes():
        if node not in state:
            dfs(node)

    active = {node for node, ok in reaches.items() if ok}
    active.add(destination)
    return active


def evaluate_policy_moments(graph, policy: Dict[int, Optional[int]], destination: int):
    active_nodes = _policy_nodes_reaching_destination(graph, policy, destination)
    if not active_nodes:
        return {destination: (0.0, 0.0, 0.0, 0.0)}

    nodes = sorted(active_nodes)
    indices = {node: idx for idx, node in enumerate(nodes)}
    node_count = len(nodes)

    next_indices = -np.ones(node_count, dtype=int)
    link_m1 = np.zeros(node_count)
    link_m2 = np.zeros(node_count)
    link_m3 = np.zeros(node_count)
    link_m4 = np.zeros(node_count)
    transition = np.zeros((node_count, node_count))

    for node in nodes:
        if node == destination:
            continue
        next_node = policy.get(node)
        if next_node is None or next_node not in indices or not graph.has_edge(node, next_node):
            continue
        node_idx = indices[node]
        next_idx = indices[next_node]
        edge = graph[node][next_node]
        next_indices[node_idx] = next_idx
        link_m1[node_idx] = float(edge["m1"])
        link_m2[node_idx] = float(edge["m2"])
        link_m3[node_idx] = float(edge["m3"])
        link_m4[node_idx] = float(edge["m4"])
        transition[node_idx, next_idx] = 1.0

    linear = np.eye(node_count) - transition
    has_next = next_indices >= 0

    try:
        node_m1 = np.linalg.solve(linear, link_m1)
        rhs2 = link_m2.copy()
        rhs2[has_next] += 2.0 * link_m1[has_next] * node_m1[next_indices[has_next]]
        node_m2 = np.linalg.solve(linear, rhs2)

        rhs3 = link_m3.copy()
        rhs3[has_next] += (
            3.0 * link_m1[has_next] * node_m2[next_indices[has_next]]
            + 3.0 * link_m2[has_next] * node_m1[next_indices[has_next]]
        )
        node_m3 = np.linalg.solve(linear, rhs3)

        rhs4 = link_m4.copy()
        rhs4[has_next] += (
            4.0 * link_m3[has_next] * node_m1[next_indices[has_next]]
            + 6.0 * link_m2[has_next] * node_m2[next_indices[has_next]]
            + 4.0 * link_m1[has_next] * node_m3[next_indices[has_next]]
        )
        node_m4 = np.linalg.solve(linear, rhs4)
    except np.linalg.LinAlgError:
        return evaluate_policy_moments_iterative(graph, policy, destination)

    return {
        node: (
            float(node_m1[indices[node]]),
            float(node_m2[indices[node]]),
            float(node_m3[indices[node]]),
            float(node_m4[indices[node]]),
        )
        for node in nodes
    }


def evaluate_policy_moments_iterative(
    graph,
    policy: Dict[int, Optional[int]],
    destination: int,
    max_iter: int = 100,
    tol: float = 1e-5,
):
    node_moments = {node: (0.0, 0.0, 0.0, 0.0) for node in graph.nodes()}
    for _ in range(max_iter):
        delta = 0.0
        new_node_moments = node_moments.copy()
        for node in graph.nodes():
            if node == destination:
                new_node_moments[node] = (0.0, 0.0, 0.0, 0.0)
                continue
            next_node = policy.get(node)
            if next_node is None or not graph.has_edge(node, next_node):
                continue
            edge = graph[node][next_node]
            updated = aggregate_moments(
                (edge["m1"], edge["m2"], edge["m3"], edge["m4"]),
                node_moments[next_node],
            )
            delta = max(delta, abs(updated[0] - node_moments[node][0]))
            new_node_moments[node] = updated
        node_moments = new_node_moments
        if delta < tol:
            break
    return node_moments


def build_network(
    csv_path: Union[str, Path],
    kappa: float = 0.3,
    variance_path: Optional[Union[str, Path]] = None,
    variance: Optional[np.ndarray] = None,
    randomize_variance: bool = True,
    rng=None,
):
    df = calculate_link_moments(
        csv_path=csv_path,
        kappa=kappa,
        variance_path=variance_path,
        variance=variance,
        randomize_variance=randomize_variance,
        rng=rng,
    )
    return dataframe_to_graph(df)
