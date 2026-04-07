from __future__ import annotations

from typing import Callable

from .graph_algorithms import write_graph_summary
from .runtime_execution import annotate_runtime_summary, close_runtime_session, create_runtime_session
from .sioux_config import SiouxConfig
from .sioux_runner import load_sioux_resume_snapshots, run_sioux_experiment
from .sioux_sweep_config import SiouxSweepConfig


def _format_zeta_key(zeta: float) -> str:
    return f"{zeta:g}"


def _build_single_config(config: SiouxSweepConfig, zeta: float, seed_offset: int) -> SiouxConfig:
    return SiouxConfig(
        run_name=f"{config.run_name}_zeta_{_format_zeta_key(zeta)}",
        network_path=config.network_path,
        trips_path=config.trips_path,
        output_path=config.output_path,
        episodes=config.episodes,
        average_runs=config.average_runs,
        interval=config.interval,
        epsilon=config.epsilon,
        zeta=zeta,
        alpha=config.alpha,
        beta=config.beta,
        lambda_mean=config.lambda_mean,
        lambda_variance=config.lambda_variance,
        nu=config.nu,
        seed=config.seed + seed_offset,
        max_steps=config.max_steps,
        origin=config.origin,
        destination=config.destination,
        algorithms=config.algorithms,
        output=config.output,
        checkpoint=config.checkpoint,
        early_stop=config.early_stop,
        resume=config.resume,
    )


def run_sioux_zeta_scan(
    config: SiouxSweepConfig,
    *,
    progress_callback: Callable[[dict[str, object]], None] | None = None,
    resume_callback: Callable[[dict[str, object]], None] | None = None,
) -> dict[str, object]:
    zeta_results: dict[str, dict[str, object]] = {}
    cross_zeta_algorithms = {
        algorithm_name: {
            "final_objective_by_zeta": [],
            "episodes_to_reference_objective": [],
            "episodes_to_within_1pct": [],
        }
        for algorithm_name in config.algorithms
    }
    reference_objective_by_zeta: list[float] = []
    let_objective_by_zeta: list[float] = []
    lambda_vs_ctd_within_1pct: list[dict[str, object]] = []
    best_final_objective_algorithm_by_zeta: list[dict[str, object]] = []

    for index, zeta in enumerate(config.zetas):
        def _progress_callback(snapshot: dict[str, object]) -> None:
            if progress_callback is None:
                return
            progress_snapshot = dict(snapshot)
            progress_snapshot["zeta"] = zeta
            progress_callback(progress_snapshot)

        single_config = _build_single_config(config, zeta=zeta, seed_offset=1000 * index)
        resume_snapshots = load_sioux_resume_snapshots(
            single_config,
            phase_name="phase_3_sioux_falls",
            allow_missing=True,
        )
        if resume_snapshots is not None and resume_callback is not None:
            for snapshot in resume_snapshots.values():
                resume_metadata = dict(snapshot)
                resume_metadata["zeta"] = zeta
                resume_callback(resume_metadata)
        single_summary = run_sioux_experiment(
            single_config,
            progress_callback=_progress_callback if progress_callback is not None else None,
            resume_snapshots=resume_snapshots,
        )
        zeta_key = _format_zeta_key(zeta)
        zeta_results[zeta_key] = single_summary
        reference_objective_by_zeta.append(single_summary["exact_reference_path"]["objective_value"])
        let_objective_by_zeta.append(single_summary["let_path"]["objective_value"])

        best_algorithm_name = None
        best_objective_value = None
        for algorithm_name in config.algorithms:
            algorithm_summary = single_summary["algorithms"][algorithm_name]
            final_objective = algorithm_summary["final_policy_objective"]
            convergence = algorithm_summary["convergence"]
            cross_zeta_algorithms[algorithm_name]["final_objective_by_zeta"].append(final_objective)
            cross_zeta_algorithms[algorithm_name]["episodes_to_reference_objective"].append(
                convergence["episodes_to_reference_objective"]
            )
            cross_zeta_algorithms[algorithm_name]["episodes_to_within_1pct"].append(
                convergence["episodes_to_within_1pct"]
            )
            if best_objective_value is None or final_objective < best_objective_value:
                best_algorithm_name = algorithm_name
                best_objective_value = final_objective

        ctd_within_1pct = single_summary["algorithms"]["ctd"]["convergence"]["episodes_to_within_1pct"]
        ctd_lambda_within_1pct = single_summary["algorithms"]["ctd_lambda"]["convergence"]["episodes_to_within_1pct"]
        lambda_not_slower = None
        if ctd_within_1pct is not None and ctd_lambda_within_1pct is not None:
            lambda_not_slower = ctd_lambda_within_1pct <= ctd_within_1pct
        lambda_vs_ctd_within_1pct.append(
            {
                "zeta": zeta,
                "ctd": ctd_within_1pct,
                "ctd_lambda": ctd_lambda_within_1pct,
                "ctd_lambda_not_slower": lambda_not_slower,
            }
        )
        best_final_objective_algorithm_by_zeta.append(
            {
                "zeta": zeta,
                "algorithm": best_algorithm_name,
                "objective_value": best_objective_value,
            }
        )

    return {
        "run_name": config.run_name,
        "phase": "phase_3_sioux_zeta_scan",
        "config": {
            "episodes": config.episodes,
            "average_runs": config.average_runs,
            "interval": config.interval,
            "epsilon": config.epsilon,
            "zetas": list(config.zetas),
            "alpha": config.alpha,
            "beta": config.beta,
            "lambda_mean": config.lambda_mean,
            "lambda_variance": config.lambda_variance,
            "nu": config.nu,
            "seed": config.seed,
            "max_steps": config.max_steps,
            "origin": config.origin,
            "destination": config.destination,
            "algorithms": list(config.algorithms),
            "network_path": str(config.network_path),
            "trips_path": str(config.trips_path),
        },
        "zeta_results": zeta_results,
        "cross_zeta_audit": {
            "zeta_order": list(config.zetas),
            "reference_objective_by_zeta": reference_objective_by_zeta,
            "let_objective_by_zeta": let_objective_by_zeta,
            "algorithms": cross_zeta_algorithms,
            "lambda_vs_ctd_within_1pct": lambda_vs_ctd_within_1pct,
            "best_final_objective_algorithm_by_zeta": best_final_objective_algorithm_by_zeta,
        },
    }


def execute_sioux_zeta_scan(config: SiouxSweepConfig) -> dict[str, object]:
    runtime_session = create_runtime_session(
        mode="sweep",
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
            episodes=config.episodes,
            average_runs=config.average_runs,
            zetas=",".join(f"{value:g}" for value in config.zetas),
            seed=config.seed,
            output_path=config.output_path,
            resume_enabled=config.resume.enabled,
        )
        summary = run_sioux_zeta_scan(
            config,
            progress_callback=runtime_session.progress_callback,
            resume_callback=runtime_session.record_resume_loaded,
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


__all__ = ["execute_sioux_zeta_scan", "run_sioux_zeta_scan", "write_graph_summary"]
