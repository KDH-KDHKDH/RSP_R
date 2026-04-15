from __future__ import annotations

from dataclasses import dataclass
import io
from pathlib import Path
import random
from time import perf_counter
from typing import Any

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
    supplementary_unseen_eval_time_s: float
    training_device_resolved: str
    online_eval_device_resolved: str
    train_eval_records: tuple[dict[str, float | int], ...]
    primary_eval_records: tuple[dict[str, float | int], ...]
    supplementary_unseen_eval_records: tuple[dict[str, float | int], ...]
    supplementary_unseen_metric_value: float | None


def _evaluate_origin_policy(
    *,
    eval_agent: DQNAgent,
    env: RoutingEnv,
    network: NetworkData,
    origin: int,
    episodes: int,
    rsp_parameter: float,
    sample_seed: int,
    precomputed_walk: list[int] | None = None,
) -> dict[str, float | int]:
    walk = list(precomputed_walk) if precomputed_walk is not None else eval_agent.full_path(env=env, origin=origin)[1]
    selected_edge_ids = env.selected_edge_ids_from_walk(walk)

    edge_lookup = {int(edge.edge_id): edge for edge in network.edges}
    path_edges = [edge_lookup[edge_id] for edge_id in selected_edge_ids]
    planned_mean_time = float(sum(float(edge.mean_cost) for edge in path_edges))
    time_budget = float(planned_mean_time * rsp_parameter)
    sampled = sample_total_travel_time(path_edges=path_edges, seed=sample_seed, sample_count=episodes)
    empirical_mean_time = float(sum(float(value) for value in sampled) / len(sampled))
    empirical_std_time = float(np.std(np.asarray(sampled, dtype=float)))
    empirical_t_alpha = float(np.quantile(np.asarray(sampled, dtype=float), 0.95))
    success_rate = float(sum(1 for value in sampled if value <= time_budget) / len(sampled))
    return {
        "origin": int(origin),
        "destination": int(env.termination),
        "planned_mean_time": planned_mean_time,
        "time_budget": time_budget,
        "empirical_mean_time": empirical_mean_time,
        "empirical_std_time": empirical_std_time,
        "empirical_t_alpha": empirical_t_alpha,
        "success_rate": success_rate,
        "sample_count": int(episodes),
        "selected_edge_ids": tuple(int(edge_id) for edge_id in selected_edge_ids),
        "selected_path_nodes": tuple(int(node) for node in walk),
        "decision_step_count": len(selected_edge_ids),
    }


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
    device: str,
    online_eval_device: str,
    train_origins: tuple[int, ...] = (),
    eval_origins: tuple[int, ...] = (),
    supplementary_eval_origins: tuple[int, ...] = (),
    include_train_eval: bool = False,
    logger: Any | None = None,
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
    training_device = torch.device(device)
    eval_device = torch.device(online_eval_device)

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

    requested_train_origins = tuple(int(value) for value in train_origins) if train_origins else ()
    requested_eval_origins = tuple(int(value) for value in eval_origins) if eval_origins else ()

    origin_selection_mode = "explicit"
    if requested_train_origins:
        normalized_train_origins = requested_train_origins
    elif origin is None:
        origin_selection_mode = "auto_sampled"
        normalized_train_origins = (int(random.Random(seed).choice(reachable_origins)),)
    else:
        normalized_train_origins = (int(origin),)

    for selected_origin in normalized_train_origins:
        if selected_origin == destination:
            raise ValueError(f"origin must differ from destination: {selected_origin}")
        if selected_origin not in reachable_origins:
            raise ValueError(f"origin cannot reach destination under current network: {selected_origin} -> {destination}")

    normalized_eval_origins = requested_eval_origins or normalized_train_origins
    for eval_origin in normalized_eval_origins:
        if eval_origin == destination:
            raise ValueError(f"eval origin must differ from destination: {eval_origin}")
        if eval_origin not in reachable_origins:
            raise ValueError(f"eval origin cannot reach destination under current network: {eval_origin} -> {destination}")

    if logger is not None:
        logger.log(
            "train_setup",
            destination=destination,
            train_origins=list(normalized_train_origins),
            eval_origins=list(normalized_eval_origins),
            supplementary_eval_origins=list(supplementary_eval_origins),
            origin_selection_mode=origin_selection_mode,
            candidate_origin_count=len(reachable_origins),
            train_episodes=train_episodes,
            eval_episodes=episodes,
            embedding_dim=embedding_dim,
            batch_size=batch_size,
            layer_size=layer_size,
            buffer_size=buffer_size,
            learning_rate=learning_rate,
            tau=tau,
            gamma=gamma,
            n_step=n_step,
            num_quantiles=num_quantiles,
            epsilon_episodes=epsilon_episodes,
            min_epsilon=min_epsilon,
            embedding_num_walks=embedding_num_walks,
            embedding_walk_length=embedding_walk_length,
            training_device=training_device,
            online_eval_device=eval_device,
        )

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
    if logger is not None:
        logger.log(
            "embedding_ready",
            backend="upstream_path2vec",
            dimensions=embedding_dim,
            num_walks=embedding_num_walks,
            walk_length=embedding_walk_length,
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
        device=training_device,
        embedding_model=embedding,
        seed=seed,
        num_quantiles=num_quantiles,
    )
    train_start = perf_counter()
    if logger is not None:
        logger.log("train_start", policy_backend="training_core", total_episodes=train_episodes)
    history = agent.all_train(
        env=env,
        episodes=train_episodes,
        origins=normalized_train_origins,
        epsilon_episodes=epsilon_episodes,
        min_epsilon=min_epsilon,
        progress_callback=(lambda payload: logger.log("train_episode", **payload)) if logger is not None else None,
    )
    train_time_s = perf_counter() - train_start
    if logger is not None:
        logger.log(
            "train_done",
            history_length=len(history),
            train_time_s=train_time_s,
            last_fraction_loss=(None if not history else history[-1].fraction_loss),
            last_quantile_loss=(None if not history else history[-1].quantile_loss),
            last_average_score=(None if not history else history[-1].average_score),
        )

    checkpoint_buffer = io.BytesIO()
    torch.save(
        {
            "qnetwork_local": agent.qnetwork_local.state_dict(),
            "qnetwork_target": agent.qnetwork_target.state_dict(),
            "fpn": agent.fpn.state_dict(),
        },
        checkpoint_buffer,
    )
    checkpoint_buffer.seek(0)
    loaded_checkpoint = torch.load(checkpoint_buffer, map_location=eval_device)
    eval_agent = DQNAgent(
        input_size=embedding_dim * 3,
        layer_size=layer_size,
        n_step=n_step,
        batch_size=batch_size,
        buffer_size=buffer_size,
        learning_rate=learning_rate,
        tau=tau,
        gamma=gamma,
        device=eval_device,
        embedding_model=embedding,
        seed=seed,
        num_quantiles=num_quantiles,
    )
    eval_agent.qnetwork_local.load_state_dict(loaded_checkpoint["qnetwork_local"])
    eval_agent.qnetwork_target.load_state_dict(loaded_checkpoint["qnetwork_target"])
    eval_agent.fpn.load_state_dict(loaded_checkpoint["fpn"])

    decision_start = perf_counter()
    train_eval_records: list[dict[str, float | int]] = []
    if include_train_eval:
        for train_eval_index, train_eval_origin in enumerate(normalized_train_origins):
            train_eval_records.append(
                _evaluate_origin_policy(
                    eval_agent=eval_agent,
                    env=env,
                    network=network,
                    origin=train_eval_origin,
                    episodes=episodes,
                    rsp_parameter=rsp_parameter,
                    sample_seed=seed + 50000 + train_eval_index,
                )
            )
            if logger is not None:
                logger.log(
                    "train_eval_origin",
                    eval_origin=train_eval_origin,
                    destination=destination,
                    success_rate=train_eval_records[-1]["success_rate"],
                    empirical_mean_time=train_eval_records[-1]["empirical_mean_time"],
                    empirical_std_time=train_eval_records[-1]["empirical_std_time"],
                    empirical_t_alpha=train_eval_records[-1]["empirical_t_alpha"],
                    time_budget=train_eval_records[-1]["time_budget"],
                    selected_edge_ids=list(train_eval_records[-1]["selected_edge_ids"]),
                )
    primary_eval_records: list[dict[str, float | int]] = []
    policy_trace_scores: tuple[float, ...] = ()
    total_reward = 0.0
    for eval_index, eval_origin in enumerate(normalized_eval_origins):
        precomputed_walk = None
        if eval_index == 0:
            total_reward, walk, decision_scores = eval_agent.full_path(env=env, origin=eval_origin)
            precomputed_walk = list(walk)
            policy_trace_scores = tuple(float(score) for score in decision_scores)
        primary_eval_records.append(
            _evaluate_origin_policy(
                eval_agent=eval_agent,
                env=env,
                network=network,
                origin=eval_origin,
                episodes=episodes,
                rsp_parameter=rsp_parameter,
                sample_seed=seed + eval_index,
                precomputed_walk=precomputed_walk,
            )
        )
        if logger is not None:
            logger.log(
                "eval_origin",
                eval_origin=eval_origin,
                destination=destination,
                success_rate=primary_eval_records[-1]["success_rate"],
                empirical_mean_time=primary_eval_records[-1]["empirical_mean_time"],
                empirical_std_time=primary_eval_records[-1]["empirical_std_time"],
                empirical_t_alpha=primary_eval_records[-1]["empirical_t_alpha"],
                time_budget=primary_eval_records[-1]["time_budget"],
                selected_edge_ids=list(primary_eval_records[-1]["selected_edge_ids"]),
            )
    decision_time_s = perf_counter() - decision_start

    primary_metric_value = float(
        sum(float(record["success_rate"]) for record in primary_eval_records) / len(primary_eval_records)
    )
    primary_empirical_mean = float(
        sum(float(record["empirical_mean_time"]) for record in primary_eval_records) / len(primary_eval_records)
    )
    primary_empirical_std = float(
        sum(float(record["empirical_std_time"]) for record in primary_eval_records) / len(primary_eval_records)
    )
    primary_empirical_t_alpha = float(
        sum(float(record["empirical_t_alpha"]) for record in primary_eval_records) / len(primary_eval_records)
    )
    primary_planned_mean_time = float(
        sum(float(record["planned_mean_time"]) for record in primary_eval_records) / len(primary_eval_records)
    )
    primary_time_budget = float(
        sum(float(record["time_budget"]) for record in primary_eval_records) / len(primary_eval_records)
    )
    first_primary_eval = primary_eval_records[0]

    supplementary_unseen_eval_records: list[dict[str, float | int]] = []
    supplementary_started = perf_counter()
    for supplementary_origin in supplementary_eval_origins:
        if int(supplementary_origin) == int(selected_origin):
            continue
        supplementary_unseen_eval_records.append(
            _evaluate_origin_policy(
                eval_agent=eval_agent,
                env=env,
                network=network,
                origin=int(supplementary_origin),
                episodes=episodes,
                rsp_parameter=rsp_parameter,
                sample_seed=seed + int(supplementary_origin) * 1000 + int(destination),
            )
        )
        if logger is not None:
            logger.log(
                "supplementary_eval_origin",
                eval_origin=int(supplementary_origin),
                destination=destination,
                success_rate=supplementary_unseen_eval_records[-1]["success_rate"],
                empirical_mean_time=supplementary_unseen_eval_records[-1]["empirical_mean_time"],
                empirical_std_time=supplementary_unseen_eval_records[-1]["empirical_std_time"],
                empirical_t_alpha=supplementary_unseen_eval_records[-1]["empirical_t_alpha"],
                time_budget=supplementary_unseen_eval_records[-1]["time_budget"],
            )
    supplementary_unseen_eval_time_s = perf_counter() - supplementary_started if supplementary_unseen_eval_records else 0.0
    supplementary_unseen_metric_value = (
        float(
            sum(float(record["success_rate"]) for record in supplementary_unseen_eval_records)
            / len(supplementary_unseen_eval_records)
        )
        if supplementary_unseen_eval_records
        else None
    )

    training_last_loss = None if not history else float(history[-1].quantile_loss)
    if logger is not None:
        logger.log(
            "eval_done",
            primary_success_rate=primary_metric_value,
            primary_empirical_mean=primary_empirical_mean,
            primary_empirical_std=primary_empirical_std,
            primary_empirical_t_alpha=primary_empirical_t_alpha,
            decision_time_s=decision_time_s,
            supplementary_unseen_metric_value=supplementary_unseen_metric_value,
            supplementary_unseen_eval_time_s=supplementary_unseen_eval_time_s,
            selected_origin=int(normalized_train_origins[0]),
        )
    return TrainingRunResult(
        selected_origin=int(normalized_train_origins[0]),
        destination=int(destination),
        origin_selection_mode=origin_selection_mode,
        candidate_origin_count=len(reachable_origins),
        selected_edge_ids=tuple(first_primary_eval["selected_edge_ids"]),
        selected_path_nodes=tuple(first_primary_eval["selected_path_nodes"]),
        planned_mean_time=primary_planned_mean_time,
        empirical_mean_time=primary_empirical_mean,
        empirical_std_time=primary_empirical_std,
        empirical_t_alpha=primary_empirical_t_alpha,
        time_budget=primary_time_budget,
        success_rate=primary_metric_value,
        sample_count=int(episodes * len(primary_eval_records)),
        policy_backend="training_core",
        decision_step_count=int(first_primary_eval["decision_step_count"]),
        embedding_backend="upstream_path2vec",
        policy_trace_scores=policy_trace_scores,
        policy_trace_quantiles=(),
        training_meta={
            "train_episodes": int(train_episodes),
            "train_origin_count": len(normalized_train_origins),
            "eval_origin_count": len(normalized_eval_origins),
            "train_eval_origin_count": len(train_eval_records),
            "training_history_length": len(history),
            "training_last_loss": training_last_loss,
            "training_total_reward": float(total_reward),
            "batch_size": int(batch_size),
            "num_quantiles": int(num_quantiles),
        },
        train_time_s=float(train_time_s),
        decision_time_s=float(decision_time_s),
        supplementary_unseen_eval_time_s=float(supplementary_unseen_eval_time_s),
        training_device_resolved=str(training_device),
        online_eval_device_resolved=str(eval_device),
        train_eval_records=tuple(train_eval_records),
        primary_eval_records=tuple(primary_eval_records),
        supplementary_unseen_eval_records=tuple(supplementary_unseen_eval_records),
        supplementary_unseen_metric_value=supplementary_unseen_metric_value,
    )
