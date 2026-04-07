from __future__ import annotations

import math
import random
import statistics
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter

from ctd_r.algo.td_learning import SUPPORTED_ALGORITHMS, run_algorithm_suite, write_json_summary
from ctd_r.app.config import BatchRunConfig, ComparisonEvalConfig, SingleRunConfig, load_single_run_config
from ctd_r.app.runlog import annotate_runtime_summary, close_runtime_session, create_runtime_session, load_latest_resume_snapshots
from ctd_r.eval.graph import build_graph, enumerate_path_metrics, estimate_path_success_rate, shortest_path_by_edge_cost
from ctd_r.eval.io import generate_sigma_values, load_tntp_network, load_tntp_trips
from ctd_r.eval.toy import ToyNetwork, default_toy_network


@dataclass(frozen=True)
class ToyRunResult:
    q_mean_history: tuple[tuple[float, ...], ...]
    q_variance_history: tuple[tuple[float, ...], ...]
    performance_history: tuple[float, ...]
    final_q_mean: tuple[float, ...]
    final_q_variance: tuple[float, ...]
    final_q_table: tuple[float, ...]
    final_best_action: int


def _epsilon_greedy_action(q_table: tuple[float, ...], epsilon: float, rng: random.Random) -> int:
    actions = list(range(len(q_table)))
    if rng.random() >= epsilon:
        return min(actions, key=q_table.__getitem__)
    return actions[rng.randrange(len(actions))]


def _run_single_toy_training(config: SingleRunConfig, network: ToyNetwork, seed: int) -> ToyRunResult:
    rng = random.Random(seed)
    q_mean = [0.0 for _ in range(network.action_count)]
    q_variance = [0.0 for _ in range(network.action_count)]
    q_mean_history: list[tuple[float, ...]] = []
    q_variance_history: list[tuple[float, ...]] = []
    performance_history: list[float] = []

    for episode_index in range(config.episodes):
        q_mean_history.append(tuple(q_mean))
        q_variance_history.append(tuple(q_variance))
        q_table = tuple(
            q_mean[action] + float(config.zeta) * math.sqrt(max(q_variance[action], 0.0))
            for action in range(network.action_count)
        )
        action = _epsilon_greedy_action(q_table=q_table, epsilon=config.epsilon, rng=rng)
        reward = network.sample_reward(action_index=action, rng=rng)
        delta = reward - q_mean[action]
        q_mean[action] = q_mean[action] + config.alpha * delta
        delta_variance = delta * delta - q_variance[action]
        q_variance[action] = q_variance[action] + config.beta * delta_variance
        if (episode_index + 1) % config.interval == 0:
            updated_q_table = tuple(
                q_mean[index] + float(config.zeta) * math.sqrt(max(q_variance[index], 0.0))
                for index in range(network.action_count)
            )
            best_action = min(range(network.action_count), key=updated_q_table.__getitem__)
            performance_history.append(network.objective_value(best_action, float(config.zeta)))

    final_q_table = tuple(
        q_mean[index] + float(config.zeta) * math.sqrt(max(q_variance[index], 0.0))
        for index in range(network.action_count)
    )
    final_best_action = min(range(network.action_count), key=final_q_table.__getitem__)
    return ToyRunResult(
        q_mean_history=tuple(q_mean_history),
        q_variance_history=tuple(q_variance_history),
        performance_history=tuple(performance_history),
        final_q_mean=tuple(q_mean),
        final_q_variance=tuple(q_variance),
        final_q_table=final_q_table,
        final_best_action=final_best_action,
    )


def _aggregate_history(history_runs: list[tuple[tuple[float, ...], ...]]) -> dict[str, list[list[float]]]:
    history_mean: list[list[float]] = []
    history_std: list[list[float]] = []
    for episode_index in range(len(history_runs[0])):
        episode_mean: list[float] = []
        episode_std: list[float] = []
        for action_index in range(len(history_runs[0][episode_index])):
            values = [run[episode_index][action_index] for run in history_runs]
            episode_mean.append(statistics.fmean(values))
            episode_std.append(statistics.pstdev(values))
        history_mean.append(episode_mean)
        history_std.append(episode_std)
    return {"mean": history_mean, "std": history_std}


def _aggregate_vector(vectors: list[tuple[float, ...]]) -> dict[str, list[float]]:
    return {
        "mean": [statistics.fmean([vector[index] for vector in vectors]) for index in range(len(vectors[0]))],
        "std": [statistics.pstdev([vector[index] for vector in vectors]) for index in range(len(vectors[0]))],
    }


