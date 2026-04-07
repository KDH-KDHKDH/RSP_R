"""Routing environment for stochastic on-time arrival experiments."""

from __future__ import annotations

import math

import networkx as nx
import numpy as np

from .map_info import MapInfo


class Env:
    """Minimal routing environment over a directed graph.

    The environment keeps two kinds of state:
    - graph-level state: origin, destination, LET cache
    - episode-level state: current position, elapsed cost, path, done flag
    """

    def __init__(
        self,
        map_info: MapInfo,
        origin: int,
        destination: int,
        max_steps: int = 500,
        strict_let: bool = True,
    ) -> None:
        self.map_info = map_info
        self.origin = int(origin)
        self.destination = int(destination)
        self.max_steps = int(max_steps)
        self.strict_let = bool(strict_let)

        self.position = self.origin
        self.cost_time = 0.0
        self.step_cnt = 0
        self.done = 0
        self.path = [self.origin]

        self.LET_path: list[list[int] | None] = []
        self.LET_cost: list[float] = []
        self._refresh_let_cache()
        self.reset()

    def _safe_let_info(self, node: int) -> tuple[list[int] | None, float]:
        """Return LET path and cost for one node.

        Unreachable nodes are stored as `(None, inf)` so the cache can still be
        built for the whole graph. Only the current origin is required to have a
        valid LET path when `strict_let=True`.
        """

        try:
            path = self.map_info.get_let_path(node, self.destination)
            cost = self.map_info.get_let_time(node, self.destination)
            return path, float(cost)
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return None, float("inf")

    def _refresh_let_cache(self) -> None:
        """Pre-compute LET path and LET cost for the current destination."""

        self.LET_path = []
        self.LET_cost = []
        for node in range(1, self.map_info.n_node + 1):
            path, cost = self._safe_let_info(node)
            self.LET_path.append(path)
            self.LET_cost.append(cost)
        self._validate_origin_let()

    def _validate_origin_let(self) -> None:
        """Fail loudly when the configured origin cannot reach the destination."""

        if not self.strict_let:
            return

        path = self.LET_path[self.origin - 1]
        cost = float(self.LET_cost[self.origin - 1])
        legal_next_nodes = self.map_info.get_next_nodes(self.origin)
        is_valid = (
            isinstance(path, list)
            and len(path) >= 2
            and int(path[0]) == self.origin
            and int(path[-1]) == self.destination
            and int(path[1]) in legal_next_nodes
            and math.isfinite(cost)
            and cost > 0.0
        )
        if not is_valid:
            raise ValueError(
                f"[LET invalid] OD=({self.origin}->{self.destination}) "
                f"LET_cost={cost} LET_path={path}"
            )

    def _reset_episode_state(self) -> None:
        self.position = self.origin
        self.cost_time = 0.0
        self.step_cnt = 0
        self.done = 0
        self.path = [self.origin]

    def _move_to(self, next_node: int) -> None:
        next_node = int(next_node)
        legal_next_nodes = self.map_info.get_next_nodes(self.position)
        if next_node not in legal_next_nodes:
            raise ValueError(f"Edge[{self.position}, {next_node}] Not Found!")
        self.position = next_node

    def _update_done(self) -> None:
        if self.position == self.destination:
            self.done = 1
        elif self.step_cnt >= self.max_steps:
            self.done = 2
        else:
            self.done = 0

    def get_agent_mask(self, one_hot: bool = True):
        return self.map_info.get_next_nodes(self.position, zero_mask=one_hot)

    def get_agent_obs(self) -> list[int]:
        return [int(self.position), int(self.destination)]

    def get_agent_obs_onehot(self) -> list[float]:
        position_onehot = np.eye(self.map_info.n_node, dtype=np.float32)[self.position - 1]
        destination_onehot = np.eye(self.map_info.n_node, dtype=np.float32)[self.destination - 1]
        return list(position_onehot) + list(destination_onehot)

    def step(self, action: int) -> tuple[list[int], float, int]:
        """Execute one action and return `(obs, sampled_cost, done_flag)`."""

        action = int(action)
        sampled_cost = float(self.map_info.get_edge_cost([self.position, action]))
        self._move_to(action)

        self.step_cnt += 1
        self.cost_time += sampled_cost
        self.path.append(self.position)
        self._update_done()
        return self.get_agent_obs(), sampled_cost, self.done

    def reset(self) -> list[int]:
        self._reset_episode_state()
        return self.get_agent_obs()

    def all_reset(
        self,
        origin: int,
        destination: int,
        max_steps: int | None = None,
        strict_let: bool | None = None,
    ) -> None:
        """Reset both graph-level OD state and episode-level state."""

        self.origin = int(origin)
        self.destination = int(destination)
        if max_steps is not None:
            self.max_steps = int(max_steps)
        if strict_let is not None:
            self.strict_let = bool(strict_let)
        self._refresh_let_cache()
        self.reset()

    def render(self) -> None:
        print(f"\r step_count:{self.step_cnt}; agents_pos:{self.position};", end="")

    def close(self) -> None:
        return None
