from __future__ import annotations

import math
from typing import Callable

from .graph_algorithms import run_algorithm_suite, write_graph_summary
from .graph_env import build_graph, enumerate_path_metrics, shortest_path_by_edge_cost
from .runtime_execution import annotate_runtime_summary, close_runtime_session, create_runtime_session
from .runtime_support import load_latest_resume_snapshots
from .sioux_config import SiouxConfig
from .tntp_io import generate_sigma_values, load_tntp_network, load_tntp_trips


def _lognormal_params(mean_value: float, std_value: float) -> dict[str, float]:
    # The paper gives mean and std on each link; sampling uses the equivalent lognormal parameters.
    variance = std_value * std_value
    sigma_squared = math.log(1.0 + variance / (mean_value * mean_value))
    return {
        "log_mu": math.log(mean_value) - 0.5 * sigma_squared,
        "log_sigma": math.sqrt(sigma_squared),
    }


def load_sioux_resume_snapshots(
    config: SiouxConfig,
    *,
    phase_name: str,
    allow_missing: bool = False,
) -> dict[tuple[str, int], dict[str, object]] | None:
    if not config.resume.enabled:
        return None
    if config.resume.checkpoint_dir is None:
        raise ValueError("resume.checkpoint_dir must be set when resume.enabled is true")
    try:
        return load_latest_resume_snapshots(
            checkpoint_dir=config.resume.checkpoint_dir,
            run_name=config.run_name,
            phase_name=phase_name,
            zeta=config.zeta,
        )
    except ValueError:
        if allow_missing:
            return None
        raise


def run_sioux_experiment(
    config: SiouxConfig,
    *,
    progress_callback: Callable[[dict[str, object]], None] | None = None,
    resume_snapshots: dict[tuple[str, int], dict[str, object]] | None = None,
) -> dict[str, object]:
    # Phase 3 wraps the generic graph learner with real Sioux Falls data and paper-style sigma generation.
    network = load_tntp_network(config.network_path)
    trips = load_tntp_trips(config.trips_path)
    sigma_values = generate_sigma_values(network=network, nu=config.nu, seed=config.seed)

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

    graph = build_graph(tuple(edge_specs), origin=config.origin, destination=config.destination)
    # Exact simple-path enumeration is still affordable on Sioux Falls and gives us an auditable reference target.
    exact_reference_path = min(
        enumerate_path_metrics(graph=graph, zeta=config.zeta, max_depth=network.node_count),
        key=lambda item: item.objective_value,
    )
    let_edge_costs = {edge.edge_id: edge.mean_cost for edge in graph.edges}
    let_path = shortest_path_by_edge_cost(graph=graph, edge_costs=let_edge_costs, zeta=config.zeta)

    summary = run_algorithm_suite(
        graph=graph,
        algorithms=config.algorithms,
        episodes=config.episodes,
        average_runs=config.average_runs,
        interval=config.interval,
        epsilon=config.epsilon,
        zeta=config.zeta,
        alpha=config.alpha,
        beta=config.beta,
        lambda_mean=config.lambda_mean,
        lambda_variance=config.lambda_variance,
        seed=config.seed,
        max_steps=config.max_steps,
        reference_path=exact_reference_path,
        phase_name="phase_3_sioux_falls",
        run_name=config.run_name,
        extra_config={
            "nu": config.nu,
            "network_path": str(config.network_path),
            "trips_path": str(config.trips_path),
            "origin": config.origin,
            "destination": config.destination,
            "reference_mode": "exact_simple_path_enumeration",
            "od_demand": trips.demand[config.origin][config.destination],
        },
        reference_label="exact_reference_path",
        early_stop=config.early_stop,
        progress_callback=progress_callback,
        resume_snapshots=resume_snapshots,
    )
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
        "source_repo": "TransportationNetworks",
    }
    return summary


def execute_sioux_experiment(config: SiouxConfig) -> dict[str, object]:
    phase_name = "phase_3_sioux_falls"
    # The CLI-facing function is intentionally thin: open runtime session, run experiment, attach runtime metadata.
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
            mode=runtime_session.mode,
            run_name=config.run_name,
            origin=config.origin,
            destination=config.destination,
            episodes=config.episodes,
            average_runs=config.average_runs,
            zeta=config.zeta,
            seed=config.seed,
            output_path=config.output_path,
            resume_enabled=config.resume.enabled,
        )
        resume_snapshots = load_sioux_resume_snapshots(config, phase_name=phase_name)
        if resume_snapshots is not None:
            for snapshot in resume_snapshots.values():
                runtime_session.record_resume_loaded(snapshot)
        summary = run_sioux_experiment(
            config,
            progress_callback=runtime_session.progress_callback,
            resume_snapshots=resume_snapshots,
        )
        annotate_runtime_summary(summary, runtime_session)
        runtime_session.logger.log(
            "run_done",
            mode=runtime_session.mode,
            run_name=config.run_name,
            output_path=config.output_path,
            log_path=runtime_session.logger.log_path,
            checkpoint_count=len(runtime_session.checkpoint_recorder.written_paths),
            resume_loaded_count=len(runtime_session.resume_events),
        )
        return summary
    finally:
        close_runtime_session(runtime_session)


__all__ = ["execute_sioux_experiment", "load_sioux_resume_snapshots", "run_sioux_experiment", "write_graph_summary"]
