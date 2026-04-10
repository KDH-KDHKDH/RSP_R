from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import random
from time import perf_counter

import numpy as np
import torch

from ge_ddrl_r.algo.agent import DQNAgent
from ge_ddrl_r.algo.embedding import Path2Vec
from ge_ddrl_r.algo.env import RoutingEnv, collect_reachable_origins
from ge_ddrl_r.eval.io import NetworkData, sample_total_travel_time


@dataclass(frozen=True)
class TrainingRunResult:
    selected_origin: int
    destination: int
    origin_selection_mode: str
    candidate_origin_count: int
    selected_edge_ids: tuple[int, ...]
    selected_path_nodes: tuple[int, ...]
    planned_mean_time: float
    empirical_mean_time: float
    empirical_std_time: float
    empirical_t_alpha: float
    time_budget: float
    success_rate: float
    sample_count: int
    policy_backend: str
    decision_step_count: int
    embedding_backend: str
    policy_trace_scores: tuple[float, ...]
    policy_trace_quantiles: tuple[dict[str, float], ...]
    training_meta: dict[str, float | int | None]
    train_time_s: float
    decision_time_s: float


def run_training_core(
    *,
    network: NetworkData,
    origin: int | None,
    destination: int,
    rsp_type: str,
    rsp_parameter: float,
    seed: int,
    episodes: int,
    train_episodes: int,
    embedding_dim: int,
    batch_size: int,
    layer_size: int,
    buffer_size: int,
    learning_rate: float,
    tau: float,
    gamma: float,
    n_step: int,
    num_quantiles: int,
    epsilon_episodes: int,
    min_epsilon: float,
    embedding_num_walks: int,
    embedding_walk_length: int,
) -> TrainingRunResult:
    if rsp_type != "LET":
        raise ValueError(f"training_core only supports rsp_type=LET, got {rsp_type}")
    if episodes <= 0:
        raise ValueError(f"episodes must be > 0, got {episodes}")
    if train_episodes <= 0:
        raise ValueError(f"train_episodes must be > 0, got {train_episodes}")

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    env = RoutingEnv(
        network=network,
        termination=destination,
        rsp_type=rsp_type,
        rsp_parameter=rsp_parameter,
        seed=seed,
    )
    env.prune_invalid_actions()
    reachable_origins = collect_reachable_origins(env)
    if not reachable_origins:
        raise ValueError(f"no reachable origin exists for destination: {destination}")

    origin_selection_mode = "explicit"
    if origin is None:
        origin_selection_mode = "auto_sampled"
        selected_origin = random.Random(seed).choice(reachable_origins)
    else:
        selected_origin = int(origin)
        if selected_origin == destination:
            raise ValueError(f"origin must differ from destination: {selected_origin}")
        if selected_origin not in reachable_origins:
            raise ValueError(f"origin cannot reach destination under current network: {selected_origin} -> {destination}")

    embedding = Path2Vec(
        env=env,
        dimensions=embedding_dim,
        walk_length=embedding_walk_length,
        num_walks=embedding_num_walks,
        workers=1,
        policy_func="LET",
        epsilon=0.01,
        seed=seed,
    )
    agent = DQNAgent(
        input_size=embedding_dim * 3,
        layer_size=layer_size,
        n_step=n_step,
        batch_size=batch_size,
        buffer_size=buffer_size,
        learning_rate=learning_rate,
        tau=tau,
        gamma=gamma,
        device=torch.device("cpu"),
        embedding_model=embedding,
        seed=seed,
        num_quantiles=num_quantiles,
    )
    train_start = perf_counter()
    history = agent.all_train(
        env=env,
        episodes=train_episodes,
        origin=selected_origin,
        epsilon_episodes=epsilon_episodes,
        min_epsilon=min_epsilon,
    )
    train_time_s = perf_counter() - train_start

    decision_start = perf_counter()
    total_reward, walk, decision_scores = agent.full_path(env=env, origin=selected_origin)
    selected_edge_ids = env.selected_edge_ids_from_walk(walk)

    edge_lookup = {int(edge.edge_id): edge for edge in network.edges}
    path_edges = [edge_lookup[edge_id] for edge_id in selected_edge_ids]
    planned_mean_time = float(sum(float(edge.mean_cost) for edge in path_edges))
    time_budget = float(planned_mean_time * rsp_parameter)
    sampled = sample_total_travel_time(path_edges=path_edges, seed=seed, sample_count=episodes)
    empirical_mean_time = float(sum(float(value) for value in sampled) / len(sampled))
    empirical_std_time = float(np.std(np.asarray(sampled, dtype=float)))
    empirical_t_alpha = float(np.quantile(np.asarray(sampled, dtype=float), 0.95))
    success_rate = float(sum(1 for value in sampled if value <= time_budget) / len(sampled))
    decision_time_s = perf_counter() - decision_start

    training_last_loss = None if not history else float(history[-1].quantile_loss)
    return TrainingRunResult(
        selected_origin=int(selected_origin),
        destination=int(destination),
        origin_selection_mode=origin_selection_mode,
        candidate_origin_count=len(reachable_origins),
        selected_edge_ids=tuple(int(edge_id) for edge_id in selected_edge_ids),
        selected_path_nodes=tuple(int(node) for node in walk),
        planned_mean_time=planned_mean_time,
        empirical_mean_time=empirical_mean_time,
        empirical_std_time=empirical_std_time,
        empirical_t_alpha=empirical_t_alpha,
        time_budget=time_budget,
        success_rate=success_rate,
        sample_count=len(sampled),
        policy_backend="training_core",
        decision_step_count=len(selected_edge_ids),
        embedding_backend="upstream_path2vec",
        policy_trace_scores=tuple(float(score) for score in decision_scores),
        policy_trace_quantiles=(),
        training_meta={
            "train_episodes": int(train_episodes),
            "training_history_length": len(history),
            "training_last_loss": training_last_loss,
            "training_total_reward": float(total_reward),
            "batch_size": int(batch_size),
            "num_quantiles": int(num_quantiles),
        },
        train_time_s=float(train_time_s),
        decision_time_s=float(decision_time_s),
    )
