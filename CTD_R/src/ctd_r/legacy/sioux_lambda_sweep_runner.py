from __future__ import annotations

from typing import Callable

from .graph_algorithms import write_graph_summary
from .runtime_execution import annotate_runtime_summary, close_runtime_session, create_runtime_session
from .sioux_config import SiouxConfig
from .sioux_lambda_sweep_config import SiouxLambdaSweepConfig
from .sioux_runner import load_sioux_resume_snapshots, run_sioux_experiment


def _format_lambda_key(lambda_value: float) -> str:
    return f"{lambda_value:g}"


def _build_single_config(config: SiouxLambdaSweepConfig, lambda_variance: float) -> SiouxConfig:
    lambda_key = _format_lambda_key(lambda_variance).replace(".", "p")
    return SiouxConfig(
        run_name=f"{config.run_name}_lambda_var_{lambda_key}",
        network_path=config.network_path,
        trips_path=config.trips_path,
        output_path=config.output_path,
        episodes=config.episodes,
        average_runs=config.average_runs,
        interval=config.interval,
        epsilon=config.epsilon,
        zeta=config.zeta,
        alpha=config.alpha,
        beta=config.beta,
        lambda_mean=config.lambda_mean,
        lambda_variance=lambda_variance,
        nu=config.nu,
        seed=config.seed,
        max_steps=config.max_steps,
        origin=config.origin,
        destination=config.destination,
        algorithms=config.algorithms,
        output=config.output,
        checkpoint=config.checkpoint,
        early_stop=config.early_stop,
        resume=config.resume,
    )


def run_sioux_lambda_variance_scan(
    config: SiouxLambdaSweepConfig,
    *,
    progress_callback: Callable[[dict[str, object]], None] | None = None,
    resume_callback: Callable[[dict[str, object]], None] | None = None,
) -> dict[str, object]:
    lambda_results: dict[str, dict[str, object]] = {}
    cross_lambda_algorithms = {
        algorithm_name: {
            "final_objective_by_lambda_variance": [],
            "episodes_to_reference_objective": [],
            "episodes_to_within_1pct": [],
        }
        for algorithm_name in config.algorithms
    }
    reference_objective_by_lambda_variance: list[float] = []
    let_objective_by_lambda_variance: list[float] = []
    lambda_vs_ctd_within_1pct: list[dict[str, object]] = []
    best_final_objective_algorithm_by_lambda_variance: list[dict[str, object]] = []

    for lambda_variance in config.lambda_variances:
        def _progress_callback(snapshot: dict[str, object]) -> None:
            if progress_callback is None:
                return
            progress_snapshot = dict(snapshot)
            progress_snapshot["lambda_mean"] = config.lambda_mean
            progress_snapshot["lambda_variance"] = lambda_variance
            progress_callback(progress_snapshot)

        single_config = _build_single_config(config, lambda_variance=lambda_variance)
        resume_snapshots = load_sioux_resume_snapshots(
            single_config,
            phase_name="phase_3_sioux_falls",
            allow_missing=True,
        )
        if resume_snapshots is not None and resume_callback is not None:
            for snapshot in resume_snapshots.values():
                resume_metadata = dict(snapshot)
                resume_metadata["lambda_mean"] = config.lambda_mean
                resume_metadata["lambda_variance"] = lambda_variance
                resume_callback(resume_metadata)
        single_summary = run_sioux_experiment(
            single_config,
            progress_callback=_progress_callback if progress_callback is not None else None,
            resume_snapshots=resume_snapshots,
        )
        lambda_key = _format_lambda_key(lambda_variance)
        lambda_results[lambda_key] = single_summary
        reference_objective_by_lambda_variance.append(single_summary["exact_reference_path"]["objective_value"])
        let_objective_by_lambda_variance.append(single_summary["let_path"]["objective_value"])

        best_algorithm_name = None
        best_objective_value = None
        for algorithm_name in config.algorithms:
            algorithm_summary = single_summary["algorithms"][algorithm_name]
            final_objective = algorithm_summary["final_policy_objective"]
            convergence = algorithm_summary["convergence"]
            cross_lambda_algorithms[algorithm_name]["final_objective_by_lambda_variance"].append(final_objective)
            cross_lambda_algorithms[algorithm_name]["episodes_to_reference_objective"].append(
                convergence["episodes_to_reference_objective"]
            )
            cross_lambda_algorithms[algorithm_name]["episodes_to_within_1pct"].append(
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
                "lambda_variance": lambda_variance,
                "ctd": ctd_within_1pct,
                "ctd_lambda": ctd_lambda_within_1pct,
                "ctd_lambda_not_slower": lambda_not_slower,
            }
        )
        best_final_objective_algorithm_by_lambda_variance.append(
            {
                "lambda_variance": lambda_variance,
                "algorithm": best_algorithm_name,
                "objective_value": best_objective_value,
            }
        )

    return {
        "run_name": config.run_name,
        "phase": "phase_3_sioux_lambda_variance_scan",
        "config": {
            "episodes": config.episodes,
            "average_runs": config.average_runs,
            "interval": config.interval,
            "epsilon": config.epsilon,
            "zeta": config.zeta,
            "alpha": config.alpha,
            "beta": config.beta,
            "lambda_mean": config.lambda_mean,
            "lambda_variances": list(config.lambda_variances),
            "nu": config.nu,
            "seed": config.seed,
            "max_steps": config.max_steps,
            "origin": config.origin,
            "destination": config.destination,
            "algorithms": list(config.algorithms),
            "network_path": str(config.network_path),
            "trips_path": str(config.trips_path),
        },
        "lambda_variance_results": lambda_results,
        "cross_lambda_variance_audit": {
            "lambda_variance_order": list(config.lambda_variances),
            "reference_objective_by_lambda_variance": reference_objective_by_lambda_variance,
            "let_objective_by_lambda_variance": let_objective_by_lambda_variance,
            "algorithms": cross_lambda_algorithms,
            "lambda_vs_ctd_within_1pct": lambda_vs_ctd_within_1pct,
            "best_final_objective_algorithm_by_lambda_variance": best_final_objective_algorithm_by_lambda_variance,
        },
    }


def execute_sioux_lambda_variance_scan(config: SiouxLambdaSweepConfig) -> dict[str, object]:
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
            zeta=config.zeta,
            lambda_mean=config.lambda_mean,
            lambda_variances=",".join(f"{value:g}" for value in config.lambda_variances),
            seed=config.seed,
            output_path=config.output_path,
            resume_enabled=config.resume.enabled,
        )
        summary = run_sioux_lambda_variance_scan(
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


__all__ = [
    "execute_sioux_lambda_variance_scan",
    "run_sioux_lambda_variance_scan",
    "write_graph_summary",
]