def _run_toy(config: SingleRunConfig, network: ToyNetwork | None = None) -> dict[str, object]:
    toy_network = network or default_toy_network()
    run_results = [
        _run_single_toy_training(config=config, network=toy_network, seed=config.seed + run_index)
        for run_index in range(config.average_runs)
    ]
    q_mean_history = _aggregate_history([result.q_mean_history for result in run_results])
    q_variance_history = _aggregate_history([result.q_variance_history for result in run_results])
    performance_history = _aggregate_vector([result.performance_history for result in run_results])
    final_q_mean = _aggregate_vector([result.final_q_mean for result in run_results])
    final_q_variance = _aggregate_vector([result.final_q_variance for result in run_results])
    final_q_table = _aggregate_vector([result.final_q_table for result in run_results])
    best_action_counts = [0 for _ in range(toy_network.action_count)]
    for result in run_results:
        best_action_counts[result.final_best_action] += 1
    best_action_index = min(range(toy_network.action_count), key=final_q_table["mean"].__getitem__)
    return {
        "schema_version": "ctd_r.v1",
        "algorithm": "CTD",
        "mode": "single",
        "scenario": config.scenario_name,
        "run_name": config.run_name,
        "phase": "template_single_toy",
        "seed": config.seed,
        "config": {
            "episodes": config.episodes,
            "average_runs": config.average_runs,
            "interval": config.interval,
            "epsilon": config.epsilon,
            "zeta": config.zeta,
            "alpha": config.alpha,
            "beta": config.beta,
            "seed": config.seed,
        },
        "toy_network": {
            "mean_values": list(toy_network.mean_values),
            "std_values": list(toy_network.std_values),
            "true_objective_values": [
                toy_network.objective_value(action_index, float(config.zeta)) for action_index in range(toy_network.action_count)
            ],
            "true_best_action_1based": toy_network.best_action(float(config.zeta)) + 1,
        },
        "final": {
            "best_action_index_1based": best_action_index + 1,
            "best_action_counts_1based": {str(index + 1): count for index, count in enumerate(best_action_counts)},
            "q_mean": final_q_mean,
            "q_variance": final_q_variance,
            "q_table": final_q_table,
        },
        "histories": {
            "q_mean": q_mean_history,
            "q_variance": q_variance_history,
            "performance": performance_history,
        },
    }


def _run_small_graph(config: SingleRunConfig) -> dict[str, object]:
    graph = build_graph(config.edges, origin=int(config.origin), destination=int(config.destination))
    path_metrics = enumerate_path_metrics(graph=graph, zeta=float(config.zeta))
    true_best_path = min(path_metrics, key=lambda item: item.objective_value)
    training_started = perf_counter()
    summary = run_algorithm_suite(
        graph=graph,
        algorithms=config.algorithms,
        episodes=config.episodes,
        average_runs=config.average_runs,
        interval=config.interval,
        epsilon=config.epsilon,
        zeta=float(config.zeta),
        alpha=config.alpha,
        beta=config.beta,
        lambda_mean=float(config.lambda_mean),
        lambda_variance=float(config.lambda_variance),
        seed=config.seed,
        max_steps=int(config.max_steps),
        reference_path=true_best_path,
        phase_name="template_single_small_graph",
        run_name=config.run_name,
        extra_config={"scenario": config.scenario_name, "schema_version": "ctd_r.v1", "algorithm": "CTD", "mode": "single"},
        reference_label="true_best_path",
    )
    training_time_s = perf_counter() - training_started
    summary["scenario"] = config.scenario_name
    summary["schema_version"] = "ctd_r.v1"
    summary["algorithm"] = "CTD"
    summary["mode"] = "single"
    summary["origin"] = config.origin
    summary["destination"] = config.destination
    summary["seed"] = config.seed
    summary["zeta"] = config.zeta
    _run_comparison_eval(
        config=config,
        comparison_eval=config.comparison_eval,
        graph=graph,
        let_path=true_best_path,
        reference_path=true_best_path,
        summary=summary,
    )
    summary["timing"] = {
        "reference_prep_time_s": 0.0,
        "training_time_s": training_time_s,
        "evaluation_time_s": 0.0,
        "offline_time_s": training_time_s,
        "online_time_s": 0.0,
        "total_time_s": training_time_s,
    }
    return summary


