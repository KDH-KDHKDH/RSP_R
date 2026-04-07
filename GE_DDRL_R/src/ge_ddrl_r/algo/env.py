from __future__ import annotations

from dataclasses import dataclass
import heapq

import networkx as nx
import numpy as np

from ge_ddrl_r.eval.io import Edge, NetworkData


@dataclass(frozen=True)
class RoutingMap:
    network: NetworkData
    edge_index_to_id: tuple[int, ...]
    mu: np.ndarray
    sigma: np.ndarray
    sigma2: np.ndarray
    M: np.ndarray
    G: nx.DiGraph
    n_node: int
    n_link: int

    @classmethod
    def from_network(cls, network: NetworkData) -> "RoutingMap":
        n_node = int(network.node_count)
        n_link = int(network.edge_count)
        incidence = np.zeros((n_node, n_link), dtype=float)
        mu = np.zeros((n_link, 1), dtype=float)
        sigma = np.zeros((n_link, 1), dtype=float)
        sigma2 = np.zeros((n_link, n_link), dtype=float)
        graph = nx.DiGraph()
        edge_index_to_id: list[int] = []

        for idx, edge in enumerate(network.edges):
            origin_idx = int(edge.origin) - 1
            destination_idx = int(edge.destination) - 1
            incidence[origin_idx, idx] = 1.0
            incidence[destination_idx, idx] = -1.0
            mu[idx, 0] = float(edge.mean_cost)
            sigma[idx, 0] = float(edge.std_cost)
            sigma2[idx, idx] = float(edge.std_cost)
            graph.add_edge(origin_idx, destination_idx, weight=float(edge.mean_cost), index=idx, edge_id=int(edge.edge_id))
            edge_index_to_id.append(int(edge.edge_id))

        return cls(
            network=network,
            edge_index_to_id=tuple(edge_index_to_id),
            mu=mu,
            sigma=sigma,
            sigma2=sigma2,
            M=incidence,
            G=graph,
            n_node=n_node,
            n_link=n_link,
        )

    def get_edge_normal_cost(self, edge_idx: int, rng: np.random.RandomState) -> float:
        mean = float(self.mu[edge_idx, 0])
        std = float(self.sigma2[edge_idx, edge_idx])
        return float(rng.normal(mean, std, 1).item())

    def mean_cost_from_edge_indices(self, edge_indices: list[int]) -> float:
        return float(sum(float(self.mu[index, 0]) for index in edge_indices))


class RoutingEnv:
    def __init__(
        self,
        *,
        network: NetworkData,
        termination: int,
        rsp_type: str = "LET",
        rsp_parameter: float = 1.0,
        seed: int = 0,
    ) -> None:
        self.map = RoutingMap.from_network(network)
        self.RSP_type = rsp_type
        self.RSP_initial_parameter = float(rsp_parameter)
        self.RSP_parameter = float(rsp_parameter)
        self.termination = int(termination)
        self.state_size = self.map.n_node
        self.action_size = self.map.n_link
        self.curr_state = 1
        self.walk = [self.curr_state]
        self.total_reward = 0.0
        self.rng = np.random.RandomState(seed)
        self.LET_plan = self._build_let_plan()

    def _build_let_plan(self) -> list[list[int] | None]:
        plans: list[list[int] | None] = [None] * self.map.n_node
        for idx in range(self.map.n_node):
            if plans[idx]:
                continue
            if idx in self.map.G.nodes and nx.has_path(self.map.G, idx, self.termination - 1):
                path = nx.dijkstra_path(self.map.G, idx, self.termination - 1, "weight")
                plans[idx] = path
                for offset in range(1, len(path)):
                    child = path[offset]
                    if not plans[child]:
                        plans[child] = path[offset:]
            else:
                plans[idx] = None
        return plans

    def prune_invalid_actions(self) -> None:
        removable: list[tuple[int, int]] = []
        for origin, destination in self.map.G.edges():
            if not self.LET_plan[destination]:
                removable.append((origin, destination))
        for origin, destination in removable:
            self.map.G.remove_edge(origin, destination)

    def reset(self, state: int | None = None) -> int:
        if state is not None:
            self.curr_state = int(state)
        else:
            self.curr_state = int(self.rng.randint(1, self.state_size + 1))
            while not self.LET_plan[self.curr_state - 1] or self.curr_state == self.termination:
                self.curr_state = int(self.rng.randint(1, self.state_size + 1))
        self.walk = [self.curr_state]
        self.total_reward = 0.0
        self.RSP_parameter = self.RSP_initial_parameter
        return self.curr_state

    def get_actions(self, state: int) -> list[tuple[int, int]]:
        return list(self.map.G.edges(state - 1))

    def get_dijkstra_action(self, state: int) -> tuple[int, int]:
        path = self.LET_plan[state - 1]
        if not path or len(path) < 2:
            raise ValueError(f"LET plan is unavailable for state={state}")
        return int(path[0]), int(path[1])

    def get_ave_time(self, path: list[int]) -> float:
        total_reward = 0.0
        for start, end in zip(path[:-1], path[1:]):
            edge_idx = int(self.map.G.get_edge_data(start, end)["index"])
            total_reward += float(self.map.mu[edge_idx, 0])
        return float(total_reward)

    def step(self, action: tuple[int, int], reward_type: str = "normal") -> tuple[int, float, int]:
        if reward_type != "normal":
            raise ValueError(f"unsupported reward_type: {reward_type}")
        edge_idx = int(self.map.G.get_edge_data(action[0], action[1])["index"])
        next_state = int(action[1]) + 1
        reward = -self.map.get_edge_normal_cost(edge_idx, self.rng)
        while reward > 0:
            reward = -self.map.get_edge_normal_cost(edge_idx, self.rng)
        done = int(next_state == self.termination)
        self.total_reward += reward
        self.curr_state = next_state
        self.walk.append(self.curr_state)
        return next_state, float(reward), done

    def selected_edge_ids_from_walk(self, walk: list[int]) -> tuple[int, ...]:
        edge_ids: list[int] = []
        for start, end in zip(walk[:-1], walk[1:]):
            edge_payload = self.map.G.get_edge_data(int(start) - 1, int(end) - 1)
            edge_ids.append(int(edge_payload["edge_id"]))
        return tuple(edge_ids)


def collect_reachable_origins(env: RoutingEnv) -> list[int]:
    return [
        node_idx + 1
        for node_idx, path in enumerate(env.LET_plan)
        if path is not None and node_idx + 1 != env.termination
    ]


def shortest_mean_distance_to_destination(env: RoutingEnv) -> dict[int, float]:
    reverse_adj: dict[int, list[tuple[int, Edge]]] = {}
    for edge in env.map.network.edges:
        reverse_adj.setdefault(edge.destination, []).append((edge.origin, edge))

    dist: dict[int, float] = {env.termination: 0.0}
    heap: list[tuple[float, int]] = [(0.0, env.termination)]
    while heap:
        curr_cost, node = heapq.heappop(heap)
        if curr_cost > dist.get(node, float("inf")):
            continue
        for prev_node, edge in reverse_adj.get(node, []):
            candidate = curr_cost + float(edge.mean_cost)
            if candidate < dist.get(prev_node, float("inf")):
                dist[prev_node] = candidate
                heapq.heappush(heap, (candidate, prev_node))
    return dist
