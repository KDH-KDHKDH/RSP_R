import math
import os
import shutil
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import torch

from utils.env_sota import Env
from utils.map_info import MapInfo
from utils.models import Critic, Policy, Probability, build_state_ids_with_time


def _prepare_case_dir(case_name: str) -> Path:
    case_dir = ROOT_DIR / "tests" / "_artifacts" / case_name
    if case_dir.exists():
        shutil.rmtree(case_dir)
    case_dir.mkdir(parents=True, exist_ok=True)
    return case_dir


def _cleanup_case_dir(case_dir: Path) -> None:
    if case_dir.exists():
        shutil.rmtree(case_dir)


def _write_network_csv(case_dir: Path, file_name: str, rows: list[tuple[int, int, float, float]]) -> str:
    csv_path = case_dir / file_name
    lines = ["From,To,Cost,Var"]
    for origin, destination, cost, var in rows:
        lines.append(f"{origin},{destination},{cost},{var}")
    csv_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(csv_path)


def test_map_info_normalizes_zero_based_csv_and_queries():
    case_dir = _prepare_case_dir("map_info_basic")
    try:
        csv_path = _write_network_csv(
            case_dir,
            "network.csv",
            [
                (0, 1, 1.0, 0.0),
                (1, 2, 2.0, 0.0),
                (0, 2, 5.0, 0.0),
            ],
        )
        map_info = MapInfo(csv_path, is_multi=True)

        assert map_info.n_node == 3
        assert map_info.n_edge == 3
        assert sorted(map_info.get_next_nodes(1)) == [2, 3]
        assert map_info.get_let_path(1, 3) == [1, 2, 3]
        assert map_info.get_let_time(1, 3) == 3.0
        assert map_info.get_edge_weight([1, 2]) == 1.0
        assert map_info.get_edge_cost([1, 2]) == 1.0
    finally:
        _cleanup_case_dir(case_dir)


def test_env_handles_unreachable_non_origin_nodes_and_episode_flow():
    case_dir = _prepare_case_dir("env_flow")
    try:
        csv_path = _write_network_csv(
            case_dir,
            "network.csv",
            [
                (0, 1, 1.0, 0.0),
                (1, 2, 2.0, 0.0),
                (3, 4, 1.0, 0.0),
            ],
        )
        map_info = MapInfo(csv_path, is_multi=True)
        env = Env(map_info=map_info, origin=1, destination=3, max_steps=5, strict_let=True)

        # Node 4 cannot reach destination 3, but that should not break env init.
        assert env.LET_path[3] is None
        assert math.isinf(env.LET_cost[3])

        assert env.reset() == [1, 3]
        assert env.get_agent_mask(one_hot=False) == [2]

        obs, cost, done = env.step(2)
        assert obs == [2, 3]
        assert cost == 1.0
        assert done == 0

        obs, cost, done = env.step(3)
        assert obs == [3, 3]
        assert cost == 2.0
        assert done == 1
        assert env.path == [1, 2, 3]

        env.all_reset(origin=2, destination=3, max_steps=2)
        assert env.position == 2
        assert env.destination == 3
        assert env.max_steps == 2
        assert env.done == 0
    finally:
        _cleanup_case_dir(case_dir)


def test_build_state_and_model_output_shapes():
    case_dir = _prepare_case_dir("model_shapes")
    try:
        csv_path = _write_network_csv(
            case_dir,
            "network.csv",
            [
                (0, 1, 1.0, 0.0),
                (1, 2, 2.0, 0.0),
            ],
        )
        env = Env(MapInfo(csv_path, is_multi=True), origin=1, destination=3, max_steps=5)
        env.step(2)
        state = build_state_ids_with_time(env, time_budget=10.0)
        assert state == (1, 2, 9.0)

        cur_id = torch.tensor([state[0]], dtype=torch.long)
        dst_id = torch.tensor([state[1]], dtype=torch.long)
        t_rem = torch.tensor([[state[2]]], dtype=torch.float32)

        policy = Policy(n_node=3)
        probability = Probability(n_node=3)
        critic = Critic(n_node=3)

        assert policy(cur_id, dst_id, t_rem).shape == (1, 3)
        assert probability(cur_id, dst_id, t_rem).shape == (1, 1)
        mu, log_var = critic(cur_id, dst_id, t_rem)
        assert mu.shape == (1, 1)
        assert log_var.shape == (1, 1)
    finally:
        _cleanup_case_dir(case_dir)