def _lognormal_params(mean_value: float, std_value: float) -> dict[str, float]:
    variance = std_value * std_value
    sigma_squared = math.log(1.0 + variance / (mean_value * mean_value))
    return {"log_mu": math.log(mean_value) - 0.5 * sigma_squared, "log_sigma": math.sqrt(sigma_squared)}


def _load_resume_snapshots(config: SingleRunConfig, *, phase_name: str, allow_missing: bool = False) -> dict[tuple[str, int], dict[str, object]] | None:
    if not config.resume.enabled:
        return None
    if config.resume.checkpoint_dir is None:
        raise ValueError("resume.checkpoint_dir must be set when resume.enabled is true")
    try:
        return load_latest_resume_snapshots(
            checkpoint_dir=config.resume.checkpoint_dir,
            run_name=config.run_name,
            phase_name=phase_name,
            zeta=float(config.zeta) if config.zeta is not None else None,
        )
    except ValueError:
        if allow_missing:
            return None
        raise


def _edge_ids_from_path_mapping(path_mapping: object) -> tuple[int, ...] | None:
    if not isinstance(path_mapping, dict):
        return None
    raw_edge_ids = path_mapping.get("edge_ids")
    if not isinstance(raw_edge_ids, list) or not raw_edge_ids:
        return None
    return tuple(int(edge_id) for edge_id in raw_edge_ids)


def _resolve_sioux_dataset_mode(config: SingleRunConfig) -> str:
    if config.network_path is None or config.trips_path is None:
        raise ValueError("sioux run requires network_path and trips_path")
    network_suffix = config.network_path.suffix.lower()
    trips_suffix = config.trips_path.suffix.lower()
    if network_suffix == ".csv" and trips_suffix == ".csv":
        return "root_siouxfalls_canonical_tables"
    return "ctd_tntp_public"


def _resolve_sioux_source_repo(dataset_mode: str) -> str:
    if dataset_mode == "root_siouxfalls_canonical_tables":
        return "repository_root_data"
    return "TransportationNetworks"


def _run_comparison_eval(
    *,
    config: SingleRunConfig,
    comparison_eval: ComparisonEvalConfig,
    graph,
    let_path,
    reference_path,
    summary: dict[str, object],
) -> None:
    if not comparison_eval.enabled:
        return
    if comparison_eval.budget_source != "let_path_mean_cost":
        raise ValueError("unsupported comparison_eval.budget_source")
    time_budget = let_path.mean_cost * comparison_eval.budget_alpha
    reference_eval = estimate_path_success_rate(
        graph=graph,
        edge_ids=reference_path.edge_ids,
        time_budget=time_budget,
        episodes=comparison_eval.evaluation_episodes,
        seed=config.seed + comparison_eval.seed_offset,
    )
    let_eval = estimate_path_success_rate(
        graph=graph,
        edge_ids=let_path.edge_ids,
        time_budget=time_budget,
        episodes=comparison_eval.evaluation_episodes,
        seed=config.seed + comparison_eval.seed_offset + 1,
    )
    summary["comparison_eval"] = {
        "enabled": True,
        "metric_name": "success_rate",
        "budget_source": comparison_eval.budget_source,
        "budget_alpha": comparison_eval.budget_alpha,
        "time_budget": time_budget,
        "evaluation_episodes": comparison_eval.evaluation_episodes,
        "reference_path_success_rate": reference_eval["success_rate"],
        "let_path_success_rate": let_eval["success_rate"],
    }
    algorithms = summary.get("algorithms")
    if not isinstance(algorithms, dict):
        raise TypeError("summary.algorithms must be a mapping for comparison evaluation")
    for algorithm_offset, (algorithm_name, algorithm_summary) in enumerate(algorithms.items(), start=10):
        if not isinstance(algorithm_summary, dict):
            raise TypeError("algorithm summary must be a mapping")
        final_path_edge_ids = _edge_ids_from_path_mapping(algorithm_summary.get("final_path_from_mean_q"))
        learned_eval = None
        if final_path_edge_ids is not None:
            learned_eval = estimate_path_success_rate(
                graph=graph,
                edge_ids=final_path_edge_ids,
                time_budget=time_budget,
                episodes=comparison_eval.evaluation_episodes,
                seed=config.seed + comparison_eval.seed_offset + algorithm_offset,
            )
        algorithm_summary["comparison_eval"] = {
            "enabled": True,
            "metric_name": "success_rate",
            "metric_value": None if learned_eval is None else learned_eval["success_rate"],
            "budget_source": comparison_eval.budget_source,
            "budget_alpha": comparison_eval.budget_alpha,
            "time_budget": time_budget,
            "evaluation_episodes": comparison_eval.evaluation_episodes,
            "evaluation_seed": config.seed + comparison_eval.seed_offset + algorithm_offset,
            "reference_path_success_rate": reference_eval["success_rate"],
            "let_path_success_rate": let_eval["success_rate"],
            "policy_path_success_rate": None if learned_eval is None else learned_eval["success_rate"],
            "policy_path_sample_mean_cost": None if learned_eval is None else learned_eval["sample_mean_cost"],
            "policy_path_sample_std_cost": None if learned_eval is None else learned_eval["sample_std_cost"],
            "path_matches_reference": final_path_edge_ids == reference_path.edge_ids,
            "path_objective_gap": None
            if algorithm_summary.get("final_policy_objective") is None
            else float(algorithm_summary["final_policy_objective"]) - reference_path.objective_value,
        }


