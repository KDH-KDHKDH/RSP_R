from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
import importlib
import os
import random
import sys

import numpy as np
import torch

from ge_ddrl_r.eval.io import Edge, NetworkData


@dataclass(frozen=True)
class TrainShellResult:
    selected_path_nodes: tuple[int, ...]
    selected_edge_ids: tuple[int, ...]
    planned_mean_time: float
    training_episodes: int
    training_history_length: int
    training_last_loss: float | None
    training_total_reward: float


@contextmanager
def _pushd(path: Path):
    previous = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)


def _import_upstream_modules(repo_root: Path):
    upstream_dir = repo_root / "GE_DDRL"
    if not upstream_dir.is_dir():
        raise FileNotFoundError(f"missing upstream GE_DDRL directory: {upstream_dir.as_posix()}")
    if str(upstream_dir) not in sys.path:
        sys.path.insert(0, str(upstream_dir))
    env_module = importlib.import_module("Env")
    ge_module = importlib.import_module("GE")
    fqf_module = importlib.import_module("FQF")
    return upstream_dir, env_module, ge_module, fqf_module


def _prune_invalid_actions(env) -> None:
    removable = []
    for u, v in env.map.G.edges():
        if not env.LET_plan[v]:
            removable.append((u, v))
    for u, v in removable:
        env.map.G.remove_edge(u, v)


def _extract_edge_ids_from_walk(network: NetworkData, walk: list[int]) -> tuple[int, ...]:
    pair_to_id: dict[tuple[int, int], int] = {}
    for edge in network.edges:
        pair_to_id[(edge.origin, edge.destination)] = edge.edge_id
    edge_ids: list[int] = []
    for origin, destination in zip(walk[:-1], walk[1:]):
        key = (int(origin), int(destination))
        if key not in pair_to_id:
            raise ValueError(f"walk edge missing in loaded network: {key}")
        edge_ids.append(pair_to_id[key])
    return tuple(edge_ids)


def _planned_mean_from_edge_ids(network: NetworkData, edge_ids: tuple[int, ...]) -> float:
    id_to_mean = {int(edge.edge_id): float(edge.mean_cost) for edge in network.edges}
    total = 0.0
    for edge_id in edge_ids:
        if edge_id not in id_to_mean:
            raise ValueError(f"edge_id not found in network: {edge_id}")
        total += id_to_mean[edge_id]
    return float(total)


def run_upstream_fqf_train_shell(
    *,
    repo_root: Path,
    network: NetworkData,
    origin: int,
    destination: int,
    rsp_parameter: float,
    embedding_dim: int,
    train_episodes: int,
    seed: int,
) -> TrainShellResult:
    if train_episodes <= 0:
        raise ValueError(f"train_episodes must be > 0, got {train_episodes}")
    if embedding_dim <= 0:
        raise ValueError(f"embedding_dim must be > 0, got {embedding_dim}")

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    upstream_dir, env_module, ge_module, fqf_module = _import_upstream_modules(repo_root)
    with _pushd(upstream_dir):
        env = env_module.Env("SiouxFalls", destination, RSP_type="LET", RSP_parameter=rsp_parameter)
        _prune_invalid_actions(env)

        embedding_model = ge_module.Path2Vec(
            env=env,
            dimensions=embedding_dim,
            num_walks=200,
            workers=1,
            epi=0.01,
            is_gen=True,
            seed=seed,
        )
        agent = fqf_module.DQN_Agent(
            input_size=embedding_dim * 3,
            layer_size=128,
            n_step=1,
            BATCH_SIZE=16,
            BUFFER_SIZE=2000,
            LR=1e-3,
            TAU=1e-2,
            GAMMA=1.0,
            device=torch.device("cpu"),
            embedding_model=embedding_model,
            seed=seed,
            N=32,
        )
        history = agent.all_train(
            env=env,
            episodes=train_episodes,
            origin=origin,
            eps_fixed=True,
            eps_episodes=train_episodes,
            min_eps=0.05,
            file_path="",
        )
        total_reward, walk = agent.full_path(env=env, origin=origin, is_plan=True)

    path_nodes = tuple(int(node) for node in walk)
    edge_ids = _extract_edge_ids_from_walk(network, list(path_nodes))
    planned_mean_time = _planned_mean_from_edge_ids(network, edge_ids)

    training_last_loss: float | None = None
    if history:
        # history tuple shape: (episode, frac_loss, loss, avg_score)
        training_last_loss = float(history[-1][2])

    return TrainShellResult(
        selected_path_nodes=path_nodes,
        selected_edge_ids=edge_ids,
        planned_mean_time=planned_mean_time,
        training_episodes=train_episodes,
        training_history_length=len(history),
        training_last_loss=training_last_loss,
        training_total_reward=float(total_reward),
    )