def _run_sioux(
    config: SingleRunConfig,
    *,
    progress_callback=None,
    resume_snapshots=None,
) -> dict[str, object]:
    reference_prep_started = perf_counter()
    dataset_mode = _resolve_sioux_dataset_mode(config)
    network = load_tntp_network(Path(config.network_path))
    trips = load_tntp_trips(Path(config.trips_path))
    sigma_values = generate_sigma_values(network=network, nu=float(config.nu), seed=config.seed)
    edge_specs = []
    for edge_id, (edge, sigma_value) in enumerate(zip(network.edges, sigma_values), start=1):
        edge_specs.append(
            {
                "edge_id": edge_id,
                "start": edge.init_node,
                "end": edge.term_node,
                "mean": edge.free_flow_time,
                "std": sigma_value,
                "distribution": "lognormal",
                "distribution_params": _lognormal_params(edge.free_flow_time, sigma_value),
            }
        )
    graph = build_graph(tuple(edge_specs), origin=int(config.origin), destination=int(config.destination))
    exact_reference_path = min(
        enumerate_path_metrics(graph=graph, zeta=float(config.zeta), max_depth=network.node_count),
        key=lambda item: item.objective_value,
    )
    let_edge_costs = {edge.edge_id: edge.mean_cost for edge in graph.edges}
    let_path = shortest_path_by_edge_cost(graph=graph, edge_costs=let_edge_costs, zeta=float(config.zeta))
    reference_prep_time_s = perf_counter() - reference_prep_started
    training_started = perf_counter()
    summary = run_algorithm_suite(
        graph=graph,
        algorithms=config.algorithms,
        episodes=config.episodes,
        average_runs=config.average_runs,
        interval=config.interval,
        epsilon=config.epsilon,
        zeta=float(config.zeta),
        alpha=config.alpha,
        beta=config.beta,
        lambda_mean=float(config.lambda_mean),
        lambda_variance=float(config.lambda_variance),
        seed=config.seed,
        max_steps=int(config.max_steps),
        reference_path=exact_reference_path,
        phase_name="template_single_sioux",
        run_name=config.run_name,
        extra_config={
            "schema_version": "ctd_r.v1",
            "algorithm": "CTD",
            "mode": "single",
            "scenario": config.scenario_name,
            "dataset_mode": dataset_mode,
            "evaluation_contract": "training_core_plus_post_train_success_eval",
            "time_contract": "reference_prep_plus_offline_train_plus_online_eval",
            "nu": config.nu,
            "network_path": str(config.network_path),
            "trips_path": str(config.trips_path),
            "origin": config.origin,
            "destination": config.destination,
            "reference_mode": "exact_simple_path_enumeration",
            "od_demand": trips.demand[int(config.origin)][int(config.destination)],
        },
        reference_label="exact_reference_path",
        early_stop=config.early_stop,
        progress_callback=progress_callback,
        resume_snapshots=resume_snapshots,
    )
    training_time_s = perf_counter() - training_started
    evaluation_started = perf_counter()
    summary["schema_version"] = "ctd_r.v1"
    summary["algorithm"] = "CTD"
    summary["mode"] = "single"
    summary["scenario"] = config.scenario_name
    summary["origin"] = config.origin
    summary["destination"] = config.destination
    summary["seed"] = config.seed
    summary["zeta"] = config.zeta
    summary["dataset_mode"] = dataset_mode
    summary["evaluation_contract"] = "training_core_plus_post_train_success_eval"
    summary["time_contract"] = "reference_prep_plus_offline_train_plus_online_eval"
    summary["let_path"] = {
        "edge_ids": list(let_path.edge_ids),
        "node_path": list(let_path.node_path),
        "mean_cost": let_path.mean_cost,
        "std_cost": let_path.std_cost,
        "objective_value": let_path.objective_value,
    }
    summary["data_audit"] = {
        "network_nodes": network.node_count,
        "network_links": network.link_count,
        "zones": network.zone_count,
        "total_od_flow": trips.total_od_flow,
        "source_repo": _resolve_sioux_source_repo(dataset_mode),
    }
    _run_comparison_eval(
        config=config,
        comparison_eval=config.comparison_eval,
        graph=graph,
        let_path=let_path,
        reference_path=exact_reference_path,
        summary=summary,
    )
    evaluation_time_s = perf_counter() - evaluation_started
    summary["timing"] = {
        "reference_prep_time_s": reference_prep_time_s,
        "training_time_s": training_time_s,
        "evaluation_time_s": evaluation_time_s,
        "offline_time_s": training_time_s,
        "online_time_s": evaluation_time_s,
        "total_time_s": reference_prep_time_s + training_time_s + evaluation_time_s,
    }
    return summary


def execute_single_config(config: SingleRunConfig) -> dict[str, object]:
    if config.kind == "toy":
        toy_started = perf_counter()
        summary = _run_toy(config)
        total_time_s = perf_counter() - toy_started
        summary["timing"] = {
            "reference_prep_time_s": 0.0,
            "training_time_s": total_time_s,
            "evaluation_time_s": 0.0,
            "offline_time_s": total_time_s,
            "online_time_s": 0.0,
            "total_time_s": total_time_s,
        }
        write_json_summary(summary, config.output_path)
        return summary
    runtime_session = create_runtime_session(
        mode="single",
        run_name=config.run_name,
        output=config.output,
        checkpoint=config.checkpoint,
        early_stop=config.early_stop,
        resume=config.resume,
    )
    try:
        runtime_session.logger.log(
            "run_start",
            mode="single",
            run_name=config.run_name,
            scenario=config.scenario_name,
            episodes=config.episodes,
            average_runs=config.average_runs,
            zeta=config.zeta,
            seed=config.seed,
            output_path=config.output_path,
            resume_enabled=config.resume.enabled,
        )
        if config.kind == "small_graph":
            summary = _run_small_graph(config)
        elif config.kind == "sioux_tntp":
            resume_snapshots = _load_resume_snapshots(config, phase_name="template_single_sioux")
            if resume_snapshots is not None:
                for snapshot in resume_snapshots.values():
                    runtime_session.record_resume_loaded(snapshot)
            summary = _run_sioux(config, progress_callback=runtime_session.progress_callback, resume_snapshots=resume_snapshots)
        else:
            raise ValueError(f"unsupported single-run kind: {config.kind}")
        annotate_runtime_summary(summary, runtime_session)
        write_json_summary(summary, config.output_path)
        runtime_session.logger.log(
            "run_done",
            mode="single",
            run_name=config.run_name,
            output_path=config.output_path,
            log_path=runtime_session.logger.log_path,
        )
        return summary
    finally:
        close_runtime_session(runtime_session)


def run_single(config: str | Path | SingleRunConfig) -> dict[str, object]:
    resolved_config = config if isinstance(config, SingleRunConfig) else load_single_run_config(config)
    return execute_single_config(resolved_config)


def single_config_from_batch(config: BatchRunConfig, *, run_name: str, output_path: Path, zeta: float | None, lambda_variance: float | None, seed_offset: int = 0) -> SingleRunConfig:
    return SingleRunConfig(
        mode="single",
        kind=config.kind,
        run_name=run_name,
        scenario_name=config.scenario_name,
        output_path=output_path,
        episodes=config.episodes,
        average_runs=config.average_runs,
        interval=config.interval,
        epsilon=config.epsilon,
        alpha=config.alpha,
        beta=config.beta,
        seed=config.seed + seed_offset,
        output=config.output,
        checkpoint=config.checkpoint,
        early_stop=config.early_stop,
        resume=config.resume,
        zeta=zeta if zeta is not None else config.zeta,
        lambda_mean=config.lambda_mean,
        lambda_variance=lambda_variance if lambda_variance is not None else config.lambda_variance,
        algorithms=config.algorithms,
        max_steps=config.max_steps,
        origin=config.origin,
        destination=config.destination,
        network_path=config.network_path,
        trips_path=config.trips_path,
        nu=config.nu,
        comparison_eval=config.comparison_eval,
    )
